"""
O dinheiro que os internos deixam guardado com a casa, para o escritório controlar o que se gasta.

  * ENTRADA: quanto foi deixado.
  * AUTORIZAÇÃO do dia: os itens que vão ser comprados e até quanto cada um; sai o papel com o nome e o CPF para a pessoa assinar.
    Enquanto a compra não é registrada, o valor fica reservado.
  * COMPRA: o que foi gasto de fato em cada item (no total, nunca mais que o autorizado); o troco volta a ficar disponível.
  * ENTREGA A FAMILIAR: a pessoa autoriza a casa a entregar um valor a quem ela indicar; o valor fica reservado até a entrega ser registrada.
  * DEVOLUÇÃO: o que sobra é devolvido à pessoa, com recibo.

Saldo = entradas - devoluções - gastos e entregas registrados. Disponível = saldo - o reservado em autorizações ainda não cumpridas.
O dinheiro é da pessoa (não de uma internação) e é sempre contado em centavos. Quem lança não apaga nada: o que foi lançado errado é anulado.
Só o administrador exclui um lançamento de vez (excluir): some do banco e do histórico, sem volta.
"""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import selectinload

from documentos import N, Assinatura, Coluna, Documento, Paragrafo, Tabela, Titulo, data_por_extenso
from identidade import atual as identidade
from modelos import FORMAS_DE_PAGAMENTO, ItemDinheiro, MovimentoDinheiro, Pessoa, db
from prontuario import fmt_data, fmt_reais, ler_data
from validacao import cpf_valido, escrever_bem, fmt_cpf, normalizar_nome, so_digitos

LIMITE_DE_ITENS = 20
MAIOR_VALOR = 100_000_00                 # R$ 100.000,00: acima disso é erro de digitação
LARGURA = 9638                           # largura útil da folha do documento, em twips


# ------------------------------------------------------------ valores
def ler_centavos(texto):
    """"12,50", "12.5", "1.234,56" ou "1200" -> centavos; vazio ou que não é um valor -> None."""
    texto = str("" if texto is None else texto).replace("R$", "").strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d{1,2})?", texto):
        return None
    try:
        return int(Decimal(texto) * 100)
    except InvalidOperation:
        return None


def fmt(centavos):
    """12345 -> 'R$ 123,45'."""
    return fmt_reais(centavos / 100)


# ------------------------------------------------------------ saldo
@dataclass
class Saldo:
    saldo: int = 0             # o que está guardado
    reservado: int = 0         # autorizado e ainda sem a compra registrada

    @property
    def disponivel(self):
        return self.saldo - self.reservado


def saldo(pessoa):
    total = Saldo()
    for m in pessoa.dinheiro:
        if m.anulado_em:
            continue
        if m.tipo == "entrada":
            total.saldo += m.valor_centavos
        elif m.tipo == "devolucao":
            total.saldo -= m.valor_centavos
        elif m.comprado_em:
            total.saldo -= m.gasto_centavos
        else:
            total.reservado += m.valor_centavos
    return total


def resumo(pessoa):
    """O que a ficha e a tela do dinheiro mostram de uma pessoa: os números e os lançamentos, do mais novo para o mais antigo."""
    return {"pessoa": pessoa, "saldo": saldo(pessoa), "lancamentos": sorted(pessoa.dinheiro, key=lambda m: (m.data, m.id), reverse=True), "janela": para_janela(pessoa)}


def internado(pessoa):
    return any(i.status == "ativo" for i in pessoa.internacoes)


def impede_excluir(internacao):
    """Excluir o único registro de quem tem dinheiro guardado faria o saldo sumir das telas: o motivo para recusar, ou None."""
    pessoa = internacao.pessoa
    if any(o.id != internacao.id for o in pessoa.internacoes):
        return None
    s = saldo(pessoa)
    if not s.saldo and not s.reservado:
        return None
    return f"Há {fmt(s.saldo)} guardado em nome de {pessoa.nome}: registre a devolução antes de excluir."


def pessoas_com_dinheiro():
    """Quem tem algum lançamento, em ordem de nome."""
    pessoas = db.session.execute(db.select(Pessoa).where(Pessoa.dinheiro.any())
                                 .options(selectinload(Pessoa.dinheiro).selectinload(MovimentoDinheiro.itens), selectinload(Pessoa.internacoes))).scalars().all()
    return sorted(pessoas, key=lambda p: normalizar_nome(p.nome))


def a_devolver():
    """Quem já não está internado e ainda tem dinheiro guardado (ou uma autorização sem a compra registrada): [(pessoa, Saldo)]."""
    achados = []
    for p in pessoas_com_dinheiro():
        if internado(p) or not any(i.status == "inativo" for i in p.internacoes):
            continue
        s = saldo(p)
        if s.saldo or s.reservado:
            achados.append((p, s))
    return achados


# ------------------------------------------------------------ lançar
def _data(dados, erros, hoje, futuro=0):
    data = ler_data(str(dados.get("data", "")))
    if data is None:
        erros["data"] = "Informe a data."
    elif data > hoje + timedelta(days=futuro):
        erros["data"] = "A data não pode ser no futuro." if not futuro else "A data está longe demais no futuro."
    return data


def _valor(dados, erros):
    valor = ler_centavos(dados.get("valor"))
    if not valor or valor > MAIOR_VALOR:
        erros["valor"] = "Informe o valor."
    return valor


def _forma(dados, erros):
    forma = str(dados.get("forma", ""))
    if forma not in FORMAS_DE_PAGAMENTO:
        erros["forma"] = "Escolha se foi em dinheiro ou Pix."
    return forma


def _gravar(movimento):
    db.session.add(movimento)
    db.session.commit()
    return movimento


def registrar_entrada(pessoa, dados, quem, hoje):
    """(lançamento, None) ou (None, erros)."""
    erros = {}
    data, valor, forma = _data(dados, erros, hoje), _valor(dados, erros), _forma(dados, erros)
    if erros:
        return None, erros
    return _gravar(MovimentoDinheiro(pessoa=pessoa, tipo="entrada", data=data, valor_centavos=valor, forma=forma, registrado_por=quem,
                                     observacao=str(dados.get("observacao", "")).strip()[:200], disponivel_antes_centavos=saldo(pessoa).disponivel)), None


def autorizar(pessoa, dados, quem, hoje):
    """A autorização de gasto: dados = {data, itens: [{descricao, valor}]}. O total não passa do disponível."""
    erros, itens = {}, []
    data = _data(dados, erros, hoje, futuro=30)
    linhas = dados.get("itens") if isinstance(dados.get("itens"), list) else []
    for linha in linhas[:LIMITE_DE_ITENS + 1]:
        linha = linha if isinstance(linha, dict) else {}
        descricao = escrever_bem("frase", str(linha.get("descricao", "")))[:120]
        descricao = descricao[:1].upper() + descricao[1:]          # "passagem ao CAPS": a inicial maiúscula, sem mexer no resto
        bruto = str(linha.get("valor", "")).strip()
        if not descricao and not bruto:
            continue
        valor = ler_centavos(bruto)
        if not descricao or not valor or valor > MAIOR_VALOR:
            erros["itens"] = "Cada item precisa do nome e do valor."
            continue
        itens.append(ItemDinheiro(descricao=descricao, valor_centavos=valor))
    if len(linhas) > LIMITE_DE_ITENS:
        erros["itens"] = f"No máximo {LIMITE_DE_ITENS} itens por autorização."
    elif not itens:
        erros.setdefault("itens", "Informe o que vai ser comprado.")
    disponivel = saldo(pessoa).disponivel
    total = sum(i.valor_centavos for i in itens)
    if not erros and total > disponivel:
        erros["itens"] = f"Os itens somam {fmt(total)} e o disponível é {fmt(disponivel)}."
    if erros:
        return None, erros
    return _gravar(MovimentoDinheiro(pessoa=pessoa, tipo="autorizacao", data=data, valor_centavos=total, itens=itens, registrado_por=quem,
                                     disponivel_antes_centavos=disponivel)), None


def registrar_compra(movimento, dados, quem, hoje):
    """O que foi gasto em cada item: dados = {data, itens: [{id, gasto}]} (0 = não foi comprado). Também corrige uma compra já registrada."""
    if movimento.tipo != "autorizacao" or movimento.anulado_em:
        return None, {"geral": "Este lançamento não é uma autorização de pé."}
    erros = {}
    data = _data(dados, erros, hoje)
    if data and data < movimento.data:
        erros["data"] = f"A compra não pode ser antes da autorização ({fmt_data(movimento.data)})."
    enviados = {str(x.get("id")): x.get("gasto") for x in dados.get("itens") or [] if isinstance(x, dict)}
    gastos = {}
    for item in movimento.itens:
        valor = ler_centavos(enviados.get(str(item.id)))
        if valor is None or valor > MAIOR_VALOR:
            erros["itens"] = "Informe quanto custou cada item (0 se não foi comprado)."
        gastos[item.id] = valor or 0
    total = sum(gastos.values())
    if "itens" not in erros and total > movimento.valor_centavos:
        erros["itens"] = (f"O gasto ({fmt(total)}) passou do autorizado ({fmt(movimento.valor_centavos)}). "
                          "Registre até o autorizado e faça outra autorização para a diferença.")
    if erros:
        return None, erros
    for item in movimento.itens:
        item.gasto_centavos = gastos[item.id]
    movimento.comprado_em, movimento.comprado_por = data, quem
    db.session.commit()
    return movimento, None


def autorizar_entrega(pessoa, dados, quem, hoje):
    """A autorização para entregar um valor a um familiar: dados = {data, valor, forma, destinatario, parentesco, destinatario_cpf (opcional)}."""
    erros = {}
    data, valor, forma = _data(dados, erros, hoje, futuro=30), _valor(dados, erros), _forma(dados, erros)
    destinatario = escrever_bem("nome", str(dados.get("destinatario", "")).strip())[:200]
    parentesco = escrever_bem("frase", str(dados.get("parentesco", "")).strip())[:50]
    cpf = so_digitos(str(dados.get("destinatario_cpf", "")))
    if not destinatario:
        erros["destinatario"] = "Informe quem vai receber."
    if not parentesco:
        erros["parentesco"] = "Informe o parentesco."
    if cpf and not cpf_valido(cpf):
        erros["destinatario_cpf"] = "O CPF de quem vai receber não confere."
    disponivel = saldo(pessoa).disponivel
    if "valor" not in erros and valor > disponivel:
        erros["valor"] = f"Só há {fmt(disponivel)} disponível."
    if erros:
        return None, erros
    return _gravar(MovimentoDinheiro(pessoa=pessoa, tipo="entrega", data=data, valor_centavos=valor, forma=forma, registrado_por=quem, destinatario=destinatario,
                                     parentesco=parentesco, destinatario_cpf=cpf, disponivel_antes_centavos=disponivel)), None


def registrar_entrega(movimento, dados, quem, hoje):
    """O familiar recebeu: dados = {data}. Também corrige a data de uma entrega já registrada."""
    if movimento.tipo != "entrega" or movimento.anulado_em:
        return None, {"geral": "Este lançamento não é uma entrega de pé."}
    erros = {}
    data = _data(dados, erros, hoje)
    if data and data < movimento.data:
        erros["data"] = f"A entrega não pode ser antes da autorização ({fmt_data(movimento.data)})."
    if erros:
        return None, erros
    movimento.comprado_em, movimento.comprado_por = data, quem
    db.session.commit()
    return movimento, None


def devolver(pessoa, dados, quem, hoje):
    erros = {}
    data, valor, forma = _data(dados, erros, hoje), _valor(dados, erros), _forma(dados, erros)
    disponivel = saldo(pessoa).disponivel
    if "valor" not in erros and valor > disponivel:
        erros["valor"] = f"Só há {fmt(disponivel)} disponível."
    if erros:
        return None, erros
    return _gravar(MovimentoDinheiro(pessoa=pessoa, tipo="devolucao", data=data, valor_centavos=valor, forma=forma, registrado_por=quem,
                                     disponivel_antes_centavos=disponivel)), None


def corrigir(movimento, dados, quem, hoje):
    """Editar um lançamento: o antigo é anulado (continua no histórico, com o valor que tinha) e um novo toma o lugar, com as mesmas conferências de quem lança.
    Uma autorização só se edita antes de cumprida (depois, o que se edita é a compra ou a entrega): o papel novo é o que a pessoa assina."""
    if movimento.anulado_em or movimento.comprado_em:
        return None, {"geral": "Este lançamento não pode mais ser editado."}
    pessoa = movimento.pessoa
    lancar = {"entrada": registrar_entrada, "autorizacao": autorizar, "entrega": autorizar_entrega, "devolucao": devolver}[movimento.tipo]
    movimento.anulado_em, movimento.anulado_por = datetime.now(), quem          # sai das contas antes de conferir o novo
    if movimento.tipo == "entrada":
        falta = -(saldo(pessoa).disponivel + (ler_centavos(dados.get("valor")) or 0))
        if falta > 0:
            minimo = (ler_centavos(dados.get("valor")) or 0) + falta
            db.session.rollback()
            return None, {"valor": f"Já foi gasto, devolvido ou autorizado mais do que isso: o mínimo é {fmt(minimo)}."}
    novo, erros = lancar(pessoa, dados, quem, hoje)
    if erros:
        db.session.rollback()
    return novo, erros


def anular(movimento, quem):
    """Anula um lançamento (ele continua à vista, sem contar). Devolve o erro, ou None."""
    if movimento.anulado_em:
        return "Este lançamento já estava anulado."
    if movimento.tipo == "entrada" and saldo(movimento.pessoa).disponivel < movimento.valor_centavos:
        return "Este dinheiro já foi gasto, devolvido ou está reservado: anule antes esses lançamentos."
    movimento.anulado_em, movimento.anulado_por = datetime.now(), quem
    db.session.commit()
    return None


ROTULOS = {"entrada": "Dinheiro deixado", "autorizacao": "Autorização", "entrega": "Entrega a familiar", "devolucao": "Devolução"}


def excluir(movimento):
    """Tira um lançamento do banco, sem volta (só o administrador chega aqui: quem confere é a rota). Um já anulado não conta para nada e sai sem mais; um que vale só sai
    se o saldo continuar fechando, como na anulação: o dinheiro que entrou não pode ser tirado depois de gasto, devolvido ou reservado. Devolve o erro, ou None."""
    if not movimento.anulado_em and movimento.tipo == "entrada" and saldo(movimento.pessoa).disponivel < movimento.valor_centavos:
        return "Este dinheiro já foi gasto, devolvido ou está reservado: anule ou exclua antes esses lançamentos."
    db.session.delete(movimento)                  # os itens vão junto (cascade)
    db.session.commit()
    return None


# ------------------------------------------------------------ o que se manda para as janelas (static/dinheiro.js)
def _responsavel(pessoa):
    """O responsável do registro mais novo: a sugestão de quem vai receber o dinheiro."""
    for i in sorted(pessoa.internacoes, key=lambda i: i.id, reverse=True):
        if i.resp_nome:
            return {"nome": i.resp_nome, "parentesco": i.parentesco, "cpf": fmt_cpf(i.resp_cpf) if i.resp_cpf else ""}
    return {"nome": "", "parentesco": "", "cpf": ""}


def para_janela(pessoa):
    s = saldo(pessoa)
    return {"id": pessoa.id, "nome": pessoa.nome, "disponivel": f"{s.disponivel / 100:.2f}", "disponivel_fmt": fmt(s.disponivel), "familiar": _responsavel(pessoa)}


def edicao_para_janela(m):
    """O lançamento como está, para a janela de editar. `disponivel` é o que haveria sem ele."""
    s = saldo(m.pessoa)
    sem_ele = s.disponivel + (-m.valor_centavos if m.tipo == "entrada" else m.valor_centavos)
    return {"id": m.id, "tipo": m.tipo, "nome": m.pessoa.nome, "data": m.data.isoformat(), "valor": f"{m.valor_centavos / 100:.2f}", "forma": m.forma, "observacao": m.observacao,
            "disponivel_fmt": fmt(max(sem_ele, 0)), "familiar": {"nome": m.destinatario, "parentesco": m.parentesco, "cpf": fmt_cpf(m.destinatario_cpf) if m.destinatario_cpf else ""},
            "itens": [{"descricao": i.descricao, "valor": f"{i.valor_centavos / 100:.2f}"} for i in m.itens]}


def compra_para_janela(movimento):
    return {"id": movimento.id, "nome": movimento.pessoa.nome, "data": movimento.data.isoformat(), "total_fmt": fmt(movimento.valor_centavos), "para": movimento.para_quem,
            "comprado_em": movimento.comprado_em.isoformat() if movimento.comprado_em else "",
            "itens": [{"id": i.id, "descricao": i.descricao, "autorizado_fmt": fmt(i.valor_centavos),
                       "gasto": f"{(i.valor_centavos if i.gasto_centavos is None else i.gasto_centavos) / 100:.2f}"} for i in movimento.itens]}


# ------------------------------------------------------------ os papéis
def _cpf(pessoa):
    return fmt_cpf(pessoa.cpf) if pessoa.cpf else "____________________"


def _fim(movimento, pessoa):
    """A data (a do lançamento, por extenso) e as assinaturas: a do interno, com nome e CPF, e a de quem lançou."""
    return [Paragrafo([f"{identidade().cidade}, {data_por_extenso(movimento.data)}."], "direita", antes=26, unido_ao_proximo=True),
            Assinatura(nome=pessoa.nome, cargo=f"CPF {_cpf(pessoa)}", papel="Assinatura do interno", antes=46),
            Assinatura(nome=movimento.registrado_por, cargo="", papel="Responsável pelo lançamento", antes=40)]


def _blocos_da_autorizacao(m):
    p = m.pessoa
    linhas = [[n, i.descricao, fmt(i.valor_centavos)] for n, i in enumerate(m.itens, 1)]
    return [Titulo("AUTORIZAÇÃO PARA GASTO DE DINHEIRO", tamanho=15),
            Paragrafo([f"Autorização nº {m.id}"], "centro", depois=18, tamanho=10),
            Paragrafo(["Eu, ", N(p.nome), ", inscrito(a) no CPF sob o nº ", N(_cpf(p)), f", autorizo a {identidade().nome_formal} a usar o dinheiro que deixei guardado "
                       "para comprar os itens abaixo, até o valor indicado em cada um."], "justificado", depois=12, entrelinha=1.3),
            Tabela([Coluna("Nº", 700, "centro"), Coluna("Item", LARGURA - 700 - 2600), Coluna("Até", 2600, "direita")],
                   linhas + [["", "Total autorizado", fmt(m.valor_centavos)]], negrito_linhas=(len(linhas),), tamanho=11),
            Paragrafo([f"Valor disponível antes desta autorização: {fmt(m.disponivel_antes_centavos)}. O que não for gasto continua guardado em meu nome."],
                      "justificado", antes=12, entrelinha=1.3),
            *_fim(m, p)]


def _blocos_da_devolucao(m):
    p = m.pessoa
    como = "em dinheiro" if m.forma == "dinheiro" else "por Pix"
    return [Titulo("RECIBO DE DEVOLUÇÃO DE DINHEIRO", tamanho=15),
            Paragrafo([f"Recibo nº {m.id}"], "centro", depois=18, tamanho=10),
            Paragrafo(["Eu, ", N(p.nome), ", inscrito(a) no CPF sob o nº ", N(_cpf(p)), f", declaro que recebi de volta da {identidade().nome_formal} a quantia de ",
                       N(fmt(m.valor_centavos).replace(" ", "\xa0")), f", {como}, do dinheiro que eu havia deixado guardado. Depois desta devolução ficam guardados "
                       f"{fmt(m.disponivel_antes_centavos - m.valor_centavos)}."], "justificado", depois=12, entrelinha=1.3),
            *_fim(m, p)]


def _blocos_da_entrega(m):
    p = m.pessoa
    como = "em dinheiro" if m.forma == "dinheiro" else "por Pix"
    parentesco = m.parentesco.lower()
    cpf = fmt_cpf(m.destinatario_cpf) if m.destinatario_cpf else "____________________"
    return [Titulo("AUTORIZAÇÃO PARA ENTREGA DE DINHEIRO", tamanho=15),
            Paragrafo([f"Autorização nº {m.id}"], "centro", depois=18, tamanho=10),
            Paragrafo(["Eu, ", N(p.nome), ", inscrito(a) no CPF sob o nº ", N(_cpf(p)), f", autorizo a {identidade().nome_formal} a entregar a quantia de ",
                       N(fmt(m.valor_centavos).replace(" ", "\xa0")), f", {como}, do dinheiro que deixei guardado, a ", N(m.destinatario), f" ({parentesco}), CPF {cpf}."],
                      "justificado", depois=12, entrelinha=1.3),
            Paragrafo([f"Valor disponível antes desta autorização: {fmt(m.disponivel_antes_centavos)}. O que sobrar continua guardado em meu nome."],
                      "justificado", entrelinha=1.3),
            Paragrafo([f"{identidade().cidade}, {data_por_extenso(m.data)}."], "direita", antes=26, unido_ao_proximo=True),
            Assinatura(nome=p.nome, cargo=f"CPF {_cpf(p)}", papel="Assinatura do interno", antes=46),
            Paragrafo(["Recebi a quantia acima em ____/____/________."], antes=40, unido_ao_proximo=True),
            Assinatura(nome=m.destinatario, cargo=f"CPF {cpf}", papel=f"Assinatura de quem recebeu ({parentesco})", antes=40),
            Assinatura(nome=m.registrado_por, cargo="", papel="Responsável pelo lançamento", antes=40)]


PAPEIS = {"autorizacao": (_blocos_da_autorizacao, "Autorização de gasto"), "entrega": (_blocos_da_entrega, "Autorização de entrega"),
          "devolucao": (_blocos_da_devolucao, "Recibo de devolução")}


def documento(movimento):
    """A autorização (de gasto ou de entrega) ou o recibo de devolução de um lançamento (Documento, documentos.py)."""
    blocos, titulo = PAPEIS[movimento.tipo]
    return Documento(nome_arquivo=f"{titulo} {movimento.id} - {movimento.pessoa.nome} - {movimento.data:%d-%m-%Y}",
                     titulo=f"{titulo} – {movimento.pessoa.nome}", blocos=blocos(movimento))


def autorizacoes_do_dia(dia):
    """As autorizações de `dia` (de gasto e de entrega) ainda não cumpridas, em ordem de nome (as de quem foi excluído não entram)."""
    achadas = [m for p in pessoas_com_dinheiro() for m in p.dinheiro if m.aguardando and m.data == dia]
    return achadas


def documento_do_dia(autorizacoes, dia):
    """Todas as autorizações do dia num documento só, uma folha para cada uma."""
    blocos = []
    for m in autorizacoes:
        if blocos:
            blocos.append(Paragrafo([""], quebra_antes=True))
        blocos += PAPEIS[m.tipo][0](m)
    return Documento(nome_arquivo=f"Autorizações do dinheiro - {dia:%d-%m-%Y}", titulo=f"Autorizações de {fmt_data(dia)}", blocos=blocos)

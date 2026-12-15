"""
Sistema de Prontuários para comunidades terapêuticas

Telas:
    /login, /sair, /senha           entrar, sair e alterar a própria senha (todo o resto exige login)
    /                               home: indicadores, vagas por categoria e agenda dos próximos dias
    /triagens                       lista de triagens (muda a situação pelo navegador)
    /triagens/nova                  formulário de triagem (?pessoa=<id> = paciente já cadastrado)
    /fila                           a lista de espera: uma fila por categoria em ordem de chegada (com ajuste manual), as vagas a preencher e quem chamar,
                                    o registro de cada tentativa de contato e o dia combinado para ligar de novo (fila.py)
    /internos                       lista de internos (ativos / inativos); "Dar baixa" muda para inativo
                                    e pergunta se o prontuário em papel já voltou ao escritório (avisos.py cobra);
                                    a busca, os filtros, a ordem e as páginas são feitos no servidor (busca_de_internos.py)
    /prontuario/novo                formulário do prontuário (?pessoa=<id> = paciente já cadastrado)
    /internacoes/<id>               ficha: dados, parcelas, outras internações e as ações da situação da pessoa (admitir, dar baixa, mudar a situação,
                                    registrar contato), com as mesmas janelas das listas (static/acoes.js)
    /internacoes/<id>/editar        abre o formulário certo (triagem ou prontuário) já preenchido
    /internacoes/<id>/envelope      marca se o prontuário em papel de quem recebeu baixa já voltou ao escritório
    /relatorios                     relatórios (internos ativos por convênio e por mês; passaram pela casa no ano, com colunas
                                    opcionais por convênio e quem assina escolhido na própria tela)
    /cadastros/convenios            cadastro de convênios (nome, vagas, cor): um convênio novo aparece sozinho em
                                    formulários, vagas e relatórios
    /cadastros/funcionarios         cadastro de funcionários: quem assina como responsável pela emissão dos documentos;
                                    o administrador também cria o usuário e a senha de cada um e escolhe o nível de acesso
    /cadastros/niveis               níveis de acesso, em cascata (do que tem mais acesso para o que tem menos); o
                                    primeiro é o do administrador, e só ele altera os níveis
    /cadastros/permissoes           o que cada nível pode fazer (nível mínimo de cada permissão); só o administrador altera
    /cadastros/backup               (administrador) o backup do dia, os pen-drives em rodízio e o teste de restauração
    /cadastros/auditoria            (administrador) a trilha de auditoria: quem fez o quê e quando, com filtros e CSV
    /senha/esqueci, /senha/redefinir/<link>   "esqueci minha senha": o link vai por e-mail e vale uma vez, por 30 minutos
    /login/codigo                   segunda etapa da entrada de quem ativou o segundo fator (aplicativo autenticador)
    /seguranca                      Minha segurança: confirmar o e-mail e ativar ou desativar o segundo fator
    /internacoes/<id>/prontuario    baixa o .docx
    /internacoes/<id>/impressos     as folhas dos impressos da triagem (pedido de exames, enxoval) e da internação (prontuário,
                                    manual de orientação, ficha multiprofissional, capa do envelope, relatório do Serviço Social)
                                    num documento só, para o preview da aba Imprimir da ficha (?embutido=1); não é uma tela à parte
    /internacoes/<id>/relatorio-social   o acolhimento social: a assistente social preenche a ficha, escreve o relatório, classifica
                                    o risco e dá o parecer no sistema (sigiloso: só Serviço Social e administrador); depois de finalizado
                                    ela ainda o altera, cada alteração vira uma versão do histórico; um parecer "não condizente" marca a
                                    triagem como "Rejeitado na triagem"
    /internacoes/<id>/saude        a ficha de saúde (anamnese) de quem já foi internado, escrita pela enfermeira (COREN válido); sigilosa;
                                    depois de finalizada ela ainda a altera (versões no histórico); /saude/enfermagem são os registros de
                                    enfermagem (sinais vitais, glicemia, perdas) e /saude/evolucao a evolução multiprofissional, cada
                                    profissional na sua categoria
    /internacoes/<id>/relatorio-de-alta   o relatório de alta de quem recebeu baixa: um texto livre da assistente social (sigiloso), que sai no
                                    timbre com os dados básicos do acolhido e a assinatura dela (nome e CRESS); mesmo molde do acolhimento social
    /notificacoes                   as notificações da própria pessoa (o sino do cabeçalho): baixa dada, prontuário novo do Escritório
    /internacoes/<id>/historico/<social|saude|alta>   (administrador) o histórico de versões do acolhimento social, da ficha de saúde ou do
                                    relatório de alta e, em /<n>, o documento daquela versão
    /internacoes/<id>/excluir      exclui o registro: o operador só tira de circulação; o administrador também apaga de vez
    /cadastros/lixeira              (administrador) o que foi excluído: restaurar ou apagar do banco

Organização:
    validacao.py   CPF, RG, CEP, telefone, hora
    prontuario.py  regras do documento e geração do .docx
    modelos.py     tabelas (pessoas, internacoes, parcelas)
    servicos.py    regras de negócio: validar, gravar, mudar status, parcelas
    avisos.py      quadro de avisos (na tela de Notificações; o Início mostra o número)
    copia_externa.py  cópia criptografada do backup em pen-drives em rodízio (usada pelo backup.py)
    permissoes.py  o que cada nível de acesso pode fazer e a regra de cada rota (nega por padrão)
    auditoria.py   a trilha de auditoria (quem fez o quê e quando); só se acrescenta
    contas.py      e-mail confirmado, "esqueci minha senha" e segundo fator; email_envio.py envia; totp.py é o código do autenticador;
                   senhas_fracas.py barra as senhas fáceis de adivinhar
    catalogo.py    o que o sistema sabe de cada convênio (lido do cadastro, uma vez por requisição)
    cadastros.py   cadastros de convênios e de funcionários
    fichas.py      pedido de exames, enxoval, capa do envelope e ficha multiprofissional (em branco ou com o que foi escrito no sistema)
    ficha_saude.py a ficha de saúde: perguntas da anamnese, registros de enfermagem e evolução multiprofissional
    manual_de_orientacao.py  o manual que a família recebe na internação (o texto vem da identidade)
    identidade.py  o nome, as logos, o timbre e os textos da instituição (um pacote em instance/identidade, ou o genérico)
    servico_social.py  o acolhimento social: perguntas, classificação, parecer, gravação e documento
    exclusao.py   excluir em duas etapas: some de tudo sem sair do banco, até o administrador apagar de vez
    impressos.py   reúne os impressos de cada acolhido num documento só
    vagas.py       ocupação das vagas por categoria
    fila.py        a lista de espera: ordem de chamada, vagas a preencher, contatos
    painel.py      números e agenda dos próximos dias da página inicial
    autenticacao.py  login: usuários, senhas, sessão e proteção das rotas
    banco.py       onde fica o banco (SQLite local ou Postgres da hospedagem)
    copiar_banco.py  leva os dados do SQLite local para o banco da hospedagem
    verificar_vazamento.py  confere se algum dado de interno foi parar no git
    app.py         este arquivo: só liga as rotas às partes acima

ATENÇÃO: o banco guarda dados pessoais sensíveis e NUNCA vai para o git (instance/ está
no .gitignore; na hospedagem o banco é externo, via DATABASE_URL — veja banco.py).
Toda tela e todo dado exigem login (o administrador cria os usuários em Cadastros > Funcionários;
veja autenticacao.py para o primeiro usuário e para as variáveis de ambiente da hospedagem) e, depois do login, a
permissão do nível de acesso da pessoa (permissoes.REGRAS: rota sem regra fica fechada). Em produção use HTTPS e um servidor de
verdade (gunicorn app:app) — `python app.py` é só para uso local.
"""

import os
from datetime import date, datetime

from flask import (Flask, Response, abort, flash, g, jsonify, redirect, render_template, request, send_file,
                   session, url_for)
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

import anexos
import auditoria
import autenticacao
import banco
import cadastros as cadastros_
import catalogo
import contas
import contribuicoes
import csrf
import copia_externa
import declaracoes
import dinheiro
import documentos
import fichas
import identidade
import fila
import email_envio
import exclusao
import ficha_saude
import manutencao
import impressos
import busca_de_internos
import notificacoes
import painel
import permissoes
import conferencia
import rascunhos
import relatorio_alta
import relatorios
import servico_social
import servicos
import totp
import versoes
from avisos import dias_de_espera, gerar_avisos, tempo_decorrido
from banco import arquivo_ultimo_backup
from modelos import (ENVELOPE_RECEBIDO, FORMAS_DE_PAGAMENTO, STATUS, STATUS_INTERNACAO, STATUS_TRIAGEM, AvisoDispensado, Convenio, Funcionario,
                     Internacao, MovimentoDinheiro, NivelAcesso, Parcela, Pessoa, Usuario, db)
from migracoes import migrar
from prontuario import (calcular_idade, faixas_do_particular, fmt_data, fmt_reais, gerar_docx, ler_data, montar_documento,
                        previsao_termino)
from validacao import avatar_da_pessoa, fmt_cep, fmt_cpf, fmt_hora, fmt_rg, normalizar_nome
from vagas import gerar_vagas, totais

app = Flask(__name__)
# o banco fica fora do git: SQLite local por padrão, ou o que estiver em DATABASE_URL (banco.py)
app.config["SQLALCHEMY_DATABASE_URI"] = banco.url_do_banco()
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = banco.opcoes_do_motor(app.config["SQLALCHEMY_DATABASE_URI"])
app.config["SECRET_KEY"] = autenticacao.chave_secreta(app.instance_path)  # assina a sessão do login
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,       # o JavaScript da página não lê o cookie
    SESSION_COOKIE_SAMESITE="Lax",      # o navegador não manda o cookie em POST vindo de outro site
    # só trafega por HTTPS, exceto em desenvolvimento e na rede interna do escritório enquanto ela usa http
    # (servidor.py liga SESSAO_SEM_HTTPS=1 nos modos "http" e "misto"; no modo "https" e em hospedagem com HTTPS a variável não existe)
    SESSION_COOKIE_SECURE=not app.debug and os.environ.get("SESSAO_SEM_HTTPS") != "1",
    SESSION_REFRESH_EACH_REQUEST=False,    # o login não se renova sozinho: vale 10 h (ou 30 dias, se a pessoa marcou "manter conectado") e acabou
    PERMANENT_SESSION_LIFETIME=autenticacao.DURACAO_LEMBRADA,      # o maior prazo que um cookie assinado aceita; o prazo de cada sessão é conferido em autenticacao.usuario_da_sessao
    MAX_CONTENT_LENGTH=anexos.LIMITE_DA_REQUISICAO,      # o maior envio aceito: um PDF escaneado (anexos.py); o resto do sistema manda pouca coisa
    CSRF_ATIVO=True,                    # csrf.py: todo envio que muda coisas precisa do token da página (os testes antigos desligam)
    CSP_SOMENTE_RELATORIO=os.environ.get("CSP_SOMENTE_RELATORIO") == "1",    # emergência: a política só avisa, não bloqueia (csrf.py)
)
identidade.instalar(app)                           # nome, logos, timbre e textos da instituição (identidade.py): o pacote de instance/identidade ou o genérico
app.session_interface = autenticacao.InterfaceDaSessao()     # o cookie dura 10 h ou 30 dias, conforme a pessoa marcou "manter conectado"
db.init_app(app)

with app.app_context():
    db.create_all()   # cria as tabelas que ainda não existem
    migrar(db)        # acrescenta colunas novas em bancos antigos
    autenticacao.criar_usuario_inicial()

app.before_request(csrf.verificar)                  # o primeiro de todos: envio sem o token da página não passa (nem a entrada)
app.before_request(autenticacao.exigir_login)


def _visibilidade_dos_registros():
    """before_request, logo depois do login: quem não pode conferir os importados (só o administrador) não enxerga os que ainda não foram conferidos (exclusao.py)."""
    usuario = g.get("usuario")
    g.esconder_nao_conferidos = usuario is None or not permissoes.pode("conferir", usuario=usuario)


app.before_request(_visibilidade_dos_registros)
app.after_request(auditoria.depois_da_requisicao)       # leituras (auditoria.LEITURAS); as alterações são registradas onde dão certo
app.before_request(permissoes.exigir_permissao)     # depois do login: a rota pede uma permissão e a pessoa tem? (permissoes.REGRAS)
app.after_request(autenticacao.cabecalhos_de_seguranca)
app.after_request(csrf.cabecalhos)                  # política de conteúdo (CSP) e cabeçalhos que fecham o que o navegador não precisa
app.jinja_env.globals.update(csrf_token=csrf.token, csp_nonce=csrf.nonce, dias_conectado=autenticacao.DURACAO_LEMBRADA.days, formas_de_pagamento=FORMAS_DE_PAGAMENTO)      # {{ csrf_token() }} nos formulários; {{ csp_nonce() }} nas tags de dentro da página
app.jinja_env.filters.update(centavos=dinheiro.fmt, para_compra=dinheiro.compra_para_janela, para_edicao=dinheiro.edicao_para_janela)
autenticacao.registrar_comandos(app)
contas.registrar_comandos(app)
def _e_administrador():
    """O usuário logado é o administrador? (cadastros.pode_gerenciar_acessos: enquanto nenhum administrador tem usuário
    vinculado, vale para quem está logado.) Guardado por requisição: as telas perguntam várias vezes."""
    return permissoes.e_administrador()


def _pode_servico_social():
    """O usuário logado lê e escreve o acolhimento social (ficha, relatório e parecer)? Só o Serviço Social e o
    administrador (cadastros.pode_servico_social). Guardado por requisição, como _e_administrador."""
    if "pode_servico_social" not in g:
        g.pode_servico_social = cadastros_.pode_servico_social(g.get("usuario"))
    return g.pode_servico_social


class _SobDemanda:
    """Um sim/não que só é calculado se o template perguntar ({% if pode_ler_saude %}): cada um custa algumas consultas, e a maioria das telas
    não usa nenhum."""

    def __init__(self, funcao):
        self._funcao = funcao

    def __bool__(self):
        return bool(self._funcao())


def _pode(chave, funcao):
    """Uma das regras de relatórios sigilosos de cadastros.py (pode_ler_social, pode_escrever_saude...) para quem está logado, guardada por requisição."""
    if chave not in g:
        setattr(g, chave, funcao(g.get("usuario")))
    return g.get(chave)


def _pode_ler_social():
    """Lê o acolhimento social finalizado: quem escreve (Serviço Social e administrador) e quem recebeu a permissão de ler os sigilosos."""
    return _pode("pode_ler_social", cadastros_.pode_ler_social)


def _pode_escrever_saude():
    """Abre a ficha de saúde para escrever: a enfermeira com COREN válido e o administrador."""
    return _pode("pode_escrever_saude", cadastros_.pode_escrever_saude)


def _pode_assinar_saude():
    """Assina o que é da enfermagem (finalizar e alterar a anamnese, registros): só a enfermeira com COREN válido."""
    return _pode("pode_assinar_saude", cadastros_.pode_assinar_saude)


def _pode_ler_saude():
    return _pode("pode_ler_saude", cadastros_.pode_ler_saude)


def _pode_evoluir():
    return _pode("pode_evoluir", cadastros_.pode_evoluir)


def _notificacoes_nao_lidas():
    """Quantas notificações quem está logado ainda não leu (o número do sino), contadas uma vez por requisição e só se a tela perguntar."""
    if "notificacoes_nao_lidas" not in g:
        g.notificacoes_nao_lidas = notificacoes.nao_lidas(g.get("usuario"))
    return g.notificacoes_nao_lidas


def _sem_polo():
    """Os nomes dos funcionários ativos, com login, que ainda não têm polo (o aviso do administrador no quadro de avisos)."""
    return [f.nome for f in cadastros_.funcionarios() if f.ativo and f.usuario and not cadastros_.polo_de(f)]


def _quantos_rascunhos():
    """Quantos rascunhos tem quem está logado (o selo do menu), contados uma vez por requisição e só se a tela perguntar."""
    if "quantos_rascunhos" not in g:
        g.quantos_rascunhos = rascunhos.quantos(g.get("usuario"))
    return g.quantos_rascunhos


def _quantos_a_conferir():
    """Quantos registros importados ainda esperam a conferência (o selo do menu), contados uma vez por requisição e só se a tela perguntar."""
    if "quantos_a_conferir" not in g:
        g.quantos_a_conferir = conferencia.quantos_a_conferir()
    return g.quantos_a_conferir


# pode('triagem') nos templates esconde o que a pessoa não pode usar; permissoes_js() leva o mesmo ao JavaScript das listas
app.context_processor(lambda: {"quantos_rascunhos": _quantos_rascunhos, "quantos_a_conferir": _quantos_a_conferir, "usuario_atual": g.get("usuario"), "e_administrador": _e_administrador(),
                               "pode_servico_social": _pode_servico_social(), "pode_ler_social": _SobDemanda(_pode_ler_social),
                               "pode_escrever_saude": _SobDemanda(_pode_escrever_saude), "pode_assinar_saude": _SobDemanda(_pode_assinar_saude),
                               "pode_ler_saude": _SobDemanda(_pode_ler_saude), "pode_evoluir": _SobDemanda(_pode_evoluir),
                               "pode": permissoes.pode, "permissoes_js": permissoes.do_usuario, "restricao_da_conta": g.get("restricao_da_conta"),
                               "notificacoes_nao_lidas": _notificacoes_nao_lidas})

# filtros usados nos templates: {{ p.cpf | cpf }}, {{ i.inicio | data }} ...
app.jinja_env.filters.update(cpf=fmt_cpf, rg=fmt_rg, cep=fmt_cep, data=fmt_data, hora=fmt_hora,
                             reais=lambda v: fmt_reais(v or 0.0), tamanho=anexos.tamanho_legivel)


def _buscar(modelo, id):
    return db.session.get(modelo, id) or abort(404)


# Páginas de erro na mesma linguagem do resto do sistema (templates/erro.html). O que é de API (JSON) segue com a resposta padrão.
MENSAGENS_DE_ERRO = {
    400: ("Pedido inválido", "O sistema não entendeu o que foi enviado. Volte e tente de novo."),
    403: ("Sem permissão", "Você não tem permissão para abrir esta página."),
    404: ("Página não encontrada", "O endereço não existe, ou o registro foi excluído."),
    405: ("Ação não permitida", "Esta página não aceita essa ação."),
    413: ("Arquivo grande demais", f"O envio passa de {anexos.LIMITE_DO_ARQUIVO // (1024 * 1024)} MB. Escaneie de novo com resolução menor (150 a 200 dpi bastam) e envie outra vez."),
    500: ("Algo deu errado", "O sistema não conseguiu concluir. Tente de novo e, se continuar, avise o administrador."),
}


@app.errorhandler(HTTPException)
def pagina_de_erro(erro):
    if erro.code is None or erro.code < 400 or request.path.startswith("/api/") or request.is_json:     # redirecionamentos e API seguem como são
        return erro
    titulo, texto = MENSAGENS_DE_ERRO.get(erro.code, ("Não foi possível abrir", "Volte para o início e tente de novo."))
    return render_template("erro.html", codigo=erro.code, titulo=titulo, texto=texto), erro.code


@app.errorhandler(cadastros_.ErroDeAssinatura)
def assinatura_sem_registro(erro):
    """A assistente social escolhida para assinar está sem o CRESS no cadastro: o documento não sai sem ele."""
    return render_template("erro.html", codigo=409, titulo="Falta o CRESS na assinatura", texto=str(erro)), 409


@app.errorhandler(Exception)
def erro_interno(erro):
    """Erro de verdade (um bug): registra o que aconteceu e mostra a página, sem detalhe técnico. Em desenvolvimento
    (debug), deixa o depurador do Flask mostrar tudo."""
    if app.debug:
        raise erro
    app.logger.exception("Erro não tratado em %s", request.path)
    return render_template("erro.html", codigo=500, titulo=MENSAGENS_DE_ERRO[500][0], texto=MENSAGENS_DE_ERRO[500][1]), 500


def _dados_para_novo(pessoa_id):
    """Formulário novo; se veio ?pessoa=<id>, já traz os dados do paciente."""
    if not pessoa_id:
        return {}, None
    pessoa = _buscar(Pessoa, pessoa_id)
    dados = pessoa.como_formulario()
    dados["pessoa_id"] = str(pessoa.id)
    return dados, pessoa


# ==================================================================== login
def _detalhe_da_entrada(como="", lembrar=False):
    """O que a auditoria guarda de uma entrada: como a pessoa entrou e, se marcou, que pediu para continuar conectada."""
    return ", ".join(p for p in (como, f"manter conectado ({autenticacao.texto_da_duracao(autenticacao.DURACAO_LEMBRADA)})" if lembrar else "") if p)


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.usuario:
        return redirect(url_for("home"))
    proximo = request.values.get("next", "")
    aviso = "Senha alterada. Entre com a senha nova." if request.args.get("redefinida") else None
    if request.method == "POST":
        lembrar = request.form.get("lembrar") == "1"              # a caixa "manter conectado": sem ela (ou sem o campo) vale o prazo comum de 10 horas
        usuario, erro = autenticacao.entrar(request.form.get("usuario"), request.form.get("senha"))
        if usuario and cadastros_.acesso_desativado(usuario):     # a senha confere, mas o funcionário foi desativado
            auditoria.registrar("login.desativado", usuario=usuario.nome)
            usuario, erro = None, "Este acesso foi desativado. Procure o administrador."
        if usuario and usuario.totp_ativo:                        # senha certa; falta o código do aplicativo autenticador
            autenticacao.iniciar_segundo_fator(usuario, proximo, lembrar)
            return redirect(url_for("login_codigo"))
        if usuario:
            autenticacao.abrir_sessao(usuario, lembrar)
            contas.registrar_entrada(usuario, _detalhe_da_entrada(lembrar=lembrar))
            return redirect(autenticacao.destino_seguro(proximo, url_for("home")))
        return render_template("login.html", erro=erro, proximo=proximo, aviso=None, lembrar=lembrar), 401
    return render_template("login.html", erro=None, proximo=proximo, aviso=aviso, lembrar=True)


@app.route("/login/codigo", methods=["GET", "POST"])
def login_codigo():
    """Segunda etapa da entrada de quem ativou o segundo fator: o código do aplicativo autenticador (ou um de recuperação)."""
    if g.usuario:
        return redirect(url_for("home"))
    usuario = autenticacao.usuario_aguardando_codigo()
    if usuario is None:
        return redirect(url_for("login"))
    erro = None
    if request.method == "POST":
        como = contas.verificar_segundo_fator(usuario, request.form.get("codigo"))
        if como:
            proximo, lembrar = session["mfa"].get("proximo", ""), bool(session["mfa"].get("lembrar"))
            autenticacao.abrir_sessao(usuario, lembrar)
            contas.registrar_entrada(usuario, _detalhe_da_entrada("com o código do aplicativo" if como == "app" else "com um código de recuperação", lembrar))
            return redirect(autenticacao.destino_seguro(proximo, url_for("home")))
        bloqueou = autenticacao.registrar_falha(usuario, "login.codigo_errado")
        if bloqueou or autenticacao.errou_o_codigo() >= autenticacao.MAX_FALHAS:
            session.pop("mfa", None)
            return render_template("login.html", erro="Muitos códigos errados. Espere 10 minutos e entre de novo." if bloqueou else "Muitos códigos errados. Entre de novo com a senha.",
                                   proximo="", aviso=None, lembrar=True), 401
        erro = "Esse código não confere. Digite o que o aplicativo mostra agora (ele muda a cada 30 segundos) ou um código de recuperação."
    return render_template("login_codigo.html", erro=erro)


@app.route("/senha/esqueci", methods=["GET", "POST"])
def esqueci_senha():
    """O pedido de "esqueci minha senha": a resposta é igual exista ou não o usuário (contas.pedir_redefinicao)."""
    if g.usuario:
        return redirect(url_for("alterar_senha"))
    if request.method == "POST":
        problema = contas.pedir_redefinicao(request.form.get("usuario"), request.remote_addr or "")
        return render_template("esqueci_senha.html", enviado=problema is None, problema=problema)
    return render_template("esqueci_senha.html", enviado=False, problema=None)


@app.route("/senha/redefinir/<token>", methods=["GET", "POST"])
def redefinir_senha(token):
    """O link do e-mail: escolher a senha nova. Abrir o link não gasta nada; só o envio do formulário (que os leitores de e-mail não fazem)."""
    achado = contas.link_valido(token)
    if achado is None:
        return render_template("redefinir_senha.html", valido=False, erro=None, pede_codigo=False, minimo=autenticacao.SENHA_MINIMA), 410
    erro = None
    if request.method == "POST":
        erro = contas.concluir_redefinicao(token, request.form.get("nova"), request.form.get("confirmacao"), request.form.get("codigo", ""))
        if not erro:
            return redirect(url_for("login", redefinida=1))
    return render_template("redefinir_senha.html", valido=True, erro=erro, pede_codigo=achado[1].totp_ativo, minimo=autenticacao.SENHA_MINIMA)


@app.post("/sair")
def sair():
    auditoria.registrar("sair")
    session.clear()
    return redirect(url_for("login"))


@app.route("/senha", methods=["GET", "POST"])
def alterar_senha():
    erro = None
    if request.method == "POST":
        funcionario = cadastros_.funcionario_do_usuario(g.usuario)
        erro = autenticacao.trocar_senha(g.usuario, request.form.get("atual"), request.form.get("nova"), request.form.get("confirmacao"),
                                         nomes=[funcionario.nome] if funcionario else ())
        if not erro:
            autenticacao.abrir_sessao(g.usuario)   # a sessão de agora continua valendo
            auditoria.registrar("senha.trocada")
            contas.avisar_senha_trocada(g.usuario)
            flash("Senha alterada.")
            return redirect(url_for("home"))
    return render_template("senha.html", erro=erro, minimo=autenticacao.SENHA_MINIMA)


# ----------------------------------------------------------------- Minha segurança: e-mail e segundo fator
@app.get("/seguranca")
def seguranca():
    funcionario = cadastros_.funcionario_do_usuario(g.usuario)
    return render_template("seguranca.html", funcionario=funcionario, e_administrador=_e_administrador(), totp_ativo=g.usuario.totp_ativo,
                           restam=totp.quantos_codigos_de_recuperacao(g.usuario.totp_recuperacao), envio_configurado=email_envio.configurado(app.instance_path),
                           email_mascarado=email_envio.mascarar(funcionario.email) if funcionario and funcionario.email else "")


@app.post("/seguranca/email/codigo")
def enviar_codigo_email():
    erro = contas.enviar_codigo_de_email(g.usuario)
    funcionario = cadastros_.funcionario_do_usuario(g.usuario)
    flash(erro or f"Enviamos um código para {email_envio.mascarar(funcionario.email)}. Ele vale por 30 minutos.")
    return redirect(url_for("seguranca") + "#email")


@app.post("/seguranca/email/confirmar")
def confirmar_email():
    era_obrigatorio = g.get("restricao_da_conta") == "email"
    erro = contas.confirmar_email(g.usuario, request.form.get("codigo"))
    flash(erro or "E-mail confirmado.")
    if era_obrigatorio and not erro:                 # acesso novo: com o e-mail confirmado o sistema abre
        return redirect(url_for("home"))
    return redirect(url_for("seguranca") + "#email")


@app.route("/seguranca/autenticador", methods=["GET", "POST"])
def ativar_autenticador():
    """Ativar o segundo fator: mostra o QR code, a pessoa digita o primeiro código do aplicativo, e os códigos de recuperação aparecem uma única vez."""
    if g.usuario.totp_ativo:
        return redirect(url_for("seguranca") + "#autenticador")
    erro = None
    if request.method == "POST" and request.form.get("acao") == "novo":
        contas.iniciar_ativacao(g.usuario)
    elif request.method == "POST":
        codigos = contas.confirmar_ativacao(g.usuario, request.form.get("codigo"))
        if codigos:
            return render_template("autenticador.html", codigos=codigos, dados=None, erro=None)
        erro = "Esse código não confere. Confira se o relógio do celular está certo e digite o código que o aplicativo mostra agora."
    dados = contas.ativacao_pendente(g.usuario) or contas.iniciar_ativacao(g.usuario)
    return render_template("autenticador.html", codigos=None, dados=dados, erro=erro)


@app.post("/seguranca/autenticador/desativar")
def desativar_autenticador():
    """A própria pessoa desliga o segundo fator: pede a senha e um código (do aplicativo ou de recuperação), para ninguém desligar por ela."""
    if not g.usuario.totp_ativo:
        return redirect(url_for("seguranca"))
    if not check_password_hash(g.usuario.senha_hash, request.form.get("senha") or "") or contas.verificar_segundo_fator(g.usuario, request.form.get("codigo")) is None:
        flash("A senha ou o código não conferem: o segundo fator continua ativo.")
    else:
        contas.desativar(g.usuario)
        flash("Segundo fator desativado.")
    return redirect(url_for("seguranca") + "#autenticador")


@app.post("/csp-relatorio")
def csp_relatorio():
    """O navegador conta aqui quando a política de conteúdo barra alguma coisa (csrf.relatorio: uma linha curta no registro do servidor)."""
    return csrf.relatorio()


def _avisos_de_quem_olha():
    """O quadro de avisos para quem está logado (avisos.py): a tela de Notificações mostra os avisos, e o Início só o número deles."""
    return gerar_avisos(_pode_servico_social(), contas.pendencias_da_conta(g.usuario), manutencao.avisos(app.instance_path) if _e_administrador() else (),
                        pode_assinar_saude=_pode_assinar_saude(), sem_polo=_sem_polo() if _e_administrador() else (), pode_dinheiro=permissoes.pode("financeiro"),
                        e_administrador=_e_administrador())        # (as pendências do sistema: backup, cópia externa e rede, são só dele)


# ===================================================================== home
@app.get("/")
def home():
    hoje = date.today()
    lista_de_vagas = gerar_vagas()
    retrato_da_fila = fila.resumo(lista_de_vagas, hoje)
    return render_template("home.html", fila_chamar=fila.para_chamar(retrato_da_fila), fila_por_categoria=fila.na_fila_por_categoria(retrato_da_fila),
                           avisos=_avisos_de_quem_olha(), vagas=lista_de_vagas, vagas_total=totais(lista_de_vagas),
                           resumo=painel.resumo(), agenda=painel.agenda(hoje=hoje),
                           contribuicoes=contribuicoes.do_mes(hoje) if permissoes.pode("financeiro") else None,       # o que entrou no mês: dado financeiro, só de quem tem a permissão
                           para_imprimir=painel.impressos_da_internacao(hoje=hoje) if permissoes.pode("documentos") else {"total": 0, "itens": []},
                           dias_da_agenda=painel.DIAS_DA_AGENDA, fim_do_tratamento=painel.tratamentos_a_finalizar(hoje=hoje),
                           hoje_por_extenso=painel.data_por_extenso(hoje),
                           na_lixeira=exclusao.quantos_excluidos() if _e_administrador() else 0,     # o que os operadores excluíram
                           lembrete_da_troca=copia_externa.lembrete_de_troca(app.instance_path) if os.environ.get("AVISAR_BACKUP") == "1" and _e_administrador() else None)     # o pen-drive é do administrador


@app.post("/avisos/ciente")
def aviso_ciente():
    chave = request.form["chave"]
    if not db.session.get(AvisoDispensado, chave):
        db.session.add(AvisoDispensado(chave=chave))
        db.session.commit()
    _registrar_ciente(chave)
    return redirect(url_for("lista_notificacoes") + "#avisos")


def _registrar_ciente(chave):
    """O 'Ciente' de um aviso: guarda o tipo do aviso e de quem é, nunca o que a chave traz (pode ser um CPF)."""
    tipo, _, resto = chave.partition(":")
    numero = resto.partition(":")[0]
    id_ = int(numero) if numero.isdigit() else None
    if tipo in exclusao.AVISOS_DA_PESSOA:
        auditoria.registrar("aviso.ciente", "pessoa", id_, id_, f"aviso: {tipo}")
    elif tipo in exclusao.AVISOS_DA_INTERNACAO:
        internacao = db.session.get(Internacao, id_) if id_ else None
        auditoria.registrar("aviso.ciente", "internacao", id_, internacao.pessoa_id if internacao else None, f"aviso: {tipo}")
    else:
        auditoria.registrar("aviso.ciente", detalhe=f"aviso: {tipo}")


@app.get("/notificacoes")
def lista_notificacoes():
    """O sino: as notificações de quem está logado (notificacoes.py, só as dele) e o quadro de avisos."""
    return render_template("notificacoes.html", itens=notificacoes.da_pessoa(g.usuario), nao_lidas=notificacoes.nao_lidas(g.usuario), tipos=notificacoes.TIPOS,
                           avisos=_avisos_de_quem_olha())


@app.post("/notificacoes/lidas")
def marcar_notificacoes_lidas():
    notificacoes.marcar_lidas(g.usuario)
    return redirect(url_for("lista_notificacoes"))


@app.post("/pessoas/<int:manter>/unificar/<int:remover>")
def unificar_pessoas(manter, remover):
    servicos.unificar(_buscar(Pessoa, manter), _buscar(Pessoa, remover))
    auditoria.registrar("pessoa.unificar", "pessoa", manter, manter, f"o cadastro {remover} foi unificado no {manter}")
    flash("Cadastros unificados.")
    return redirect(url_for("lista_notificacoes") + "#avisos")


@app.get("/api/pessoas")
def api_pessoas():
    return jsonify(servicos.buscar_pessoas(request.args.get("q", "")))


# ================================================================= triagens
@app.get("/triagens")
def lista_triagens():
    if request.args.get("situacao") == "lista_espera":                  # a lista de espera tem tela própria (fila.py); o endereço de antes leva a ela
        return redirect(url_for("pagina_fila"))
    # novo = triagem recém-gravada (a linha é destacada); imprimir = 1 pergunta se imprime exames e enxoval dela
    return render_template("triagens.html", na_fila=painel.resumo()["lista_espera"], novo=request.args.get("novo", type=int),
                           imprimir=request.args.get("imprimir", type=int), **servicos.opcoes_formulario())


@app.get("/api/triagens")
def api_triagens():
    itens = db.session.execute(
        db.select(Internacao).filter(Internacao.status.in_(STATUS_TRIAGEM))
        .order_by(Internacao.primeiro_contato.desc().nulls_last(), Internacao.id.desc())).scalars()
    pode = _pode_ler_social()           # a classificação de risco é do sigilo do Serviço Social: só vai para quem pode vê-la
    return jsonify([{**i.para_triagem(), **({"classificacao": servico_social.classificacao(i.relatorio_social)} if pode else {})}
                    for i in itens])


@app.get("/triagens/nova")
def nova_triagem():
    rascunho = rascunhos.do_token(g.usuario, request.args.get("rascunho"), "triagem")
    if rascunho:                                        # retomando um rascunho (Rascunhos, ou o aviso da própria tela)
        dados = rascunhos.formulario(rascunho)
        pessoa = db.session.get(Pessoa, dados.get("pessoa_id", type=int) or 0)
    else:
        dados, pessoa = _dados_para_novo(request.args.get("pessoa", type=int))
        dados.setdefault("primeiro_contato", servicos.opcoes_formulario()["hoje"])
    return render_template("triagem_form.html", d=dados, erros={}, pessoa=pessoa, rascunho=rascunhos.da_tela(g.usuario, "triagem", rascunho=rascunho),
                           **servicos.opcoes_formulario())


@app.post("/triagens/salvar")
def salvar_triagem():
    antes = _antes_de_salvar(request.form)
    internacao, erros = servicos.salvar_triagem(request.form)
    if erros:
        pessoa = db.session.get(Pessoa, request.form.get("pessoa_id", type=int) or 0)
        return render_template("triagem_form.html", d=request.form, erros=erros, pessoa=pessoa,
                               rascunho=rascunhos.da_tela(g.usuario, "triagem", alvo=request.form.get("internacao_id", type=int), form=request.form),
                               **servicos.opcoes_formulario(request.form.get("convenio", ""))), 400
    rascunhos.concluir(g.usuario, request.form.get("rascunho"), "triagem", request.form.get("internacao_id", type=int))
    _registrar_gravacao("triagem", internacao, antes, request.form)
    # internação marcada: a lista pergunta se é para imprimir o pedido de exames e o enxoval (até alguém imprimir)
    return redirect(url_for("lista_triagens", novo=internacao.id, imprimir=1 if _perguntar_impressao(internacao) else None))


def _baixa_pelo_formulario():
    """O formulário do prontuário traz o término ou o motivo (o que transforma o interno ativo em inativo): é uma baixa."""
    return bool(request.form.get("termino") or request.form.get("motivo"))


def _antes_de_salvar(form):
    """O que o registro tinha antes de salvar, só para a trilha de auditoria dizer QUAIS campos mudaram (nunca os valores)."""
    id_ = form.get("internacao_id", type=int)
    internacao = db.session.get(Internacao, id_) if id_ else None
    return internacao.dados_completos() if internacao else None


def _registrar_gravacao(tipo, internacao, antes, form):
    """Trilha de auditoria de uma triagem ou prontuário gravado: criou (paciente novo ou já cadastrado) ou editou (quais campos)."""
    if antes is None:
        auditoria.registrar(f"{tipo}.criar", "internacao", internacao.id, internacao.pessoa_id,
                            "paciente já cadastrado" if form.get("pessoa_id") else "paciente novo")
        return
    depois = internacao.dados_completos()
    campos = sorted(campo for campo in depois if antes.get(campo) != depois[campo])
    auditoria.registrar(f"{tipo}.editar", "internacao", internacao.id, internacao.pessoa_id, ("campos: " + ", ".join(campos)) if campos else "sem mudança")


def _perguntar_impressao(internacao):
    """Triagem com a internação marcada (hoje ou depois) cujo pedido de exames e enxoval ainda não foram impressos para essa
    data. Remarcar a data pergunta de novo; imprimir (impressos.py) anota a data e a pergunta para."""
    return bool(internacao.status in painel.NA_TRIAGEM and internacao.internacao_agendada
                and internacao.internacao_agendada >= date.today()
                and internacao.exames_impressos_para != internacao.internacao_agendada)


@app.post("/triagens/<int:id>/status")
def mudar_status(id):
    internacao = _buscar(Internacao, id)
    status_antes = internacao.status
    erros = servicos.mudar_status(internacao, request.get_json(force=True))
    if erros:
        return jsonify(ok=False, erros=erros), 400
    auditoria.registrar("status.mudar", "internacao", id, internacao.pessoa_id, f"para {internacao.status}")
    if internacao.status == "ativo" and status_antes != "ativo":
        notificacoes.avisar_prontuario_novo(internacao, g.usuario, admitido=True)       # o Escritório admitiu: a enfermeira fica sabendo
    return jsonify(ok=True, status=internacao.status, ficha=url_for("ficha", id=id), editar=url_for("editar_internacao", id=id),
                   acolhimento=url_for("relatorio_social", id=id) if _pode_servico_social() else None)


# ============================================================ lista de espera (fila.py)
@app.get("/fila")
def pagina_fila():
    hoje = date.today()
    return render_template("fila.html", retrato=fila.resumo(hoje=hoje), hoje=hoje, resultados=fila.RESULTADOS, com_retorno=sorted(fila.COM_RETORNO),
                           convenios=catalogo.atual().para_escolher(""))


def _nome_de_quem_ligou():
    """O nome do funcionário de quem está logado (na falta dele, o login)."""
    funcionario = cadastros_.funcionario_do_usuario(g.usuario)
    return funcionario.nome if funcionario is not None else _nome_do_usuario()


@app.post("/fila/<int:id>/contato")
def registrar_contato_fila(id):
    internacao = _buscar(Internacao, id)
    resultado = request.form.get("resultado", "")
    retornar_em = ler_data(request.form.get("retornar_em"))
    erros = fila.registrar_contato(internacao, _nome_de_quem_ligou(), resultado, request.form.get("observacao", ""), retornar_em)
    if erros:
        flash(" ".join(erros.values()))
    else:
        rotulo = fila.RESULTADOS[resultado][0]
        auditoria.registrar("fila.contato", "internacao", id, internacao.pessoa_id, f"resultado: {rotulo.lower()}")
        flash(f"Contato com {internacao.pessoa.nome} registrado: {rotulo.lower()}." + (" Saiu da lista de espera (desistência)." if resultado == "desistiu" else ""))
    if request.form.get("voltar") == "ficha":                              # registrado de dentro do prontuário: continua nele
        return redirect(url_for("ficha", id=id) + "#aba-resumo")
    return redirect(url_for("pagina_fila") + ("" if not erros and resultado == "desistiu" else f"#fila-{id}"))       # (quem desistiu saiu da fila: não há linha para voltar a ela)


@app.post("/fila/<int:id>/mover")
def mover_na_fila(id):
    internacao = _buscar(Internacao, id)
    acao = request.form.get("acao", "")
    if fila.mover(internacao, acao):
        auditoria.registrar("fila.mover", "internacao", id, internacao.pessoa_id, fila.ACOES_DE_MOVER[acao])
    return redirect(url_for("pagina_fila") + f"#fila-{id}")


# ================================================================== internos
@app.get("/internos")
def lista_internos():
    return render_template("internos.html", motivos=servicos.MOTIVOS, tamanhos=busca_de_internos.TAMANHOS,
                           tamanho_padrao=busca_de_internos.TAMANHO_PADRAO, **busca_de_internos.opcoes_dos_filtros())


@app.get("/api/internos/busca")
def api_internos_busca():
    """A página da lista de internos: busca, filtros, ordem e a página pedida (busca_de_internos.py), em vez de todos os internos de uma vez."""
    return jsonify(busca_de_internos.consultar(request.args))


@app.get("/api/internos")
def api_internos():
    itens = db.session.execute(
        db.select(Internacao).filter(Internacao.status.in_(STATUS_INTERNACAO))
        .order_by(Internacao.inicio.desc().nulls_last(), Internacao.id.desc())).scalars()
    return jsonify([i.para_lista() for i in itens])


@app.post("/internacoes/<int:id>/baixa")
def baixa_interno(id):
    internacao = _buscar(Internacao, id)
    erros = servicos.dar_baixa(internacao, request.get_json(force=True))
    if erros:
        return jsonify(ok=False, erros=erros), 400
    auditoria.registrar("baixa.dar", "internacao", id, internacao.pessoa_id, f"saída em {fmt_data(internacao.termino)}; motivo: {internacao.motivo or 'não informado'}")
    notificacoes.avisar_baixa(internacao, g.usuario)
    notificacoes.avisar_vaga(internacao, g.usuario)                           # abriu vaga e há gente esperando: quem cuida da lista de espera fica sabendo quem chamar
    return jsonify(ok=True, status=internacao.status_txt, saida=fmt_data(internacao.termino),
                   envelope=internacao.envelope, ficha=url_for("ficha", id=id))


@app.post("/internacoes/<int:id>/envelope")
def registrar_envelope(id):
    """Onde está o prontuário em papel de quem recebeu baixa. Chamado pelo quadro de avisos (voltar=avisos)
    e pelo cartão da ficha."""
    internacao = _buscar(Internacao, id)
    erro = servicos.registrar_envelope(internacao, request.form.get("situacao"))
    if not erro:
        auditoria.registrar("envelope.registrar", "internacao", id, internacao.pessoa_id, f"situação: {internacao.envelope or 'sem registro'}")
    if erro:
        flash(erro)
    elif internacao.envelope == ENVELOPE_RECEBIDO:
        flash(f"Prontuário de {internacao.pessoa.nome} registrado como recebido no escritório.")
    else:
        flash(f"Prontuário de {internacao.pessoa.nome} registrado como ainda na casa de acolhida.")
    if request.form.get("voltar") == "avisos":
        return redirect(url_for("lista_notificacoes") + "#avisos")
    return redirect(url_for("ficha", id=id) + "#envelope")


@app.get("/prontuario/novo")
def formulario():
    rascunho = rascunhos.do_token(g.usuario, request.args.get("rascunho"), "prontuario")
    if rascunho:
        dados = rascunhos.formulario(rascunho)
        pessoa = db.session.get(Pessoa, dados.get("pessoa_id", type=int) or 0)
    else:
        pessoa_id = request.args.get("pessoa", type=int)
        if pessoa_id and not request.args.get("a_parte"):
            triagem = servicos.triagem_em_aberto(_buscar(Pessoa, pessoa_id))
            if triagem is not None:             # já tem triagem em andamento: pergunta se a internação sai dela, em vez de criar um segundo registro
                return _perguntar_internar_da_triagem(triagem)
        dados, pessoa = _dados_para_novo(pessoa_id)
    anterior = pessoa.ultima_internacao if pessoa else None
    return render_template("formulario.html", d=dados, erros={}, pessoa=pessoa, anterior=anterior, rascunho=rascunhos.da_tela(g.usuario, "prontuario", rascunho=rascunho),
                           **servicos.opcoes_formulario())


def _perguntar_internar_da_triagem(triagem, erros=None, form=None):
    """A página que pergunta, a quem pediu uma nova internação de quem tem triagem em andamento, se é para internar a partir dela (a triagem sai da lista de
    triagens e entra na de internos) ou criar uma internação à parte. O que vale como sugestão: a data marcada na triagem, se já chegou; senão, hoje."""
    hoje = relatorios.hoje_no_brasil()
    agendada = triagem.internacao_agendada
    padrao = {"inicio": (agendada if agendada and agendada <= hoje else hoje).isoformat(), "hora_internacao": "", "convenio": "", "contribuicao_valor": ""}
    return render_template("internar_da_triagem.html", t=triagem, pessoa=triagem.pessoa, erros=erros or {}, d=form if form is not None else padrao,
                           **servicos.opcoes_formulario(triagem.convenio)), 400 if erros else 200


@app.post("/triagens/<int:id>/internar")
def internar_da_triagem(id):
    """Internar a pessoa a partir da triagem dela: é a mesma admissão da lista de triagens ('Admitido → internos'), só que pedida de dentro da nova
    internação. O registro da triagem vira o da internação (sai da lista de triagens e entra na de internos); não nasce um segundo."""
    triagem = _buscar(Internacao, id)
    if triagem.status not in servicos.TRIAGEM_EM_ABERTO:
        flash("Esta triagem já não está em andamento: não há o que internar a partir dela.")
        return redirect(url_for("ficha", id=id))
    erros = servicos.mudar_status(triagem, {"status": "ativo", "inicio": request.form.get("inicio"), "hora_internacao": request.form.get("hora_internacao"),
                                            "convenio": request.form.get("convenio"), "contribuicao_valor": request.form.get("contribuicao_valor")})
    if erros:
        return _perguntar_internar_da_triagem(triagem, erros, request.form)
    auditoria.registrar("status.mudar", "internacao", id, triagem.pessoa_id, "para ativo (internação pedida a partir da triagem)")
    notificacoes.avisar_prontuario_novo(triagem, g.usuario, admitido=True)       # o Escritório admitiu: a enfermeira fica sabendo
    flash(f"{triagem.pessoa.nome} foi admitido(a): saiu da lista de triagens e entrou na de internos. Complete o prontuário.")
    return redirect(url_for("editar_internacao", id=id) if permissoes.pode("internacao") else url_for("ficha", id=id))


@app.post("/prontuario/salvar")
def gerar():
    antes = _antes_de_salvar(request.form)
    id_existente = request.form.get("internacao_id", type=int)
    existente = db.session.get(Internacao, id_existente) if id_existente else None
    era_ativo = existente is not None and existente.status == "ativo"
    internacao, erros = servicos.salvar_prontuario(request.form) if not (era_ativo and _baixa_pelo_formulario() and not permissoes.pode("baixa")) else (
        None, {"termino": "Quem dá baixa é a enfermeira (ou o administrador): peça a ela. Deixe o término e o motivo em branco para salvar o resto."})
    if erros:
        pessoa = db.session.get(Pessoa, request.form.get("pessoa_id", type=int) or 0)
        return render_template("formulario.html", d=request.form, erros=erros, pessoa=pessoa, anterior=None, editando=existente,
                               conferir=conferencia.filtros_de(request.form, "c_"), faltas=conferencia.faltas(existente) if existente and existente.a_conferir else [],
                               rascunho=rascunhos.da_tela(g.usuario, "prontuario", alvo=request.form.get("internacao_id", type=int), form=request.form),
                               **servicos.opcoes_formulario(request.form.get("convenio", ""))), 400
    rascunhos.concluir(g.usuario, request.form.get("rascunho"), "prontuario", request.form.get("internacao_id", type=int))
    _registrar_gravacao("prontuario", internacao, antes, request.form)
    if antes is None and internacao.status == "ativo":
        notificacoes.avisar_prontuario_novo(internacao, g.usuario)            # prontuário novo: se foi o Escritório, a enfermeira fica sabendo
    if era_ativo and internacao.status == "inativo":
        notificacoes.avisar_baixa(internacao, g.usuario)                      # a baixa veio pelo formulário do prontuário
        notificacoes.avisar_vaga(internacao, g.usuario)
    if internacao.a_conferir and request.form.get("acao") in ("proximo", "conferido") and permissoes.pode("conferir"):
        return _seguir_conferindo(internacao, request.form.get("acao") == "conferido")
    # Post/Redirect/Get: a pessoa vai para a ficha dela (o prontuário que acabou de salvar) e, se foi "Salvar e baixar", a ficha começa o download do .docx
    baixar = 1 if request.form.get("acao") == "baixar" and permissoes.pode("documentos") else None
    flash(f"Prontuário de {internacao.pessoa.nome} salvo." + (" O download do conjunto da internação começou." if baixar else ""))
    return redirect(url_for("ficha", id=internacao.id, baixar=baixar))


# ===================================================================== conferência dos importados (conferencia.py)
def _seguir_conferindo(internacao, marcar):
    """Depois de salvar um registro importado: (se foi o botão 'Conferido') marca como conferido e abre o próximo da fila, com os mesmos filtros."""
    filtros = conferencia.filtros_de(request.form, "c_")
    if marcar:
        conferencia.marcar(internacao, _nome_do_usuario(), True)
        auditoria.registrar("conferido.marcar", "internacao", internacao.id, internacao.pessoa_id, "ao salvar o prontuário")
    feito = f"{internacao.pessoa.nome}: salvo{' e marcado como conferido' if marcar else ''}."
    proximo = conferencia.proxima(internacao, filtros)
    if proximo is None:
        flash(feito + " Não há mais ninguém na fila.")
        return redirect(url_for("lista_para_conferir", **conferencia.como_argumentos(filtros)))
    flash(f"{feito} Agora: {proximo.pessoa.nome}.")
    return redirect(url_for("editar_internacao", id=proximo.id, conferir=1, **conferencia.como_argumentos(filtros)))


@app.get("/conferir")
def lista_para_conferir():
    filtros = conferencia.filtros_de(request.args)
    return render_template("conferir.html", f=filtros, r=conferencia.consultar(filtros, request.args.get("pagina", type=int) or 1), faltas=conferencia.FALTAS,
                           situacoes=conferencia.SITUACOES, origens=conferencia.origens(), progresso=conferencia.progresso(), args_dos_filtros=conferencia.como_argumentos(filtros))


@app.post("/internacoes/<int:id>/conferido")
def marcar_conferido(id):
    internacao = _buscar(Internacao, id)
    if not internacao.importado:
        flash("Só se confere um registro importado de pastas e planilhas antigas.")
        return redirect(url_for("ficha", id=id))
    desfazer = request.form.get("desfazer") == "1"
    conferencia.marcar(internacao, _nome_do_usuario(), not desfazer)
    auditoria.registrar("conferido.desfazer" if desfazer else "conferido.marcar", "internacao", id, internacao.pessoa_id, "")
    flash(f"{internacao.pessoa.nome}: conferência reaberta." if desfazer else f"{internacao.pessoa.nome}: marcado como conferido com o prontuário físico.")
    if request.form.get("voltar") == "lista":
        return redirect(url_for("lista_para_conferir"))
    return redirect(url_for("ficha", id=id))


# ===================================================================== ficha
@app.get("/internacoes/<int:id>")
def ficha(id):
    internacao = _buscar(Internacao, id)
    notificacoes.marcar_lidas(g.usuario, id)              # abrir a ficha é ficar sabendo: as notificações de quem abriu, sobre esta pessoa, ficam lidas
    p, hoje = internacao.pessoa, relatorios.hoje_no_brasil()
    passagens = _passagens_da_pessoa(p, internacao, hoje, request.args.get("itens"))
    emissores, emissor_escolhido = [], None
    if permissoes.pode("documentos"):                      # quem assina a declaração: a escolha só aparece se há mais de um funcionário ativo (senão assina o único)
        ativos = [f for f in cadastros_.funcionarios() if f.ativo]
        emissores = [(f.id, cadastros_.rotulo_do_emissor(f), cadastros_.sem_registro(f)) for f in ativos] if len(ativos) > 1 else []
        try:
            emissor_escolhido = _emissor()[1]               # o que veio em ?emissor=, senão o funcionário de quem está logado, senão o padrão
        except cadastros_.ErroDeAssinatura:                 # quem seria o de sempre está sem o registro profissional: a pessoa escolhe outro
            emissor_escolhido = None
    return render_template("ficha.html", i=internacao, imprimir_ao_abrir=bool(request.args.get("imprimir")), emissores=emissores, emissor_escolhido=emissor_escolhido, idade=calcular_idade(p.nascimento, hoje), avatar=avatar_da_pessoa(p.nome),
                           baixar=request.args.get("baixar", type=int), titulos_de_anexo=anexos.TITULOS_SUGERIDOS, rotulos_das_areas=anexos.AREAS,
                           areas_de_anexo=[(chave, rotulo) for chave, rotulo in anexos.AREAS.items() if _pode_anexar_na_area(chave)],
                           limite_do_anexo=anexos.LIMITE_DO_ARQUIVO,
                           passagens=passagens, n_passagens=len(p.passagens),
                           # as ações sobre a pessoa (admitir, dar baixa, registrar contato): as mesmas janelas das listas
                           convenios=catalogo.atual().para_escolher(""), motivos=servicos.MOTIVOS, hoje=hoje,
                           resultados=fila.RESULTADOS, com_retorno=sorted(fila.COM_RETORNO), status_triagem=[(s, STATUS[s]) for s in STATUS_TRIAGEM],
                           din=dinheiro.resumo(p) if permissoes.pode("financeiro") else None,       # o dinheiro guardado: só de quem cuida do financeiro
                           sem_categoria=fila.SEM_CATEGORIA)


@app.get("/pessoas/<int:id>/prontuario")
def prontuario_da_pessoa(id):
    """O prontuário da PESSOA, aberto na passagem mais recente (ou, se ainda não houve internação, no registro mais recente). É o mesmo que a ficha: o
    endereço de cada passagem é /internacoes/<id>, e a página mostra todas as passagens da pessoa."""
    pessoa = _buscar(Pessoa, id)
    registros = pessoa.passagens or pessoa.registros
    if not registros:
        abort(404)
    return redirect(url_for("ficha", id=registros[-1].id))


def _periodo_do_registro(o):
    """O período de um registro, em palavras, para o cabeçalho de cada passagem na ficha."""
    if o.e_triagem:
        if o.internacao_agendada and o.status in servicos.TRIAGEM_EM_ABERTO:
            return f"internação marcada para {fmt_data(o.internacao_agendada)}"
        return f"1º contato em {fmt_data(o.primeiro_contato)}" if o.primeiro_contato else "sem datas"
    return o.periodo_txt


def _documentos_da_passagem(o, itens=None):
    """Os documentos PARA IMPRIMIR de UMA passagem (a aba "Imprimir" da ficha): o que quem abre a ficha pode imprimir. Quem tem `documentos` vê todos; quem só lê o Serviço Social
    ou a saúde vê (e imprime) o que lê. Cada um: {chave, rotulo, aviso, impresso, marcado}. A declaração (de internação ou de ex-interno) é um deles (só de quem tem `documentos`):
    sai com a fonte e as margens dela e com a assinatura de quem a pessoa escolher. `marcado`: faz parte do conjunto que a aba já mostra no preview (as caixinhas vêm marcadas): o que `itens` pediu (um atalho de imprimir) ou, sem isso, o conjunto padrão da passagem."""
    geral = permissoes.pode("documentos")
    leitores = permissoes.QUEM_LE_O_IMPRESSO
    padrao = set(impressos.ler_itens(itens, o, _pode_ler_social()))       # os marcados: o que o atalho pediu (?itens=) ou o conjunto padrão
    lista = [dict(d, impresso=True, marcado=d["chave"] in padrao) for d in impressos.disponiveis(o, _pode_ler_social(), _pode_ler_saude(), pedidos=padrao if itens else ())
             if geral or (d["chave"] in leitores and leitores[d["chave"]](g.get("usuario")))]
    return lista


def _passagens_da_pessoa(pessoa, atual, hoje, itens=None):
    """Todos os registros da pessoa (as passagens, que são internações de verdade, e as triagens), do mais novo para o mais antigo: cada um tem a sua visão na ficha
    (o cabeçalho e as abas, com tudo o que ele tem; a faixa de passagens troca de uma para a outra sem sair da página). O que a visão mostra de cada relatório é o que a
    ficha sempre mostrou a quem a abre (em que pé está; o conteúdo sigiloso fica nas próprias telas). `atual`: o registro do endereço aberto, que sai à mostra e leva os
    ids de sempre (#acolhimento, #parcelas...); os outros levam o número do registro na frente (#p12-acolhimento). `itens`: os documentos da aba Imprimir que a abertura pediu (só vale para `atual`)."""
    passagens = []
    for o in reversed(pessoa.registros):
        n = o.numero_da_passagem
        fim = o.termino or (hoje if o.status == "ativo" else None)
        dias = (fim - o.inicio).days if n and o.inicio and fim and fim >= o.inicio else None
        espera, atrasado = dias_de_espera(o)
        em_aberto = o.status in servicos.TRIAGEM_EM_ABERTO
        passagens.append({"o": o, "em_aberto": em_aberto, "fila": fila.lugar_na_fila(o, hoje),
                          "marcada_passou": em_aberto and bool(o.internacao_agendada) and o.internacao_agendada < hoje,
                          "aberta": o.id == atual.id, "prefixo": "" if o.id == atual.id else f"p{o.id}-", "numero": n,
                          "rotulo": f"Passagem {n}" if n else "Triagem", "periodo": _periodo_do_registro(o), "duracao": _duracao(dias) if dias is not None else "",
                          "previsao": previsao_termino(o.inicio, o.tratamento_ate) if o.inicio else None,
                          "acolhimento": _resumo_do_acolhimento(o), "saude": _resumo_da_saude(o), "alta": _resumo_da_alta(o),
                          "envelope_tempo": tempo_decorrido(espera) if espera is not None else "", "envelope_atrasado": atrasado,
                          "documentos": _documentos_da_passagem(o, itens if o.id == atual.id else None), "escaneados": _anexos_visiveis(o)})
    return passagens


def _duracao(dias):
    """Quanto tempo, em palavras: '12 dias', '8 meses', '1 ano e 3 meses' (o cabeçalho da ficha mostra quanto ficou ou está internado)."""
    if dias < 60:
        return f"{dias} dia{'' if dias == 1 else 's'}"
    meses = round(dias / 30.44)
    if meses < 24:
        return f"{meses} meses"
    anos, resto = divmod(meses, 12)
    return f"{anos} anos" + (f" e {resto} mese{'s' if resto > 1 else ''}" if resto else "")


def _resumo_do_acolhimento(internacao):
    """O que a ficha mostra do acolhimento social. Quem não é do Serviço Social (nem administrador) só fica sabendo se
    foi feito e quando: a classificação, o parecer e quem escreveu são do sigilo. O histórico de versões é só do administrador."""
    relatorio = internacao.relatorio_social
    situacao = servico_social.estado(relatorio)
    resumo = {"estado": situacao, "em": None}
    if situacao:
        resumo["em"] = relatorio.finalizado_em if situacao == "finalizado" else relatorio.atualizado_em
    if situacao and _pode_ler_social():
        resumo.update(por=(relatorio.assinatura or relatorio.finalizado_por) if situacao == "finalizado" else relatorio.atualizado_por,
                      risco=servico_social.classificacao(relatorio), parecer=servico_social.resposta(relatorio, "parecer"))
    resumo["historico"] = bool(situacao) and _e_administrador() and versoes.tem_historico(internacao, versoes.SOCIAL)
    return resumo


def _resumo_da_alta(internacao):
    """O que a ficha mostra do relatório de alta (só de quem recebeu baixa): em que pé está e quando. O texto é sigiloso: quem não pode lê-lo só fica sabendo se foi
    feito; quem pode vê também quem escreveu. O histórico de versões é só do administrador."""
    if internacao.status != "inativo":
        return None
    relatorio = internacao.relatorio_alta
    situacao = relatorio_alta.estado(relatorio)
    resumo = {"estado": situacao, "em": None}
    if situacao:
        resumo["em"] = relatorio.finalizado_em if situacao == "finalizado" else relatorio.atualizado_em
    if situacao and _pode_ler_social():
        resumo["por"] = (relatorio.assinatura or relatorio.finalizado_por) if situacao == "finalizado" else relatorio.atualizado_por
    resumo["historico"] = bool(situacao) and _e_administrador() and versoes.tem_historico(internacao, versoes.ALTA)
    return resumo


def _resumo_da_saude(internacao):
    """O que a ficha do acolhido mostra da ficha de saúde (só de quem já foi internado): em que pé está e quando. O conteúdo é sigiloso: quem não
    pode lê-lo só fica sabendo se foi feita; quem pode vê também quem assinou. O histórico de versões é só do administrador."""
    if internacao.e_triagem:
        return None
    resumo = ficha_saude.resumo(internacao)
    ficha = internacao.ficha_saude
    if resumo["estado"] and _pode_ler_saude():
        resumo.update(por=(ficha.assinatura or ficha.finalizado_por) if resumo["estado"] == "finalizado" else ficha.atualizado_por)
    resumo["historico"] = bool(resumo["estado"]) and _e_administrador() and versoes.tem_historico(internacao, versoes.SAUDE)
    return resumo


@app.get("/internacoes/<int:id>/editar")
def editar_internacao(id):
    internacao = _buscar(Internacao, id)
    dados = internacao.dados_completos() | {"internacao_id": str(internacao.id),
                                            "pessoa_id": str(internacao.pessoa_id),
                                            "status": internacao.status}
    modelo, tipo = ("triagem_form.html", "triagem") if internacao.e_triagem else ("formulario.html", "prontuario")
    rascunho = rascunhos.do_registro(g.usuario, tipo, internacao.id)
    if rascunho:                                        # o que a pessoa já tinha mudado e não chegou a gravar
        dados = rascunhos.formulario(rascunho)
        dados["internacao_id"], dados["pessoa_id"] = str(internacao.id), str(internacao.pessoa_id)
    return render_template(modelo, d=dados, erros={}, pessoa=internacao.pessoa, anterior=None, editando=internacao,
                           conferir=conferencia.filtros_de(request.args), faltas=conferencia.faltas(internacao) if internacao.a_conferir else [],
                           rascunho=rascunhos.da_tela(g.usuario, tipo, internacao=internacao, rascunho=rascunho),
                           **servicos.opcoes_formulario(dados.get("convenio") or internacao.convenio))


@app.get("/internacoes/<int:id>/prontuario")
def baixar_prontuario(id):
    arquivo, nome = gerar_docx(_buscar(Internacao, id).dados_completos())
    return send_file(arquivo, as_attachment=True, download_name=nome)


@app.post("/internacoes/<int:id>/parcelas")
def lancar_parcela(id):
    internacao = _buscar(Internacao, id)
    erro = servicos.lancar_parcela(internacao, request.form)
    if not erro:
        auditoria.registrar("parcela.lancar", "internacao", id, internacao.pessoa_id, detalhe=internacao.parcelas[-1].forma_txt)      # a forma (Dinheiro ou Pix), não o valor
    flash(erro or "Parcela lançada.")
    return redirect(url_for("ficha", id=id) + "#parcelas")


@app.post("/parcelas/<int:id>/forma")
def mudar_forma_da_parcela(id):
    """Marca como a parcela foi paga. A ficha chama por JavaScript (JSON, sem recarregar a página); sem JavaScript vale o formulário comum, que volta para a ficha."""
    parcela = _buscar(Parcela, id)
    dados = request.get_json(silent=True) if request.is_json else request.form
    antes = parcela.forma_txt or "não informada"
    erro = servicos.mudar_forma_da_parcela(parcela, (dados or {}).get("forma"))
    if not erro and parcela.forma_txt != antes:
        auditoria.registrar("parcela.forma", "internacao", parcela.internacao_id, parcela.internacao.pessoa_id, detalhe=f"{antes} -> {parcela.forma_txt}")      # só as formas, nunca o valor
    if request.is_json:
        if erro:
            return jsonify(ok=False, erro=erro), 400
        return jsonify(ok=True, forma=parcela.forma, forma_txt=parcela.forma_txt, numero=parcela.numero)
    flash(erro or f"{parcela.numero}ª parcela: {parcela.forma_txt}.")
    return redirect(url_for("ficha", id=parcela.internacao_id) + "#parcelas")


@app.post("/parcelas/<int:id>/excluir")
def excluir_parcela(id):
    parcela = _buscar(Parcela, id)
    internacao_id, pessoa_id = parcela.internacao_id, parcela.internacao.pessoa_id
    db.session.delete(parcela)
    db.session.commit()
    auditoria.registrar("parcela.excluir", "internacao", internacao_id, pessoa_id)
    flash("Parcela excluída.")
    return redirect(url_for("ficha", id=internacao_id) + "#parcelas")


# ============================================================== o dinheiro que os internos deixam guardado (dinheiro.py)
def _ficha_do_dinheiro(pessoa):
    """O prontuário da pessoa, aberto na aba Financeiro (onde está o cartão do dinheiro)."""
    registros = pessoa.passagens or pessoa.registros
    return url_for("ficha", id=registros[-1].id) + "#aba-financeiro" if registros else url_for("pagina_dinheiro")


def _lancamento(id):
    movimento = _buscar(MovimentoDinheiro, id)
    return movimento if movimento.pessoa is not None else abort(404)          # o cadastro da pessoa está na lixeira


def _voltar_do_dinheiro(pessoa):
    return url_for("pagina_dinheiro") if request.values.get("de") == "lista" else _ficha_do_dinheiro(pessoa)


def _lancar_no_dinheiro(acao, funcao, alvo):
    """O que as janelas mandam (static/dinheiro.js): roda `funcao` (de dinheiro.py) e responde em JSON."""
    dados = request.get_json(silent=True)
    movimento, erros = funcao(alvo, dados if isinstance(dados, dict) else {}, _nome_de_quem_ligou(), relatorios.hoje_no_brasil())
    if erros:
        return jsonify(ok=False, erros=erros), 400
    auditoria.registrar(acao, "pessoa", movimento.pessoa_id, movimento.pessoa_id)      # nunca o valor
    return movimento


@app.get("/internos/dinheiro")
def pagina_dinheiro():
    hoje = relatorios.hoje_no_brasil()
    linhas = [dinheiro.resumo(p) | {"internado": dinheiro.internado(p)} for p in dinheiro.pessoas_com_dinheiro()]
    linhas.sort(key=lambda r: not (r["saldo"].saldo or r["saldo"].reservado or r["internado"]))      # (ordem estável: por nome dentro de cada grupo)
    aguardando = sorted((m for r in linhas for m in r["lancamentos"] if m.aguardando), key=lambda m: (m.data, m.id))
    # quem pode deixar dinheiro: quem está internado e quem já tem lançamento
    ativos = db.session.execute(db.select(Internacao).where(Internacao.status == "ativo")).scalars()
    pessoas = {i.pessoa_id: i.pessoa for i in ativos if i.pessoa} | {r["pessoa"].id: r["pessoa"] for r in linhas}
    escolhas = [dinheiro.para_janela(p) for p in sorted(pessoas.values(), key=lambda p: normalizar_nome(p.nome))]
    return render_template("dinheiro.html", linhas=linhas, aguardando=aguardando, escolhas=escolhas, hoje=hoje,
                           de_hoje=sum(1 for m in aguardando if m.data == hoje))


@app.post("/pessoas/<int:id>/dinheiro/entrada")
def dinheiro_entrada(id):
    pessoa = _buscar(Pessoa, id)
    r = _lancar_no_dinheiro("dinheiro.entrada", dinheiro.registrar_entrada, pessoa)
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, mensagem=f"Anotado: {pessoa.nome} deixou {dinheiro.fmt(r.valor_centavos)}.")


@app.post("/pessoas/<int:id>/dinheiro/autorizacao")
def dinheiro_autorizar(id):
    r = _lancar_no_dinheiro("dinheiro.autorizacao", dinheiro.autorizar, _buscar(Pessoa, id))
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, documento=url_for("ver_dinheiro", id=r.id))


@app.post("/pessoas/<int:id>/dinheiro/devolucao")
def dinheiro_devolver(id):
    r = _lancar_no_dinheiro("dinheiro.devolucao", dinheiro.devolver, _buscar(Pessoa, id))
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, documento=url_for("ver_dinheiro", id=r.id))


@app.post("/pessoas/<int:id>/dinheiro/familiar")
def dinheiro_autorizar_entrega(id):
    r = _lancar_no_dinheiro("dinheiro.autorizacao_entrega", dinheiro.autorizar_entrega, _buscar(Pessoa, id))
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, documento=url_for("ver_dinheiro", id=r.id))


@app.post("/dinheiro/<int:id>/entrega")
def dinheiro_entrega(id):
    r = _lancar_no_dinheiro("dinheiro.entrega", dinheiro.registrar_entrega, _lancamento(id))
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, mensagem=f"Entrega registrada: {dinheiro.fmt(r.valor_centavos)} para {r.para_quem}.")


@app.post("/dinheiro/<int:id>/compra")
def dinheiro_compra(id):
    r = _lancar_no_dinheiro("dinheiro.compra", dinheiro.registrar_compra, _lancamento(id))
    if isinstance(r, tuple):
        return r
    return jsonify(ok=True, mensagem=f"Compra de {r.pessoa.nome} registrada: {dinheiro.fmt(r.gasto_centavos)}.")


@app.post("/dinheiro/<int:id>/editar")
def dinheiro_editar(id):
    r = _lancar_no_dinheiro("dinheiro.corrigir", dinheiro.corrigir, _lancamento(id))
    if isinstance(r, tuple):
        return r
    if r.tipo == "entrada":
        return jsonify(ok=True, mensagem=f"Corrigido: {r.pessoa.nome} deixou {dinheiro.fmt(r.valor_centavos)}.")
    return jsonify(ok=True, documento=url_for("ver_dinheiro", id=r.id))          # autorização (de gasto ou entrega) ou devolução: o papel novo, para assinar


@app.post("/dinheiro/<int:id>/anular")
def dinheiro_anular(id):
    movimento = _lancamento(id)
    erro = dinheiro.anular(movimento, _nome_de_quem_ligou())
    if not erro:
        auditoria.registrar("dinheiro.anular", "pessoa", movimento.pessoa_id, movimento.pessoa_id)
    flash(erro or "Lançamento anulado.")
    return redirect(_voltar_do_dinheiro(movimento.pessoa))


@app.post("/dinheiro/<int:id>/excluir")
def dinheiro_excluir(id):
    """Excluir de vez um lançamento (anulado ou não): só o administrador; o histórico dele some. O registro fica na auditoria, sem valores."""
    movimento = _lancamento(id)
    pessoa = movimento.pessoa
    if not _e_administrador():
        flash("Só o administrador pode excluir um lançamento do dinheiro. Para tirar das contas, use Anular.")
        return redirect(_voltar_do_dinheiro(pessoa))
    qual = f"{dinheiro.ROTULOS[movimento.tipo]} nº {movimento.id}"
    erro = dinheiro.excluir(movimento)
    if not erro:
        auditoria.registrar("dinheiro.excluir", "pessoa", pessoa.id, pessoa.id, qual)
    flash(erro or f"{qual} excluído do banco.")
    return redirect(_voltar_do_dinheiro(pessoa))


def _papel_do_dinheiro(id):
    """O lançamento que tem papel: as autorizações (para assinar) e o recibo de devolução."""
    movimento = _lancamento(id)
    return movimento if movimento.tipo in dinheiro.PAPEIS else abort(404)


@app.get("/dinheiro/<int:id>/documento")
def ver_dinheiro(id):
    movimento = _papel_do_dinheiro(id)
    avisos = [] if movimento.pessoa.cpf else ["CPF não informado no cadastro."]
    if movimento.anulado_em:
        avisos.append("Este lançamento foi anulado.")
    return _mostrar(dinheiro.documento(movimento), url_for("baixar_dinheiro", id=id), _voltar_do_dinheiro(movimento.pessoa), avisos=avisos)


@app.get("/dinheiro/<int:id>/documento.docx")
def baixar_dinheiro(id):
    return _baixar(dinheiro.documento(_papel_do_dinheiro(id)))


def _autorizacoes_pedidas():
    dia = ler_data(request.args.get("data", "")) or relatorios.hoje_no_brasil()
    return dia, dinheiro.autorizacoes_do_dia(dia)


@app.get("/internos/dinheiro/autorizacoes")
def ver_autorizacoes_do_dia():
    dia, autorizacoes = _autorizacoes_pedidas()
    if not autorizacoes:
        flash(f"Não há autorização em aberto em {fmt_data(dia)}.")
        return redirect(url_for("pagina_dinheiro"))
    return _mostrar(dinheiro.documento_do_dia(autorizacoes, dia), url_for("baixar_autorizacoes_do_dia", data=dia.isoformat()), url_for("pagina_dinheiro"))


@app.get("/internos/dinheiro/autorizacoes.docx")
def baixar_autorizacoes_do_dia():
    dia, autorizacoes = _autorizacoes_pedidas()
    return _baixar(dinheiro.documento_do_dia(autorizacoes, dia)) if autorizacoes else abort(404)


# ============================================================== documentos
# Cada documento tem três saídas: ver no navegador (com botão de imprimir), imprimir direto (?imprimir=1)
# e baixar o .docx. Todos nascem do mesmo motor (documentos.py), com o mesmo timbre.
def _emissor():
    """Quem assina o documento: ?emissor=<id> na página, senão o funcionário do usuário logado, senão o padrão.
    Devolve (Emissor, id do funcionário)."""
    return cadastros_.emissor_para(g.get("usuario"), request.args.get("emissor", type=int))


def _escolha_de_emissor():
    """O ?emissor= que a pessoa escolheu na tela (None se não escolheu): é o que os botões e o download repetem."""
    return request.args.get("emissor", type=int)


def _anonimo():
    """Os relatórios mostram só as iniciais (o padrão); a chave "Anonimizar" desligada pede o nome completo (?nomes=completos)."""
    return request.args.get("nomes") != "completos"


def _informacoes_pedidas():
    """As informações que a pessoa escolheu mostrar (?campos=...): None se não escolheu (vale o padrão do relatório) e a lista de chaves se escolheu."""
    return relatorios.ler_informacoes(request.args.getlist("campos"))


def _mostrar(doc, docx, voltar, avisos=(), embutido=False):
    """`embutido`: a página aparece dentro de outra (o preview da aba Imprimir da ficha e o da página de Relatórios): sem o menu do sistema, sem o "Voltar", sem o título e sem os botões."""
    doc.voltar = voltar
    return render_template("documento.html", doc=doc, docx=docx, avisos=avisos, cabecalho=identidade.atual().cabecalho,
                           rodape=identidade.atual().rodape, embutido=embutido)


def _baixar(doc):
    return send_file(documentos.para_docx(doc), as_attachment=True, download_name=doc.nome_arquivo + ".docx")


def _declaracao_de(id):
    """A internação (ativa ou inativa) da declaração pedida; triagem ainda não é interno: não há o que declarar."""
    internacao = _buscar(Internacao, id)
    if declaracoes.tipo_da_declaracao(internacao) is None:
        abort(404)
    return internacao


@app.get("/internacoes/<int:id>/prontuario/visualizar")
def ver_prontuario(id):
    doc = montar_documento(_buscar(Internacao, id).dados_completos())
    return _mostrar(doc, url_for("baixar_prontuario", id=id), url_for("ficha", id=id))


@app.get("/internacoes/<int:id>/declaracao")
def ver_declaracao(id):
    """A declaração é um impresso da aba Imprimir (com a escolha de quem assina): o endereço de antes só leva para lá."""
    _declaracao_de(id)
    return redirect(_para_impressao(id, "declaracao", bool(request.args.get("imprimir")), _escolha_de_emissor()))


@app.get("/internacoes/<int:id>/declaracao.docx")
def baixar_declaracao(id):
    _declaracao_de(id)
    return redirect(url_for("baixar_impressos", id=id, itens="declaracao", emissor=_escolha_de_emissor()))


# Os impressos da triagem (pedido de exames, enxoval) e da internação (prontuário, ficha multiprofissional, capa do
# envelope, relatório do Serviço Social) saem num documento só; ?itens=a,b escolhe quais (veja impressos.py).
def _impresso(id):
    internacao = _buscar(Internacao, id)
    itens = impressos.ler_itens(request.args.get("itens"), internacao, _pode_ler_social())
    return internacao, itens, impressos.documento(internacao, itens, relatorios.hoje_no_brasil(), saude=_pode_ler_saude(),
                                                  emissor=_emissor()[0] if "declaracao" in itens else None)        # quem assina só importa se a declaração estiver entre os itens


def _anotar_impressao(internacao, itens):
    """Pedido de exames ou enxoval impresso (ou baixado): anota para qual data de internação, e a pergunta ao salvar a
    triagem para de aparecer (a data mudando, ela volta)."""
    if ({"exames", "enxoval"} & set(itens)) and internacao.internacao_agendada \
            and internacao.exames_impressos_para != internacao.internacao_agendada:
        internacao.exames_impressos_para = internacao.internacao_agendada
        db.session.commit()


def _para_impressao(id, itens, imprimir=False, emissor=None):
    """A aba Imprimir da ficha, com os `itens` marcados (e, com `imprimir`, já mandando imprimir; `emissor`: quem assina a declaração): é para onde vão os atalhos de imprimir
    (não existe mais uma página de impressão à parte)."""
    return url_for("ficha", id=id, itens=itens, imprimir=1 if imprimir else None, emissor=emissor, _anchor="aba-imprimir")


@app.get("/internacoes/<int:id>/impressos")
def ver_impressos(id):
    """As folhas dos impressos que o preview da aba Imprimir carrega (?embutido=1; ?imprimir=1 faz a página mandar imprimir ao abrir, e é só aí que o impresso conta como impresso).
    Quem chega sem ?embutido=1 (um endereço antigo, uma aba aberta antes da mudança) vai para a aba Imprimir da ficha, com os mesmos documentos marcados."""
    internacao = _buscar(Internacao, id)
    itens = impressos.ler_itens(request.args.get("itens"), internacao, _pode_ler_social())
    if not request.args.get("embutido"):
        return redirect(_para_impressao(id, ",".join(itens), bool(request.args.get("imprimir")), _escolha_de_emissor()))
    if request.args.get("imprimir"):                      # só quem vai imprimir; ver o documento não conta como impresso
        _anotar_impressao(internacao, itens)
    doc = impressos.documento(internacao, itens, relatorios.hoje_no_brasil(), saude=_pode_ler_saude(), emissor=_emissor()[0] if "declaracao" in itens else None)
    return _mostrar(doc, url_for("baixar_impressos", id=id, itens=",".join(itens), emissor=_escolha_de_emissor()), url_for("ficha", id=id), embutido=True)


@app.get("/internacoes/<int:id>/impressos.docx")
def baixar_impressos(id):
    internacao, itens, doc = _impresso(id)
    _anotar_impressao(internacao, itens)
    return _baixar(doc)


# ------------------------------------------------------- acolhimento social
# Ficha, relatório livre, classificação de risco e parecer da assistente social (servico_social.py). Sigiloso: só o
# Serviço Social e o administrador abrem; os outros veem na ficha se foi feito (e a folha-resumo nos impressos).
def _so_servico_social(id):
    """Quem não é do Serviço Social (nem administrador) volta para a ficha com o aviso, sem ver nada do conteúdo. Quem só tem a permissão de
    ler os sigilosos lê o acolhimento finalizado, mas não escreve."""
    flash("Você lê o acolhimento social depois de finalizado, mas só a assistente social e o administrador o escrevem." if _pode_ler_social()
          else "O acolhimento social é sigiloso: só a assistente social e o administrador abrem.")
    return redirect(url_for("ficha", id=id))


def _tela_relatorio(internacao, form, erros, status=200, rascunho=None):
    relatorio = internacao.relatorio_social
    acolhido, responsavel = servico_social.identificacao(internacao, relatorios.hoje_no_brasil())
    valores = servico_social.valores_do_formulario(form, servico_social.campos_para(internacao)) if form is not None \
        else servico_social.valores(internacao, relatorio, servico_social.campos_para(internacao))
    anterior = servico_social.anterior(internacao) if relatorio is None and form is None else None      # readmissão: de onde vieram as respostas
    return render_template("servico_social_form.html", i=internacao, secoes=servico_social.secoes_para(internacao), visual=servico_social.VISUAL, v=valores, erros=erros,
                           relatorio=relatorio, acolhido=acolhido, responsavel=responsavel, anterior=anterior,
                           rascunho=rascunhos.da_tela(g.usuario, "acolhimento", internacao=internacao, rascunho=rascunho, form=None if rascunho else form),
                           alteracao=versoes.ultima_alteracao(internacao, versoes.SOCIAL)), status


@app.route("/internacoes/<int:id>/relatorio-social", methods=["GET", "POST"])
def relatorio_social(id):
    internacao = _buscar(Internacao, id)
    if not _pode_servico_social():
        finalizado = internacao.relatorio_social is not None and internacao.relatorio_social.finalizado
        if request.method == "GET" and finalizado and _pode_ler_social():       # só leitura: abre o documento finalizado
            return redirect(_para_impressao(id, "relatorio-social"))
        return _so_servico_social(id)
    relatorio = internacao.relatorio_social
    finalizado = relatorio is not None and relatorio.finalizado
    if request.method == "POST":
        acao = request.form.get("acao")
        if finalizado and acao == "finalizar":
            acao = "salvar"                                     # já finalizado: o que existe é alterar
        if (acao == "finalizar" or finalizado) and cadastros_.registro_pendente(g.get("usuario")):       # finalizar e alterar levam o CRESS: sem ele, não
            return _tela_relatorio(internacao, request.form, {"_": cadastros_.MENSAGEM_SEM_CRESS}, 400)
        antes = versoes.quantas(internacao, versoes.SOCIAL)
        _, erros = servicos.salvar_relatorio_social(internacao, request.form, _nome_do_usuario(), finalizar=acao == "finalizar",
                                                    assinatura=cadastros_.assinatura_do_usuario(g.get("usuario")))
        if erros:
            return _tela_relatorio(internacao, request.form, erros, 400)
        rascunhos.concluir(g.usuario, request.form.get("rascunho"), "acolhimento", id)
        if finalizado:
            if versoes.quantas(internacao, versoes.SOCIAL) > antes:
                auditoria.registrar("acolhimento.alterar", "internacao", id, internacao.pessoa_id, versoes.descricao_da_ultima(internacao, versoes.SOCIAL))
                flash("Alterações salvas.")
            else:
                flash("Nada foi alterado.")
            if acao == "imprimir":
                return redirect(_para_impressao(id, "relatorio-social", imprimir=True))
            return redirect(url_for("ficha", id=id) + "#acolhimento")
        auditoria.registrar("acolhimento.finalizar" if acao == "finalizar" else "acolhimento.salvar", "internacao", id, internacao.pessoa_id,
                            "a triagem foi marcada como rejeitada" if acao == "finalizar" and internacao.status == "rejeitado" else "")
        if acao == "finalizar":
            flash("Acolhimento social finalizado." + (f" {internacao.pessoa.nome} foi marcado como rejeitado na triagem."
                                                      if internacao.status == "rejeitado" else ""))
            return redirect(url_for("ficha", id=id) + "#acolhimento")
        if acao == "imprimir":
            return redirect(_para_impressao(id, "relatorio-social", imprimir=True))
        flash("Rascunho salvo.")
        return redirect(url_for("relatorio_social", id=id))
    rascunho = rascunhos.do_registro(g.usuario, "acolhimento", id)
    return _tela_relatorio(internacao, rascunhos.formulario(rascunho) if rascunho else None, {}, rascunho=rascunho)


# ------------------------------------------------------- relatório de alta
# O texto livre da assistente social quando a pessoa recebe baixa (relatorio_alta.py). Sigiloso, como o acolhimento social: escrevem a assistente social e o
# administrador; quem recebeu a permissão de ler os sigilosos lê depois de finalizado; os outros só veem na ficha se foi feito.
def _tela_alta(internacao, form, erros, status=200, rascunho=None):
    relatorio = internacao.relatorio_alta
    valores = {"texto": form.get("texto") or ""} if form is not None else relatorio_alta.valores(relatorio)
    return render_template("relatorio_alta_form.html", i=internacao, v=valores, erros=erros, relatorio=relatorio,
                           basicos=relatorio_alta.dados_basicos(internacao, relatorios.hoje_no_brasil()),
                           rascunho=rascunhos.da_tela(g.usuario, "alta", internacao=internacao, rascunho=rascunho, form=None if rascunho else form),
                           alteracao=versoes.ultima_alteracao(internacao, versoes.ALTA)), status


@app.route("/internacoes/<int:id>/relatorio-de-alta", methods=["GET", "POST"])
def relatorio_de_alta(id):
    internacao = _buscar(Internacao, id)
    if internacao.status != "inativo":
        flash("O relatório de alta é de quem já recebeu baixa.")
        return redirect(url_for("ficha", id=id))
    if not _pode_servico_social():
        finalizado = internacao.relatorio_alta is not None and internacao.relatorio_alta.finalizado
        if request.method == "GET" and finalizado and _pode_ler_social():       # só leitura: abre o documento finalizado
            return redirect(_para_impressao(id, "relatorio-alta"))
        flash("Você lê o relatório de alta depois de finalizado, mas só a assistente social e o administrador o escrevem." if _pode_ler_social()
              else "O relatório de alta é sigiloso: só a assistente social e o administrador abrem.")
        return redirect(url_for("ficha", id=id))
    relatorio = internacao.relatorio_alta
    finalizado = relatorio is not None and relatorio.finalizado
    if request.method == "POST":
        acao = request.form.get("acao")
        if finalizado and acao == "finalizar":
            acao = "salvar"                                     # já finalizado: o que existe é alterar
        if (acao == "finalizar" or finalizado) and cadastros_.registro_pendente(g.get("usuario")):       # finalizar e alterar levam o CRESS: sem ele, não
            return _tela_alta(internacao, request.form, {"_": cadastros_.MENSAGEM_SEM_CRESS}, 400)
        antes = versoes.quantas(internacao, versoes.ALTA)
        _, erros = servicos.salvar_relatorio_alta(internacao, request.form, _nome_do_usuario(), finalizar=acao == "finalizar",
                                                  assinatura=cadastros_.assinatura_do_usuario(g.get("usuario")))
        if erros:
            return _tela_alta(internacao, request.form, erros, 400)
        rascunhos.concluir(g.usuario, request.form.get("rascunho"), "alta", id)
        if finalizado:
            if versoes.quantas(internacao, versoes.ALTA) > antes:
                auditoria.registrar("alta.alterar", "internacao", id, internacao.pessoa_id, versoes.descricao_da_ultima(internacao, versoes.ALTA))
                flash("Alterações salvas.")
            else:
                flash("Nada foi alterado.")
            if acao == "imprimir":
                return redirect(_para_impressao(id, "relatorio-alta", imprimir=True))
            return redirect(url_for("ficha", id=id) + "#alta")
        auditoria.registrar("alta.finalizar" if acao == "finalizar" else "alta.salvar", "internacao", id, internacao.pessoa_id)
        if acao == "finalizar":
            flash("Relatório de alta finalizado.")
            return redirect(url_for("ficha", id=id) + "#alta")
        if acao == "imprimir":
            return redirect(_para_impressao(id, "relatorio-alta", imprimir=True))
        flash("Rascunho salvo.")
        return redirect(url_for("relatorio_de_alta", id=id))
    rascunho = rascunhos.do_registro(g.usuario, "alta", id)
    return _tela_alta(internacao, rascunhos.formulario(rascunho) if rascunho else None, {}, rascunho=rascunho)


@app.get("/internacoes/<int:id>/rejeicao")
def relatorio_de_rejeicao(id):
    """O relatório de rejeição virou o parecer do acolhimento social: o endereço antigo continua levando para lá."""
    return redirect(url_for("relatorio_social", id=id))


# ------------------------------------------------------- ficha de saúde
# A anamnese, os registros de enfermagem e a evolução multiprofissional (ficha_saude.py), só depois que a pessoa foi internada. Escreve a
# enfermagem (a enfermeira, com COREN válido, que também assina; o administrador só prepara o rascunho da anamnese) e, na evolução, cada
# profissional da equipe na sua categoria. Lê quem escreve e quem recebeu a permissão de ler os relatórios sigilosos.
def _internado(id):
    """(internação, None) se a pessoa já foi internada; senão, (None, o redirecionamento para a ficha, com o aviso)."""
    internacao = _buscar(Internacao, id)
    if internacao.e_triagem:
        flash("A ficha de saúde abre depois que a pessoa é internada.")
        return None, redirect(url_for("ficha", id=id))
    return internacao, None


def _sem_acesso_a_saude(id):
    flash("A ficha de saúde é sigilosa: só a enfermeira, o administrador e quem recebeu a permissão de ler os relatórios sigilosos abrem.")
    return redirect(url_for("ficha", id=id))


def _abas_da_saude(internacao, atual):
    return {"atual": atual, "registros": len(internacao.registros_enfermagem), "evolucoes": len(internacao.evolucoes_saude)}


def _tela_saude(internacao, form, erros, status=200, rascunho=None):
    ficha = internacao.ficha_saude
    valores = ficha_saude.valores_do_formulario(form) if form is not None else ficha_saude.valores(internacao, ficha)
    return render_template("saude_form.html", i=internacao, secoes=ficha_saude.SECOES, visual=ficha_saude.VISUAL, v=valores, erros=erros, ficha=ficha,
                           rascunho=rascunhos.da_tela(g.usuario, "saude", internacao=internacao, rascunho=rascunho, form=None if rascunho else form),
                           abas=_abas_da_saude(internacao, "anamnese"), alteracao=versoes.ultima_alteracao(internacao, versoes.SAUDE)), status


@app.route("/internacoes/<int:id>/saude", methods=["GET", "POST"], endpoint="ficha_saude")
def saude_anamnese(id):
    internacao, desvio = _internado(id)
    if desvio:
        return desvio
    if not _pode_ler_saude():
        return _sem_acesso_a_saude(id)
    ficha = internacao.ficha_saude
    finalizada = ficha is not None and ficha.finalizado
    if finalizada and request.method == "GET" and not _pode_assinar_saude():     # finalizada: só a enfermeira a abre para alterar; os outros abrem o documento
        return redirect(_para_impressao(id, "multiprofissional"))
    if not _pode_escrever_saude():                           # só leitura (a permissão de ler os sigilosos): lê depois de finalizada
        flash("Você lê a ficha de saúde, mas só a enfermeira a escreve." if request.method == "POST"
              else "A ficha de saúde ainda não foi finalizada: você a lê depois que a enfermeira finalizar.")
        return redirect(url_for("ficha", id=id))
    if request.method == "POST":
        acao = request.form.get("acao")
        if finalizada and not _pode_assinar_saude():
            flash("Só a enfermeira altera a ficha de saúde já finalizada.")
            return redirect(url_for("ficha", id=id) + "#saude")
        if finalizada and acao == "finalizar":
            acao = "salvar"                                     # já finalizada: o que existe é alterar
        if acao == "finalizar" and not _pode_assinar_saude():     # finalizar assina com o COREN: sem ele (ou sem ser a enfermeira), não
            return _tela_saude(internacao, request.form, {"_": cadastros_.MENSAGEM_SEM_COREN}, 400)
        antes = versoes.quantas(internacao, versoes.SAUDE)
        _, erros = servicos.salvar_ficha_saude(internacao, request.form, _nome_do_usuario(), finalizar=acao == "finalizar",
                                               assinatura=cadastros_.assinatura_do_usuario(g.get("usuario")))
        if erros:
            return _tela_saude(internacao, request.form, erros, 400)
        rascunhos.concluir(g.usuario, request.form.get("rascunho"), "saude", id)
        if finalizada:
            if versoes.quantas(internacao, versoes.SAUDE) > antes:
                auditoria.registrar("saude.alterar", "internacao", id, internacao.pessoa_id, versoes.descricao_da_ultima(internacao, versoes.SAUDE))
                flash("Alterações salvas.")
            else:
                flash("Nada foi alterado.")
            if acao == "imprimir":
                return redirect(_para_impressao(id, "multiprofissional", imprimir=True))
            return redirect(url_for("ficha", id=id) + "#saude")
        auditoria.registrar("saude.finalizar" if acao == "finalizar" else "saude.salvar", "internacao", id, internacao.pessoa_id)
        if acao == "finalizar":
            flash("Ficha de saúde finalizada.")
            return redirect(url_for("ficha", id=id) + "#saude")
        if acao == "imprimir":
            return redirect(_para_impressao(id, "multiprofissional", imprimir=True))
        flash("Rascunho salvo.")
        return redirect(url_for("ficha_saude", id=id))
    rascunho = rascunhos.do_registro(g.usuario, "saude", id)
    return _tela_saude(internacao, rascunhos.formulario(rascunho) if rascunho else None, {}, rascunho=rascunho)


# ------------------------------------------------------- histórico de versões (só o administrador)
def _historico_do_administrador(id, tipo):
    """(internação, None) para o administrador; para os outros, (None, o redirecionamento para a ficha, com o aviso)."""
    if tipo not in versoes.TIPOS:
        abort(404)
    internacao = _buscar(Internacao, id)
    if not _e_administrador():
        flash("O histórico de versões é do administrador.")
        return None, redirect(url_for("ficha", id=id))
    return internacao, None


@app.get("/internacoes/<int:id>/historico/<tipo>", endpoint="historico_do_relatorio")
def historico_de_versoes(id, tipo):
    internacao, desvio = _historico_do_administrador(id, tipo)
    if desvio:
        return desvio
    return render_template("historico_relatorio.html", i=internacao, tipo=tipo, titulo=versoes.TIPOS[tipo], itens=list(reversed(versoes.historico(internacao, tipo))))


@app.get("/internacoes/<int:id>/historico/<tipo>/<int:numero>", endpoint="ver_versao_do_relatorio")
def abrir_versao(id, tipo, numero):
    """O documento do relatório como estava naquela versão (só para ler e imprimir)."""
    internacao, desvio = _historico_do_administrador(id, tipo)
    if desvio:
        return desvio
    versao = versoes.versao(internacao, tipo, numero) or abort(404)
    hoje = relatorios.hoje_no_brasil()
    if tipo == versoes.SOCIAL:
        blocos = [documentos.Pagina(), *servico_social.blocos(internacao, versoes.como_relatorio(internacao.relatorio_social, versao), hoje)]
    elif tipo == versoes.ALTA:
        blocos = [documentos.Pagina(), *relatorio_alta.blocos(internacao, versoes.como_relatorio(internacao.relatorio_alta, versao), hoje)]
    else:
        ficha = versoes.como_relatorio(internacao.ficha_saude, versao)
        blocos = fichas.anamnese(internacao.pessoa.nome, ficha_saude.Conteudo(v=ficha_saude.valores(internacao, ficha), ficha=ficha))
    titulo = f"{versoes.TIPOS[tipo]} - versão {numero} - {internacao.pessoa.nome}"
    return _mostrar(documentos.Documento(nome_arquivo=titulo, titulo=titulo, blocos=blocos, fonte="Arial", tamanho=12, margem_lateral=720), "",
                    url_for("historico_do_relatorio", id=id, tipo=tipo))


def _tela_registros(internacao, aba, form=None, erros=None, status=200, categoria="", rascunho=None):
    """Registros de enfermagem ou evolução multiprofissional: lista (a mais nova em cima) e, para quem escreve, o formulário."""
    erros = erros or {}
    if aba == "enfermagem":
        itens = sorted(internacao.registros_enfermagem, key=lambda r: (r.quando, r.id), reverse=True)
        pode_escrever = _pode_assinar_saude()
        categorias = []
    else:
        categorias = [(chave, ficha_saude.CATEGORIAS_DE_EVOLUCAO[chave][0]) for chave in _categorias_de_evolucao()]
        itens = [e for e in sorted(internacao.evolucoes_saude, key=lambda e: (e.criado_em, e.id), reverse=True) if not categoria or e.categoria == categoria]
        pode_escrever = _pode_evoluir()
    agora = datetime.now().strftime("%Y-%m-%dT%H:%M")
    tipo = "enfermagem" if aba == "enfermagem" else "evolucao"
    return render_template("saude_registros.html", i=internacao, aba=aba, itens=itens, pode_escrever=pode_escrever,
                           d=form if form else ({"quando": agora} if aba == "enfermagem" else {}), erros=erros,
                           rascunho=rascunhos.da_tela(g.usuario, tipo, internacao=internacao, rascunho=rascunho, form=None if rascunho else form),
                           abas=_abas_da_saude(internacao, aba), categorias=categorias, categoria=categoria,
                           nomes_das_categorias={k: v[0] for k, v in ficha_saude.CATEGORIAS_DE_EVOLUCAO.items()}, finalizada=bool(internacao.ficha_saude and internacao.ficha_saude.finalizado)), status


def _categorias_de_evolucao():
    """As categorias em que quem está logado escreve na evolução: a da função dele na equipe (o administrador, sem função, escreve como
    'outros profissionais', e também nela se tiver uma função)."""
    funcionario = cadastros_.funcionario_do_usuario(g.get("usuario"))
    propria = ficha_saude.categoria_do(cadastros_.profissao_de(funcionario))
    return [propria] + (["outros"] if _e_administrador() and propria != "outros" else [])


@app.route("/internacoes/<int:id>/saude/enfermagem", methods=["GET", "POST"], endpoint="saude_enfermagem")
def saude_registros_de_enfermagem(id):
    internacao, desvio = _internado(id)
    if desvio:
        return desvio
    if not _pode_ler_saude():
        return _sem_acesso_a_saude(id)
    if request.method == "POST":
        if not _pode_assinar_saude():
            flash(cadastros_.MENSAGEM_SEM_COREN if _pode_escrever_saude() else "Só a enfermeira faz registros de enfermagem.")
            return redirect(url_for("saude_enfermagem", id=id))
        registro, erros = servicos.registrar_enfermagem(internacao, request.form, cadastros_.assinatura_do_usuario(g.get("usuario")))
        if erros:
            return _tela_registros(internacao, "enfermagem", request.form, erros, 400)
        rascunhos.concluir(g.usuario, request.form.get("rascunho"), "enfermagem", id)
        auditoria.registrar("saude.enfermagem", "internacao", id, internacao.pessoa_id)
        flash("Registro de enfermagem salvo.")
        return redirect(url_for("saude_enfermagem", id=id))
    rascunho = rascunhos.do_registro(g.usuario, "enfermagem", id) if _pode_assinar_saude() else None
    return _tela_registros(internacao, "enfermagem", rascunhos.formulario(rascunho) if rascunho else None, rascunho=rascunho)


@app.route("/internacoes/<int:id>/saude/evolucao", methods=["GET", "POST"], endpoint="saude_evolucao")
def saude_evolucao_multiprofissional(id):
    internacao, desvio = _internado(id)
    if desvio:
        return desvio
    if not (_pode_ler_saude() or _pode_evoluir()):           # quem escreve na evolução também a lê
        return _sem_acesso_a_saude(id)
    if request.method == "POST":
        if not _pode_evoluir():
            flash("Só quem tem função na equipe escreve na evolução multiprofissional. O administrador define a função em Cadastros > Funcionários.")
            return redirect(url_for("saude_evolucao", id=id))
        erro = servicos.registrar_evolucao(internacao, request.form.get("texto"), request.form.get("categoria"), _categorias_de_evolucao(),
                                           cadastros_.assinatura_do_usuario(g.get("usuario")))
        if erro:
            return _tela_registros(internacao, "evolucao", request.form, {"_": erro}, 400)
        rascunhos.concluir(g.usuario, request.form.get("rascunho"), "evolucao", id)
        auditoria.registrar("saude.evolucao", "internacao", id, internacao.pessoa_id, "categoria: " + request.form.get("categoria", ""))
        flash("Anotação registrada.")
        return redirect(url_for("saude_evolucao", id=id))
    categoria = request.args.get("categoria", "")
    rascunho = rascunhos.do_registro(g.usuario, "evolucao", id) if _pode_evoluir() else None
    return _tela_registros(internacao, "evolucao", rascunhos.formulario(rascunho) if rascunho else None,
                           categoria=categoria if categoria in ficha_saude.CATEGORIAS_DE_EVOLUCAO else "", rascunho=rascunho)


# ----------------------------------------------------------- rascunhos
# Salvamento automático (rascunhos.py, static/rascunho.js): a página manda uma cópia do que está sendo digitado, que só a própria pessoa vê.
@app.post("/rascunhos/salvar")
def salvar_rascunho():
    """A cópia automática. Não valida nem grava no prontuário: só guarda o rascunho (quem pode escrever naquela tela, e só para si)."""
    if (request.content_length or 0) > rascunhos.LIMITE_DO_ENVIO:
        return jsonify(ok=False, erros={"rascunho": "O formulário ficou grande demais para guardar como rascunho."}), 413
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(ok=False, erros={"rascunho": "Cópia inválida."}), 400
    try:
        resultado = rascunhos.salvar(g.usuario, dados.get("tipo"), dados.get("token"), dados.get("alvo"), dados.get("campos"))
    except rascunhos.ErroDeRascunho as erro:
        return jsonify(ok=False, erros={"rascunho": erro.texto}), erro.status
    return jsonify(ok=True, concluido=resultado["concluido"], quando=resultado["quando"].strftime("%H:%M"))


@app.get("/rascunhos")
def lista_rascunhos():
    return render_template("rascunhos.html", itens=rascunhos.listar(g.usuario), dias=rascunhos.DIAS_DE_VALIDADE)


@app.post("/rascunhos/<token>/descartar")
def descartar_rascunho(token):
    rascunho = rascunhos.descartar(g.usuario, token)
    if rascunho is None:
        flash("Esse rascunho já não existe.")
        return redirect(url_for("lista_rascunhos"))
    internacao = db.session.get(Internacao, rascunho.internacao_id) if rascunho.internacao_id else None
    auditoria.registrar("rascunho.descartar", "internacao" if internacao else "", rascunho.internacao_id, internacao.pessoa_id if internacao else None,
                        rascunhos.TIPOS[rascunho.tipo].rotulo)
    flash("Rascunho descartado.")
    if request.form.get("de") == "tela":              # do aviso da própria tela: volta a ela, já sem o rascunho
        return redirect(rascunhos.endereco(rascunho.tipo, rascunho.internacao_id) or url_for("lista_rascunhos"))
    return redirect(url_for("lista_rascunhos"))


# ----------------------------------------------------------- excluir registros
# Quem não é administrador só "exclui": o registro some das telas e continua no banco. O administrador vê o que foi
# excluído na lixeira (Cadastros), restaura ou apaga de vez, e também pode apagar de vez direto da ficha (exclusao.py).
def _nome_do_usuario():
    return g.usuario.nome if g.get("usuario") else ""


# ============================================================ documentos escaneados (anexos.py)
def _pode_ver_area_do_anexo(area):
    """Quem vê os documentos escaneados de cada área: o sigilo da área manda. Serviço Social: quem lê o Serviço Social; Saúde: quem lê a saúde; Financeiro: quem
    tem a permissão do financeiro; geral (sem área): quem tem `documentos`. O administrador vê tudo."""
    if _e_administrador():
        return True
    return {"": permissoes.pode("documentos"), "social": _pode_ler_social(), "saude": _pode_ler_saude(), "financeiro": permissoes.pode("financeiro")}.get(area, False)


def _pode_anexar_na_area(area):
    """Anexar pede a permissão `anexar` (conferida na rota); numa área com sigilo, também é preciso poder ver a área (senão a pessoa guardaria o que não consegue abrir)."""
    return area == "" or _pode_ver_area_do_anexo(area)


def _anexos_visiveis(internacao):
    """Os anexos do registro que quem pede pode ver: os removidos só o administrador, e cada um só se ele vê a área do documento."""
    return [a for a in anexos.do_registro(internacao, com_removidos=_e_administrador()) if _pode_ver_area_do_anexo(a.area)]


def _de_volta_aos_anexos(id):
    """Depois de mexer num documento escaneado, a ficha volta ao cartão "Documentos escaneados" daquela passagem."""
    return redirect(url_for("ficha", id=id, _anchor="escaneados"))


@app.post("/internacoes/<int:id>/anexos")
def enviar_anexo(id):
    """Anexa o PDF do documento físico assinado e escaneado à ficha, vinculado a uma área (ou geral)."""
    internacao = _buscar(Internacao, id)
    area = anexos.limpar_area(request.form.get("area"))
    if not _pode_anexar_na_area(area):
        flash(f"Você não tem acesso à área {anexos.AREAS[area]}: escolha outra área.")
        return _de_volta_aos_anexos(id)
    try:
        anexo = anexos.guardar(internacao, request.files.get("arquivo"), request.form.get("titulo"), _nome_do_usuario(), area)
    except anexos.ErroDeAnexo as erro:
        flash(str(erro))
        return _de_volta_aos_anexos(id)
    auditoria.registrar("anexo.enviar", "internacao", id, internacao.pessoa_id, f"anexo nº {anexo.id}, {anexos.tamanho_legivel(anexo.tamanho)}, área {anexos.AREAS[anexo.area]}")
    flash("Documento anexado.")
    return _de_volta_aos_anexos(id)


def _servir_anexo(id, anexo_id, baixar):
    internacao = _buscar(Internacao, id)
    anexo = anexos.achar(internacao, anexo_id, com_removidos=_e_administrador())          # o removido só o administrador abre
    if anexo is None:
        abort(404)
    if not _pode_ver_area_do_anexo(anexo.area):                                            # o sigilo da área do documento (Serviço Social, Saúde, Financeiro)
        abort(403)
    try:
        arquivo = anexos.caminho(anexo)
    except anexos.ErroDeAnexo:
        abort(404)
    if not arquivo.is_file():
        app.logger.error("O arquivo do anexo %s (registro %s) não está no disco", anexo.id, id)
        abort(404)
    return send_file(arquivo, mimetype="application/pdf", as_attachment=baixar, download_name=anexos.nome_para_baixar(anexo), conditional=True)


@app.get("/internacoes/<int:id>/anexos/<int:anexo_id>")
def ver_anexo(id, anexo_id):
    """Abre o PDF no leitor do navegador (em outra aba)."""
    return _servir_anexo(id, anexo_id, baixar=False)


@app.get("/internacoes/<int:id>/anexos/<int:anexo_id>/baixar")
def baixar_anexo(id, anexo_id):
    return _servir_anexo(id, anexo_id, baixar=True)


def _anexo_do_registro(id, anexo_id):
    internacao = _buscar(Internacao, id)
    anexo = anexos.achar(internacao, anexo_id, com_removidos=True) or abort(404)
    return internacao, anexo


@app.post("/internacoes/<int:id>/anexos/<int:anexo_id>/remover")
def remover_anexo(id, anexo_id):
    """Esconde o documento da ficha (o arquivo continua guardado; só o administrador restaura ou apaga de vez)."""
    internacao, anexo = _anexo_do_registro(id, anexo_id)
    if not _pode_ver_area_do_anexo(anexo.area):                    # quem não vê o documento também não o remove
        abort(403)
    if anexo.excluido_em is None:
        anexos.remover(anexo, _nome_do_usuario())
        auditoria.registrar("anexo.remover", "internacao", id, internacao.pessoa_id, f"anexo nº {anexo.id}")
        flash("Documento removido da ficha. O administrador ainda pode restaurá-lo.")
    return _de_volta_aos_anexos(id)


@app.post("/internacoes/<int:id>/anexos/<int:anexo_id>/area")
def mudar_area_do_anexo(id, anexo_id):
    """Vincula o documento a outra área (Saúde, Financeiro, Serviço Social) ou o deixa sem área. Quem muda precisa ver a área de onde ele sai e a para onde vai."""
    internacao, anexo = _anexo_do_registro(id, anexo_id)
    nova = anexos.limpar_area(request.form.get("area"))
    if anexo.excluido_em is not None or not _pode_ver_area_do_anexo(anexo.area) or not _pode_anexar_na_area(nova):
        abort(403)
    if nova != anexo.area:
        antiga = anexo.area
        anexos.mudar_area(anexo, nova)
        auditoria.registrar("anexo.area", "internacao", id, internacao.pessoa_id, f"anexo nº {anexo.id}, de {anexos.AREAS[antiga]} para {anexos.AREAS[nova]}")
        flash(f"Documento vinculado à área {anexos.AREAS[nova]}.")
    return _de_volta_aos_anexos(id)


@app.post("/internacoes/<int:id>/anexos/<int:anexo_id>/restaurar")
def restaurar_anexo(id, anexo_id):
    internacao, anexo = _anexo_do_registro(id, anexo_id)
    if anexo.excluido_em is not None:
        anexos.restaurar(anexo)
        auditoria.registrar("anexo.restaurar", "internacao", id, internacao.pessoa_id, f"anexo nº {anexo.id}")
        flash("Documento restaurado.")
    return redirect(url_for("ficha", id=id, _anchor="escaneados"))


@app.post("/internacoes/<int:id>/anexos/<int:anexo_id>/apagar")
def apagar_anexo(id, anexo_id):
    """Apaga o documento do disco e do banco. Não tem volta (só o administrador)."""
    internacao, anexo = _anexo_do_registro(id, anexo_id)
    numero = anexo.id
    anexos.apagar(anexo)
    auditoria.registrar("anexo.apagar", "internacao", id, internacao.pessoa_id, f"anexo nº {numero}")
    flash("Documento apagado de vez.")
    return redirect(url_for("ficha", id=id, _anchor="escaneados"))


@app.post("/internacoes/<int:id>/excluir")
def excluir_registro(id):
    internacao = _buscar(Internacao, id)
    nome, volta, pessoa_id = internacao.pessoa.nome, "lista_triagens" if internacao.e_triagem else "lista_internos", internacao.pessoa_id
    motivo = dinheiro.impede_excluir(internacao)
    if motivo:
        flash(motivo)
        return redirect(url_for("ficha", id=id))
    if request.form.get("acao") == "apagar":
        if not _e_administrador():
            flash("Só o administrador pode apagar um registro do banco.")
            return redirect(url_for("ficha", id=id))
        with exclusao.vendo_tudo():
            exclusao.apagar(internacao)
        auditoria.registrar("registro.apagar", "internacao", id, pessoa_id, "apagado direto da ficha")
        flash(f"Registro de {nome} apagado do banco.")
    else:
        exclusao.excluir(internacao, _nome_do_usuario())
        auditoria.registrar("registro.excluir", "internacao", id, pessoa_id)
        flash(f"Registro de {nome} excluído.")
    return redirect(url_for(volta))


@app.get("/cadastros/lixeira")
def lixeira():
    if not _e_administrador():
        flash("Só o administrador vê a lixeira.")
        return redirect(url_for("home"))
    with exclusao.vendo_tudo():
        return render_template("lixeira.html", registros=exclusao.excluidos())


def _registro_excluido(id):
    """O registro que está na lixeira, ou volta para a lixeira com aviso (só o administrador mexe nela)."""
    if not _e_administrador():
        flash("Só o administrador restaura ou apaga registros da lixeira.")
        return None
    with exclusao.vendo_tudo():
        return db.session.get(Internacao, id) or abort(404)


@app.post("/internacoes/<int:id>/restaurar")
def restaurar_registro(id):
    if (internacao := _registro_excluido(id)) is None:
        return redirect(url_for("home"))
    with exclusao.vendo_tudo():
        nome, pessoa_id = internacao.pessoa.nome, internacao.pessoa_id
        exclusao.restaurar(internacao)
    auditoria.registrar("registro.restaurar", "internacao", id, pessoa_id)
    flash(f"Registro de {nome} restaurado.")
    return redirect(url_for("lixeira"))


@app.post("/internacoes/<int:id>/apagar")
def apagar_registro(id):
    if (internacao := _registro_excluido(id)) is None:
        return redirect(url_for("home"))
    with exclusao.vendo_tudo():
        nome, pessoa_id = internacao.pessoa.nome, internacao.pessoa_id
        exclusao.apagar(internacao)
    auditoria.registrar("registro.apagar", "internacao", id, pessoa_id, "apagado da lixeira")
    flash(f"Registro de {nome} apagado do banco.")
    return redirect(url_for("lixeira"))


# ================================================================ relatórios
# Uma tela só, como a aba Imprimir da ficha: a caixa à esquerda escolhe os relatórios (e as opções deles) e o preview das folhas fica ao lado (static/impressao.js monta os endereços
# a cada escolha). Quem manda é o endereço: ?itens=anual,contribuicoes,ativos-caps-ad (sem ?itens= vale o primeiro da lista) escolhe os relatórios; as opções são ?nomes=completos
# (anonimização desligada), ?colunas=caps-ad,prefeitura (convênios como colunas do relatório do ano), ?mes=2026-08 (meses detalhados), ?camposmes= e ?campos= (informações das tabelas de
# gente: internações do mês e internos ativos), ?ativosmes=2026-08 e ?camposativosmes= (os meses e as informações do relatório de internos ativos por mês; sem ?ativosmes= vale o mês de hoje),
# ?ano= (o das contribuições) e ?emissor= (quem assina).
PARAMETROS_DOS_RELATORIOS = ("nomes", "colunas", "mes", "campos", "camposmes", "ativosmes", "camposativosmes", "ano", "emissor")


def _relatorios_disponiveis(hoje):
    """Os relatórios que esta pessoa pode pedir, na ordem de impressão: [{"chave", "rotulo", "nota", "tipo"}]. O de contribuições é dado financeiro: só de quem lança as parcelas."""
    itens = []
    if permissoes.pode("relatorios"):
        itens.append({"chave": "anual", "rotulo": f"Passaram pela casa em {hoje.year}", "nota": "todos os convênios", "tipo": ""})
        itens.append({"chave": relatorios.CHAVE_POR_MES, "rotulo": "Internos ativos por mês", "nota": "quem estava internado em cada mês", "tipo": ""})
    if permissoes.pode("financeiro"):
        itens.append({"chave": "contribuicoes", "rotulo": "Contribuições recebidas", "nota": "relatório total do ano", "tipo": ""})
    if permissoes.pode("relatorios"):
        for b in relatorios.painel():
            n = len(b["itens"])
            itens.append({"chave": f"ativos-{b['slug']}", "rotulo": f"Internos ativos – {b['nome']}", "nota": f"{n} interno{'' if n == 1 else 's'} ativo{'' if n == 1 else 's'}", "tipo": b["tipo"]})
    return itens


def _chaves_dos_relatorios(disponiveis, sempre=False):
    """?itens=a,b -> só os que existem e que esta pessoa pode ver, na ordem da lista. Sem ?itens= vale o primeiro; `sempre`: sem nenhum válido também (o preview e o Word nunca saem vazios)."""
    texto = request.args.get("itens")
    if texto is None:
        escolha = [disponiveis[0]["chave"]] if disponiveis else []
    else:
        pedidos = {p.strip() for p in texto.split(",")}
        escolha = [i["chave"] for i in disponiveis if i["chave"] in pedidos]
    return escolha or ([disponiveis[0]["chave"]] if sempre and disponiveis else [])


def _ano_das_contribuicoes(hoje):
    """O ano do relatório de contribuições (?ano=): de 2000 até o ano de hoje; fora disso (ou sem pedir) vale o ano de hoje."""
    ano = request.args.get("ano", type=int)
    return ano if ano and 2000 <= ano <= hoje.year else hoje.year


def _colunas_do_relatorio_anual(hoje):
    """Os convênios pedidos em ?colunas=caps-ad,prefeitura (só os que existem, na ordem do cadastro) e todos os que
    podem ser pedidos. Um convênio novo cadastrado aparece aqui sozinho."""
    disponiveis = relatorios.colunas_disponiveis(hoje)
    pedidos = set(request.args.get("colunas", "").split(","))
    return [c for c in disponiveis if c.slug in pedidos], disponiveis


def _documento_dos_relatorios(hoje, chaves):
    """Os relatórios escolhidos num documento só (um depois do outro, cada um em página nova), com as opções do endereço: (Documento, avisos só da tela)."""
    emissor, anonimo = _emissor()[0], _anonimo()
    documentos_, avisos = [], []
    for chave in chaves:
        if chave == "anual":
            meses = relatorios.ler_meses(request.args.getlist("mes"), hoje)
            documentos_.append(relatorios.documento_anual(hoje, _colunas_do_relatorio_anual(hoje)[0], emissor, meses, anonimo, relatorios.ler_informacoes(request.args.getlist("camposmes"))))
            avisos.append(relatorios.aviso_do_resumo(relatorios.resumo_anual(hoje)))
        elif chave == relatorios.CHAVE_POR_MES:
            meses = relatorios.ler_meses_dos_ativos(request.args.getlist("ativosmes"), hoje)
            documentos_.append(relatorios.documento_ativos_por_mes(hoje, meses, emissor, anonimo, relatorios.ler_informacoes(request.args.getlist("camposativosmes"))))
            avisos.append(relatorios.aviso_dos_ativos_por_mes(meses, hoje))
        elif chave == "contribuicoes":
            ano = _ano_das_contribuicoes(hoje)
            documentos_.append(contribuicoes.documento_do_ano(ano, hoje, emissor, anonimo))
            avisos.append(contribuicoes.aviso_do_ano(contribuicoes.resumo_do_ano(ano, hoje, anonimo)))
        else:
            documentos_.append(relatorios.documento_convenio(chave[len("ativos-"):], hoje, emissor, anonimo, _informacoes_pedidas()))
    return relatorios.reunir(documentos_, hoje), [a for a in avisos if a]


def _escolhas_dos_relatorios(**mais):
    """As opções do endereço (nomes, colunas, meses, informações, ano, emissor) para repetir em outro endereço, mais o que vier em `mais`."""
    escolhas = {k: v for k, v in request.args.to_dict(flat=False).items() if k in PARAMETROS_DOS_RELATORIOS}
    escolhas.update({k: v for k, v in mais.items() if v is not None})
    return escolhas


@app.get("/relatorios")
def pagina_relatorios():
    hoje = relatorios.hoje_no_brasil()
    disponiveis = _relatorios_disponiveis(hoje)
    marcados = _chaves_dos_relatorios(disponiveis)
    escolhidas, colunas = _colunas_do_relatorio_anual(hoje)
    meses = relatorios.ler_meses(request.args.getlist("mes"), hoje)
    ativas = {c.slug for c in escolhidas}
    pedidas_ativos, pedidas_mes = _informacoes_pedidas(), relatorios.ler_informacoes(request.args.getlist("camposmes"))
    marcadas_ativos = list(relatorios.PADRAO_DOS_ATIVOS) if pedidas_ativos is None else pedidas_ativos
    marcadas_mes = list(relatorios.PADRAO_DO_MES) if pedidas_mes is None else pedidas_mes
    meses_por_mes = relatorios.ler_meses_dos_ativos(request.args.getlist("ativosmes"), hoje)
    pedidas_por_mes = relatorios.ler_informacoes(request.args.getlist("camposativosmes"))
    marcadas_por_mes = list(relatorios.PADRAO_DOS_ATIVOS_POR_MES) if pedidas_por_mes is None else pedidas_por_mes
    funcionarios = [f for f in cadastros_.funcionarios() if f.ativo]
    financeiro = permissoes.pode("financeiro")
    return render_template(
        "relatorios.html", hoje=hoje, itens=disponiveis, marcados=marcados, anonimo=_anonimo(),
        tem_anual=any(i["chave"] == "anual" for i in disponiveis), chaves_ativos=[i["chave"] for i in disponiveis if i["chave"].startswith("ativos-")],
        mostrar_ativos=any(c.startswith("ativos-") for c in marcados),
        colunas=[{"slug": c.slug, "nome": c.nome_tela, "tipo": c.cor, "marcada": c.slug in ativas} for c in colunas],
        anos_do_detalhe=relatorios.meses_disponiveis(hoje, set(meses)),
        grupos_ativos=relatorios.grupos_de_informacoes(set(marcadas_ativos)), padrao_ativos=",".join(relatorios.PADRAO_DOS_ATIVOS),
        grupos_mes=relatorios.grupos_de_informacoes(set(marcadas_mes)), padrao_mes=",".join(relatorios.PADRAO_DO_MES),
        tem_por_mes=any(i["chave"] == relatorios.CHAVE_POR_MES for i in disponiveis), chave_por_mes=relatorios.CHAVE_POR_MES, anos_por_mes=relatorios.meses_com_ativos(hoje, set(meses_por_mes)),
        mes_padrao_por_mes=f"{hoje.year}-{hoje.month:02d}",
        grupos_por_mes=relatorios.grupos_de_informacoes(set(marcadas_por_mes)), padrao_por_mes=",".join(relatorios.PADRAO_DOS_ATIVOS_POR_MES),
        emissores=[(f.id, cadastros_.rotulo_do_emissor(f), cadastros_.sem_registro(f)) for f in funcionarios] if len(funcionarios) > 1 else [], emissor_escolhido=_emissor()[1],
        ano_das_contribuicoes=_ano_das_contribuicoes(hoje), anos_das_contribuicoes=contribuicoes.anos_disponiveis(hoje) if financeiro else [],
        imprimir_ao_abrir=bool(request.args.get("imprimir")) and bool(marcados))


@app.get("/relatorios/folhas")
def ver_relatorios():
    """As folhas dos relatórios escolhidos, que o preview da página de Relatórios carrega (?embutido=1; ?imprimir=1 faz a página mandar imprimir ao abrir). Quem chega sem ?embutido=1
    (um endereço antigo) vai para a página de Relatórios, com o mesmo que estava escolhido."""
    hoje = relatorios.hoje_no_brasil()
    chaves = _chaves_dos_relatorios(_relatorios_disponiveis(hoje), sempre=True)
    if not request.args.get("embutido"):
        return redirect(url_for("pagina_relatorios", itens=",".join(chaves), imprimir=1 if request.args.get("imprimir") else None, **_escolhas_dos_relatorios()))
    doc, avisos = _documento_dos_relatorios(hoje, chaves)
    return _mostrar(doc, url_for("baixar_relatorios", itens=",".join(chaves), **_escolhas_dos_relatorios()), url_for("pagina_relatorios"), avisos=avisos, embutido=True)


@app.get("/relatorios/baixar.docx")
def baixar_relatorios():
    hoje = relatorios.hoje_no_brasil()
    return _baixar(_documento_dos_relatorios(hoje, _chaves_dos_relatorios(_relatorios_disponiveis(hoje), sempre=True))[0])


# Os endereços de cada relatório, de antes da tela única: levam para ela (a página, ou o download), com o mesmo relatório escolhido.
def _para_relatorios(endpoint, chave, **mais):
    escolhas = {k: v for k, v in request.args.to_dict(flat=False).items() if k in PARAMETROS_DOS_RELATORIOS or k == "imprimir"}
    if "campos" in escolhas and chave == "anual":                    # no relatório do ano, ?campos= era o das internações do mês
        escolhas["camposmes"] = escolhas.pop("campos")
    return redirect(url_for(endpoint, itens=chave, **escolhas, **mais))


@app.get("/relatorios/internos-ativos/<slug>")
def ver_relatorio(slug):
    if relatorios.convenio_do_relatorio(slug) is None:
        abort(404)
    return _para_relatorios("pagina_relatorios", f"ativos-{slug}")


@app.get("/relatorios/internos-ativos/<slug>.docx")
def baixar_relatorio(slug):
    if relatorios.convenio_do_relatorio(slug) is None:
        abort(404)
    return _para_relatorios("baixar_relatorios", f"ativos-{slug}")


@app.get("/relatorios/passaram-pela-casa")
def ver_relatorio_anual():
    return _para_relatorios("pagina_relatorios", "anual")


@app.get("/relatorios/passaram-pela-casa.docx")
def baixar_relatorio_anual():
    return _para_relatorios("baixar_relatorios", "anual")


@app.get("/relatorios/contribuicoes/<int:ano>")
def ver_relatorio_contribuicoes(ano):
    return _para_relatorios("pagina_relatorios", "contribuicoes", ano=ano)


@app.get("/relatorios/contribuicoes/<int:ano>.docx")
def baixar_relatorio_contribuicoes(ano):
    return _para_relatorios("baixar_relatorios", "contribuicoes", ano=ano)


# ================================================================= cadastros
@app.get("/cadastros")
def cadastros():
    return redirect(url_for("lista_convenios"))


@app.get("/cadastros/convenios")
def lista_convenios():
    ativos = {nome: n for nome, n in db.session.execute(
        db.select(Internacao.convenio, db.func.count()).filter(Internacao.status == "ativo").group_by(Internacao.convenio))}
    por_categoria = {v["categoria"]: v for v in gerar_vagas()}      # vagas e internos ativos de cada faixa do Particular
    faixas = [{"categoria": categoria, "valor": valor, **{k: por_categoria[categoria][k] for k in ("tipo", "limite", "ocupadas")}}
              for categoria, valor in faixas_do_particular()]
    return render_template("cadastro_convenios.html", convenios=cadastros_.convenios(), internos_ativos=ativos, faixas=faixas)


def _convenio_editavel(id):
    convenio = _buscar(Convenio, id)
    if not convenio.gratuito:       # o Particular é definido pelo valor da contribuição: não tem o que editar
        abort(404)
    return convenio


@app.route("/cadastros/convenios/novo", methods=["GET", "POST"])
def novo_convenio():
    if request.method == "POST":
        convenio, erros = cadastros_.salvar_convenio(request.form)
        if not erros:
            auditoria.registrar("convenio.criar", "convenio", convenio.id, detalhe=convenio.nome_tela)
            flash(f"Convênio {convenio.nome_tela} cadastrado. Ele já aparece nos formulários, nas vagas e nos relatórios.")
            return redirect(url_for("lista_convenios"))
        return render_template("cadastro_convenio_form.html", d=request.form, erros=erros, convenio=None,
                               cores=catalogo.CORES), 400
    return render_template("cadastro_convenio_form.html", d={"cor": cadastros_.cor_automatica(), "vagas": ""},
                           erros={}, convenio=None, cores=catalogo.CORES)


@app.route("/cadastros/convenios/<int:id>/editar", methods=["GET", "POST"])
def editar_convenio(id):
    convenio = _convenio_editavel(id)
    if request.method == "POST":
        _, erros = cadastros_.salvar_convenio(request.form, convenio)
        if not erros:
            auditoria.registrar("convenio.editar", "convenio", convenio.id, detalhe=convenio.nome_tela)
            flash(f"Convênio {convenio.nome_tela} atualizado.")
            return redirect(url_for("lista_convenios"))
        return render_template("cadastro_convenio_form.html", d=request.form, erros=erros, convenio=convenio,
                               cores=catalogo.CORES), 400
    dados = {"nome_tela": convenio.nome_tela, "vagas": "" if convenio.vagas is None else convenio.vagas,
             "cor": convenio.cor, "ativo": "1" if convenio.ativo else ""}
    return render_template("cadastro_convenio_form.html", d=dados, erros={}, convenio=convenio, cores=catalogo.CORES)


@app.get("/cadastros/funcionarios")
def lista_funcionarios():
    lista = cadastros_.funcionarios()
    logins = {u.nome: u for u in db.session.execute(db.select(Usuario)).scalars()}
    return render_template("cadastro_funcionarios.html", funcionarios=lista, logins=logins, funcoes=cadastros_.PROFISSOES, polos=cadastros_.POLOS)


CAMPOS_DO_FUNCIONARIO = ("nome", "cargo", "ativo", "padrao", "usuario", "nivel_id", "profissao", "polo", "le_sigilosos", "registro_profissional")
EXEMPLOS_DE_REGISTRO = {"assistente_social": "ex.: CRESS 12345 · 6ª Região", "enfermeiro": "ex.: COREN-SP 123.456-ENF", "medico": "ex.: CRM-SP 123456",
                        "nutricionista": "ex.: CRN-3 12345", "psicologo": "ex.: CRP 06/12345"}


def _foto_do_funcionario(funcionario):
    return {campo: getattr(funcionario, campo) for campo in CAMPOS_DO_FUNCIONARIO}


def _registrar_funcionario(funcionario, antes, form, pode):
    """Trilha de auditoria do cadastro de funcionário: criou ou editou (quais campos), e o usuário/senha que o administrador definiu."""
    if antes is None:
        auditoria.registrar("funcionario.criar", "funcionario", funcionario.id, detalhe=f"nível {funcionario.nivel.nome if funcionario.nivel else 'nenhum'}")
    else:
        campos = [campo for campo in CAMPOS_DO_FUNCIONARIO if antes[campo] != getattr(funcionario, campo)]
        auditoria.registrar("funcionario.editar", "funcionario", funcionario.id, detalhe=("campos: " + ", ".join(campos)) if campos else "sem mudança")
    if pode and (form.get("novo_usuario") or "").strip():
        auditoria.registrar("usuario.criar", "funcionario", funcionario.id, detalhe=f"usuário {funcionario.usuario}")
    elif pode and form.get("senha"):
        auditoria.registrar("senha.redefinida", "funcionario", funcionario.id, detalhe=f"usuário {funcionario.usuario}")


def _tela_funcionario(funcionario, dados, erros, status=200):
    """Formulário de funcionário. Nunca devolve a senha digitada (um erro em outro campo não a mostra de volta)."""
    login = funcionario.usuario if funcionario is not None and autenticacao.buscar_usuario(funcionario.usuario) else ""
    nivel = funcionario.nivel.nome if funcionario is not None and funcionario.nivel else ""
    if funcionario is None:
        nivel = next((n for i, n in cadastros_.niveis_para_escolher() if i == cadastros_.nivel_para_novo_funcionario()), "")
    dados = {k: v for k, v in dados.items() if k not in ("senha", "confirmacao")}
    login_do_usuario = autenticacao.buscar_usuario(login) if login else None
    return render_template("cadastro_funcionario_form.html", d=dados, erros=erros, funcionario=funcionario,
                           profissoes=[(chave, rotulo) for chave, (rotulo, _) in cadastros_.PROFISSOES.items()],
                           funcao_atual=cadastros_.PROFISSOES.get(cadastros_.profissao_de(funcionario), ("",))[0],
                           polos=list(cadastros_.POLOS.items()), polo_atual=cadastros_.POLOS.get(cadastros_.polo_de(funcionario), "Não definido"),
                           exemplos_de_registro=EXEMPLOS_DE_REGISTRO,
                           usuarios=cadastros_.usuarios_para_vincular(funcionario), niveis=cadastros_.niveis_para_escolher(funcionario),
                           pode_acessos=cadastros_.pode_gerenciar_acessos(g.usuario), login_atual=login, nivel_atual=nivel,
                           totp_ativo=bool(login_do_usuario and login_do_usuario.totp_ativo)), status


@app.route("/cadastros/funcionarios/novo", methods=["GET", "POST"])
def novo_funcionario():
    if request.method == "POST":
        pode = cadastros_.pode_gerenciar_acessos(g.usuario)
        funcionario, erros = cadastros_.salvar_funcionario(request.form, por=g.usuario)
        if not erros:
            _registrar_funcionario(funcionario, None, request.form, pode)
            flash(f"{funcionario.nome} cadastrado(a)." + cadastros_.frase_do_acesso(request.form, pode, funcionario.usuario))
            return redirect(url_for("lista_funcionarios"))
        return _tela_funcionario(None, request.form, erros, 400)
    return _tela_funcionario(None, {"ativo": "1", "nivel_id": cadastros_.nivel_para_novo_funcionario()}, {})


@app.route("/cadastros/funcionarios/<int:id>/editar", methods=["GET", "POST"])
def editar_funcionario(id):
    funcionario = _buscar(Funcionario, id)
    if request.method == "POST":
        pode = cadastros_.pode_gerenciar_acessos(g.usuario)
        antes = _foto_do_funcionario(funcionario)
        _, erros = cadastros_.salvar_funcionario(request.form, funcionario, por=g.usuario)
        if not erros:
            _registrar_funcionario(funcionario, antes, request.form, pode)
            if pode and request.form.get("desativar_totp") == "1":          # celular perdido: o administrador desliga o segundo fator da pessoa
                login = autenticacao.buscar_usuario(funcionario.usuario)
                if login is not None and login.totp_ativo:
                    contas.desativar(login, por=g.usuario.nome)
            if pode and request.form.get("senha") and funcionario.usuario == g.usuario.nome:
                autenticacao.abrir_sessao(g.usuario)    # trocou a própria senha: a sessão de agora continua valendo
            flash(f"{funcionario.nome} atualizado(a)." + cadastros_.frase_do_acesso(request.form, pode, funcionario.usuario))
            return redirect(url_for("lista_funcionarios"))
        return _tela_funcionario(funcionario, request.form, erros, 400)
    dados = {"nome": funcionario.nome, "cargo": funcionario.cargo, "usuario": funcionario.usuario,
             "nivel_id": str(funcionario.nivel_id or ""), "ativo": "1" if funcionario.ativo else "",
             "padrao": "1" if funcionario.padrao else "", "profissao": cadastros_.profissao_de(funcionario), "polo": cadastros_.polo_de(funcionario),
             "le_sigilosos": "1" if funcionario.le_sigilosos else "",
             "registro_profissional": funcionario.registro_profissional, "email": funcionario.email}
    return _tela_funcionario(funcionario, dados, {})


@app.get("/cadastros/niveis")
def lista_niveis():
    em_uso = {nivel_id: n for nivel_id, n in db.session.execute(
        db.select(Funcionario.nivel_id, db.func.count()).filter(Funcionario.ativo.is_(True)).group_by(Funcionario.nivel_id))}
    return render_template("cadastro_niveis.html", niveis=cadastros_.niveis(), funcionarios_por_nivel=em_uso,
                           pode_acessos=cadastros_.pode_gerenciar_acessos(g.usuario))


# A trilha de auditoria (só o administrador): quem fez o quê e quando, com filtros e exportação (auditoria.py). Consultar e exportar
# também ficam registrados.
@app.get("/cadastros/auditoria")
def pagina_auditoria():
    filtros = auditoria.filtros_da_requisicao(request.args)
    auditoria.registrar("auditoria.ver", detalhe=auditoria.resumo_dos_filtros(filtros))
    eventos, total, mais = auditoria.consultar(filtros)
    return render_template("cadastro_auditoria.html", linhas=auditoria.descrever(eventos), total=total, mais=mais, filtros=filtros,
                           usuarios=auditoria.usuarios_com_eventos(), categorias=auditoria.CATEGORIAS, por_pagina=auditoria.POR_PAGINA,
                           consulta={k: v for k, v in request.args.items() if k != "pagina" and v})


@app.get("/cadastros/auditoria.csv")
def exportar_auditoria():
    filtros = auditoria.filtros_da_requisicao(request.args)
    conteudo, quantas = auditoria.csv_da_trilha(filtros)
    auditoria.registrar("auditoria.exportar", detalhe=f"{quantas} linhas; {auditoria.resumo_dos_filtros(filtros)}")
    return Response(conteudo, mimetype="text/csv", headers={"Content-Disposition": f'attachment; filename="auditoria-{date.today():%Y-%m-%d}.csv"'})


# A situação do backup (só o administrador): o do dia, os pen-drives em rodízio e o teste de restauração (copia_externa.py).
@app.get("/cadastros/backup")
def pagina_backup():
    try:
        ultimo = datetime.fromisoformat(arquivo_ultimo_backup(app.instance_path).read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        ultimo = None
    return render_template("cadastro_backup.html", externo=copia_externa.resumo(app.instance_path), ultimo_backup=ultimo, agora=datetime.now())


# A revisão trimestral dos acessos (só o administrador): cada login, o funcionário, o nível, a última entrada e o que merece atenção; mais a
# revisão semestral do plano de segurança. Marcar como revisado apaga o aviso da página inicial até o prazo vencer (manutencao.py).
@app.get("/cadastros/revisao-de-acessos")
def revisao_de_acessos():
    agora = datetime.now()
    return render_template("cadastro_revisao.html", situacao=manutencao.situacao_dos_acessos(agora), agora=agora, prazo_acessos=manutencao.DIAS_ACESSOS, prazo_plano=manutencao.DIAS_PLANO,
                           revisao_acessos=manutencao.ultima_revisao(app.instance_path, "acessos"), revisao_plano=manutencao.ultima_revisao(app.instance_path, "plano"),
                           dependencias=manutencao.resumo_dependencias(app.instance_path, agora), servidor=manutencao.resumo_verificacao(app.instance_path, agora))


@app.post("/cadastros/revisao-de-acessos")
def marcar_revisao():
    o_que = request.form.get("o_que")
    if o_que not in ("acessos", "plano"):
        abort(400)
    manutencao.marcar_revisao(app.instance_path, o_que, g.usuario.nome)
    auditoria.registrar("revisao.acessos" if o_que == "acessos" else "revisao.plano")
    flash("Revisão dos acessos marcada como feita." if o_que == "acessos" else "Revisão do plano de segurança marcada como feita.")
    return redirect(url_for("revisao_de_acessos"))


# O que cada nível pode fazer (permissoes.py). Quem tem "cadastros" vê; só o administrador ("acessos") altera.
@app.get("/cadastros/permissoes")
def lista_permissoes():
    niveis, grupos = permissoes.matriz()
    return render_template("cadastro_permissoes.html", niveis=niveis, grupos=grupos, pode_acessos=permissoes.pode("acessos"),
                           acolhimento_social=permissoes.ACOLHIMENTO_SOCIAL)


@app.post("/cadastros/permissoes")
def salvar_permissoes():
    erros, mudaram = permissoes.salvar_matriz(request.form, _nome_do_usuario())
    if erros:
        flash(" ".join(erros.values()))
    elif mudaram:
        flash(f"Permissões salvas ({mudaram} alterada{'s' if mudaram != 1 else ''}).")
    else:
        flash("Nada mudou.")
    return redirect(url_for("lista_permissoes"))


def _so_administrador(destino):
    """None se quem está logado pode mexer nos acessos; senão avisa e devolve o redirecionamento para `destino`."""
    if cadastros_.pode_gerenciar_acessos(g.usuario):
        return None
    flash("Só o administrador pode alterar os níveis de acesso.")
    return redirect(url_for(destino))


@app.route("/cadastros/niveis/novo", methods=["GET", "POST"])
def novo_nivel():
    if negado := _so_administrador("lista_niveis"):
        return negado
    if request.method == "POST":
        nivel, erros = cadastros_.salvar_nivel(request.form)
        if not erros:
            auditoria.registrar("nivel.criar", "nivel", nivel.id, detalhe=nivel.nome)
            flash(f"Nível {nivel.nome} cadastrado, no fim da cascata (o de menos acesso).")
            return redirect(url_for("lista_niveis"))
        return render_template("cadastro_nivel_form.html", d=request.form, erros=erros, nivel=None), 400
    return render_template("cadastro_nivel_form.html", d={}, erros={}, nivel=None)


@app.route("/cadastros/niveis/<int:id>/editar", methods=["GET", "POST"])
def editar_nivel(id):
    nivel = _buscar(NivelAcesso, id)
    if negado := _so_administrador("lista_niveis"):
        return negado
    if request.method == "POST":
        _, erros = cadastros_.salvar_nivel(request.form, nivel)
        if not erros:
            auditoria.registrar("nivel.editar", "nivel", nivel.id, detalhe=nivel.nome)
            flash(f"Nível {nivel.nome} atualizado.")
            return redirect(url_for("lista_niveis"))
        return render_template("cadastro_nivel_form.html", d=request.form, erros=erros, nivel=nivel), 400
    dados = {"nome": nivel.nome, "descricao": nivel.descricao, "ativo": "1" if nivel.ativo else ""}
    return render_template("cadastro_nivel_form.html", d=dados, erros={}, nivel=nivel)


@app.post("/cadastros/niveis/<int:id>/mover")
def mover_nivel(id):
    nivel = _buscar(NivelAcesso, id)
    if negado := _so_administrador("lista_niveis"):
        return negado
    if cadastros_.mover_nivel(nivel, request.form.get("sentido", "")):
        auditoria.registrar("nivel.mover", "nivel", nivel.id, detalhe=f"{nivel.nome} {'subiu' if request.form['sentido'] == 'cima' else 'desceu'}")
        flash(f"{nivel.nome} {'subiu' if request.form['sentido'] == 'cima' else 'desceu'} na cascata.")
    return redirect(url_for("lista_niveis"))


if __name__ == "__main__":
    app.config["SESSION_COOKIE_SECURE"] = False   # uso local: http://localhost, sem HTTPS
    app.run(debug=True)

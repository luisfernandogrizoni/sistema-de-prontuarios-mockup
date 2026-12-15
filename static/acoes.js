// As ações sobre uma pessoa que aparecem em mais de uma tela (o prontuário, a lista de triagens, a lista de internos e a lista de espera): a mesma janela,
// os mesmos campos e a mesma mensagem em todas. As janelas são templates/_janela_admitir.html e templates/_janela_baixa.html; quem não pode a ação não
// recebe a janela. `item` = Internacao.para_acao() (ou a linha da lista, que traz os mesmos campos).
//
//   Acoes.admitir(item)                  abre a janela; devolve a resposta do servidor, ou null se a pessoa cancelou
//   Acoes.darBaixa(item)                 idem
//   Acoes.mudarSituacao(item, status)    muda a situação da triagem (menos admitir, que tem a janela): devolve [deu certo, resposta]
//   Acoes.avisoDa...(...)                o texto do que aconteceu: uma lista de pedaços (texto, ou {texto, url} para um link)
//   Acoes.nos(pedacos)                   os pedaços como nós da página
//   Acoes.recarregarCom(pedacos)         recarrega a página e mostra o aviso nela (em #aviso)
window.Acoes = (function () {
  "use strict";

  const CHAVE = "aviso-de-uma-acao";
  const SEM_RESPOSTA = "Não foi possível falar com o sistema. Tente de novo.";

  function hojeIso() {                           // a data de hoje NO FUSO LOCAL (toISOString usaria UTC)
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  async function enviar(url, dados) {
    try {
      const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(dados) });
      return [r.ok, await r.json()];
    } catch {
      return [false, { erros: { geral: SEM_RESPOSTA } }];
    }
  }

  const textoDosErros = resposta => Object.values((resposta && resposta.erros) || { geral: (resposta && resposta.erro) || SEM_RESPOSTA }).join(" ");

  // uma janela com formulário que envia sozinha: se o servidor recusar, o motivo aparece na própria janela, com o que foi digitado
  // `endereco` pode ser uma função (o destino depende do que se escolheu na janela); `montar(form)` monta o que se envia, quando os campos não bastam (listas)
  function janela(id, preencher, endereco, extras, montar) {
    const dialogo = document.getElementById(id);
    const form = dialogo.querySelector("form");
    const erro = dialogo.querySelector("[data-erro]");
    const confirmar = dialogo.querySelector("[data-confirma]");
    form.reset();
    erro.textContent = "";
    preencher(form, dialogo);
    return new Promise(resolve => {
      let resposta = null;
      const aoEnviar = async e => {
        e.preventDefault();
        confirmar.disabled = true;               // evita o clique duplo
        const corpo = montar ? montar(form) : { ...extras, ...Object.fromEntries(new FormData(form)) };
        const [ok, dados] = await enviar(typeof endereco === "function" ? endereco(form) : endereco, corpo);
        confirmar.disabled = false;
        if (!ok) { erro.textContent = textoDosErros(dados); return; }
        resposta = dados;
        dialogo.close();
      };
      const aoCancelar = () => dialogo.close();
      form.addEventListener("submit", aoEnviar);
      dialogo.querySelector("[data-fechar]").addEventListener("click", aoCancelar);
      dialogo.addEventListener("close", () => {
        form.removeEventListener("submit", aoEnviar);
        dialogo.querySelector("[data-fechar]").removeEventListener("click", aoCancelar);
        resolve(resposta);
      }, { once: true });
      dialogo.showModal();
    });
  }

  function admitir(item) {
    return janela("admitir", (form, dialogo) => {
      dialogo.querySelector("[data-nome]").textContent = item.nome;
      // sugestão: a data marcada, se já chegou; senão hoje. Quem confirma é a pessoa
      form.inicio.value = item.agendada && item.agendada <= hojeIso() ? item.agendada : hojeIso();
      form.hora_internacao.value = item.agendada === form.inicio.value ? item.hora_agendada || "" : "";
      form.contribuicao_valor.value = item.valor > 0 ? item.valor : "";
      dialogo.querySelector("[data-campo-convenio]").hidden = !!item.convenio_definido;
      form.convenio.required = !item.convenio_definido;
    }, `/triagens/${item.id}/status`, { status: "ativo" });
  }

  function darBaixa(item) {
    return janela("baixa", (form, dialogo) => {
      dialogo.querySelector("[data-nome]").textContent = item.nome;
      form.termino.max = hojeIso();              // não deixa escolher data futura
      form.termino.min = item.inicio || "";      // nem anterior à internação
      form.termino.value = hojeIso();
    }, `/internacoes/${item.id}/baixa`, {});
  }

  const mudarSituacao = (item, status) => enviar(`/triagens/${item.id}/status`, { status });

  // ------------------------------------------------------------ o que dizer depois (o mesmo texto em qualquer tela)
  // `naFicha`: a pessoa já está no prontuário, então o link "ver ficha" não é oferecido
  const verFicha = (resposta, naFicha, antes = " · ") => naFicha ? [] : [antes, { texto: "ver ficha", url: resposta.ficha }];

  function avisoDaSituacao(item, resposta, rotulo, { naFicha = false, podeEditar = false } = {}) {
    if (resposta.status === "ativo")
      return [`Admissão de ${item.nome} registrada: já está na lista de internos. `,
              ...(podeEditar ? [{ texto: "Completar o prontuário", url: resposta.editar }] : []),
              ...verFicha(resposta, naFicha, podeEditar ? " · " : "")];
    if (resposta.status === "rejeitado")
      return [`Rejeição de ${item.nome} na triagem registrada. `,
              ...(resposta.acolhimento ? [{ texto: "Escrever o parecer da rejeição", url: resposta.acolhimento }] : ["A assistente social precisa escrever o parecer."]),
              ...verFicha(resposta, naFicha)];
    if (resposta.status === "lista_espera")
      return [`${item.nome} agora está na lista de espera. `, { texto: "Ver a lista de espera", url: `/fila#fila-${item.id}` }, ...verFicha(resposta, naFicha)];
    return [`Situação de ${item.nome} alterada para "${rotulo}".`];
  }

  function avisoDaBaixa(item, resposta, { naFicha = false } = {}) {
    const pendente = resposta.envelope === "pendente";
    return [`Baixa de ${item.nome} registrada: ${resposta.status}, saída em ${resposta.saida}. `,
            ...(pendente ? ["O prontuário em papel ainda precisa voltar da casa de acolhida. ", { texto: "Ver avisos", url: "/notificacoes#avisos" }] : []),
            ...verFicha(resposta, naFicha, pendente ? " · " : "")];
  }

  // ------------------------------------------------------------ mostrar o aviso
  const nos = pedacos => pedacos.map(p => {
    if (typeof p === "string") return document.createTextNode(p);
    const a = document.createElement("a");
    a.href = p.url;
    a.textContent = p.texto;
    return a;
  });

  function recarregarCom(pedacos) {
    try { sessionStorage.setItem(CHAVE, JSON.stringify({ caminho: location.pathname, pedacos })); } catch { /* sem armazenamento: só não repete o aviso */ }
    location.reload();
  }

  function mostrarGuardado() {
    const caixa = document.getElementById("aviso");
    let guardado = null;
    try { guardado = JSON.parse(sessionStorage.getItem(CHAVE)); sessionStorage.removeItem(CHAVE); } catch { /* nada guardado */ }
    if (!caixa || !guardado || guardado.caminho !== location.pathname) return;
    caixa.replaceChildren(...nos(guardado.pedacos));
    caixa.hidden = false;
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mostrarGuardado); else mostrarGuardado();

  return { hojeIso, janela, admitir, darBaixa, mudarSituacao, avisoDaSituacao, avisoDaBaixa, textoDosErros, nos, recarregarCom };
})();

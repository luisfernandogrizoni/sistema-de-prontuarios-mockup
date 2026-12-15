// As janelas do dinheiro guardado (templates/_janelas_dinheiro.html), abertas pelos botões com data-dinheiro, no prontuário e na tela "Dinheiro
// guardado". Usa a janela comum de static/acoes.js (o erro do servidor aparece na própria janela). Depois de uma autorização ou devolução abre o papel
// para assinar; depois do resto a página se refaz e diz o que aconteceu.
(function () {
  "use strict";

  const reais = n => n.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  const naLista = location.pathname === "/internos/dinheiro";
  const abrirPapel = resposta => { location.href = resposta.documento + (naLista ? "?de=lista" : ""); };
  const avisar = resposta => Acoes.recarregarCom([resposta.mensagem]);
  const pedaco = (dialogo, nome) => dialogo.querySelector(`[data-${nome}]`);

  // o total que se vê embaixo da lista de itens
  function somar(dialogo) {
    const campos = dialogo.querySelectorAll('[data-itens] input[type="number"]');
    pedaco(dialogo, "total").textContent = reais([...campos].reduce((soma, c) => soma + (Number(c.value) || 0), 0));
  }

  function novoItem(dialogo) {
    const linha = pedaco(dialogo, "modelo-item").content.firstElementChild.cloneNode(true);
    pedaco(dialogo, "itens").append(linha);
    return linha;
  }

  // as janelas de lançar servem também para editar: `m` é o lançamento como está (dinheiro.edicao_para_janela), e o envio vai para ele
  const destino = (p, m, tipo) => m ? `/dinheiro/${m.id}/editar` : `/pessoas/${p.id}/dinheiro/${tipo}`;
  const depois = resposta => resposta.documento ? abrirPapel(resposta) : avisar(resposta);

  function entrada(p, m) {
    Acoes.janela("dinheiro-entrada", (form, dialogo) => {
      pedaco(dialogo, "editando").hidden = !m;
      pedaco(dialogo, "de-quem").textContent = m ? `: ${m.nome}` : p ? `: ${p.nome}` : "";
      dialogo.dataset.pessoa = p ? p.id : "";
      form.data.max = form.data.value = Acoes.hojeIso();
      const campo = pedaco(dialogo, "campo-pessoa");          // só existe na tela do dinheiro
      if (campo) { campo.hidden = !!(p || m); form.pessoa.required = !(p || m); }
      if (m) { form.data.value = m.data; form.valor.value = m.valor; form.forma.value = m.forma; form.observacao.value = m.observacao; }
    }, form => m ? `/dinheiro/${m.id}/editar` : `/pessoas/${form.closest("dialog").dataset.pessoa || form.pessoa.value}/dinheiro/entrada`, {}).then(r => r && depois(r));
  }

  function autorizacao(p, m) {
    Acoes.janela("dinheiro-autorizacao", (form, dialogo) => {
      pedaco(dialogo, "editando").hidden = !m;
      pedaco(dialogo, "nome").textContent = (m || p).nome;
      pedaco(dialogo, "disponivel").textContent = (m || p).disponivel_fmt;
      form.data.value = m ? m.data : Acoes.hojeIso();
      pedaco(dialogo, "itens").replaceChildren();
      (m ? m.itens : [{ descricao: "", valor: "" }]).forEach(item => {
        const linha = novoItem(dialogo);
        linha.querySelector('[name="descricao"]').value = item.descricao;
        linha.querySelector('[name="valor"]').value = item.valor;
      });
      somar(dialogo);
    }, destino(p, m, "autorizacao"), {}, form => ({
      data: form.data.value,
      itens: [...form.querySelectorAll(".din-item")].map(l => ({ descricao: l.querySelector('[name="descricao"]').value, valor: l.querySelector('[name="valor"]').value })),
    })).then(r => r && depois(r));
  }

  function compra(c) {
    Acoes.janela("dinheiro-compra", (form, dialogo) => {
      pedaco(dialogo, "nome").textContent = c.nome;
      pedaco(dialogo, "autorizado").textContent = c.total_fmt;
      form.data.min = c.data;
      form.data.max = Acoes.hojeIso();
      form.data.value = c.comprado_em || Acoes.hojeIso();
      pedaco(dialogo, "itens").replaceChildren(...c.itens.map(item => {
        const linha = document.createElement("label");
        linha.className = "din-compra";
        linha.dataset.item = item.id;
        const nome = document.createElement("span"), limite = document.createElement("small"), campo = document.createElement("input");
        nome.textContent = item.descricao;
        limite.textContent = `autorizado ${item.autorizado_fmt}`;
        nome.append(limite);
        Object.assign(campo, { type: "number", step: "0.01", min: "0", required: true, inputMode: "decimal", value: item.gasto });
        campo.setAttribute("aria-label", `Quanto custou: ${item.descricao}`);
        linha.append(nome, campo);
        return linha;
      }));
      somar(dialogo);
    }, `/dinheiro/${c.id}/compra`, {}, form => ({
      data: form.data.value,
      itens: [...form.querySelectorAll("[data-item]")].map(l => ({ id: l.dataset.item, gasto: l.querySelector("input").value })),
    })).then(r => r && avisar(r));
  }

  function devolucao(p, m) {
    Acoes.janela("dinheiro-devolucao", (form, dialogo) => {
      pedaco(dialogo, "editando").hidden = !m;
      pedaco(dialogo, "nome").textContent = (m || p).nome;
      pedaco(dialogo, "disponivel").textContent = (m || p).disponivel_fmt;
      form.data.max = Acoes.hojeIso();
      form.data.value = m ? m.data : Acoes.hojeIso();
      form.valor.value = m ? m.valor : p.disponivel;
      if (m) form.forma.value = m.forma;
    }, destino(p, m, "devolucao"), {}).then(r => r && depois(r));
  }

  function familiar(p, m) {
    Acoes.janela("dinheiro-familiar", (form, dialogo) => {
      pedaco(dialogo, "editando").hidden = !m;
      pedaco(dialogo, "nome").textContent = (m || p).nome;
      pedaco(dialogo, "disponivel").textContent = (m || p).disponivel_fmt;
      form.data.value = m ? m.data : Acoes.hojeIso();
      const quem = (m || p).familiar;          // ao lançar, a sugestão é o responsável do cadastro
      form.destinatario.value = quem.nome;
      form.parentesco.value = quem.parentesco;
      form.destinatario_cpf.value = quem.cpf;
      if (m) { form.valor.value = m.valor; form.forma.value = m.forma; }
    }, destino(p, m, "familiar"), {}).then(r => r && depois(r));
  }

  function entrega(c) {
    Acoes.janela("dinheiro-entrega", (form, dialogo) => {
      pedaco(dialogo, "nome").textContent = c.nome;
      pedaco(dialogo, "autorizado").textContent = c.total_fmt;
      pedaco(dialogo, "para").textContent = c.para;
      form.data.min = c.data;
      form.data.max = Acoes.hojeIso();
      form.data.value = c.comprado_em || Acoes.hojeIso();
    }, `/dinheiro/${c.id}/entrega`, {}).then(r => r && avisar(r));
  }

  const editar = m => ({ entrada, autorizacao, entrega: familiar, devolucao })[m.tipo](null, m);
  const acoes = { entrada, autorizacao, compra, familiar, entrega, devolucao, editar };

  document.addEventListener("click", evento => {
    const botao = evento.target.closest("[data-dinheiro]");
    if (botao) {
      const menu = botao.closest("details");
      if (menu) menu.open = false;
      acoes[botao.dataset.dinheiro](botao.dataset.pessoa ? JSON.parse(botao.dataset.pessoa) : null);
      return;
    }
    const mais = evento.target.closest("[data-mais-item]");
    if (mais) novoItem(mais.closest("dialog")).querySelector("input").focus();
    const tirar = evento.target.closest("[data-tirar-item]");
    if (tirar) {
      const dialogo = tirar.closest("dialog");
      tirar.closest(".din-item").remove();
      if (!dialogo.querySelector(".din-item")) novoItem(dialogo);
      somar(dialogo);
    }
  });

  document.addEventListener("input", evento => {
    if (evento.target.matches("[data-cpf]")) {          // 000.000.000-00 enquanto digita (o servidor confere o número)
      const d = evento.target.value.replace(/\D/g, "").slice(0, 11);
      evento.target.value = d.replace(/^(\d{3})(\d)/, "$1.$2").replace(/^(\d{3})\.(\d{3})(\d)/, "$1.$2.$3").replace(/\.(\d{3})(\d{1,2})$/, ".$1-$2");
    }
    const dialogo = evento.target.closest("#dinheiro-autorizacao, #dinheiro-compra");
    if (dialogo) somar(dialogo);
  });
})();

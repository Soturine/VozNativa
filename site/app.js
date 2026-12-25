"use strict";
(() => {
  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const D = window.DEMO, calmo = matchMedia("(prefers-reduced-motion: reduce)");
  const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };

  /* ---- texto que se rearranja: o que sai se espreme, o que fica desliza, o que entra se abre ---- */
  const palavras = t => t.match(/\S+\s*/g) || [];
  function classes(texto, marcas) {                      // classe de cada palavra, pelas frases marcadas
    const out = []; let pos = 0;
    const faixas = Object.entries(marcas).flatMap(([classe, frases]) => frases.map(f => {
      const a = texto.indexOf(f); return a < 0 ? null : [a, a + f.length, classe]; }).filter(Boolean));
    for (const p of palavras(texto)) {
      const fim = pos + p.trimEnd().length, f = faixas.find(([a, b]) => pos < b && fim > a);
      out.push(f ? f[2] : ""); pos += p.length;
    }
    return out;
  }
  function comuns(a, b) {                                // maior sequência comum, por palavra
    const L = Array.from({length: a.length + 1}, () => new Int16Array(b.length + 1));
    for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--)
      L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    return L;
  }
  function escreve(alvo, texto, marcas = {}) {
    const leitor = alvo._leitor || (alvo._leitor = el("span", {className: "so-leitor"}));
    const tela = alvo._tela || (alvo._tela = el("span")); tela.setAttribute("aria-hidden", "true");
    if (!tela.isConnected) alvo.replaceChildren(leitor, tela);
    leitor.textContent = texto;
    $$(".saindo", tela).forEach(n => n.remove());
    tela.getAnimations({subtree: true}).filter(a => !a.animationName).forEach(a => a.finish());
    const velhas = [...tela.children], novas = palavras(texto), cls = classes(texto, marcas);
    const final = j => cls[j] && cls[j] !== cls[j + 1] && /\s$/.test(novas[j]);
    const a = velhas.map(n => n.textContent.trim()), b = novas.map(p => p.trim()), L = comuns(a, b);
    let i = 0, j = 0, k = 0, ref = velhas[0] || null; const entrando = [], saindo = [];
    const veste = (n, c, p, ultima) => { n.textContent = ultima ? p.trimEnd() : p; const nome = "t " + c + (ultima ? " fim" : ""); if (n.className !== nome) { n.className = nome; n.style.setProperty("--n", c ? k++ : 0); } };
    while (i < a.length || j < b.length) {
      if (i < a.length && j < b.length && a[i] === b[j]) { veste(velhas[i], cls[j], novas[j], final(j)); ref = velhas[++i] || null; j++; }
      else if (i < a.length && (j >= b.length || L[i + 1][j] >= L[i][j + 1])) { saindo.push(velhas[i]); ref = velhas[++i] || null; }
      else { const n = el("span"); veste(n, cls[j], novas[j], final(j)); tela.insertBefore(n, ref); entrando.push(n); j++; }
    }
    if (!velhas.length || calmo.matches) { saindo.forEach(n => n.remove()); return; }
    for (const n of saindo) {
      n.classList.add("saindo");
      n.animate([{width: n.offsetWidth + "px", opacity: 1, fontStretch: "100%"}, {width: 0, opacity: 0, fontStretch: "62%"}],
        {duration: 420, easing: "cubic-bezier(.3,0,.2,1)", fill: "forwards"}).finished.then(() => n.remove(), () => {});
    }
    for (const n of entrando)
      n.animate([{width: 0, opacity: 0, fontStretch: "62%"}, {width: n.offsetWidth + "px", opacity: 1, fontStretch: "100%"}],
        {duration: 480, delay: 140, easing: "cubic-bezier(.3,0,.2,1)", fill: "backwards"});
  }

  /* ---- chave de opções com o traço que corre ---- */
  function chave(grupo, aoEscolher) {
    const botoes = $$("button", grupo);
    const pinta = () => { const b = botoes.find(x => x.getAttribute("aria-pressed") === "true"); if (!b) return;
      grupo.style.setProperty("--x", b.offsetLeft + "px"); grupo.style.setProperty("--w", b.offsetWidth + "px"); };
    const escolhe = b => { botoes.forEach(x => x.setAttribute("aria-pressed", x === b)); pinta(); aoEscolher(b); };
    botoes.forEach(b => b.addEventListener("click", () => escolhe(b)));
    new ResizeObserver(pinta).observe(grupo); pinta();
    return escolhe;
  }
  /* ---- abas: setas do teclado e uma só na ordem de tabulação ---- */
  function abas(lista, itens, painel, mostra) {
    const botoes = itens.map((it, i) => el("button", {type: "button", role: "tab", id: `${lista.id}-${i}`, textContent: it.nome}));
    const escolhe = i => { botoes.forEach((b, n) => { b.setAttribute("aria-selected", n === i); b.tabIndex = n === i ? 0 : -1; });
      painel.setAttribute("aria-labelledby", botoes[i].id); mostra(itens[i]); };
    botoes.forEach((b, i) => { b.setAttribute("aria-controls", painel.id); b.addEventListener("click", () => escolhe(i));
      b.addEventListener("keydown", e => { const p = {ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1}[e.key]; if (!p) return;
        e.preventDefault(); const n = (i + p + botoes.length) % botoes.length; escolhe(n); botoes[n].focus(); }); });
    lista.append(...botoes); escolhe(0);
  }

  /* ---- abertura ---- */
  const FIXOS = ["sexta-feira, 14/11/2025", "não", "R$ 12.000,00"], FORMULAS = ["É importante destacar que", "Vale ressaltar que"];
  const abertura = $("#texto-abertura");
  const etapas = {antes: [D.gate.original, {}], marcado: [D.gate.original, {corte: FORMULAS, pino: FIXOS}], depois: [D.gate.candidate, {pino: FIXOS}]};
  escreve(abertura, D.gate.original);
  const botoesAbertura = $$(".controle-abertura [data-etapa]"); let relogios = [];
  const vaiPara = chave($(".controle-abertura .chave"), b => escreve(abertura, ...etapas[b.dataset.etapa]));
  $(".controle-abertura").addEventListener("pointerdown", () => { relogios.forEach(clearTimeout); });
  $(".controle-abertura").addEventListener("keydown", () => { relogios.forEach(clearTimeout); });
  if (calmo.matches) vaiPara(botoesAbertura[2]);
  else document.fonts.ready.then(() => { relogios = [setTimeout(() => vaiPara(botoesAbertura[1]), 900), setTimeout(() => vaiPara(botoesAbertura[2]), 3000)]; });

  /* ---- tente estragar ---- */
  const quebravel = $("#quebravel"), quebrado = new Set(), G = D.gate;
  const DITOS = {
    date: "A data mudou: a do original sumiu e apareceu outra.", money: "O valor mudou: o do original sumiu e apareceu outro.",
    negation_changed: "A negação sumiu: um limite virou permissão.",
    predicate_missing: "A ação de encaminhar sumiu: sobrou um verbo que não diz o que será feito."};
  const SENTENCAS = {
    no_deterministic_issues: ["Nada encontrado", ["Os fatos continuam lá. Isso não prova que o sentido é o mesmo: falta um juiz ou uma pessoa confirmar."]],
    review_required: ["Vai para revisão", []], fail: ["Reprovada", []]};
  const RISCO = '<svg viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true"><path d="M58 3C28 0 4 7 3 21c-1 13 26 17 52 16 26-1 43-8 42-19C96 7 70 1 38 5"/></svg>';
  let resto = G.candidate;
  for (const d of G.damage) {
    const [antes, ...depois] = resto.split(d.before); resto = depois.join(d.before);
    const rotulo = el("span", {textContent: d.before}), peca = el("button", {type: "button", className: "peca"}, rotulo);
    peca.insertAdjacentHTML("beforeend", RISCO); peca.setAttribute("aria-pressed", "false");
    peca.addEventListener("click", () => { quebrado.has(d.id) ? quebrado.delete(d.id) : quebrado.add(d.id); troca(d, peca, rotulo); julga(); });
    d.arruma = () => { if (quebrado.delete(d.id)) troca(d, peca, rotulo); };
    quebravel.append(antes, peca);
  }
  quebravel.append(resto);
  function troca(d, peca, rotulo) {
    const ruim = quebrado.has(d.id), de = rotulo.offsetWidth;
    peca.setAttribute("aria-pressed", ruim); rotulo.textContent = ruim ? d.after : d.before;
    const para = rotulo.offsetWidth;
    if (!calmo.matches) rotulo.animate([{width: de + "px"}, {width: para + "px"}], {duration: 320, easing: "cubic-bezier(.3,0,.2,1)"});
  }
  function julga() {
    const r = G.answers[G.damage.filter(d => quebrado.has(d.id)).map(d => d.id).join("+") || "nada"], [titulo, fixos] = SENTENCAS[r.status];
    const ditos = [...new Set(r.issues.map(i => DITOS[i.type] || DITOS[i.code]))];
    const s = $("#sentenca"), mudou = s.textContent && s.textContent !== titulo;
    s.textContent = titulo; $("#veredito").dataset.status = r.status;
    if (mudou) { s.classList.remove("bate"); void s.offsetWidth; s.classList.add("bate"); }
    const fim = r.status === "fail" ? ["Esta versão não seria entregue. Você receberia o texto original."] : [];
    $("#motivos").replaceChildren(...[...fixos, ...ditos, ...fim].map((t, n) => { const li = el("li", {textContent: t}); li.style.setProperty("--n", n); return li; }));
    $("#consertar").disabled = !quebrado.size;
  }
  $("#consertar").addEventListener("click", () => { G.damage.forEach(d => d.arruma()); julga(); quebravel.querySelector("button").focus({preventScroll: true}); });
  julga();

  /* ---- modos ---- */
  const M = D.modes, PODE = [["formal_error", "Erros formais"], ["formula", "Fórmulas vazias"], ["style", "Estilo e ritmo"], ["destination", "Canal e público"]];
  const MODOS = [
    ["PRESERVE", "Preservar", "Não toca no texto. Só confere e relata.", "Texto igual ao recebido."],
    ["REVIEW", "Revisar", "Aponta o que está errado e deixa a decisão com você.", "O erro que o diagnóstico confirmou está sublinhado."],
    ["PROOFREAD", "Corrigir", "Conserta só erro formal de alta confiança. Não chama modelo nenhum.", "Saída real do comando rewrite neste modo."],
    ["POLISH", "Polir", "Tira fórmulas e melhora o ritmo, com o mesmo conteúdo.", null],
    ["ADAPT", "Adaptar", "Leva o texto para outro canal ou público. Aqui, uma mensagem de WhatsApp.", null],
    ["CREATE", "Criar", "Escreve um texto novo só com as fontes que você entrega. O que falta vira pergunta.", "Precisa das suas fontes: notas, dados ou um repositório."]];
  const A_MAO = "Versão escrita à mão para este exemplo. O verificador comparou com o original e não encontrou problema.";
  const nomes = $("#nomes"), faixa = $("#liberdade"), textoModo = $("#texto-modo");
  $("#permissoes").append(...PODE.map(([id, nome]) => { const li = el("li", {textContent: nome}); li.dataset.id = id; return li; }));
  MODOS.forEach(([, nome], i) => nomes.append(el("button", {type: "button", textContent: nome, onclick: () => { faixa.value = i; modo(i); }})));
  function modo(i) {
    const [id, nome, descricao, origem] = MODOS[i], m = M.modes[id], pode = id === "CREATE" ? [] : m.may;
    $$("button", nomes).forEach((b, n) => b.setAttribute("aria-pressed", n === i));
    faixa.setAttribute("aria-valuetext", nome); $(".regua").style.setProperty("--p", i / 5);
    $("#modo-descricao").textContent = descricao; $("#origem-modo").textContent = origem || (m.status === "no_deterministic_issues" ? A_MAO : "");
    $$("#permissoes li").forEach(li => li.classList.toggle("sim", pode.includes(li.dataset.id)));
    const texto = id === "CREATE" ? "Notas: desconto, clientes antigos, sexta-feira, 13/11/2026." : m.text || M.draft;
    escreve(textoModo, texto, {pino: ["sexta-feira, 13/11/2026", "sexta, 13/11/2026"].filter(f => texto.includes(f)).slice(0, 1), erro: id === "REVIEW" ? M.found.filter(f => f.status === "ERROR_CONFIRMED").map(f => " " + f.text + " ") : []});
  }
  faixa.addEventListener("input", () => modo(+faixa.value)); modo(2);

  /* ---- funções ---- */
  const F = D.functions, palco = $("#palco"), fala = html => { const p = el("p", {className: "fala"}); p.innerHTML = html; return p; };
  const linha = () => el("p", {className: "texto"});
  const FUNCOES = [
    {nome: "Separa erro de gosto", mostra() { const t = linha(), d = F.diagnosis; palco.append(t, fala(`Ela sugere trocar <strong>${d.found[0].text}</strong> por “Faz”: com tempo decorrido, o verbo fica no singular. Já “tem muita gente” passa, porque é uma variante legítima do português do Brasil.`)); escreve(t, d.text, {erro: d.found.map(f => f.text), pino: ["tem muita gente"]}); }},
    {nome: "Guarda citações como foram ditas", mostra() { const t = linha(), q = F.quotation, c = opcoes(["Original", "Reescrita"], n => { escreve(t, n ? q.after : q.before, n ? {erro: ["alguém"]} : {pino: ["“ninguém avisou os pais”"]}); v.innerHTML = n ? "Uma palavra trocada dentro das aspas <strong>reprova</strong> a reescrita." : "A fala inteira fica protegida, de qualquer tamanho. Se tiver um deslize, ela só sugere."; }); const v = fala(""); palco.append(t, v, c.grupo); c.inicia(); }},
    {nome: "Só usa palavra regional com prova", mostra() { const t = linha(), lugares = Object.keys(F.atlas), v = fala(""), c = opcoes(lugares.map(l => l.split(",")[0]), n => { const a = F.atlas[lugares[n]]; escreve(t, a.form ? `Bolo de ${a.form}` : "Bolo de mandioca", a.form ? {pino: [a.form]} : {}); v.innerHTML = a.form ? `No Norte, <strong>${String(a.share).replace(".", ",")}% das respostas</strong> de uma pesquisa de fala feita até 2013 dizem “${a.form}”. É uma opção, com fonte e data.` : "Sem registro para São Paulo no período, ela <strong>se abstém</strong>. Não adivinha regionalismo."; }); palco.append(t, v, c.grupo); c.inicia(); }},
    {nome: "Reconhece grafia de época", mostra() { const t = linha(), s = F.spelling; palco.append(t, fala(`<strong>${s.words[0]}</strong> não é erro: é grafia usada até ${s.until}. Em texto antigo, ela preserva.`)); escreve(t, s.text, {pino: s.words}); }},
    {nome: "Acha caractere escondido", mostra() { const t = linha(); const txt = F.integrity.text;
      for (const c of txt) { const o = c.charCodeAt(0); t.append(o === 0x200b ? el("span", {className: "oculto vazio"}) : o > 0x3ff && o < 0x530 ? el("span", {className: "oculto", textContent: c}) : c); }
      palco.append(t, fala(`Parece uma frase comum. Ela encontra <strong>${F.integrity.found.length} problemas</strong>: um “е” que vem do alfabeto cirílico e um espaço de largura zero depois de “sexta”.`)); }},
    {nome: "Divide documento longo sem perder nada", mostra() { const u = el("div", {className: "unidades"}), L = F.long;
      const fixas = L.units.filter(s => s === "protected").length;
      L.units.forEach((s, i) => { const b = el("i", {className: s === "protected" ? "fixo" : ""}); b.style.setProperty("--n", i); u.append(b); });
      palco.append(u, fala(`No documento de exemplo, o texto vira ${L.units.length} partes. <strong>${L.units.length - fixas} podem ser reescritas</strong>. As outras ${fixas}, um bloco de código e uma tabela, nunca vão para o modelo. No fim, o documento inteiro é conferido de novo.`)); }}];
  function opcoes(nomesOp, aoMudar) {
    const grupo = el("div", {className: "chave"}, ...nomesOp.map((n, i) => { const b = el("button", {type: "button", textContent: n}); b.setAttribute("aria-pressed", i === 0); return b; }));
    grupo.setAttribute("role", "group"); grupo.setAttribute("aria-label", "Comparar");
    return {grupo, inicia() { chave(grupo, b => aoMudar($$("button", grupo).indexOf(b))); aoMudar(0); }};
  }
  abas($("#lista"), FUNCOES, palco, f => { palco.replaceChildren(); f.mostra(); });

  /* ---- caminho: a linha avança com a leitura ---- */
  const passos = $("#passos"), itens = $$("li", passos);
  function anda() {
    const r = passos.getBoundingClientRect(), estreito = innerWidth <= 900;
    const p = estreito ? (innerHeight * .65 - r.top) / r.height : (innerHeight * .85 - r.top) / (innerHeight * .45);
    const q = Math.max(0, Math.min(1, p)); passos.style.setProperty("--andou", q);
    itens.forEach((li, i) => li.classList.toggle("feito", q >= i / itens.length + .02));
  }
  let pedido = 0; const agenda = () => { pedido ||= requestAnimationFrame(() => { pedido = 0; anda(); }); };
  addEventListener("scroll", agenda, {passive: true}); addEventListener("resize", agenda); anda();

  /* ---- medida: 83 traços ---- */
  const tracos = $("#tracos");
  for (let i = 0; i < 83; i++) { const t = el("i"); t.style.setProperty("--n", i); t.style.setProperty("--r", ((i * 37) % 13 - 6) + "deg"); tracos.append(t); }
  chave($(".medida .chave"), b => conta(+b.dataset.vistas));
  function conta(n) { $$("i", tracos).forEach((t, i) => t.classList.toggle("visto", i < n));
    $("#contagem").textContent = n < 83 ? `A versão 0.25 percebeu ${n} das 83 mudanças.` : "A versão 0.26 percebeu as 83."; }
  conta(6);
  $("#resultados").append(...D.measures.map(m => {
    const li = el("li"), antes = el("del", {textContent: m.before}), auditoria = el("a", {textContent: "versão " + m.version, href: `https://github.com/Soturine/VozNativa/blob/main/${m.audit}`});
    li.append(el("span", {className: "o-que", textContent: m.what[0].toUpperCase() + m.what.slice(1)}), antes, el("ins", {textContent: m.after}), auditoria); return li; }));

  /* ---- instalar ---- */
  const REPO = "https://github.com/Soturine/VozNativa";
  const LUGARES = [
    {nome: "Claude Code", cmd: `git clone ${REPO}.git ~/.claude/skills/voznativa`, fim: "Depois é só pedir: “revise este e-mail sem mudar os prazos”."},
    {nome: "Codex", cmd: `git clone ${REPO}.git ~/.agents/skills/voznativa`, fim: "Depois é só pedir a revisão citando a skill: $voznativa."},
    {nome: "Gemini CLI", cmd: `gemini skills install ${REPO} --consent`, fim: "O teste de ponta a ponta neste agente ainda não foi feito."},
    {nome: "Linha de comando", cmd: `git clone ${REPO}.git\ncd VozNativa\npython -m pip install .\nvoznativa demo`, fim: "O comando demo mostra a comparação, o plano e o diagnóstico sem chamar modelo. O pacote não está no PyPI."}];
  let atual = LUGARES[0];
  abas($("#abas"), LUGARES, $("#terminal"), l => { atual = l; $("#comando").textContent = l.cmd; $("#depois").textContent = l.fim; });
  const copiar = $("#copiar"); let volta;
  copiar.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(atual.cmd); } catch { ok = false; getSelection().selectAllChildren($("#comando")); }
    copiar.classList.toggle("ok", ok); $("span", copiar).textContent = ok ? "Copiado" : "Selecionado"; clearTimeout(volta);
    volta = setTimeout(() => { copiar.classList.remove("ok"); $("span", copiar).textContent = "Copiar"; }, 1800);
  });

  /* ---- menu: a seção em leitura fica marcada ---- */
  const links = $$(".topo nav a");
  const lendo = new IntersectionObserver(vistos => vistos.forEach(v => {
    const a = links.find(x => x.getAttribute("href") === "#" + v.target.id);
    v.isIntersecting ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
  }), {rootMargin: "-45% 0px -50% 0px"});
  links.forEach(a => lendo.observe($(a.getAttribute("href"))));
  $("#versao").textContent = D.version;
  $("#n-comandos").textContent = D.counts.commands; $("#n-testes").textContent = "mais de " + D.counts.tests.toLocaleString("pt-BR");
})();

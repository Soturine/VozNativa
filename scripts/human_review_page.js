"use strict";
const D = JSON.parse(document.getElementById("data").textContent), $ = i => document.getElementById(i), KEY = "vn-review-" + D.package;
const CODE = {A: "A", B: "B", equal: "E", neither: "N"}, CHOICES = [["A", "Texto A"], ["B", "Texto B"], ["equal", "Tanto faz"], ["neither", "Nenhum dos dois"]];
const pairs = Object.fromEntries(D.pairs.map(p => [p.id, p]));
let S = null;
try { S = JSON.parse(localStorage.getItem(KEY)) } catch (e) {}
if (!S || !S.order) {
  const order = D.pairs.map(p => p.id);                   // each person starts elsewhere, so that every pair is read by somebody
  for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]] }
  const id = [...crypto.getRandomValues(new Uint8Array(6))].map(x => x.toString(16).padStart(2, "0")).join("");
  S = {id, who: "", invite: "", order, at: 0, answers: {}};
}
const invite = (new URLSearchParams(location.search).get("c") || "").replace(/[^\w-]/g, "").slice(0, 30);
if (invite) S.invite = invite;
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)) } catch (e) {} };
const complete = id => D.questions.every(q => (S.answers[id] || {})[q.id]);
const read = () => S.order.filter(complete).length;
const answer = () => S.answers[S.order[S.at]] = S.answers[S.order[S.at]] || {};
const view = name => { for (const s of ["start", "read", "end"]) $(s).hidden = s !== name; window.scrollTo(0, 0) };

function show() {
  const id = S.order[S.at], p = pairs[id], r = S.answers[id] || {}, m = p.original.match(/^\[Pedido: ([^\n]*)\]\n+([^]*)$/), inBlock = S.at % D.block;
  const size = Math.min(D.block, S.order.length - (S.at - inBlock));
  $("pos").textContent = "Texto " + (inBlock + 1) + " de " + size; $("bar").max = size; $("bar").value = inBlock;
  $("ask").textContent = m ? m[1] : ""; $("ask").hidden = $("ask").previousElementSibling.hidden = !m;
  $("o").textContent = m ? m[2] : p.original; $("a").textContent = p.a; $("b").textContent = p.b; $("note").value = r.note || ""; $("warn").textContent = "";
  $("q").textContent = "";
  for (const q of D.questions) {
    const f = document.createElement("fieldset"), l = document.createElement("legend"), c = document.createElement("div");
    l.textContent = q.text; c.className = "choices"; f.append(l, c);
    for (const [v, t] of CHOICES) {
      const b = document.createElement("label"), i = document.createElement("input");
      i.type = "radio"; i.name = q.id; i.value = v; i.checked = r[q.id] === v;
      i.onchange = () => { answer()[q.id] = v; $("warn").textContent = ""; keep() };
      b.append(i, t); c.append(b);
    }
    $("q").append(f);
  }
  const w = (D.credits || {})[id]; $("credit").textContent = "";
  if (w) {
    const link = document.createElement("a"); link.href = w.url; link.target = "_blank"; link.rel = "noopener noreferrer"; link.textContent = w.title;
    $("credit").append("Texto original: ", link, (w.people.length ? ", de " + w.people.join(", ") : "") + ((w.translators || []).length ? ", tradução de " + w.translators.join(", ") : "") + ". Global Voices, licença CC BY 3.0. Os textos A e B foram feitos a partir dele por um programa.");
  }
  $("prev").hidden = S.at === 0; view("read"); $("pos").focus({preventScroll: true}); keep();
}
function end() {
  const n = read(), all = n === S.order.length;
  $("endtitle").textContent = n ? "Obrigado! Falta só enviar." : "Você ainda não respondeu nenhum texto.";
  $("endtext").textContent = n ? "Você respondeu " + n + (n === 1 ? " texto. " : " textos. ") + (all ? "Foram todos!" : "Envie agora. Se quiser ler mais depois, é só enviar de novo: vale o último envio.") : "";
  $("send").textContent = D.form ? "Enviar respostas" : "Baixar minhas respostas"; $("send").hidden = !n; $("filenote").hidden = !n || !D.form;
  $("more").hidden = all; $("more").textContent = n ? "Ler mais" : "Voltar aos textos"; $("back").hidden = !n; $("sent").textContent = "";
  view("end"); $("endtitle").focus({preventScroll: true});
}
function save() {
  const o = {kind: "voznativa.blind_form_answers", package: D.package, id: S.id, invite: S.invite, reviewer: S.who.trim(), answers: S.answers};
  const u = URL.createObjectURL(new Blob([JSON.stringify(o, null, 1)], {type: "application/json"})), x = document.createElement("a");
  x.href = u; x.download = "respostas-revisao.json"; x.click(); setTimeout(() => URL.revokeObjectURL(u), 1000);
}
function fields() {
  const marks = D.pairs.map(p => D.questions.map(q => CODE[(S.answers[p.id] || {})[q.id]] || "-").join("")).join("");
  const notes = D.pairs.map(p => [p.id, ((S.answers[p.id] || {}).note || "").replace(/\s+/g, " ").trim()]).filter(x => x[1]);
  return {who: S.who.trim() || "sem apelido", answers: ["v1", D.package, S.id, S.invite || "-", marks].join(" "), notes: notes.map(x => x.join(": ")).join("\n")};
}
function send() {
  if (!D.form) return save();
  const f = $("form"), values = fields(); f.action = D.form.action; f.textContent = "";
  for (const k in values) { const i = document.createElement("textarea"); i.name = D.form[k]; i.value = values[k]; i.hidden = true; f.append(i) }
  f.submit();
  $("sent").textContent = "Abriu uma página do Google dizendo “Sua resposta foi registrada”? Então chegou, e você já pode fechar tudo. Se não abriu, tente de novo ou baixe o arquivo abaixo.";
}
$("privacy").textContent = D.form ? "Quando você clicar em Enviar, o apelido, as marcações e os comentários vão para um formulário do Google de quem cuida desta pesquisa. Antes disso, tudo fica só neste aparelho. Não pedimos e-mail nem nome."
  : "Tudo fica só neste aparelho até você baixar o arquivo no fim e mandar a quem convidou você. Nada é mandado pela internet.";
$("who").value = S.who; $("who").oninput = e => { S.who = e.target.value; keep() };
if (Object.keys(S.answers).length) $("go").textContent = "Continuar";
$("go").onclick = show; $("note").oninput = e => { answer().note = e.target.value; keep() };
$("next").onclick = () => {
  if (!complete(S.order[S.at])) { $("warn").textContent = "Faltou responder: marque uma opção em cada pergunta."; return }
  const stop = (S.at + 1) % D.block === 0 || S.at === S.order.length - 1; if (S.at < S.order.length - 1) S.at++; keep(); stop ? end() : show();
};
$("prev").onclick = () => { S.at--; show() }; $("stop").onclick = end; $("send").onclick = send; $("save").onclick = save; $("more").onclick = show;
$("back").onclick = () => { S.at = 0; show() };

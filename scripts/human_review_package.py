#!/usr/bin/env python3
"""The human review of the 1.0 gates as two pages a person opens in a browser, with nothing to install (v0.24 F8).

``voznativa blind-review`` needs Python, a terminal and a signing key: right for a contributor, a wall for a reader
invited to judge texts. This makes two self-contained HTML files:

* ``revisao-cega.html`` (H1): the pairs of a ``blind-tasks`` file, with opaque numbers and no arm name. With ``--form`` the
  answers go to a Google form of the maintainer when the person clicks to send (v0.110); without it, nothing leaves the page;
* ``pedidos-novos.html`` (H2): a form in which someone outside the project writes requests for the holdout.

Each page can save a JSON file that the person sends back. The answers are not signed: the summary says so, and counts each
person once. The task file (which names the arms) stays with the maintainer, never in the repository or in the page.

    python scripts/human_review_package.py build --tasks tasks.json --out <folder>
    python scripts/human_review_package.py summary --tasks tasks.json respostas.csv resposta-2.json
    python scripts/human_review_package.py holdout pedidos-1.json --out live_tasks.json
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from voznativa.blind import ANSWERS, QUESTIONS  # noqa: E402
from voznativa.review import content_hash  # noqa: E402

MIN_PAIRS = 30          # C2_HUMAN_REVIEW.md: no claim below this many pairs per question
MIN_PEOPLE = 2

STYLE = """<style>
:root{color-scheme:light dark;--bg:#fbfaf7;--fg:#1f2328;--soft:#5d646c;--line:#d5d2ca;--card:#fff;--acc:#1c5d99}
@media (prefers-color-scheme:dark){:root{--bg:#16181b;--fg:#e8e6e1;--soft:#a3a9b0;--line:#3a3f45;--card:#1f2226;--acc:#7db7ea}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.55 Georgia,serif}
main{max-width:1060px;margin:0 auto;padding:24px 16px 80px}h1{font-size:1.6rem;margin:.2em 0}h2{font-size:1.1rem}
.soft{color:var(--soft)}.text{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:720px){.pair{grid-template-columns:1fr}}
fieldset{border:1px solid var(--line);border-radius:6px;margin:14px 0;padding:10px 14px}legend{padding:0 6px}
fieldset label{display:inline-block;margin:4px 18px 4px 0}button,input,textarea{font:inherit;color:inherit}
button{background:var(--card);border:1px solid var(--acc);border-radius:6px;padding:8px 16px;cursor:pointer}
button:disabled{opacity:.45;cursor:default}:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
input[type=text],textarea{width:100%;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px}
nav{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:18px}
</style>"""

BLOCK = 6               # pairs read in one sitting: about 500 words each, some 20 minutes
CODE = {"A": "A", "B": "B", "E": "equal", "N": "neither"}
PLAIN = {"meaning": "Qual diz melhor o que o original diz, sem errar nem inventar?",   # the protocol's questions, for a lay reader
         "natural": "Qual parece mais natural, escrito por gente?", "send": "Se o pedido fosse seu, qual você usaria?"}

HOLDOUT_JS = """"use strict";const $=i=>document.getElementById(i),K="vn-holdout",FORM=JSON.parse($("data").textContent);let L=[{}];try{L=JSON.parse(localStorage.getItem(K))||L}catch(e){}
const F=[["request","O que você pede",2],["text","O texto",5],["keep","O que não pode mudar nem sumir (um item por linha, copiado do texto)",2],["wrong","O que seria um erro no resultado (em suas palavras)",2]];
const keep=()=>{try{localStorage.setItem(K,JSON.stringify(L))}catch(e){}};
function show(){$("list").textContent="";L.forEach((r,n)=>{const f=document.createElement("fieldset"),g=document.createElement("legend");g.textContent="Pedido "+(n+1);f.append(g);
for(const [k,t,h] of F){const p=document.createElement("p"),l=document.createElement("label"),a=document.createElement("textarea");a.rows=h;a.id=k+n;a.value=r[k]||"";a.oninput=()=>{r[k]=a.value;keep()};l.htmlFor=a.id;l.textContent=t;p.append(l,a);f.append(p)}
const p=document.createElement("label"),c=document.createElement("input");c.type="checkbox";c.checked=!!r.good;c.onchange=()=>{r.good=c.checked;keep()};p.append(c," Este texto já está bom: o certo é não mexer");f.append(p);$("list").append(f)})}
$("add").onclick=()=>{L.push({});keep();show();$("request"+(L.length-1)).focus()};
const ready=()=>{const r=L.filter(x=>(x.request||"").trim()&&(x.text||"").trim());if(!r.length)$("msg").textContent="Escreva ao menos um pedido com o texto.";return r};
$("save").onclick=()=>{const r=ready();if(!r.length)return;const u=URL.createObjectURL(new Blob([JSON.stringify({kind:"voznativa.holdout_requests",requests:r},null,1)],{type:"application/json"})),x=document.createElement("a");x.href=u;x.download="pedidos-novos.json";x.click();setTimeout(()=>URL.revokeObjectURL(u),1000);$("msg").textContent=r.length+" pedidos salvos."};
let ID=null;try{ID=localStorage.getItem(K+"-id")}catch(e){}
if(!ID){ID=[...crypto.getRandomValues(new Uint8Array(6))].map(x=>x.toString(16).padStart(2,"0")).join("");try{localStorage.setItem(K+"-id",ID)}catch(e){}}
$("send").hidden=!FORM;$("where").textContent=FORM?"Tudo fica neste aparelho até você clicar em Enviar. Aí os pedidos vão para um formulário do Google de quem cuida desta pesquisa. Não pedimos nome nem e-mail.":"Tudo fica neste navegador até você salvar o arquivo e enviá-lo a quem convidou você.";
$("send").onclick=()=>{const r=ready();if(!r.length)return;const f=$("form"),v={who:"pedidos novos",answers:"p1 "+ID+" "+JSON.stringify(r),notes:""};f.action=FORM.action;f.textContent="";
for(const k in v){const t=document.createElement("textarea");t.name=FORM[k];t.value=v[k];t.hidden=true;f.append(t)}f.submit();$("msg").textContent="Abriu uma página do Google dizendo “Sua resposta foi registrada”? Então chegou. Se quiser mandar mais, acrescente e envie de novo: vale o último envio."};show();
"""

HOLDOUT = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="%(csp)s"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">
<title>Pedidos novos de revisão de texto</title>%(style)s</head><body><main>
<h1>Pedidos novos de revisão de texto</h1>
<p>Escreva pedidos como você faria a alguém que revisa ou adapta textos em português do Brasil. Eles vão testar uma ferramenta que ainda não os viu, então escreva do seu jeito, sem perguntar como a ferramenta funciona.</p>
<ul><li>Varie: mensagem, e-mail, trabalho escolar, legenda, aviso, conto, texto técnico.</li>
<li>Inclua alguns textos que já estão bons e não precisam de mudança.</li>
<li><strong>Invente os textos.</strong> Não use mensagens reais, nomes de conhecidos, documentos de trabalho nem texto copiado.</li></ul>
<p class="soft">Dez pedidos já ajudam. <span id="where"></span></p>
<div id="list"></div><nav><button id="add">Acrescentar pedido</button><button id="send">Enviar pedidos</button><button id="save">Baixar os pedidos num arquivo</button><span id="msg" class="soft" aria-live="polite"></span></nav>
<form id="form" method="post" target="_blank" rel="noopener"></form></main><script id="data" type="application/json">%(form)s</script><script>%(script)s</script></body></html>"""


def form_pairs(tasks: dict) -> tuple[str, list[dict]]:
    """The package id and the pairs as the reviewer sees them: opaque numbers, never the arm or the task name."""
    pairs = [{"id": f"p{n:02}", "original": t["original"], "a": t["a"]["text"], "b": t["b"]["text"]}
             for n, t in enumerate(tasks["tasks"], 1)]
    return content_hash(json.dumps(pairs, ensure_ascii=False, sort_keys=True))[:16], pairs


def _policy(script: str, form: dict | None) -> str:
    """The page runs its own script and no other, loads nothing, and can only post to the form."""
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return (f"default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; base-uri 'none'; "
            f"form-action {'https://docs.google.com' if form else chr(39) + 'none' + chr(39)}")


def build(tasks: dict, form: dict | None = None, credits: dict | None = None) -> dict[str, str]:
    """``form``: where the answers go (``action`` and the field names ``who``, ``answers``, ``notes`` of a Google form); without
    it the person saves a file. ``credits``: case -> address, title and people of the original text."""
    package, pairs = form_pairs(tasks)
    data = {"package": package, "block": BLOCK, "pairs": pairs, "questions": [{"id": i, "text": PLAIN[i]} for i, _ in QUESTIONS]}
    if form:
        data["form"] = form
    if credits:
        data["credits"] = {p["id"]: credits[t["case"]] for p, t in zip(pairs, tasks["tasks"])}
    here = Path(__file__).resolve().parent
    script = (here / "human_review_page.js").read_text(encoding="utf-8")
    page = (here / "human_review_page.html").read_text(encoding="utf-8").replace("@CSP@", _policy(script, form)).replace("@BLOCK@", str(BLOCK))
    page = page.replace("@SCRIPT@", script)
    embedded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")     # no tag can close the data block
    return {"revisao-cega.html": page.replace("@DATA@", embedded), "pedidos-novos.html": HOLDOUT % {
        "style": STYLE, "script": HOLDOUT_JS, "csp": _policy(HOLDOUT_JS, form), "form": json.dumps(form)}}


def _rows(path: Path) -> list[dict]:
    raw = path.read_bytes()
    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            raw = z.read(next(n for n in z.namelist() if n.lower().endswith(".csv")))
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def form_requests(path: Path) -> list[dict]:
    """The requests written for the holdout, from the same form: the last sending of each person."""
    last: dict[str, dict] = {}
    for row in _rows(path):
        got = re.fullmatch(r"p1 (\w+) (\[.*\])", (row.get("Respostas") or "").strip(), re.S)
        try:
            requests = json.loads(got[2]) if got else None
        except json.JSONDecodeError:
            requests = None
        if requests:
            last.pop(got[1], None)
            last[got[1]] = {"kind": "voznativa.holdout_requests", "requests": requests}
    return list(last.values())


def form_answers(path: Path, tasks: dict) -> tuple[list[dict], int]:
    """The answers of the form, from the .csv (or the .zip with it) that Google saves: the last sending of each person, and
    how many rows are not an answer of the page."""
    _, pairs = form_pairs(tasks)
    last, other = {}, 0
    for row in _rows(path):
        got = re.fullmatch(r"v1 (\w+) (\w+) ([\w-]+) ([ABEN-]+)", (row.get("Respostas") or "").strip())
        if not got or len(got[4]) != len(pairs) * len(QUESTIONS):
            other += 1
            continue
        answers: dict[str, dict] = {}
        for n, mark in enumerate(got[4]):
            if mark != "-":
                answers.setdefault(pairs[n // len(QUESTIONS)]["id"], {})[QUESTIONS[n % len(QUESTIONS)][0]] = CODE[mark]
        for line in (row.get("Comentários") or "").splitlines():
            pid, _, note = line.partition(": ")
            if note and pid in {p["id"] for p in pairs}:
                answers.setdefault(pid, {})["note"] = note
        last.pop(got[2], None)
        last[got[2]] = {"kind": "voznativa.blind_form_answers", "package": got[1], "id": got[2], "answers": answers,
                        "invite": "" if got[3] == "-" else got[3], "reviewer": (row.get("Apelido") or "").strip()}
    return list(last.values()), other


def _interval(wins: int, n: int) -> list[float]:
    """Wilson 95% interval of a proportion."""
    z, p = 1.96, wins / n
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((mid - half) / (1 + z * z / n), 3), round((mid + half) / (1 + z * z / n), 3)]


def summary(tasks: dict, files: list[dict]) -> dict:
    """Per pair of arms and question. One vote per pair: the reviewers' majority, a tie of votes counted as a tie."""
    package, pairs = form_pairs(tasks)
    arms = {p["id"]: (t["a"]["arm"], t["b"]["arm"]) for p, t in zip(pairs, tasks["tasks"])}
    rejected, seen, votes, ids = [], set(), {}, set()
    for n, f in enumerate(files):
        digest = content_hash(json.dumps(f.get("answers"), ensure_ascii=False, sort_keys=True))
        reason = ("not an answer file" if f.get("kind") != "voznativa.blind_form_answers" else
                  "answers to another package" if f.get("package") != package else
                  "the same answers were already counted" if digest in seen else
                  "the same person was already counted" if f.get("id") and f["id"] in ids else None)
        if reason:
            rejected.append({"file": n, "reason": reason})
            continue
        seen.add(digest)
        ids.add(f.get("id"))
        for pid, answer in f["answers"].items():
            for qid, _ in QUESTIONS:
                if pid in arms and answer.get(qid) in ANSWERS.values():
                    votes.setdefault((pid, qid), []).append(answer[qid])
    table: dict[str, dict] = {}
    agree = both = 0
    for (pid, qid), vs in sorted(votes.items()):
        both += len(vs) > 1
        agree += len(vs) > 1 and len(set(vs)) == 1
        top = Counter(vs).most_common(2)
        choice = "equal" if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]
        a, b = arms[pid]
        x, y = sorted((a, b))
        cell = table.setdefault(f"{x} x {y}", {}).setdefault(qid, {x: 0, y: 0, "equal": 0, "neither": 0, "pairs": 0})
        cell["pairs"] += 1
        cell[{"A": a, "B": b}.get(choice, choice)] += 1
    enough = False
    for name, questions in table.items():
        x, y = name.split(" x ")
        for cell in questions.values():
            decided = cell[x] + cell[y]
            if cell["pairs"] >= MIN_PAIRS and len(seen) >= MIN_PEOPLE and decided:
                cell[f"share_{x}"], cell["interval_95"] = round(cell[x] / decided, 3), _interval(cell[x], decided)
                enough = True
    return {"kind": "voznativa.blind_form_summary", "package": package, "people": len(seen), "rejected": rejected,
            "by_arms": table, "answered_by_more_than_one": both, "unanimous": agree,
            "status": "MEASURED" if enough else "PILOT",
            "note": f"unsigned files, one person per file as far as this can tell; no share below {MIN_PAIRS} pairs and "
                    f"{MIN_PEOPLE} people: a pilot reads the protocol, it does not rank the arms"}


def holdout(files: list[dict]) -> dict:
    """Requests of the form as a task file for ``v014_live_campaign.py --tasks``."""
    tasks, problems = [], []
    for f in files:
        for r in f.get("requests") or []:
            tid = f"LH-{len(tasks) + 1:03}"
            keep = [k.strip() for k in (r.get("keep") or "").splitlines() if k.strip()]
            lost = [k for k in keep if k not in r["text"]]
            if lost:
                problems.append({"task": tid, "not_in_the_text": len(lost)})
            checks = {"keep": [k for k in keep if k in r["text"]]}
            if r.get("good"):
                checks["unchanged"] = True
            tasks.append({"id": tid, "expect": "no_change" if r.get("good") else "edit", "request": r["request"].strip(),
                          "text": r["text"], "checks": checks, "wrong": (r.get("wrong") or "").strip()})
    return {"kind": "voznativa.live_tasks", "tasks": tasks, "problems": problems,
            "note": "holdout written by people outside the project; freeze it in a commit before any session and never "
                    "use it to develop"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--tasks", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--form", help="JSON with the address and the field names of the Google form that receives the answers")
    b.add_argument("--credits", help="JSON with address, title and people of each original text")
    b.add_argument("--site", action="store_true", help="write revisao/index.html and pedidos/index.html, as the site has them")
    s = sub.add_parser("summary")
    s.add_argument("--tasks", required=True)
    s.add_argument("answers", nargs="+", help="files of the page (.json) or the answers saved from the form (.csv or .zip)")
    s.add_argument("--invites", help="count only these invitations, separated by commas (the ?c= of the link)")
    h = sub.add_parser("holdout")
    h.add_argument("requests", nargs="+")
    h.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    read = lambda p: json.loads(Path(p).read_text(encoding="utf-8-sig"))
    if args.command == "build":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        pages = build(read(args.tasks), *(read(p) if p else None for p in (args.form, args.credits)))
        if args.site:
            pages = {"revisao/index.html": pages["revisao-cega.html"], "pedidos/index.html": pages["pedidos-novos.html"]}
        for name, html in pages.items():
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            (out / name).write_text(html, encoding="utf-8", newline="\n")
            print(out / name)
    elif args.command == "summary":
        tasks, files, other = read(args.tasks), [], 0
        for p in map(Path, args.answers):
            if p.suffix.lower() == ".json":
                files.append(read(p))
            else:
                got, strange = form_answers(p, tasks)
                files, other = files + got, other + strange
        if args.invites:
            wanted = set(args.invites.split(","))
            other, files = other + sum(f.get("invite") not in wanted for f in files), [f for f in files if f.get("invite") in wanted]
        print(json.dumps(summary(tasks, files) | {"left_out_rows": other}, ensure_ascii=False, indent=1))
    else:
        files = []
        for p in map(Path, args.requests):
            files += [read(p)] if p.suffix.lower() == ".json" else form_requests(p)
        data = holdout(files)
        Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"tasks": len(data["tasks"]), "problems": data["problems"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

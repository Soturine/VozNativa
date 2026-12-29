#!/usr/bin/env python3
"""The table of real texts in docs/evaluation/CORPORA.md, made from the manifests in evals/ (v0.93).

    python scripts/corpora_table.py           # writes the table into the page
    python scripts/corpora_table.py --check   # fails when the page is older than the manifests
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "evaluation" / "CORPORA.md"
START, END = "<!-- corpora:start -->", "<!-- corpora:end -->"
# source in the manifest -> (what a reader calls it, kind of text, variety)
KNOWN = {
    "scielo-brasil-cc-by": ("[SciELO Brasil](https://www.scielo.br)", "artigo científico", "Brasil, com alguns autores de Portugal"),
    "scielo": ("[SciELO Brasil](https://www.scielo.br), em PDF", "artigo científico", "Brasil, com alguns autores de Portugal"),
    "globalvoices-pt": ("[Global Voices em Português](https://pt.globalvoices.org)", "reportagem, muitas traduzidas", "Brasil e Portugal"),
    "wikinoticias": ("[Wikinotícias](https://pt.wikinews.org)", "notícia", "Brasil"),
    "camara-dos-deputados": ("[Câmara dos Deputados](https://dadosabertos.camara.leg.br)", "discurso de plenário", "Brasil, vários estados"),
    "wikisource-pt": ("[Wikisource](https://pt.wikisource.org)", "livro, carta, discurso e lei antigos", "Brasil e Portugal"),
    "zenodo-docx-por": ("[Zenodo](https://zenodo.org), em Word", "documento acadêmico", "autores de vários países, sem separar"),
    "zenodo-pdf-por": ("[Zenodo](https://zenodo.org), em PDF", "documento acadêmico", "autores de vários países, sem separar"),
    "wikipedia-pt": ("[Wikipédia](https://pt.wikipedia.org)", "verbete com citação estrangeira", "Brasil e Portugal"),
}
WIKISOURCE = "obra em domínio público, transcrição CC BY-SA 4.0"
SAME = {"camara-discursos": "camara-dos-deputados"}


def _year(item: dict) -> str | None:
    """The year of the text itself; the date of a wiki revision is not one."""
    for value, shape in ((item.get("year"), r"((?:1[5-9]|20)\d\d)"), (item.get("when"), r"(20\d\d)-"), (item.get("pid"), r"S\d{4}-\d{3}[\dX]((?:19|20)\d\d)"), (item.get("url"), r"/(20\d\d)/\d\d/")):
        found = re.search(shape, str(value)) if value else None
        if found:
            return found[1]
    return None


def _number(n: int) -> str:
    return f"{n:,}".replace(",", ".") if n else "não contadas"


def table() -> str:
    rows: dict[str, dict] = {}
    for path in sorted({*(ROOT / "evals").glob("v*/*MANIFEST.json")}):
        data = json.loads(path.read_text(encoding="utf-8"))
        source = SAME.get(data.get("source"), data.get("source")) if isinstance(data.get("source"), str) else None
        if source not in KNOWN or not data.get("items"):
            continue
        row = rows.setdefault(source, {"texts": set(), "words": 0, "years": set(), "licenses": set(), "rounds": set()})
        for item in data["items"]:
            key = item.get("doi") or item.get("pid") or item.get("url") or (item.get("pageid"), item.get("sha256")) if item.get("doi") or item.get("pid") or item.get("url") or item.get("pageid") else (path.name, item["id"])
            if key in row["texts"]:
                continue                                        # a text that two rounds used counts once
            row["texts"].add(key)
            row["words"] += item.get("words") or 0
            row["years"].add(_year(item))
            row["licenses"].add(re.sub(r"^CC-BY-(\d)", r"CC BY \1", item["license"]) if item.get("license") else None)
        row["licenses"].add(None if any(row["licenses"] - {None}) else data.get("license"))
        row["rounds"].add(tuple(int(n) for n in re.findall(r"\d+", path.parent.name)))
    out = ["| Fonte | Tipo de texto | Variedade | Textos | Palavras | Ano dos textos | Licença |", "|---|---|---|---:|---:|---|---|"]
    for source, row in sorted(rows.items(), key=lambda r: -r[1]["words"]):
        name, kind, variety = KNOWN[source]
        years = sorted(row["years"] - {None})
        when = "sem ano no manifesto" if not years else years[0] if len(years) == 1 else f"{years[0]} a {years[-1]}"
        licence = {"public domain, naming the source": "domínio público, citando a fonte", "public domain, source cited": "domínio público, citando a fonte", "public domain works; transcription CC-BY-SA-4.0": WIKISOURCE, "public-domain texts; Wikisource transcriptions CC BY-SA 4.0": WIKISOURCE}
        names = sorted({licence.get(x, x.replace("CC-BY", "CC BY").replace("BY-SA-", "BY-SA ").replace("BY-3", "BY 3").replace("BY-4", "BY 4")) for x in row["licenses"] - {None}})
        out.append(f"| {name} | {kind} | {variety} | {_number(len(row['texts']))} | {_number(row['words'])} | {when} | {'; '.join(names)} |")
    return "\n".join(out)


def main() -> int:
    page = PAGE.read_text(encoding="utf-8").replace("\r\n", "\n")
    before, rest = page.split(START)
    old, after = rest.split(END)
    if "--check" in sys.argv:
        print("ok" if old.strip() == table().strip() else "docs/evaluation/CORPORA.md is older than the manifests: run scripts/corpora_table.py")
        return int(old.strip() != table().strip())
    PAGE.write_text(f"{before}{START}\n{table()}\n{END}{after}", encoding="utf-8", newline="\n")
    print(table())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

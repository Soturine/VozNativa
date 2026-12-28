#!/usr/bin/env python3
"""v0.66: "se ele propor", "tinha chego", "tratam-se de casos", "cujo o dono", "ela têm", "das 8h as 18h", "mandato de prisão".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v066_forms.py collect --split dev|conf|second|third|fourth|forms|forms2 --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v066_forms.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v066_forms.py sample|reach --dir <folder> [--take 25]
    python scripts/experiments/v066_forms.py score --labels <file> --dir <folder>

The work is that of ``v065_mixups.py``, with other patterns and pages: articles 4380805 to 5024908 of the Wikipedia of 01/12/2026 and talk
pages. ``--skip`` takes the folders of the earlier rounds: a page that any of them drew, article or talk, is left out.
"""
from __future__ import annotations

import bz2
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v065_mixups as mixups  # noqa: E402
from v065_mixups import base  # noqa: E402

_I = "ver|p[ôo]r|\\w*por|\\w*ter|fazer|trazer|dizer|querer|poder|saber|estar|haver|ser|ir|intervir|caber"
_CANDIDATE = re.compile(rf"\b(?:se|quando|que)\s+(?:eu|você|vocês|ele|ela|eles|elas|a\s+gente|nós)\s+(?:não\s+|se\s+)?(?:{_I})(?:em|mos)?\b|\b(?:tinha|tinham|havia|haviam|ter|teria)\s+(?:chego|trago|compro|perco|peço|faço)\b"
                        r"|\b(?:está|fica|ficou|é|são|era|estava|parece|sou|estou)\s+meias?\s+\w+[ao]s?\b|\b(?:proibid|necessári|permitid|obrigatóri)o\s+a\s+\w+(?:ção|são|dade|agem|ência|ância|ura|ise|ença|trada)\b"
                        r"|\b(?:tratam|precisam|necessitam)-se\s+d|\bse\s+tratam\s+d|\bcuj[oa]s?\s+[oa]s?\s|\bentre\s+eu\s+e\b|\be\s+eu\s+(?:não|há)\b|\bhá\s+(?:\w+\s+){1,3}atrás\b"
                        r"|\ba\s+(?:cima|baixo)\s*[.,;)]|\bpor\s+tanto,|\bcom\s+tudo,|\bem\s+fim[,.]|\bsobre\s+tudo\b|\bem\s+quanto\s+(?:isso|que|ele|o|a)\b|\bcom\s+migo\b|\bde\s+vagar\b|\b(?:porisso|denovo|oque|porfavor|porcausa)\b|\b(?:que|se|quando)\s+agente\s"
                        r"|\b(?:cidad[õã]es|degrais|troféis|chapéis|papéls|cristões|orgões|órgões|irmões|qualquers|lêm|crêm|seje|esteje|poblema|previlégio|beneficiente|reinvindica\w+|asterístico)\b"
                        r"|\b(?:ele|ela|você|isso|[oa]\s+[a-zà-ú]+)\s+(?:não\s+|também\s+)?(?:têm|vêm|contêm|mantêm|obtêm)\b|\bdas\s+\d+[\dh:]*\s*(?:horas\s*)?as\s+\d|\b(?:cheg|começ|inici|termin|marcad|previst|realizad|ocorr)\w+\s+as\s+\d"
                        r"|\ba\s+aquel[ea]s?\b|\bà\s+(?:domicílio|respeito|bordo|vapor|título|nível|cargo|princípio|critério|convite|pedido|gás|laser|álcool)\b|\bpor\s?qu[eê]\s*\?|\bo\s+por\s?qu[eê]\s+d|(?:^|[.!?:]\s)porque\s[^.!?]{3,90}\?|\baonde\s"
                        r"|\bassist\w+\s+[oa]s?\s+(?:jogo|filme|vídeo|episódio|série|programa|aula|partida|show|novela|peça)|\bobede\w+\s+[oa]s?\s|\bpref[ei]r\w+\s+[^.,]{2,40}\sdo\s+que\b|\bsegue\s+(?:em\s+)?anex"
                        r"|\bfragrante\b|\btráfego\s+(?:internacional\s+)?de\s+[dipace]|\bdescriminação\b|\bmandatos?\s+de\s+[spbic]|\binfringi[ur]\s+(?:um|a)|\bcomprimento\s+d[aeo]s?\s+(?:lei|dever|norma|regra|pena|meta|contrato|ordem|prazo)"
                        r"|\b(?:foram|serão|eram|sejam|estão|são)\s+\w{3,}(?:[ai]d|feit)[oa]\b|\b(?:foi|será|é)\s+\w+(?:[ai]d|feit)[oa]\s+(?:os|as|dois|duas|três|vári[oa]s|algu(?:ns|mas)|muit[oa]s)\s"
                        r"|\beminente\b|\bviajem\b|\bmau\s+\w+[ai]d[oa]s?\b|\bmal\s+(?:humor|caráter|gosto|exemplo|cheiro|uso|tempo|estado|desempenho|comportamento|sinal)\b|\bouve\s+(?:um|uma|algum|consenso|erro|problema|mudança|muit)", re.I | re.M)
_LATER = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2", ("0",)), base.LATER[1]]
# The first file of articles gave none: v0.55 had drawn from every page of it. This one is the split "third"
_ARTICLES = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", ("0",))]
_PLANT = {
    "participle_number": (r"(?:(?<=\bforam\s)|(?<=\bserão\s))[a-zà-ú]+(?:ad|id)[oa]s\b", lambda m: m[0][:-1]),
    "future_subjunctive": (r"(?<=\b(?:ele|ela|ocê) )(?:fizer|tiver|quiser|puder|estiver)\b", lambda m: {"fizer": "fazer", "tiver": "ter", "quiser": "querer", "puder": "poder", "estiver": "estar"}[m[0]]),
    "cujo_article": (r"\bcuj[oa]s?(?=\s+[a-zà-ú]{4,})", lambda m: m[0] + " " + m[0][3:]),
    "needed_agreement": (r"\b(?:necessári|proibid|permitid)a(?=\s+a\s+[a-zà-ú]+(?:ção|são|dade|agem|ência|ância|ura|ise)\b)", lambda m: m[0][:-1] + "o"),
    "impersonal_se": (r"\b(?:[Tt]rata|[Pp]recisa)-se(?=\s+d[aeo]s?\b)", lambda m: m[0].replace("a-", "am-")),
    "singular_accent": (r"\b(?:tem|vem|contém|mantém)\b", lambda m: m[0].replace("ém", "êm").replace("em", "êm") if m[0] in ("tem", "vem") else m[0].replace("ém", "êm")),
    "hour_crase": (r"\bàs(?=\s+\d{1,2}(?:h|:\d\d))", "as"), "crase_aquele": (r"\bàquel[ea]s?\b", lambda m: "a a" + m[0][1:]),
    "ago_twice": (r"\bhá\s+(?:\w+\s+)?(?:anos|dias|meses|semanas)\b(?!\s+atrás)", lambda m: m[0] + " atrás"),
    "word_division": (r"\b(?:portanto(?=,)|acima(?=[.,])|abaixo(?=[.,])|de novo|por isso|o que)\b", lambda m: {"portanto": "por tanto", "acima": "a cima", "abaixo": "a baixo"}.get(m[0]) or m[0].replace(" ", "")),
    "why_form": (r"\bPor que(?=\s+(?:não|você|o|a|os|as|é)\s[^.?!]{3,60}\?)", "Porque"),
    "onde_aonde": (r"\bonde(?=\s+(?:está|fica|mora|nasceu|é|há)\b)", "aonde"), "verb_government": (r"(?<=\bassistir )(?:ao|à|aos|às)(?=\s+(?:jogo|filme|vídeo|episódio|série|programa|aula|partida|show))", lambda m: {"ao": "o", "à": "a", "aos": "os", "às": "as"}[m[0]]),
}


def _where_a_form_is(job: tuple) -> list[dict]:
    """The split "forms": nobody reads these. The rules themselves choose the paragraphs, and each form they offer is put in place."""
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import forms
    from voznativa.text import sentences
    (source, name, spaces, *_), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None:
            pageid = page.find("{*}id").text
            found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n"))
                      if len(p.split()) >= 6 and any(fix for s in sentences(p) for *_, fix in forms.find(s.text))]
        root.clear()
    return found


def _collect(job: tuple) -> list[dict]:
    base.CANDIDATE, base.LATER = _CANDIDATE, _LATER
    return base._collect(job)


def main() -> int:
    mixups._CANDIDATE, mixups._LATER, mixups._THIRD, mixups._PLANT = _CANDIDATE, _LATER, _ARTICLES, _PLANT
    skip = []
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    if "fourth" in sys.argv:                                            # earlier rounds used this file for other rules; nobody read it for these
        mixups._THIRD = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles2.xml-p105696p513712.bz2", ("0",), 0)]
        sys.argv[sys.argv.index("fourth")] = "third"
    forms_only = next((name for name in ("forms", "forms2") if name in sys.argv), None)
    if forms_only:
        files = {"forms": ("3.xml-p513713p1629224", "4.xml-p1629225p2880804", "1.xml-p1p105695"), "forms2": ("6.xml-p5024909p6524908", "5.xml-p2880805p4380804", "5.xml-p4380805p5024908")}[forms_only]
        mixups._THIRD = [("articles", f"{base.DUMPS}ptwiki-20261201-pages-articles{name}.bz2", ("0",)) for name in files]
        sys.argv[sys.argv.index(forms_only)] = "third"
    if "collect" not in sys.argv:
        return mixups.main()
    import v066_forms as again
    mixups._collect = again._where_a_form_is if forms_only else again._collect
    done, folder = mixups.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = {tuple(p["id"].split(":")[:2]) for s in skip for p in json.loads((s / "paragraphs.json").read_text(encoding="utf-8"))}
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if tuple(p["id"].split(":")[:2]) not in seen]
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    return done


if __name__ == "__main__":
    raise SystemExit(main())

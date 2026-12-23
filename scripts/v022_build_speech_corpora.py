#!/usr/bin/env python3
"""Speech stratum for the v0.22 round (O1): dated floor speeches of the Câmara dos Deputados, 2023 and 2024.

Every fresh set since v0.13 came from Wikinotícias and SciELO, two written, edited genres. This one is spoken
Portuguese as the stenographers wrote it down. Selection, written here and committed before any speech is read:

* the people who held a seat in the 57th legislature, from the open-data API, one row per id, sorted by id and
  shuffled with seed 23; walking that order, ``speech-2024`` and ``speech-2023`` take alternate people, so nobody is
  in both sets;
* for each person, the first speech of the year (by date) that was spoken and not revised: the transcript opens with
  the stenographers' note "Sem revisão do orador" (or "da oradora"). A text handed in writing ("DISCURSO
  ENCAMINHADO", "DISCURSO NA ÍNTEGRA ENCAMINHADO") is not speech and is passed over;
* the opening label (name, party, state) is removed; the text is cut at the last sentence end before ``MAX_WORDS``;
  fewer than ``MIN_WORDS`` words is passed over;
* at most ``PER_STATE`` items per state, ``TARGET`` items per set.

The state is the one that elected the person, not where the person is from: it balances the sample and is never used as
regional evidence. Names and parties are not recorded in the manifest. Text goes to ``~/.voznativa/<corpus>/items.jsonl``;
the repository gets only manifests in ``evals/v022/`` (never text).

Terms read on 2026-12-23 (https://www2.camara.leg.br/termo-de-uso-e-politica-de-privacidade, item 29): "Todas as
informações publicadas no Portal da Câmara são de domínio público, gratuitas e podem ser reproduzidas desde que citada a
fonte 'Câmara dos Deputados' e a autoria da informação, quando houver."

    python scripts/v022_build_speech_corpora.py
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from v0105_build_corpus import item  # noqa: E402

API = "https://dadosabertos.camara.leg.br/api/v2/"
HEADERS = {"User-Agent": "corpus-research-client/1.0", "Accept": "application/json"}
SEED, TARGET, PER_STATE, MIN_WORDS, MAX_WORDS = 23, 100, 8, 120, 400
YEARS = {"speech-2024": 2024, "speech-2023": 2023}
PREFIX = {"speech-2024": "o24", "speech-2023": "o23"}
MANIFESTS = ROOT / "evals" / "v022"
LABEL = re.compile(r"^\s*[OA] SRA?\.\s.{3,160}?\(((?:[^()]|\([^()]*\))*)\)\s*[-–]\s*", re.S)


def get(url: str) -> dict:
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
                return json.load(r)
        except Exception:                                     # noqa: BLE001 - network: wait and try again
            time.sleep(2 * (attempt + 1))
    return {"dados": None}


def spoken(transcript: str) -> str | None:
    """The speech without its label, or None when it was handed in writing or revised."""
    m = LABEL.match(transcript)
    if not m or not re.search(r"Sem revisão d[oa] orador", m.group(1)):
        return None
    return re.sub(r"[ \t]+", " ", transcript[m.end():]).strip()


def cut(text: str) -> str:
    if len(text.split()) <= MAX_WORDS:
        return text
    head = re.match(r"(?:\s*\S+){%d}" % MAX_WORDS, text).group(0)
    end = max(head.rfind(p) for p in (". ", "! ", "? ", ".\n", "!\n", "?\n"))
    return head[:end + 1] if end > 0 else head


def first_speech(person: dict, year: int) -> dict | None:
    url = (f"{API}deputados/{person['id']}/discursos?dataInicio={year}-01-01&dataFim={year}-12-31&itens=100"
           "&ordem=ASC&ordenarPor=dataHoraInicio")
    data = get(url)["dados"]
    if data is None:
        return {"error": True}
    for d in sorted(data, key=lambda x: x.get("dataHoraInicio") or ""):
        text = spoken(d.get("transcricao") or "")
        if text and len(text.split()) >= MIN_WORDS:
            return {"id": person["id"], "state": person["siglaUf"], "when": d["dataHoraInicio"],
                    "kind": d.get("tipoDiscurso"), "text": cut(text)}
    return None


def main() -> int:
    people = {}
    for p in get(API + "deputados?idLegislatura=57&itens=1000&ordem=ASC&ordenarPor=id")["dados"]:
        people.setdefault(p["id"], p)
    order = [people[i] for i in sorted(people)]
    random.Random(SEED).shuffle(order)
    halves = {"speech-2024": order[0::2], "speech-2023": order[1::2]}
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    for name, half in halves.items():
        with ThreadPoolExecutor(3) as pool:                   # three at a time: gentle with a public service
            found = list(pool.map(lambda p, y=YEARS[name]: first_speech(p, y), half))
        kept, states, skipped = [], Counter(), Counter()
        for f in found:                                       # the order of the shuffle, whatever finished first
            if f is None or f.get("error"):
                skipped["unavailable" if f else "no_spoken_speech"] += 1
            elif states[f["state"]] >= PER_STATE:
                skipped["state_full"] += 1
            elif len(kept) < TARGET:
                states[f["state"]] += 1
                kept.append(f)
        out = Path(f"~/.voznativa/fire-trial-{name}/items.jsonl").expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        manifest = []
        with out.open("w", encoding="utf-8") as fh:
            for n, f in enumerate(kept, 1):
                it = item("camara-discursos", "speech", "fala transcrita", f["text"], "public_domain",
                          f"{API}deputados/{f['id']}/discursos ({f['when']})", f["kind"])
                it["id"] = f"{PREFIX[name]}-{n:04d}"
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
                manifest.append({"id": it["id"], "speaker_id": f["id"], "when": f["when"], "elected_by": f["state"],
                                 "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
        summary = {"people": len(half), "kept": len(kept), "skipped": dict(skipped), "states": len(states),
                   "words": sum(m["words"] for m in manifest)}
        (MANIFESTS / f"{name.replace('-', '_').upper()}_MANIFEST.json").write_text(json.dumps({
            "kind": "voznativa.corpus_manifest", "source": "camara-discursos", "license": "public domain, source cited",
            "role": "development" if name == "speech-2024" else "fresh_holdout",
            "attribution": "Câmara dos Deputados, Dados Abertos (https://dadosabertos.camara.leg.br)",
            "selection": {"rule": "scripts/v022_build_speech_corpora.py", "seed": SEED, "target": TARGET,
                          "per_state": PER_STATE, "min_words": MIN_WORDS, "max_words": MAX_WORDS, **summary},
            "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(name, json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

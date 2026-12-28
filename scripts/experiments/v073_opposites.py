#!/usr/bin/env python3
"""v0.73: does ``compare`` ask about a word put in the place of its opposite, and does it leave right rewrites alone?

    python -X utf8 scripts/experiments/v073_opposites.py --old-src <checkout> --tasks <dir>/tasks.json ... --out <folder>

Takes the texts that real sessions delivered. Every ``opposite_word`` is written to be read (``asked.txt``). Then it puts, in each text, the
opposite in the place of one word drawn at random. "Pointed at" is a new alert about that sentence, or a text that starts to fail.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
# written by hand, apart from the rule: only words whose opposite fits in the same place without touching the rest of the sentence
SWAPS = """favorável contrário|culpado inocente|culpada inocente|bem mal|mais menos|muito pouco|muitos poucos|muitas poucas|alto baixo|alta baixa|altos baixos|altas baixas|fácil difícil
facilidade dificuldade|facilitar dificultar|forte fraco|fortes fracos|fortalecer enfraquecer|rico pobre|cheio vazio|novo velho|nova velha|novos velhos|novas velhas|vivo morto|cedo tarde
seguro perigoso|segura perigosa|segurança insegurança|presente ausente|presença ausência|verdadeiro falso|verdadeira falsa|quente frio|longo curto|longa curta|lento rápido|rápido lento
rápida lenta|grande pequeno|grandes pequenos|venceu perdeu|vencer perder|vitória derrota|entrou saiu|entrar sair|entrada saída|prendeu soltou|presos soltos|preso solto|apareceu desapareceu
construir destruir|construção destruição|confirmou negou|confirmar negar|admitiu negou|concordou discordou|apoio crítica|apoiar criticar|defendeu atacou|defende critica|defender criticar
lembrou esqueceu|comprou vendeu|comprar vender|compra venda|sobreviveu morreu|nasceu morreu|avançou recuou|avanço recuo|manteve suspendeu|manter suspender|público privado|pública privada
públicos privados|públicas privadas|gratuito pago|gratuita paga|interno externo|interna externa|interior exterior|dentro fora|acima abaixo|antes depois|direita esquerda|direito esquerdo
norte sul|sul norte|leste oeste|feminino masculino|masculino feminino|máximo mínimo|mínimo máximo|superior inferior|vantagem desvantagem|amigos inimigos|aliados adversários|paz guerra
guerra paz|temporário permanente|temporária permanente|provisória definitiva|definitiva provisória|obrigatório opcional|simples complexo|simples complicado|maioria minoria|legal ilegal
ilegal legal|suficiente insuficiente|possível impossível|regular irregular|irregular regular|justo injusto|feliz infeliz|necessário desnecessário|necessária desnecessária|favoráveis contrários""".replace("\n", "|")


def plant(source: str, text: str, seed: int) -> list[tuple[str, str]]:
    found = []
    for pair in SWAPS.split("|"):
        a, b = pair.split()
        if not re.search(rf"(?<![\w-]){a}(?![\w-])", source):       # nothing in the source says otherwise
            continue
        for m in re.finditer(rf"(?<![\w-]){a}(?![\w-])", text):
            if text[:m.start()].count('"') % 2 == 0 and text[:m.start()].count("“") == text[:m.start()].count("”"):
                found.append((f"{a} -> {b}", text[:m.start()] + b + text[m.end():]))
    return random.Random(seed).sample(found, min(1, len(found)))


def _use(src: str) -> None:
    sys.path[:] = [src] + [p for p in sys.path if not (Path(p or ".") / "voznativa").is_dir()]
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__


def _one(job: tuple) -> tuple:
    from voznativa.compare import compare
    source, text, cut, planted = job
    begun = time.process_time()
    report = compare(source, text, omission_allowed=cut)
    spent = time.process_time() - begun
    said = lambda r: Counter((i["code"], i["severity"], i.get("label") or "", i["message"][:120]) for i in r["issues"] if i["severity"] in ("major", "critical"))
    before, out = said(report), []
    for _, other in planted:
        r = compare(source, other, omission_allowed=cut)
        out.append((r["status"] == "fail" != report["status"] or bool(said(r) - before), any(i[0] == "opposite_word" for i in said(r) - before)))
    return report["status"], sorted((k, v) for k, v in before.items() if k[0] != "opposite_word"), [i for i in report["issues"] if i["code"] == "opposite_word"], spent, out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--old-src", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, nargs="+", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    sys.path[:0] = [str(HERE), str(HERE.parents[1])]
    from v051_moved_words import sessions
    asked_a_cut = {k for k, _, _ in sessions(a.tasks, True)}
    pairs = [(k, s, t) for k, s, t in sessions(a.tasks, False) if s != t]
    jobs = [(s, t, k in asked_a_cut, plant(s, t, n)) for n, (k, s, t) in enumerate(pairs)]
    sides = []
    for src in (a.old_src, a.src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(a.workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(_one, jobs, chunksize=4)))
    count, asked, silent = Counter(), [], []
    for (key, _, _), (_, _, _, planted), old, new in zip(pairs, jobs, *sides):
        count["texts"] += 1
        count["texts with opposite_word"] += bool(new[2])
        count["fail in one only"] += (old[0] == "fail") != (new[0] == "fail")
        count["another alert changed"] += old[1] != new[1]
        asked += [(key, i) for i in new[2]]
        for (words, other), x, y in zip(planted, old[4], new[4]):
            count["planted"] += 1
            count["planted, pointed at by the old"] += x[0]
            count["planted, pointed at by the new"] += y[0]
            count["planted, opposite_word"] += y[1]
            silent += [] if y[0] else [(key, words, other)]
    print("seconds of compare, old and new:", *(round(sum(r[3] for r in side), 1) for side in sides))
    for k in sorted(count):
        print(k, count[k])
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "asked.txt").write_text("\n\n".join(f"#{n} {k} | {i['before']} | {i['after']}\n O: {i['location']['source_sentence']}\n T: {i['location']['candidate_sentence']}"
                                                 for n, (k, i) in enumerate(asked, 1)), encoding="utf-8")
    (a.out / "silent.json").write_text(json.dumps(silent, ensure_ascii=False, indent=0), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""v0.95: what tells a slip of the fingers from a rare word that is right ("enfretamento" from "chancelamento").

    python scripts/experiments/v095_typo_signs.py <counts.json> [<counts.json> ...]

The counts are the ones ``v094_word_spread.py`` writes: in how many pages of the Portuguese Wikipedia each word is. Out of them come the two lists of
``voznativa/data/typo_signs_pt_br.json``: the sequences of three letters that Portuguese words have, and the words that are so common that something
one letter away from them is far more likely a slip of them than a word of its own. Only word forms and letters; no sentence of any page.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import oldspelling  # noqa: E402

IN_WORDS, PAGES_OF_A_WORD, PAGES_OF_A_COMMON_ONE = 5, 20, 10000


def main() -> int:
    pages: Counter = Counter()
    for path in sys.argv[1:]:
        pages.update(json.loads(Path(path).read_text(encoding="utf-8"))["words"])
    in_words: Counter = Counter()
    for word, n in pages.items():
        if n >= PAGES_OF_A_WORD and word.isalpha():
            around = f"^{oldspelling._folded(word).replace('ç', 'c')}$"
            in_words.update(around[i:i + 3] for i in range(len(around) - 2))
    common = sorted(w for w, n in pages.items() if n >= PAGES_OF_A_COMMON_ONE and len(w) >= 6 and oldspelling.is_current(w))
    sequences = sorted(s for s, n in in_words.items() if n >= IN_WORDS)
    (ROOT / "voznativa" / "data" / "typo_signs_pt_br.json").write_text(json.dumps({"schema_version": "1", "evidence": {"level": "editorial", "limits": "Letters of an encyclopedia; words of other trades are missing."}, 
        "about": "What tells a slip of the fingers from a rare word: the sequences of three letters that Portuguese words have (^ and $ are the ends of the word), and the words that are the most common.",
        "basis": "Counted in the pages of the Portuguese Wikipedia (CC BY-SA) by scripts/experiments/v095_typo_signs.py. Only letters and word forms; no sentence of any page.",
        "sequences": " ".join(sequences), "common": " ".join(common)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(sequences), "sequences", len(common), "common words")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

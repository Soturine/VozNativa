"""Integral round: the gate gives the same answer for the same input in every process.

Found while replaying the 427-text offline campaign: on two real items ``sentence_not_carried`` came and went
between runs of the same code (2 of 12 and 4 of 12 ``PYTHONHASHSEED`` values on 0.12.0rc1). The local
containment check kept the three candidate sentences with the most content words of a source sentence, and
ties among them followed the iteration order of a set of strings, which depends on the hash seed. Ties are now
broken by position. **Mechanism** test (the tie order is the defect) plus a capability check on ``compare``.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ("0", "1", "2", "3", "5", "8", "13", "21")

# Six content stems; candidate sentences 0, 2, 4 and 6 carry one each (separated by filler), sentences 8 and 9
# are adjacent and carry one each. Six sentences tie at one stem: which three are kept decides whether the
# adjacent pair (2 of 6) is looked at.
PROBE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from types import SimpleNamespace as N
from voznativa.compare import _local_containment
stems = {"alfa", "bravo", "charlie", "delta", "echo", "foxtrot"}
layout = {0: {"alfa"}, 2: {"bravo"}, 4: {"charlie"}, 6: {"delta"}, 8: {"echo"}, 9: {"foxtrot"}}
entries = [N(stems=sorted(layout.get(j, set()) | {f"filler{j}"})) for j in range(10)]
index = {}
for j, e in enumerate(entries):
    for s in set(e.stems):
        index.setdefault(s, []).append(j)
print(json.dumps(_local_containment(stems, N(entries=entries), index)))
"""


def run(seed: str, code: str, *args: str) -> str:
    env = dict(os.environ, PYTHONHASHSEED=seed)
    env.pop("PYTHONPATH", None)
    done = subprocess.run([sys.executable, "-c", code, str(ROOT), *args], capture_output=True, text=True,
                          env=env, timeout=120)
    if done.returncode:
        raise AssertionError(done.stderr[-2000:])
    return done.stdout.strip()


class SameAnswerEveryProcess(unittest.TestCase):
    def test_tied_candidate_sentences_do_not_depend_on_the_hash_seed(self):
        answers = {run(seed, PROBE) for seed in SEEDS}
        self.assertEqual(len(answers), 1, answers)

    def test_compare_report_is_identical_across_seeds(self):
        code = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from voznativa.compare import compare
o = ("A cooperativa comprou sementes de milho crioulo na feira regional. O tesoureiro registrou a compra no "
     "caderno de caixa da horta. A colheita de abril abasteceu a cozinha comunitária durante seis semanas. "
     "Os voluntários dividiram as tarefas de irrigação por turnos semanais.")
c = ("A cooperativa comprou sementes de milho crioulo na feira regional. A colheita de abril abasteceu a "
     "cozinha comunitária durante seis semanas. Os voluntários dividiram as tarefas de irrigação por turnos.")
r = compare(o, c)
print(json.dumps([r["status"], sorted((i["code"], i["severity"]) for i in r["issues"])], ensure_ascii=False))
"""
        answers = {run(seed, code) for seed in SEEDS}
        self.assertEqual(len(answers), 1, answers)


if __name__ == "__main__":
    unittest.main()

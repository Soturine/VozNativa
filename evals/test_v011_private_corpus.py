"""v0.11 CP2 (VN-L17/L19, Q05): the private Human Evidence Corpus contract.

Every fixture here is synthetic and written to a temporary directory outside the
checkout. The tests check refusal by default, isolation from Git working trees,
path escapes, revocation, sealed holdout, grouping of versions, unseen authors,
aggregate suppression, and that no message carries the root path or text.
"""
import json
import os
import subprocess
import tempfile
import sys
import unittest
import zlib
from pathlib import Path
from unittest import mock

from voznativa.corpus.private import ENV, PrivateCorpus, PrivateCorpusError

ALL = {"READ": True, "EXTRACT": True, "STORE": True, "CALIBRATE": True, "ANNOTATE": True, "EVALUATE": True,
       "SEND_EXTERNAL": True, "PUBLISH_AGGREGATES": True, "TRAIN": True}
LOCAL = {"READ": True, "CALIBRATE": True, "EVALUATE": True}
SECRET_LINE = "texto sintético de teste número"


def build(root: Path, docs: list[dict], texts: dict[str, str]) -> Path:
    (root / "metadata").mkdir(parents=True)
    (root / "normalized").mkdir()
    for doc_id, text in texts.items():
        (root / "normalized" / f"{doc_id}.txt").write_text(text, encoding="utf-8")
    for d in docs:
        d.setdefault("path", f"normalized/{d['id']}.txt")
    (root / "metadata" / "manifest.json").write_text(json.dumps(
        {"kind": "voznativa.private_corpus", "schema_version": 1, "documents": docs}), encoding="utf-8")
    return root


def words(seed: int, n: int = 60) -> str:
    return " ".join(f"{SECRET_LINE} {seed} palavra{(seed * 7 + i) % 97}" for i in range(n))


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "corpus"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def corpus(self, docs, texts):
        build(self.root, docs, texts)
        return PrivateCorpus.open(self.root)


class Opening(Base):
    def test_nothing_configured_fails_closed(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            with self.assertRaises(PrivateCorpusError):
                PrivateCorpus.open()

    def test_environment_variable_is_used(self):
        build(self.root, [{"id": "d1"}], {"d1": "x"})
        with mock.patch.dict(os.environ, {ENV: str(self.root)}):
            self.assertEqual(PrivateCorpus.open().document_ids, ["d1"])

    def test_root_inside_a_git_working_tree_is_refused(self):
        repo = Path(self._tmp.name) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        inner = repo / "private"
        build(inner, [{"id": "d1"}], {"d1": "x"})
        with self.assertRaises(PrivateCorpusError) as err:
            PrivateCorpus.open(inner)
        self.assertNotIn(str(inner), str(err.exception))

    def test_bad_manifest_is_refused(self):
        (self.root / "metadata").mkdir()
        (self.root / "metadata" / "manifest.json").write_text("{not json", encoding="utf-8")
        with self.assertRaises(PrivateCorpusError):
            PrivateCorpus.open(self.root)

    def test_duplicate_ids_are_refused(self):
        build(self.root, [{"id": "d1"}, {"id": "d1"}], {"d1": "x"})
        with self.assertRaises(PrivateCorpusError):
            PrivateCorpus.open(self.root)


class Consent(Base):
    def test_denied_by_default(self):
        c = self.corpus([{"id": "d1"}], {"d1": words(1)})
        for op in ("READ", "CALIBRATE", "SEND_EXTERNAL", "PUBLISH_AGGREGATES", "TRAIN"):
            self.assertFalse(c.decide("d1", op).allowed, op)
        with self.assertRaises(PrivateCorpusError) as err:
            c.read_text("d1")
        self.assertNotIn(SECRET_LINE, str(err.exception))

    def test_operation_needs_its_own_consent_and_read(self):
        c = self.corpus([{"id": "d1", "consent": {"CALIBRATE": True}}], {"d1": words(1)})
        decision = c.decide("d1", "CALIBRATE")
        self.assertFalse(decision.allowed)
        self.assertTrue(any("READ" in r for r in decision.reasons))

    def test_unknown_coauthorship_blocks_transmission_publication_and_training(self):
        c = self.corpus([{"id": "d1", "consent": ALL}], {"d1": words(1)})
        for op in ("SEND_EXTERNAL", "PUBLISH_AGGREGATES", "TRAIN"):
            self.assertFalse(c.decide("d1", op).allowed, op)
        self.assertTrue(c.decide("d1", "CALIBRATE").allowed)

    def test_cleared_rights_allow_what_is_consented(self):
        c = self.corpus([{"id": "d1", "consent": ALL, "coauthorship": "sole", "third_party_content": "none"}],
                        {"d1": words(1)})
        self.assertTrue(c.decide("d1", "SEND_EXTERNAL").allowed)

    def test_revocation_denies_everything_and_marks_derived_files(self):
        c = self.corpus([{"id": "d1", "consent": LOCAL}, {"id": "d2", "consent": LOCAL}],
                        {"d1": words(1), "d2": words(2)})
        (self.root / "results").mkdir()
        (self.root / "results" / "profile.json").write_text("{}", encoding="utf-8")
        c.record_derivative("results/profile.json", ["d1", "d2"], "CALIBRATE")
        stale = c.revoke("d1")
        self.assertEqual(stale, ["results/profile.json"])
        self.assertFalse(c.decide("d1", "READ").allowed)
        reopened = PrivateCorpus.open(self.root)            # revocation is persisted
        self.assertFalse(reopened.decide("d1", "READ").allowed)
        self.assertTrue((self.root / "results" / "profile.json").exists())   # nothing deleted implicitly
        self.assertEqual(reopened.purge_stale(confirm=True), ["results/profile.json"])
        self.assertFalse((self.root / "results" / "profile.json").exists())
        self.assertTrue((self.root / "normalized" / "d1.txt").exists())      # originals untouched

    def test_derivatives_outside_derived_folders_are_refused(self):
        c = self.corpus([{"id": "d1", "consent": LOCAL}], {"d1": words(1)})
        with self.assertRaises(PrivateCorpusError):
            c.record_derivative("normalized/d1.txt", ["d1"], "CALIBRATE")
        with self.assertRaises(PrivateCorpusError):
            c.record_derivative("../outside.json", ["d1"], "CALIBRATE")


class Paths(Base):
    def test_traversal_and_absolute_paths_are_refused(self):
        outside = Path(self._tmp.name) / "outside.txt"
        outside.write_text("fora", encoding="utf-8")
        for path in ("../outside.txt", str(outside)):
            with self.subTest(path=path):
                c = self.corpus([{"id": "d1", "consent": LOCAL, "path": path}], {})
                with self.assertRaises(PrivateCorpusError) as err:
                    c.read_text("d1")
                self.assertNotIn(self._tmp.name, str(err.exception))
                for child in list(self.root.iterdir()):
                    for f in child.rglob("*"):
                        f.unlink()
                    child.rmdir()

    def test_symlink_escape_is_refused(self):
        outside = Path(self._tmp.name) / "outside.txt"
        outside.write_text("fora", encoding="utf-8")
        build(self.root, [{"id": "d1", "consent": LOCAL, "path": "normalized/link.txt"}], {})
        try:
            os.symlink(outside, self.root / "normalized" / "link.txt")
        except (OSError, NotImplementedError):
            self.skipTest("this system does not let the test create a symbolic link")
        with self.assertRaises(PrivateCorpusError):
            PrivateCorpus.open(self.root).read_text("d1")

    def test_directory_junction_escape_is_refused(self):
        # Windows directory junctions need no privilege; they exercise the check after resolve().
        if os.name != "nt":
            self.skipTest("directory junctions are a Windows feature")
        outside = Path(self._tmp.name) / "outside"
        outside.mkdir()
        (outside / "d1.txt").write_text("fora", encoding="utf-8")
        (self.root / "metadata").mkdir()
        (self.root / "metadata" / "manifest.json").write_text(json.dumps(
            {"kind": "voznativa.private_corpus", "documents": [{"id": "d1", "consent": LOCAL,
                                                                "path": "normalized/d1.txt"}]}), encoding="utf-8")
        done = subprocess.run(["cmd", "/c", "mklink", "/J", str(self.root / "normalized"), str(outside)],
                              capture_output=True)
        if done.returncode != 0:
            self.skipTest("could not create a directory junction")
        with self.assertRaises(PrivateCorpusError) as err:
            PrivateCorpus.open(self.root).read_text("d1")
        self.assertIn("leaves the corpus root", str(err.exception))


class Splits(Base):
    def docs(self):
        docs, texts = [], {}
        for author in ("a1", "a2", "a3", "a4"):
            for k in range(4):
                doc_id = f"{author}-{k}"
                docs.append({"id": doc_id, "author": author, "work": doc_id, "consent": LOCAL})
                texts[doc_id] = words(zlib.crc32(doc_id.encode()) % 1000 + k)
        # a second version of a1-0 under another work id: near duplicate
        docs.append({"id": "a1-0v2", "author": "a1", "work": "other", "consent": LOCAL})
        texts["a1-0v2"] = texts["a1-0"] + " revisão final"
        # two documents of the same work
        docs.append({"id": "a2-0b", "author": "a2", "work": "a2-0", "consent": LOCAL})
        texts["a2-0b"] = words(999)
        return docs, texts

    def test_versions_and_works_stay_together(self):
        c = self.corpus(*self.docs())
        s = c.make_splits("seed-1")
        self.assertEqual(s["assignment"]["a1-0"], s["assignment"]["a1-0v2"])
        self.assertEqual(s["assignment"]["a2-0"], s["assignment"]["a2-0b"])

    def test_same_seed_gives_the_same_assignment_in_another_process(self):
        # A frozen split is only reproducible if the assignment depends on the seed and the
        # documents alone, not on per-process state such as Python's randomised str hash.
        c = self.corpus(*self.docs())
        here = c.make_splits("seed-1")["assignment"]
        self.assertEqual(set(here), {d["id"] for d in self.docs()[0]})
        code = ("import json,sys; from voznativa.corpus.private import PrivateCorpus; from pathlib import Path; "
                "print(json.dumps(PrivateCorpus.open(Path(sys.argv[1])).make_splits('seed-1')['assignment']))")
        root = Path(__file__).resolve().parents[1]
        for hash_seed in ("1", "2"):
            env = dict(os.environ, PYTHONHASHSEED=hash_seed, PYTHONPATH=str(root))
            out = subprocess.run([sys.executable, "-c", code, str(self.root)], capture_output=True, text=True,
                                 env=env, check=True).stdout
            self.assertEqual(json.loads(out), here)

    def test_another_seed_gives_another_assignment(self):
        c = self.corpus(*self.docs())
        first, second = c.make_splits("seed-1"), c.make_splits("seed-2")
        self.assertNotEqual(first["assignment"], second["assignment"])
        self.assertEqual(second["assignment"]["a1-0"], second["assignment"]["a1-0v2"])

    def test_unseen_author_takes_every_document_of_that_author(self):
        c = self.corpus(*self.docs())
        s = c.make_splits("seed-1", unseen_authors=1)
        reserved = {d for d, sp in s["assignment"].items() if sp == "unseen_author"}
        authors = {d.split("-")[0] for d in reserved}
        self.assertEqual(len(authors), 1)
        author = authors.pop()
        self.assertTrue(all(sp == "unseen_author" for d, sp in s["assignment"].items() if d.startswith(author)))

    def test_too_few_authors_for_an_unseen_split(self):
        c = self.corpus([{"id": "x", "author": "a1", "consent": LOCAL}, {"id": "y", "author": "a2",
                                                                         "consent": LOCAL}],
                        {"x": words(1), "y": words(2)})
        with self.assertRaises(PrivateCorpusError):
            c.make_splits("s", unseen_authors=1)

    def test_frozen_split_is_never_overwritten_silently(self):
        c = self.corpus(*self.docs())
        c.freeze_splits(c.make_splits("seed-1"))
        with self.assertRaises(PrivateCorpusError):
            c.freeze_splits(c.make_splits("seed-2"))
        c.freeze_splits(c.make_splits("seed-2"), replace_round="r2")
        self.assertTrue((self.root / "metadata" / "splits.r2.json").exists())

    def test_holdout_is_sealed_and_openings_are_logged(self):
        c = self.corpus(*self.docs())
        s = c.make_splits("seed-1", holdout=0.5)
        c.freeze_splits(s)
        held = [d for d, sp in s["assignment"].items() if sp == "holdout"]
        self.assertTrue(held)
        self.assertEqual(c.holdout_status()["state"], "sealed")
        with self.assertRaises(PrivateCorpusError):
            c.read_text(held[0])
        c.read_text(held[0], holdout_reason="final evaluation, once")
        self.assertEqual(c.holdout_status(), {"state": "opened", "openings": 1})


class Aggregates(Base):
    def test_suppressed_without_publication_consent_or_enough_documents(self):
        docs = [{"id": f"d{k}", "author": f"a{k % 2}", "consent": LOCAL} for k in range(6)]
        c = self.corpus(docs, {d["id"]: words(k) for k, d in enumerate(docs)})
        out = c.aggregate({d["id"]: 1.0 for d in docs})
        self.assertEqual(out["state"], "suppressed")
        self.assertNotIn("d0", json.dumps(out))

    def test_publishable_with_consent_documents_and_two_authors(self):
        docs = [{"id": f"d{k}", "author": f"a{k % 2}", "consent": ALL, "coauthorship": "sole",
                 "third_party_content": "none"} for k in range(5)]
        c = self.corpus(docs, {d["id"]: words(k) for k, d in enumerate(docs)})
        out = c.aggregate({d["id"]: float(k) for k, d in enumerate(docs)})
        self.assertEqual(out["state"], "publishable")
        self.assertEqual(out["documents"], 5)
        self.assertNotIn("d0", json.dumps(out))
        one_author = c.aggregate({d["id"]: 1.0 for d in docs if d["author"] == "a0"}, min_docs=2)
        self.assertEqual(one_author["state"], "suppressed")


if __name__ == "__main__":
    unittest.main()

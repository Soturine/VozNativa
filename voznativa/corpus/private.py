"""Private Human Evidence Corpus (v0.11 CP2, VN-L17/L18/L19): a contract, not a dataset.

Real human writing a maintainer may choose to use for calibration and
evaluation lives **outside any Git checkout**, at a root given explicitly or by
``VOZNATIVA_PRIVATE_CORPUS``. Nothing in this module downloads, uploads or
publishes anything, and nothing it raises or returns carries the root path or
document text: errors name the private corpus and an opaque document id only.

Layout under the root (created by the maintainer, never by this module)::

    raw/          originals, never read here
    normalized/   UTF-8 text per document (what ``read_text`` reads)
    metadata/     manifest.json (consent per operation), splits.json, logs
    calibration/  development/  holdout/  annotations/  results/   derived files

Consent is per document **and** per operation and is denied by default: an
operation missing from the manifest is not allowed, and access to a file is not
an authorisation. Revocation denies everything from then on and marks every
derived file recorded with that document as stale. A co-author or third-party
content of unknown status blocks transmission, publication and training even
when the document's own consent allows them.

Splits group documents of the same work and near-duplicate texts (versions of
one text never land in two splits) and can reserve whole authors for a
generalisation test. A frozen split is never overwritten silently, and the
holdout is sealed: each opening is logged with its reason, so a "prospective"
claim can be checked against the log.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

ENV = "VOZNATIVA_PRIVATE_CORPUS"
OPERATIONS = ("READ", "EXTRACT", "STORE", "CALIBRATE", "ANNOTATE", "EVALUATE", "SEND_EXTERNAL",
              "PUBLISH_AGGREGATES", "TRAIN")
READS_TEXT = frozenset({"EXTRACT", "CALIBRATE", "ANNOTATE", "EVALUATE", "SEND_EXTERNAL", "TRAIN"})
NEEDS_CLEAR_RIGHTS = frozenset({"SEND_EXTERNAL", "PUBLISH_AGGREGATES", "TRAIN"})
SPLITS = ("calibration", "development", "holdout", "unseen_author")
DERIVED_DIRS = ("calibration", "development", "holdout", "annotations", "results")
MIN_AGGREGATE_DOCS = 5
NEAR_DUPLICATE = 0.5          # Jaccard of word 5-gram shingles
LABEL = "<private corpus>"


class PrivateCorpusError(Exception):
    """Refusal or failure. The message never contains the root path or any text."""


@dataclass(frozen=True)
class Decision:
    document: str
    operation: str
    allowed: bool
    reasons: tuple[str, ...]


def _inside_git_worktree(path: Path) -> bool:
    for parent in (path, *path.parents):
        if (parent / ".git").exists():
            return True
    return False


def _atomic_write(path: Path, data: str) -> None:
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(data, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _shingles(text: str, n: int = 5) -> set[str]:
    words = re.findall(r"\w+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(max(1, len(words) - n + 1))} if words else set()


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _bucket(seed: str, key: str) -> float:
    return int(hashlib.sha256(f"{seed}\x00{key}".encode("utf-8")).hexdigest()[:12], 16) / float(16 ** 12)


class PrivateCorpus:
    def __init__(self, root: Path, manifest: dict):
        self._root = root
        self._manifest = manifest
        self._docs = {d["id"]: d for d in manifest.get("documents", [])}

    # --- opening -------------------------------------------------------------------------------
    @classmethod
    def open(cls, root: str | os.PathLike | None = None) -> "PrivateCorpus":
        raw = root if root is not None else os.environ.get(ENV)
        if not raw:
            raise PrivateCorpusError(f"no private corpus configured: pass a root or set {ENV}")
        path = Path(raw).expanduser()
        if not path.is_dir():
            raise PrivateCorpusError(f"{LABEL} is not a directory")
        path = path.resolve()
        if _inside_git_worktree(path):
            raise PrivateCorpusError(f"{LABEL} lies inside a Git working tree; private material must stay "
                                     "outside every checkout")
        manifest_path = path / "metadata" / "manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise PrivateCorpusError(f"{LABEL} has no metadata/manifest.json") from None
        except ValueError:
            raise PrivateCorpusError(f"{LABEL}: metadata/manifest.json is not valid JSON") from None
        if manifest.get("kind") != "voznativa.private_corpus":
            raise PrivateCorpusError(f"{LABEL}: manifest kind must be voznativa.private_corpus")
        ids = [d.get("id") for d in manifest.get("documents", [])]
        if any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
            raise PrivateCorpusError(f"{LABEL}: every document needs a unique non-empty id")
        return cls(path, manifest)

    @property
    def document_ids(self) -> list[str]:
        return sorted(self._docs)

    def _doc(self, doc_id: str) -> dict:
        try:
            return self._docs[doc_id]
        except KeyError:
            raise PrivateCorpusError(f"{LABEL}: unknown document id") from None

    # --- consent -------------------------------------------------------------------------------
    def decide(self, doc_id: str, operation: str) -> Decision:
        if operation not in OPERATIONS:
            raise ValueError(f"operation must be one of {OPERATIONS}")
        doc = self._doc(doc_id)
        consent = doc.get("consent") or {}
        reasons = []
        if doc.get("revoked"):
            reasons.append("consent revoked")
        if consent.get(operation) is not True:
            reasons.append(f"no consent recorded for {operation} (denied by default)")
        if operation in READS_TEXT and consent.get("READ") is not True:
            reasons.append(f"{operation} reads the text and READ is not consented")
        if operation in NEEDS_CLEAR_RIGHTS:
            if doc.get("coauthorship", "unknown") not in ("sole", "coauthors_consented"):
                reasons.append("co-authorship not cleared")
            if doc.get("third_party_content", "unknown") not in ("none", "marked_and_excluded"):
                reasons.append("third-party content not cleared")
        return Decision(doc_id, operation, not reasons, tuple(reasons))

    def require(self, doc_id: str, operation: str) -> None:
        decision = self.decide(doc_id, operation)
        if not decision.allowed:
            raise PrivateCorpusError(f"{LABEL}: {operation} refused for a document: " + "; ".join(decision.reasons))

    def allowed(self, operation: str) -> list[str]:
        return [d for d in self.document_ids if self.decide(d, operation).allowed]

    # --- reading -------------------------------------------------------------------------------
    def _path(self, doc_id: str) -> Path:
        rel = self._doc(doc_id).get("path") or ""
        if not rel or Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise PrivateCorpusError(f"{LABEL}: a document path must be relative to the corpus root")
        path = (self._root / rel).resolve()
        if self._root not in path.parents:
            raise PrivateCorpusError(f"{LABEL}: a document path leaves the corpus root (link or traversal)")
        return path

    def read_text(self, doc_id: str, operation: str = "READ", holdout_reason: str | None = None) -> str:
        self.require(doc_id, operation)
        if self.split_of(doc_id) == "holdout":
            if not holdout_reason:
                raise PrivateCorpusError(f"{LABEL}: the document is in the sealed holdout; give a reason to open it")
            self._log_holdout(doc_id, operation, holdout_reason)
        try:
            return self._path(doc_id).read_text(encoding="utf-8")
        except FileNotFoundError:
            raise PrivateCorpusError(f"{LABEL}: normalized text missing for a document") from None
        except UnicodeDecodeError:
            raise PrivateCorpusError(f"{LABEL}: normalized text is not UTF-8") from None

    def _log_holdout(self, doc_id: str, operation: str, reason: str) -> None:
        log = self._root / "metadata" / "holdout_access.jsonl"
        with log.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "document": doc_id,
                                 "operation": operation, "reason": reason}, ensure_ascii=False) + "\n")

    def holdout_status(self) -> dict:
        log = self._root / "metadata" / "holdout_access.jsonl"
        lines = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        return {"state": "opened" if lines else "sealed", "openings": len(lines)}

    # --- splits --------------------------------------------------------------------------------
    def _groups(self) -> tuple[list[list[str]], list[dict]]:
        """Documents joined by work id and by near-duplicate text. A document whose text cannot
        be read (no READ consent) is grouped by work only and reported."""
        ids = self.document_ids
        parent = {d: d for d in ids}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            parent[find(a)] = find(b)

        by_work: dict[str, str] = {}
        for d in ids:
            work = self._docs[d].get("work") or d
            if work in by_work:
                union(d, by_work[work])
            by_work.setdefault(work, d)
        notes, shingles = [], {}
        for d in ids:
            if self.decide(d, "READ").allowed and self.split_of(d) != "holdout":
                try:
                    shingles[d] = _shingles(self._path(d).read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError, PrivateCorpusError):
                    notes.append({"document": d, "note": "text unreadable: grouped by work only"})
            else:
                notes.append({"document": d, "note": "no READ consent: grouped by work only"})
        keys = sorted(shingles)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                if find(a) != find(b) and _jaccard(shingles[a], shingles[b]) >= NEAR_DUPLICATE:
                    union(a, b)
        groups: dict[str, list[str]] = {}
        for d in ids:
            groups.setdefault(find(d), []).append(d)
        return [sorted(g) for g in groups.values()], notes

    def make_splits(self, seed: str, holdout: float = 0.2, development: float = 0.3,
                    unseen_authors: int = 0) -> dict:
        """Deterministic split by group. ``unseen_authors`` reserves that many whole authors
        (every document of theirs) for generalisation; needs at least two other authors."""
        groups, notes = self._groups()
        author_of = {d: self._docs[d].get("author") or "unknown" for d in self.document_ids}
        authors = sorted({a for a in author_of.values() if a != "unknown"}, key=lambda a: _bucket(seed, a))
        reserved = set()
        if unseen_authors:
            if len(authors) - unseen_authors < 2:
                raise PrivateCorpusError(f"{LABEL}: not enough authors to reserve {unseen_authors} unseen "
                                         "author(s) and keep two for calibration")
            reserved = set(authors[:unseen_authors])
        assignment = {}
        for group in groups:
            group_authors = {author_of[d] for d in group}
            if group_authors & reserved:
                if not group_authors <= reserved:
                    notes.append({"group": group, "note": "mixes a reserved author with others: kept out of "
                                                          "every split"})
                    continue
                split = "unseen_author"
            else:
                u = _bucket(seed, group[0])
                split = "holdout" if u < holdout else "development" if u < holdout + development else "calibration"
            for d in group:
                assignment[d] = split
        return {"kind": "voznativa.private_corpus_splits", "schema_version": 1, "seed": seed,
                "fractions": {"holdout": holdout, "development": development}, "unseen_authors": unseen_authors,
                "assignment": assignment, "groups": groups, "notes": notes}

    def freeze_splits(self, splits: dict, replace_round: str | None = None) -> Path:
        target = self._root / "metadata" / "splits.json"
        if target.exists():
            current = json.loads(target.read_text(encoding="utf-8"))
            if current.get("assignment") == splits.get("assignment"):
                return target
            if not replace_round:
                raise PrivateCorpusError(f"{LABEL}: splits are already frozen; a new split needs a named new "
                                         "round (replace_round), never a silent overwrite")
            archive = self._root / "metadata" / f"splits.{re.sub(r'[^A-Za-z0-9_.-]', '_', replace_round)}.json"
            if archive.exists():
                raise PrivateCorpusError(f"{LABEL}: that round name was already used")
            os.replace(target, archive)
        _atomic_write(target, json.dumps(splits, ensure_ascii=False, indent=1))
        return target

    def split_of(self, doc_id: str) -> str | None:
        target = self._root / "metadata" / "splits.json"
        if not target.exists():
            return None
        return json.loads(target.read_text(encoding="utf-8")).get("assignment", {}).get(doc_id)

    # --- revocation and derived files -----------------------------------------------------------
    def record_derivative(self, relpath: str, doc_ids: list[str], operation: str) -> None:
        for d in doc_ids:
            self.require(d, operation)
        path = (self._root / relpath).resolve()
        if self._root not in path.parents or Path(relpath).parts[0] not in DERIVED_DIRS:
            raise PrivateCorpusError(f"{LABEL}: derived files live under {', '.join(DERIVED_DIRS)}")
        index = self._root / "metadata" / "derivatives.json"
        data = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {"derivatives": []}
        data["derivatives"] = [x for x in data["derivatives"] if x["path"] != relpath]
        data["derivatives"].append({"path": relpath, "documents": sorted(doc_ids), "operation": operation})
        _atomic_write(index, json.dumps(data, ensure_ascii=False, indent=1))

    def revoke(self, doc_id: str) -> list[str]:
        """Deny every operation for the document from now on and return the derived files that used
        it. Nothing is deleted here: removing files is a separate, explicit step (``purge_stale``)."""
        self._doc(doc_id)["revoked"] = True
        self._doc(doc_id)["revoked_at"] = time.strftime("%Y-%m-%d")
        _atomic_write(self._root / "metadata" / "manifest.json", json.dumps(self._manifest, ensure_ascii=False,
                                                                              indent=1))
        return self.stale_derivatives()

    def stale_derivatives(self) -> list[str]:
        index = self._root / "metadata" / "derivatives.json"
        if not index.exists():
            return []
        revoked = {d for d, doc in self._docs.items() if doc.get("revoked")}
        return sorted(x["path"] for x in json.loads(index.read_text(encoding="utf-8"))["derivatives"]
                      if revoked & set(x["documents"]))

    def purge_stale(self, confirm: bool = False) -> list[str]:
        stale = self.stale_derivatives()
        if not confirm:
            return stale
        removed = []
        for rel in stale:
            path = (self._root / rel).resolve()
            if self._root in path.parents and Path(rel).parts[0] in DERIVED_DIRS and path.is_file():
                path.unlink()
                removed.append(rel)
        index = self._root / "metadata" / "derivatives.json"
        data = json.loads(index.read_text(encoding="utf-8"))
        data["derivatives"] = [x for x in data["derivatives"] if x["path"] not in removed]
        _atomic_write(index, json.dumps(data, ensure_ascii=False, indent=1))
        return removed

    # --- aggregates ----------------------------------------------------------------------------
    def aggregate(self, values: dict[str, float], min_docs: int = MIN_AGGREGATE_DOCS) -> dict:
        """Mean and range over documents, without ids. Suppressed unless every contributing document
        consents to PUBLISH_AGGREGATES, there are at least ``min_docs`` documents and two authors."""
        docs = [d for d in values if d in self._docs]
        refused = [d for d in docs if not self.decide(d, "PUBLISH_AGGREGATES").allowed]
        authors = {self._docs[d].get("author") for d in docs}
        if refused or len(docs) < min_docs or len(authors) < 2:
            return {"state": "suppressed", "reason": "publication consent, minimum documents or two authors "
                                                      "not met"}
        nums = [values[d] for d in docs]
        return {"state": "publishable", "documents": len(docs), "mean": sum(nums) / len(nums),
                "min": min(nums), "max": max(nums)}

    def summary(self) -> dict:
        """Local status (not for publication): consent counts per operation and split state."""
        return {"documents": len(self._docs),
                "consented": {op: len(self.allowed(op)) for op in OPERATIONS},
                "revoked": sum(bool(d.get("revoked")) for d in self._docs.values()),
                "splits_frozen": (self._root / "metadata" / "splits.json").exists(),
                "holdout": self.holdout_status()}

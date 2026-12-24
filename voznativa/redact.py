"""Redaction for recorded runs and error messages (v0.4.0 M0.6).

Three kinds of sensitive data reach a recorded run:

* user texts (inputs, outputs, raw model answers, previews), replaced by a
  keyed hash and a length;
* credentials in the model command (``--api-key sk-...``, ``-H
  "Authorization: Bearer ..."``, ``TOKEN=...``), masked in argv and ids;
* fragments of either inside free text (provider errors that echo stderr,
  judge errors that quote a claim), scrubbed before anything is written.

Hashes are HMAC-SHA256 with a key that is never written to the report: a
plain sha256 of a short text ("sim", a phone number) can be reversed by
guessing. With the same key (``--redact-key``) two runs can still be
compared; without it the hashes only match texts within one run.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets

MASK = "<redacted>"
SECRET_FLAGS = re.compile(r"^--?(?:(?:\w+[-_])*(?:api[-_]?key|key|token|auth|authorization|password|passwd|pass|"
                          r"passphrase|secret|credentials?|senha|bearer|cookie|header)|H)$", re.I)
SECRET_ASSIGNMENT = re.compile(r"^((?:--)?[\w.-]*(?:key|token|secret|password|passwd|auth|senha|credential|cookie|"
                               r"header)[\w.-]*=)(.+)$", re.I)
# ``-u ana:...`` and ``-b sid=...`` (curl) carry a secret only in that shape; ``python -u run.py`` does not
_PAIR_FLAGS = {"-u": ":", "--user": ":", "-b": "="}
SECRET_VALUES = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),                     # OpenAI / Anthropic style keys
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}"),  # GitHub tokens
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),               # AWS access key id, permanent or temporary
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"),                    # Google API key
    re.compile(r"\b(?:xox[abeprs]|xapp)-[A-Za-z0-9-]{10,}"),    # Slack
    re.compile(r"hooks\.slack\.com/services/[\w/]{10,}"),
    # v0.24: formats a provider marks with its own prefix, so they are safe to look for anywhere
    re.compile(r"\bglpat-[\w-]{16,}|\bnpm_[A-Za-z0-9]{30,}|\bpypi-[\w-]{30,}|\bhf_[A-Za-z0-9]{30,}"),
    re.compile(r"\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}"),      # Stripe
    re.compile(r"\bya29\.[\w-]{16,}|\bGOCSPX-[\w-]{16,}"),     # Google OAuth
    re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*"),          # JWT
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{8,}"),
    # v0.10.5: a Python type annotation (a type name, then the end of the annotation) is not a value
    re.compile(r"(?i)\b(?:api[-_]?key|token|secret|password)\s*[:=]\s*"
               r"(?!(?:str|int|bool|float|bytes|dict|list|tuple|Any|None)(?:\s*(?:\||\)|,|=|$)))\S+"),
]
# v0.24: names and places that carry a secret in free text (a header, a JSON field, an environment line, an address).
# Only the value goes. They stay out of ``SECRET_VALUES``, which the privacy gate runs over source code, where
# an argument named after a secret is not one.
_LINE = r"[^\n\"']+"
_SECRET_CONTEXTS = [
    re.compile(rf"(?i)(\b(?:proxy-)?authorization[\"']?\s*[:=]\s*[\"']?){_LINE}"),
    re.compile(rf"(?i)(\b(?:set-)?cookie[\"']?\s*:\s*[\"']?){_LINE}"),
    re.compile(r"((?<=://)[^\s/@:]*:)[^\s/@]+(?=@)"),
    re.compile(r"(?i)([?&](?:[\w-]*(?:token|key|secret|password|signature)|sig|code)=)[^&\s\"'<>]+"),
    # a pass phrase may have spaces, so it goes to the end of the line
    re.compile(r"(?i)((?<![^\W_])(?:password|passwd|passphrase|senha):[ \t]*)"
               r"(?!(?:str|int|bool|Any|None)\b)(?![\"'])[^\n]+"),
    re.compile(r"(?i)((?<![^\W_])(?:api[-_ ]?key|access[-_]?key|private[-_]?key|token|secret|password|passwd|"
               r"passphrase|senha|credential|chave d[ea] (?:api|acesso))[\"']?\s*[:=]\s*)"
               r"(?!(?:str|int|bool|float|bytes|dict|list|tuple|Any|None)(?:\s*(?:\||\)|,|=|$)))"
               r"(?:\"[^\"\n]*\"?|'[^'\n]*'?|[^\s\"'&,]+)"),
    re.compile(r"(?i)((?<!\S)--(?:\w+[-_])*(?:api[-_]?key|token|password|secret|senha)\s+)(?!-)\S+"),
]
_QUOTED = re.compile(r"\"[^\"\n]{4,}\"|'[^'\n]{4,}'|“[^”\n]{4,}”|«[^»\n]{4,}»|‘[^’\n]{4,}’|`[^`\n]{4,}`")


def new_key() -> bytes:
    return secrets.token_bytes(32)


def shield(text: str | None, key: bytes) -> dict | None:
    """A keyed hash and the length of ``text``; never the text."""
    if text is None:
        return None
    digest = hmac.new(key, text.replace("\r\n", "\n").encode("utf-8"), hashlib.sha256).hexdigest()
    return {"hmac_sha256": digest, "chars": len(text)}


def scrub_secrets(text: str) -> str:
    for pattern in _SECRET_CONTEXTS:
        text = pattern.sub(lambda m: m.group(1) + MASK, text)
    for pattern in SECRET_VALUES:
        text = pattern.sub(MASK, text)
    return text


def redact_argv(argv: list[str]) -> list[str]:
    """Mask credential values in a command line: the value after a secret
    flag, ``name=value`` assignments whose name looks secret, header values
    and any token that matches a known key format."""
    out, mask_next, pair = [], False, None
    for arg in argv:
        if mask_next or (pair and pair in arg):
            out.append(MASK)
            mask_next, pair = False, None
            continue
        pair = _PAIR_FLAGS.get(arg)
        if arg.startswith("-H") and len(arg) > 2:      # curl accepts the header glued to the flag
            out.append("-H" + MASK)
            continue
        if SECRET_FLAGS.match(arg):
            out.append(arg)
            mask_next = True
            continue
        assignment = SECRET_ASSIGNMENT.match(arg)
        if assignment:
            out.append(assignment.group(1) + MASK)
            continue
        out.append(scrub_secrets(arg))
    return out


# Absolute paths (C:\..., \\server\..., /home/...) reveal user names and folder
# layouts; a redacted run keeps only the file name. A folder may start with any
# character ("2026-cliente", "Área"). A path that starts with a single slash needs
# a letter somewhere, so "/10/2026" stays a date.
# A name with spaces ("Ana Maria") is a folder when a separator follows it. In
# running text that is a guess, and it leans to privacy: "/home/ana/x em docs/y"
# loses the words in between. It does not cross a file name with an extension, a
# line break or "e/ou".
# An apostrophe belongs to the name between letters ("D'Ávila") or next to a separator
# ("Santos'\"); any other quote ends it.
_CHAR = r"(?:[^\s\\/\"'<>|:]|(?<=\w)'(?=[\w\\/])|(?<=[\\/])'(?=\w))"
_NAME = rf"{_CHAR}+"
_NOT_A_FILE = rf"(?!{_CHAR}*\.[A-Za-z]\w{{0,3}} )"
_SPACED = rf"(?:{_NOT_A_FILE}{_NAME} +)+(?!(?:e/ou|and/or)\b){_NAME}[\\/]"
_FOLDER = rf"(?:{_NAME}[\\/]|{_NAME}(?: +{_NAME})+\\|{_SPACED})"
_SLASH_FOLDER = rf"(?:{_NAME}[\\/]|{_SPACED})"
_ABS_PATH = re.compile(rf"(?:(?:(?<!\w)[A-Za-z]:\\|(?<![\w\\])\\\\){_FOLDER}+"
                       rf"|(?<!\w)[A-Za-z]:/{_SLASH_FOLDER}+"
                       rf"|(?<![\w/])/(?!/){_NAME}[\\/]{_SLASH_FOLDER}*)({_CHAR}*)")


_HOME_ITSELF = re.compile(r"(?i)(?:[\\/]Users|^/home)[\\/][^\\/]*$")
_FILE_URL = re.compile(r"(?i)\bfile:/+(?=[^\s/])")


def _file_name_only(match: re.Match[str]) -> str:
    path = match.group(0)
    if path.startswith("/") and not any(c.isalpha() for c in path):
        return path
    if _HOME_ITSELF.search(path):       # v0.24: the last name under the folder of all users is the person, not a file
        return "<path>"
    return "<path>/" + match.group(1)


def strip_paths(text: str) -> str:
    # v0.24: a "file:" address kept its folders, because a path does not start after a slash
    text = _FILE_URL.sub(lambda m: "file: " if re.match(r"[A-Za-z]:", text[m.end():m.end() + 2]) else "file: /", text)
    return _ABS_PATH.sub(_file_name_only, text)


_RUN = 4        # words in a row shared with a known text: enough to be a quotation of it
_WORD = re.compile(r"\w+")


def _mask_runs(message: str, texts: list[str]) -> str:
    """Mask the stretches of ``message`` that repeat ``_RUN`` or more words of a known text, whatever the case,
    the spacing or the punctuation, with the word cut in half at either end of a truncated quotation."""
    after: dict[tuple, set] = {}
    before: dict[tuple, set] = {}
    for text in texts:
        ws = [w.casefold() for w in _WORD.findall(text)]
        for i in range(len(ws) - _RUN + 1):
            gram = tuple(ws[i:i + _RUN])
            after.setdefault(gram, set()).update(ws[i + _RUN:i + _RUN + 1])
            before.setdefault(gram, set()).update(ws[i - 1:i] if i else [])
    tokens = list(_WORD.finditer(message))
    ws = [t.group(0).casefold() for t in tokens]
    covered: set[int] = set()
    for i in range(len(ws) - _RUN + 1):
        gram = tuple(ws[i:i + _RUN])
        if gram not in after:
            continue
        covered.update(range(i, i + _RUN))
        if i + _RUN < len(ws) and any(w.startswith(ws[i + _RUN]) for w in after[gram]):
            covered.add(i + _RUN)
        if i and any(w.endswith(ws[i - 1]) for w in before[gram]):
            covered.add(i - 1)
    out, pos, i = [], 0, 0
    while i < len(tokens):
        if i not in covered:
            i += 1
            continue
        j = i
        while j + 1 in covered:
            j += 1
        out += [message[pos:tokens[i].start()], MASK]
        pos, i = tokens[j].end(), j + 1
    return "".join(out) + message[pos:]


def scrub_message(message: str | None, texts: list[str] = (), limit: int = 300) -> str | None:
    """Free text safe to record in a redacted run: secrets masked, quoted
    material removed, and any sentence of a known text (input, output, model
    answer) replaced. Cut to ``limit`` characters."""
    if message is None:
        return None
    message = scrub_secrets(message)
    for text in sorted({t for t in texts if t}, key=len, reverse=True):
        for piece in sorted({p.strip() for p in re.split(r"(?<=[.!?\n])\s+", text)}, key=len, reverse=True):
            if len(piece) >= 8:
                message = message.replace(piece, MASK)
    message = _mask_runs(message, list(texts))
    # paths first: the apostrophe of a folder name would close a quote and leave the rest of the path
    message = _QUOTED.sub(MASK, strip_paths(message))
    return message if len(message) <= limit else message[:limit] + f"... [{len(message) - limit} chars cut]"

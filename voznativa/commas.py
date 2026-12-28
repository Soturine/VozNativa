"""v0.70: a comma between the subject and its verb ("o dono da padaria, chegou cedo") or before the "que" the verb asks for
("eu acho, que"). A suggestion only: the comma goes, no word changes. In v0.68 the rule was wrong in 11% of what it said, twice.
"""
from __future__ import annotations

import re

from . import oldspelling

# "Os alunos da turma da manhã, chegaram cedo"; "eu acho, que"
_FINITE = (r"(?:é|são|foi|foram|era|eram|será|serão|está|estão|estava|estavam|tem|têm|tinha|tinham|teve|tiveram|pode|podem|deve|devem|vai|vão|disse|disseram|afirmou|afirma|chegou|chegaram|saiu|saíram|começou|começaram|ficou|ficaram|"
           r"fica|ficam|possui|possuem|representa|representam|mostra|mostram|mostrou|causou|causa|causam|decidiu|decidiram|recebeu|receberam|venceu|venceram|precisa|precisam|continua|continuam|permite|permitem|apresenta|apresentam|ocorre|ocorreu|aconteceu)")
_NP = r"(?:[oa]s?|est[ea]s?|ess[ea]s?|aquel[ea]s?|noss[oa]s?|seus?|suas?|cada|tod[oa]s?\s+[oa]s?)\s+[a-zà-ú-]+(?:\s+[a-zà-ú-]+(?:[ai]d[oa]s?|os?|as?|a[li]s?|es?|is))?(?:\s+(?:d[aeo]s?|em|n[ao]s?)\s+[a-zà-ú-]+){0,2}"
_COMMA_BEFORE_VERB = re.compile(rf"^(?P<who>{_NP})(?P<at>,)\s+(?:(?:não|já|também|ainda|sempre|nunca|só)\s+)?(?P<verb>{_FINITE})\s+(?!(?:que|a|o)\s*,)[a-zà-ú]", re.I)
# "A seguir, foi": the "a" is a preposition; "a certa altura", "a meu ver"
_NOT_A_SUBJECT = re.compile(r"a\s+(?!foto\b|moto\b|tribo\b|libido\b)(?:[a-zà-ú]+(?:o|r|os)|certa|dada|meu|seu|nosso|curto|longo|médio|cada|nível|que|tal|priori|posteriori|algu[a-z]+|est[ea]s?|ess[ea]s?|aquel[ea]s?|noss[oa]s|tod[oa]s?|muit[oa]s)\b|esta\s+(?!foto\b|moto\b|tribo\b|libido\b)[a-zà-ú]+(?<!ã)o\b|(?:cada|todos?|todas?)\s+(?:os?\s+|as?\s+)?(?:vez|dia|ano|semana|mês|noite|dias|anos)\b|ess[ea]s?\s+(?:vez|dia|ano|semana|noite)|(?:o|a)\s+(?:princípio|partir)", re.I)
_COMMA_BEFORE_THAT = re.compile(r"\b(?:eu\s+(?:acho|sei|espero|acredito|creio|penso|quero)|(?:ele|ela|você|presidente|diretora?|professora?|ministr[oa]|autora?)\s+(?:disse|afirmou|acha|informou|falou|declarou|pediu|contou|explicou)|(?:(?<=^)|(?<=[.;:!?] )|(?<=não )|(?<=mas )|(?<=Mas )|(?<=pois )|(?<=que )|(?<=também ))(?:é|foi)\s+(?:importante|necessário|possível|preciso))(?<!não foi preciso)(?P<at>,)\s+que\s+(?!(?:eu\s+saiba|seja|aliás|tal|bom|pena|ótimo)\b)", re.I)
# "Aos sócios, foi oferecido um jantar" with the preposition left out: what was done does not agree with the words before the comma
_DONE = re.compile(r"\s+(?:(?:não|já|também|ainda|sempre|nunca|só)\s+)?(?:foi|foram|é|são|será|serão|era|eram)\s+[a-zà-ú]+[ai]d(?P<sex>[oa])(?P<many>s?)\b", re.I)


def _agrees(who: str, after: str) -> bool:
    m, first = _DONE.match(after), who.split()[0].lower()
    if not m or first == "cada":
        return True
    return (m["sex"] == "a", bool(m["many"])) == (first.rstrip("s").endswith("a"), first.endswith("s"))


# "Este tensor entretanto, tem", "esse sim, pode": the comma closes a pair whose first one is missing
_ASIDE_BEFORE = re.compile(r"\s(?:entretanto|todavia|sim|não|inclusive|enfim|aliás|infelizmente|felizmente|na\s+verdade|no\s+entanto|então|porém|contudo|portanto|assim|também|agora|hoje|trata\w*|depois|antes|por\s+exemplo|[a-zà-ú]+mente)$", re.I)
# "A diferença da UCI, permite", "a mim, parece": the "a" is a preposition, or an "à" that lost its accent
_LOST_CRASE = re.compile(r"a\s+(?:diferença|exceção|semelhança|exemplo|parte|medida|margem|luz|frente|direita|esquerda|mim|ti|ele|ela|você|nós|eles|elas|favor|princípio|respeito|época|noite|tarde|toda|beira|moda|distância|vista|partir|primeira\s+vista)\b", re.I)
_TOLD_APART = re.compile(r"\s*,\s+(?:foi|fui|foram|é|era|são)\s+(?:eu|ele|ela|você|vocês|nós|eles|elas)\s+(?:que|quem)\b", re.I)


def _is_a_subject(who: str) -> bool:
    """"Estas bloqueado", "nossa errei", "a página carece de fontes": the words before the comma are a sentence, not the name of something."""
    words = who.lower().split()
    if len(words) < 2 or words[0] in ("cada", "todos", "todas", "todo", "toda"):
        return True
    if words[0].endswith("s") != words[1].endswith("s") and not words[1].endswith(("ns", "x", "us", "is", "ês", "ás")) or words[1].endswith("ei"):
        return False
    return not any(len(w) > 3 and oldspelling.is_current(w + "r") and before not in ("de", "da", "do", "das", "dos", "em", "na", "no", "nas", "nos") for before, w in zip(words[1:], words[2:]))


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out = []
    if "," not in text:
        return out

    def add(m: re.Match, message: str) -> None:
        out.append(("subject_comma", *m.span("at"), message, ""))

    m = _COMMA_BEFORE_VERB.match(text)
    if m and text.count(",") == 1 and not _NOT_A_SUBJECT.match(m["who"]) and _agrees(m["who"], text[m.end("at"):]) and not _ASIDE_BEFORE.search(m["who"]) and not _LOST_CRASE.match(m["who"]) and _is_a_subject(m["who"]) and not _TOLD_APART.match(text, m.start("at")) \
            and not re.search(rf"\s(?:{_FINITE}|que|esta|[a-zà-ú]+ndo)(?:\s|$)", m["who"], re.I) and not re.match(r"\s*,\s+(?:é|foi|era|será)\s+(?:de|possível|preciso|necessário|importante|provável|claro|evidente|que)\b", text[m.start("at"):], re.I):
        add(m, "no comma between the subject and its verb")
    for m in _COMMA_BEFORE_THAT.finditer(text) if ", que " in text else ():
        row = re.match(r"\s*,?\s*que\s+(\w+)", text[m.start("at"):])
        if row and re.search(rf",\s*que\s+{row[1]}\b[^,]*$", text[:m.start("at")], re.I):
            continue                                        # "o que é bom, que é necessário, que é raro"
        if re.search(r"(?:[,—–(-]|\b(?:porque|se|quando|como|o\s+que))\s*$", text[:m.start()], re.I):
            continue                                        # "tem, eu acho, que esperar"; "não é porque você acha, que não é"
        add(m, "no comma between the verb and the 'que' it asks for")
    return out

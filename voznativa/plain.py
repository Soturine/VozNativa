"""v0.49: the comparison in everyday Portuguese, for whoever has to act on it or tell somebody about it (``compare --plain``).

The JSON is the record: codes, markers and messages in English, about ten thousand characters for a short text. An agent that read it
answered in the same terms a person who had only asked for an e-mail. This page has the same alerts, none added and none hidden: what a
reader has to look at first, the rest grouped by what may have changed, and the end of the reply.
"""
from __future__ import annotations

import re
import unicodedata

EXCERPT, LISTED = 170, 12


def _plain(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word.lower()) if not unicodedata.combining(c))


_FIRST_LINE = {
    "identical": "IGUAL: os dois textos são o mesmo.",
    "fail": "REPROVADO: pode haver mudança de fato; conserte antes de entregar.",
    "review_required": "CONFERIR: nada foi reprovado, mas os pontos abaixo pedem leitura.",
    "human_review_claimed": "CONFERIR: há uma revisão declarada, sem assinatura válida.",
    "no_deterministic_issues": "SEM APONTAMENTO: a comparação não achou mudança de fato. Isso não prova que o sentido é o mesmo.",
    "accepted_by_llm": "ACEITO por uma avaliação feita pelo próprio motor.",
    "accepted_by_human": "ACEITO por uma pessoa, com assinatura.",
}
_FIX = "Conserte: o texto volta a dizer o que o original diz, a não ser que a própria pessoa tenha pedido esta mudança:"
_READ = ("Releia cada ponto ao lado do original. Trocar palavras ou cortar o que o pedido manda pode ficar; "
         "conserte se mudou quem fez ou disse, quanto, quando, ou se é certo ou só possível:")
# v0.80: the count of "não", "pode" and "deve" does not close, and only reading tells whether the sense changed
_DECIDE = ("Decida primeiro, lendo: a conta destas palavras não fecha, e a conta não sabe dizer se o sentido mudou. Para cada frase, ache no outro texto a que diz a mesma coisa. "
           "Se uma afirma e a outra nega, se uma dá como certo o que a outra dá como possível, ou se uma dá como causa o que a outra não liga, conserte. Se dizem o mesmo com outras palavras, não mexa:")
# v0.82: the words do not tell whether a suspicion became a fact ("segundo" goes out of right summaries too); whoever reads both does
_OPEN = ("No original, isto é suspeita, acusação ou versão de alguém, e não fato certo. Para cada frase, ache no texto a que diz a mesma coisa. "
         "Se ela conta como fato certo, devolva a marca com poucas palavras; se já deixa claro, ou se ficou de fora, não mexa:")
_SAY = {
    "identical": "O texto ficou igual ao original.",
    "fail": "Comparei com o original e falta conferir este trecho: \"…\".",
    "review_required": "Comparei com o original. Ao ler, confira este trecho: \"…\". A comparação não garante o sentido.",
    "other": "Comparei com o original e não achei fato mudado; isso não garante o sentido, então leia antes de usar.",
}
# What goes in the place of "…"; said before the sentence, so that it is not copied with it.
_FILL = {
    "fail": "Antes de responder, escolha o trecho que ficou sem conserto; na resposta, diga também o que pode ter mudado nele.",
    "review_required": ("Antes de responder, escolha o ponto acima que mais pode enganar quem lê e pegue as palavras do texto; "
                        "se ele mudou de verdade e ficou, conte também o que mudou."),
}
_MARKS = {
    "negation": "negação", "modality": "força da afirmação (certeza, possibilidade, obrigação)", "causality": "ligação de causa",
    "condition": "condição ou momento", "quantifier": "quantidade ou alcance", "attribution": "quem disse", "aspect": "andamento da ação (já, ainda, voltou a)",
    "commitment": "compromisso", "polarity": "sentido da ação",
}
# What may have changed, by alert. "{…}" are fields of the alert.
_WHAT = {
    "polarity_flipped": "a ação virou o contrário",
    "opposite_word": "{before} virou {after}, que diz o contrário",
    "accusation_settled": "{before} virou {after}: quem é acusado ainda não foi condenado",
    "claim_denied": "o texto nega o que o original afirma",
    "denial_dropped": "o texto afirma o que o original nega",
    "causal_direction_reversed": "causa e efeito trocaram de lugar",
    "binding_changed": "os valores {text} e {swapped_with} trocaram de lugar",
    "entity_binding_changed": "os nomes {text} e {swapped_with} podem ter trocado de papel",
    "role_reversed": "{text} e {swapped_with} trocaram quem faz e quem recebe a ação",
    "attribution_swapped": "falas trocadas entre {text} e {swapped_with}",
    "agent_recipient_swapped": "quem dá e quem recebe trocaram",
    "event_converted": "a ação virou a inversa ({verb} → {candidate_verb})",
    "event_changed": "o verbo pode ter virado outra ação",
    "fact_status_changed": "o que aconteceu pode ter virado intenção, pedido ou proposta",
    "recipient_dropped": "sumiu quem recebe ({recipient})",
    "recipient_changed": "mudou quem recebe ({recipient})",
    "closed_value_changed": "{source_value} deu lugar a {candidate_value}",
    "coordinated_action_dropped": "uma das ações da frase saiu ({dropped})",
    "predicate_missing": "a ação da frase pode ter saído",
    "predicate_replaced": "o verbo mudou; veja se é a mesma ação",
    "qualifier_dropped": "saiu uma qualidade que delimita o fato",
    "qualifier_added": "entrou uma qualidade que o original não dá",
    "qualifier_changed": "uma qualidade virou a oposta",
    "negation_role_changed": "o \"não\" mudou de função",
    "negation_head_changed": "mudou o \"não\" ao lado de outra palavra negativa",
    "name_traded": "nome que pode estar no lugar de outro",
    "number_traded": "o original tem {other} junto dessas palavras, e aqui está {number}",
    "role_or_order_swapped": "pode ter mudado quem faz o quê, ou o que vem antes",
    "relation_changed": "mudou a ligação entre os fatos",
    "relation_invented": "entrou uma ligação de causa que o original não faz",
    "relation_dropped": "saiu uma ligação entre os fatos",
    "ambiguous_referent_resolved": "o texto escolheu a quem um pronome se refere",
    "referent_changed": "pode ter mudado a quem um pronome se refere",
    "referent_introduced": "entrou um nome que o original não menciona",
    "regional_referent_changed": "{text} virou {replacement}, que em outra região é outra coisa",
    "tense_changed": "mudou o tempo do verbo ({lemma})",
    "lookalike_swapped": "{before} virou {after}: são parecidas e dizem coisas diferentes; veja qual o original quis dizer",
    "verb_form_changed": "mudou a forma do verbo ({before} → {after})",
    "quote_form_changed": "a citação mudou de acento ou de pontuação ({text})",
    "maybe_quotation_changed": "mudou um trecho que pode ser citação ({text})",
    "maybe_quotation_unmarked": "um trecho que pode ser citação perdeu as aspas ({text})",
    "dependent_sentence_moved": "uma frase que retoma a anterior saiu de perto dela",
    "sentence_dropped": "frase do original que saiu",
    "sentence_not_carried": "trecho do original sem par no texto",
    "possible_omission": "trecho do original sem par no texto",
    "possible_addition": "trecho quase todo novo",
    "span_missing": "está no original e não no texto",
    "span_added": "está no texto e não no original",
    "span_repeated": "aparece mais vezes que no original",
    "spelling_modernized": "a grafia de um texto antigo foi atualizada",
    "spelling_archaized": "entrou grafia antiga",
    "slip_mended": "engano de escrita corrigido",
    "code_marking_added": "ganhou marca de código",
    "length_ratio": "o tamanho mudou muito (o texto tem {ratio} do original)",
    "structure_changed": "mudou o número de listas, títulos ou tabelas",
    "paragraphs_changed": "mudou o número de parágrafos",
}
# The order of the second list: first what most often hides a change of fact, last what a rewriting always sets off.
_ORDER = ("accusation", "name", "number", "attribution", "agent", "fact", "event", "closed", "lookalike", "recipient", "referent", "relation", "modality", "negation", "causality", "commitment", "span_added",
          "qualifier", "condition", "quantifier", "tense", "role", "possible_addition")
_ONLY_NAMED = {"span_missing", "span_added", "span_repeated"}
_QUOTATION = {"span_missing": "no original", "span_added": "no texto"}


def _nearest(text: str, other: str) -> int:
    """Where the piece of ``text`` with the most words of the other side starts: a long sentence is not cut where nothing was compared."""
    there = set(re.findall(r"\w{4,}", other.lower()))
    words = [(m.start(), m.end(), m.group(0).lower()) for m in re.finditer(r"\w{4,}", text)]
    held = [(len({w for a, b, w in words if start <= a and b <= start + EXCERPT and w in there}), -start) for start, _, _ in words]
    return -max(held)[1] if held and max(held)[0] else 0


def _cut(text: str, around: str = "", other: str = "") -> str:
    """At most ``EXCERPT`` characters, whole words, with the word the alert is about inside, or else what the other side also says."""
    text = " ".join(str(text).split())
    if len(text) <= EXCERPT:
        return text
    at = re.search(rf"(?<!\w){re.escape(around)}(?!\w)", text, re.I) if around else None
    start = max(0, min(at.start() - EXCERPT // 2 if at else _nearest(text, other), len(text) - EXCERPT))
    piece = text[start:start + EXCERPT]
    if start:
        piece = "…" + (piece if text[start - 1] == " " else piece.split(" ", 1)[-1])
    return piece if start + EXCERPT >= len(text) else piece.rsplit(" ", 1)[0] + "…"


def _quoted(text: str, around: str = "", other: str = "") -> str:
    text = _cut(text, around, other)
    whole = len(text) > 1 and text[0] in "\"“”«" and text[-1] in "\"“”»" and not re.search(r'["“”«»]', text[1:-1])
    return text if whole else f'"{text}"'


_TRADED = {"office": 'no original, "{office}" não é {name}, e sim {other}', "around": "o original diz isto de {other}, e aqui está {name}",
           "sentence": "{name} e {other} podem ter trocado de lugar"}


def _what(issue: dict) -> str:
    code = issue["code"]
    if code == "name_traded":
        return _TRADED[issue["how"]].format(**issue)
    if code in _WHAT:
        fields = {k: (f"{v:.0%}" if k == "ratio" else _quoted(v)) for k, v in issue.items() if isinstance(v, (str, int, float))}
        try:
            return _WHAT[code].format(**fields)
        except KeyError:                                       # an alert without one of the fields is still told
            return _WHAT[code].split(" {")[0].split(" ({")[0]
    category, _, how = code.rpartition("_")
    mark = _MARKS.get(category)
    if mark is None:
        return "outro ponto a conferir: " + _cut(issue["message"])
    if how == "moved":
        return f"{mark}: passou de uma frase para outra"
    words = ", ".join(dict.fromkeys(_quoted(w.lower()) for w in issue.get("examples") or []))
    return f"{mark}: {'entrou' if issue.get('after', 0) > issue.get('before', 0) else 'saiu'}{' ' + words if words else ''}"


def _turning(issue: dict, sentence: str | None) -> str:
    """The word of ``sentence`` around which the two sides traded places; the alert keeps only its beginning, without accents."""
    pivot = issue.get("pivot")
    return next((w for w in re.findall(r"\w+", sentence or "") if pivot and _plain(w).startswith(pivot)), "")


def _where(issue: dict) -> list[str]:
    """The passage on each side, when the alert has one."""
    at, held = issue.get("location") or {}, issue.get("where") or {}
    first = (held.get("sentences") or [None])[0]
    source = (at.get("source_sentence") or issue.get("source_sentence") or issue.get("removed_from") or (first if held.get("side") == "source" else None))
    text = (at.get("candidate_sentence") or issue.get("candidate_sentence") or issue.get("added_to") or (first if held.get("side") == "candidate" else None))
    alone = issue.get("clause") or issue.get("sentence")
    if alone and issue["code"] == "possible_addition":
        source, text = None, alone
    elif alone and not source:
        source = alone
    word = (issue.get("examples") or [issue.get("text") or ""])[0]
    turn = _turning(issue, source)
    return ([f"veja o que está antes e depois de {_quoted(turn)}"] if turn else []) + [
        f"{side}: {_quoted(said, _turning(issue, said) or word, other or '')}"
        for side, said, other in (("no original", source, text), ("no texto", text, source)) if said]


def _listed(names: list[str]) -> str:
    names = list(dict.fromkeys(names))
    return "; ".join(names[:LISTED]) + (f"; e mais {len(names) - LISTED}" if len(names) > LISTED else "")


def _rank(issue: dict) -> int:
    return next((n for n, start in enumerate(_ORDER) if issue["code"].startswith(start)), len(_ORDER))


# v0.56: these values are in the source, and the page said they were not
_SAID_INSIDE = {"value_put_together": "o original não traz este valor escrito assim, só as partes dele ou um número próximo; veja se está certo",
                "now_said_otherwise": "o original diz “atual” ou parecido, e não “hoje”; veja se o texto não marca um dia",
                "value_from_a_quotation": "o original diz isto dentro de uma citação; veja se aqui quer dizer o mesmo",
                "told_in_another_language": "o original diz isto em outra língua; veja se a tradução está certa"}


_LEFT_OUT = frozenset({"possible_omission", "sentence_dropped", "sentence_not_carried"})


def _left_out(issue: dict) -> str:
    return str(issue.get("clause") or issue.get("sentence") or (issue.get("location") or {}).get("source_sentence") or "")


def _points(issues: list[dict]) -> list[str]:
    """One line for each thing that may have changed; values and names of the same kind share a line, and so does the same doubt."""
    grouped: dict[tuple[str, bool], list[str]] = {}
    for issue in issues:
        if issue.get("type") == "quote" and issue["code"] in _QUOTATION:
            grouped.setdefault(("citação: as palavras entre aspas não são mais as da pessoa citada, ou ela saiu", False), []).append(
                f"{_QUOTATION[issue['code']]}: {_quoted(issue['text'])}")
        elif isinstance(issue.get("rewording"), str) and issue["rewording"] in _SAID_INSIDE:      # a denial said another way holds a dict
            grouped.setdefault((_SAID_INSIDE[issue["rewording"]], True), []).append(_quoted(issue["text"]))
        elif issue["code"] in _ONLY_NAMED:
            grouped.setdefault((_WHAT[issue["code"]], True), []).append(_quoted(issue["text"]))
        else:
            grouped.setdefault((_what(issue), False), []).append(" | ".join(_where(issue)))
    lines = []
    for (what, one_line), places in grouped.items():
        if one_line:
            lines.append(f"- {what}: {_listed(places)}")
            continue
        places = [p for p in dict.fromkeys(places) if p]
        lines += [f"- {what}"] + [f"    {p}" for p in places[:LISTED]] + ([f"    e mais {len(places) - LISTED}"] if len(places) > LISTED else [])
    return lines


def page(report: dict, left_out_on_request: bool = False) -> str:
    """The whole answer of ``compare --plain``."""
    status, issues = report["status"], report["issues"]
    first = [i for i in issues if i["severity"] == "critical"]
    decide = [i for i in issues if i["severity"] == "major" and i.get("rewording") == "reader_decides"]
    issues = [i for i in issues if i not in decide]
    asked = [i for i in issues if i["severity"] == "major" and i.get("rewording") == "omission_under_request"]
    rest = [i for i in issues if i["severity"] == "major" and i.get("rewording") != "omission_under_request"]
    gone = [i for i in rest if left_out_on_request and i["code"] in _LEFT_OUT]
    rest = [i for i in rest if i not in gone]
    out = [_FIRST_LINE.get(status, _FIRST_LINE["review_required"])]
    if first:
        out += ["", _FIX] + _points(first)
    if decide:
        out += ["", _DECIDE] + list(dict.fromkeys(f"- {'no texto' if c['side'] == 'candidate' else 'no original'}, “{c['word'].lower()}”: {_quoted(c['sentence'], c['word'])}" for i in decide for c in i["counted"][:4]))
        out += [f"- no original: {_quoted(i['source_sentence'])}\n  no texto: {_quoted(i['candidate_sentence'])}" for i in decide if "source_sentence" in i]
    if report.get("open_claims") and left_out_on_request:
        out += ["", _OPEN] + [f"- {_quoted(c['sentence'], c['word'])}" for c in report["open_claims"]]
    if rest:
        out += ["", _READ] + _points(sorted(rest, key=_rank))
    if asked and left_out_on_request:
        out += ["", "Ficou de fora, como o pedido permite: " + _listed([_quoted(i["text"]) for i in asked if i.get("text")])]
    if gone:                                                    # v0.59: a line each was most of the page of a good summary
        said = [_quoted(w) for i in gone if (w := _left_out(i))]
        out += ["", f"Frases e trechos do original que ficaram de fora ({len(gone)}). Veja se algum faz falta a quem vai ler: " + "; ".join(said[:LISTED]) + (f"; e mais {len(gone) - LISTED}" if len(gone) > LISTED else "")]
    if report.get("other_language"):
        out += ["", "O original tem trechos em outra língua, e deles esta comparação só lê datas, valores, nomes e negações: confira você o resto da tradução. O primeiro: " + _quoted(report["other_language"][0])]
    if any(s["not_read"] for s in report.get("sources", [])):    # v0.103: a Word or PDF file
        out += ["", "Parte do arquivo não foi lida, como imagem, comentário ou página sem texto. A lista está em `sources`, na saída sem `--plain`: conte a quem pediu."]
    for s in report.get("sources", []):                         # v0.108
        out += ["", f"{s['file']}: {s['warning']}"] if s.get("warning") else []
    out += ["", _FILL[status]] if status in _FILL else [""]
    out += ["Frase para copiar no fim da resposta a quem pediu o texto, que não viu esta página: " + _SAY.get(status, _SAY["other"])]
    return "\n".join(out)

"""v0.20 G1: an explicit genre in the person's words keeps its family downstream.

Defect of 0.19.0rc1: the router kept an explicit genre as given ("romance histórico"), but the decision points
compared it with the internal values ("literary", "academic"). A novel's represented speech got correction
suggestions, and the literary edit limits did not apply. The catalogue already knew the family.

Sentences are invented.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.longform import literary_policy
from voznativa.router import genre_value, route

SPEECH = "— Nóis vai embora amanhã — disse o vaqueiro. — Os boi tão tudo cansado."


def classes(text, genre):
    return {(d["class"], d["action"]) for d in diagnose(text, route(text, genre=genre))["diagnostics"]}


class ExplicitLiteraryGenre(unittest.TestCase):
    def test_defect_a_literary_genre_in_portuguese_preserves_represented_speech(self):
        for genre in ("romance histórico", "romance", "conto", "crônica", "cordel", "roteiro"):
            with self.subTest(genre=genre):
                self.assertEqual(classes(SPEECH, genre), {("literary_license", "preserve")})

    def test_defect_the_router_names_the_canonical_genre_and_keeps_the_words(self):
        g = route(SPEECH, genre="romance histórico")["genre"]
        self.assertEqual(g["value"], "romance histórico")
        self.assertEqual(g["canonical"], "literary")
        self.assertEqual(g["catalogue"]["family"], "literario")
        self.assertEqual(genre_value(route(SPEECH, genre="romance histórico")), "literary")

    def test_defect_the_literary_edit_limits_apply(self):
        ctx = route(SPEECH, genre="conto")
        self.assertEqual(literary_policy(SPEECH, genre_value(ctx))["policy"], "literary_prose")


class ControlsKeepTheirGenre(unittest.TestCase):
    def test_control_a_non_literary_genre_still_suggests(self):
        self.assertNotIn(("literary_license", "preserve"), classes(SPEECH, "notícia"))

    def test_control_personal_writing_has_no_canonical_genre(self):
        # a letter or a diary is not necessarily literary art: no internal equivalent, the value is kept
        g = route(SPEECH, genre="carta")["genre"]
        self.assertNotIn("canonical", g)
        self.assertEqual(genre_value(route(SPEECH, genre="carta")), "carta")

    def test_control_an_unknown_genre_is_kept_as_given(self):
        self.assertEqual(genre_value(route(SPEECH, genre="zine experimental")), "zine experimental")

    def test_control_internal_values_are_unchanged(self):
        self.assertEqual(genre_value(route(SPEECH, genre="literary")), "literary")
        self.assertEqual(genre_value(route("Texto.", genre="academic")), "academic")

    def test_academic_essay_resolves_to_the_academic_family(self):
        g = route("Neste ensaio, eu argumento que a autoria precisa ser revista.", genre="ensaio acadêmico")["genre"]
        self.assertEqual(g["catalogue"]["family"], "academico")
        self.assertEqual(g["canonical"], "academic")


class RegisterIsNotDerivedFromTheCanonicalGenre(unittest.TestCase):
    """Measured on the development corpora: a formal register derived from "artigo científico" made the planner
    propose edits to quoted transcribed speech. The register stays as the request gives it."""

    def test_control_quoted_speech_in_a_scientific_text_is_not_planned_for_edit(self):
        from voznativa.planner import plan
        text = ('Os relatos foram transcritos como falados. Um participante disse: "Era uma vez, né? '
                'O pai deles tava cansado." A análise mostra marcas de oralidade.')
        ctx = route(text, genre="artigo científico")
        self.assertEqual(ctx["genre"]["canonical"], "academic")
        self.assertNotEqual(ctx["register"]["value"], "formal")
        reasons = [r.get("id") for s in plan(text, ctx)["sentences"] for r in s.get("reasons", [])]
        self.assertNotIn("orality_in_formal", reasons)


class ClosedClassAgreementAlarms(unittest.TestCase):
    def test_defect_a_latin_plural_and_an_intensifier(self):
        for text in ("Os amici curiae participaram do julgamento no tribunal.",
                     "Muitas surgiram cedo, outras bastante tardiamente, no estudo."):
            d = [x["text"] for x in diagnose(text, route(text, genre="news"))["diagnostics"]
                 if x["type"] == "plural_agreement"]
            self.assertEqual(d, [], text)

    def test_control_a_real_slip_in_a_scientific_text(self):
        text = "Os autores apresentam as pesquisa científicas mais recentes da área."
        d = [x["text"] for x in diagnose(text, route(text, genre="artigo científico"))["diagnostics"]
             if x["type"] == "plural_agreement"]
        self.assertEqual(d, ["as pesquisa"])


if __name__ == "__main__":
    unittest.main()

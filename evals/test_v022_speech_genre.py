"""v0.22 G1: a floor speech has more than one addressee, which the catalogue's transcribed-speech entry did not say."""
import unittest

from voznativa import genres


class FloorSpeech(unittest.TestCase):
    def first(self, text):
        return genres.resolve(text)["matches"][0]

    def test_a_floor_speech_finds_its_own_entry(self):
        for asked in ("discurso parlamentar", "pronunciamento sobre a seca", "discurso em plenário"):
            self.assertEqual(self.first(asked)["id"], "discurso-de-plenario", asked)

    def test_it_says_that_two_forms_of_address_may_be_right(self):
        entry = self.first("discurso parlamentar")
        self.assertTrue(any("dois tratamentos" in x for x in entry["legitimate"]))
        self.assertTrue(any("horários" in x for x in entry["fidelity"]))

    def test_control_a_plain_transcript_keeps_its_entry(self):
        for asked in ("palestra", "depoimento", "podcast"):
            self.assertEqual(self.first(asked)["id"], "fala-transcrita", asked)


if __name__ == "__main__":
    unittest.main()

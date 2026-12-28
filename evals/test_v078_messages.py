"""v0.78: short messages: one sentence by itself, without accents, and how people write when they talk."""
import re
import unittest

from voznativa.diagnose import diagnose


def _said(text: str) -> list[tuple[str, str | None]]:
    """The word and its right form, which for a missing accent (a note since v0.76) is only in the message."""
    named = re.compile(r"(?:is written|the place is) '(.+?)'")
    return [(d["text"], d.get("fix") or (named.search(d["message"]) or [None, None])[1]) for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class Messages(unittest.TestCase):
    def test_one_sentence_by_itself(self):
        for text, word, fix in (("Ele nao veio.", "nao", "não"), ("A policia chegou.", "policia", "polícia"), ("Obrigado pela atencao.", "atencao", "atenção"), ("Ninguem respondeu.", "Ninguem", "Ninguém"),
                                ("Mudou o intinerário.", "intinerário", "itinerário"), ("Perdi o onibus.", "onibus", "ônibus"), ("Tenho uma duvida.", "duvida", "dúvida"),
                                ("Ate amanhã!", "Ate", "Até"), ("Ola Maria, tudo bem?", "Ola", "Olá"), ("Peco desculpas pelo atraso.", "Peco", "Peço")):
            self.assertIn((word, fix), _said(text), text)

    def test_other_languages_and_titles_stay_quiet(self):
        for text in ("La historia politica.", "El camino es largo.", "Una reunion importante.", "Vox populi.", "Radio Nacional.", "Obrigada pela ajuda.", "Chegou cedo.",
                     "Ola Toivonen marcou dois gols.", "A ola da torcida foi bonita.", "Eu peco pelo excesso.", "Ate an apple.", "So what?"):
            self.assertEqual(_said(text), [], text)

    def test_how_people_write_when_they_talk(self):
        for text, word, fix in (("Chego amanhã as 8h.", "as", "às"), ("A aula começou as 19:30.", "as", "às"),
                                ("Ele anda por ai.", "ai", "aí"), ("Segue os arquivos da semana.", "Segue", "Seguem"), ("Bom dia, segue os boletos.", "segue", "seguem")):
            self.assertIn((word, fix), _said(text), text)
        for text in ("Segundo a polícia, agente não estava armado.", "O agente vai depor amanhã.", "A loja abre até as 22h.", "Trabalhou das 8h às 18h.", "Todas as 8h foram pagas.", "Ai de quem chegar tarde.",
                     "Esta casa é nova.", "Segue as regras da casa.", "Aqui são as 22:00.",
                     "A afinação mais usada, chamada de natural, segue as notas da escala.", "Os lados são bi e ai seu comprimento.", "A viagem ronda as 5 horas.", "O efeito excede as 14 horas.", "As vogais ae e ai têm outro som.", "O ponto fica no plano e ai para i = 1 são vetores."):
            self.assertEqual(_said(text), [], text)


if __name__ == "__main__":
    unittest.main()

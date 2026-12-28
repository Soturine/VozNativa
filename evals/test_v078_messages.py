"""v0.78: short messages: one sentence by itself, without accents, and how people write when they talk."""
import unittest

from voznativa.diagnose import diagnose


def _said(text: str) -> list[tuple[str, str | None]]:
    return [(d["text"], d.get("fix")) for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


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
        for text, word, fix in (("Agente vai sair cedo.", "Agente", "A gente"), ("Acho que agente precisa conversar.", "agente", "a gente"), ("Chego amanhã as 8h.", "as", "às"), ("A aula começou as 19:30.", "as", "às"),
                                ("Ele anda por ai.", "ai", "aí"), ("Esta tudo certo com a entrega.", "Esta", "Está"), ("Segue os arquivos da semana.", "Segue", "Seguem"), ("Bom dia, segue os boletos.", "segue", "seguem")):
            self.assertIn((word, fix), _said(text), text)
        for text in ("Segundo a polícia, agente não estava armado.", "O agente vai depor amanhã.", "A loja abre até as 22h.", "Trabalhou das 8h às 18h.", "Todas as 8h foram pagas.", "Ai de quem chegar tarde.",
                     "Esta casa é nova.", "Segue as regras da casa.", "Aqui são as 22:00.",
                     "A afinação mais usada, chamada de natural, segue as notas da escala.", "Escreveu agente vamos, no plural.", "Os lados são bi e ai seu comprimento."):
            self.assertEqual(_said(text), [], text)


if __name__ == "__main__":
    unittest.main()

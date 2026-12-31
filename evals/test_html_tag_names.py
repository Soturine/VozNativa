"""The name of an HTML tag is not a Portuguese word without its accent.

``missing_accent`` read the tag ``<video>`` of a Markdown page as "vídeo" without the accent. Inline code and code blocks
were already left alone; HTML written straight into the page was not.

Sentences invented. Defect tests fail on 0.110.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose


def missing(text):
    return [d["text"] for d in diagnose(text)["diagnostics"] if d["type"] == "missing_accent"]


class TagNames(unittest.TestCase):
    def test_defect_tag_in_a_markdown_page(self):
        text = "Veja o passeio pelo aplicativo:\n\n<video class=\"filme\" controls muted>\n</video>\n\nDepois instale o programa.\n"
        self.assertEqual(missing(text), [])

    def test_defect_tag_inside_a_sentence(self):
        self.assertEqual(missing("O leitor abre a página e toca o passeio em <video> sem instalar nada no computador."), [])

    def test_control_the_word_in_prose(self):
        self.assertEqual(missing("Veja o video do passeio pelo aplicativo e depois instale o programa."), ["video"])

    def test_control_the_word_between_tags(self):
        self.assertEqual(missing("<p>Veja o video do passeio pelo aplicativo e depois instale o programa.</p>"), ["video"])

    def test_control_a_less_than_sign_is_not_a_tag(self):
        self.assertEqual(missing("Quando o tempo é < video do passeio pelo aplicativo, a pessoa espera e depois instala o programa."), ["video"])


if __name__ == "__main__":
    unittest.main()

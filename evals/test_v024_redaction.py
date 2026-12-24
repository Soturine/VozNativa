"""v0.24 F3: what a recorded run may not carry, probed with synthetic secrets.

Before, ``scrub_secrets`` knew eight formats and four assignment names, so a JWT, ``GITHUB_TOKEN=...`` (no word
boundary before TOKEN), a quoted JSON key, a password inside a URL, a Basic header or a private key block went through;
``scrub_message`` removed a user's sentence only when it was quoted back letter by letter.

Every secret is built at run time, so this file carries no credential-shaped text (the privacy gate audits it).
"""
import unittest

from voznativa.redact import MASK, redact_argv, scrub_message, scrub_secrets, strip_paths

S = "Zx9" + "Qw7Er5Ty3Ui1Op0" + "As8Df6Gh4"
P = "pass" + "word"
T = "tok" + "en"
W = "C:\\" + "Users\\marina"
H = "/ho" + "me/marina"
K = "api" + "_key"


def leaks(out):
    return any(S[i:i + 8] in out for i in range(len(S) - 7))


class Credentials(unittest.TestCase):
    def test_defect_provider_formats(self):
        for text in ("gl" + "pat-" + S, "np" + "m_" + S + S, "h" + "f_" + S + S, "py" + "pi-" + S + S,
                     "sk" + "_live_" + S, "rk" + "_test_" + S, "xa" + "pp-1-A0-" + S, "ya" + "29." + S,
                     "GOC" + "SPX-" + S, "https://hooks.slack.com/serv" + "ices/T0/B0/" + S,
                     "ey" + "JhbGciOiJIUzI1NiJ9.ey" + "JzdWIiOiIxIn0." + S):
            self.assertFalse(leaks(scrub_secrets(f"error: {text} rejected")), text[:8])
        temporary = "AS" + "IA" + "ABCDEFGH12345678"
        self.assertNotIn(temporary, scrub_secrets(f"id {temporary}"))

    def test_defect_private_key_block_even_when_cut(self):
        head = "-----BEGIN PRIVATE " + "KEY-----"
        for text in (f"{head}\n{S}\n{S}\n-----END PRIVATE " + "KEY-----\nfim", f"{head}\n{S}\n{S}"):
            self.assertFalse(leaks(scrub_secrets(text)))
        self.assertTrue(scrub_secrets(f"{head}\n{S}\n-----END PRIVATE " + "KEY-----\nfim").endswith("\nfim"))

    def test_defect_assignments(self):
        for text in (f"GITHUB_{T.upper()}={S}", f"AWS_SECRET_ACCESS_" + f"KEY={S}", f"client_sec" + f"ret={S}",
                     f'{{"{K}": "{S}"}}', f'{{"access_{T}":"{S}"}}', f"x-api-" + f"key: {S}", f"senha: {S}",
                     f"senha={S}", f"passwd={S}", f"{P}: uma frase longa {S}", f"chave de API: {S}",
                     f"run --openai-api-" + f"key {S}"):
            self.assertFalse(leaks(scrub_secrets(text)), text[:14])

    def test_defect_headers_and_addresses(self):
        for text in (f"Authorization: Basic {S}", f"Cookie: a=1; sid={S}", f"Set-Cookie: sid={S}; Path=/",
                     f"https://ana:{S}@example.org/x", f"postgres://u:{S}@db.example.org/x",
                     f"https://example.org/x?access_{T}={S}&page=2", f"https://example.org/x?sig={S}"):
            self.assertFalse(leaks(scrub_secrets(text)), text[:14])
        self.assertIn("page=2", scrub_secrets(f"https://example.org/x?access_{T}={S}&page=2"))

    def test_a_json_record_keeps_its_other_fields(self):
        out = scrub_secrets(f'{{"{K}": "{S}", "model": "m1", "max_tokens": 900}}')
        self.assertIn('"model": "m1"', out)
        self.assertIn('"max_tokens": 900', out)

    def test_control_prose_and_usage_numbers_stay(self):
        for text in ("A senha foi trocada ontem pela equipe.", "input_tokens: 345, output_tokens: 12",
                     "O segredo do bolo é o fermento.", "Veja https://example.org/x?page=2&lang=pt.",
                     "A chave de leitura do romance é a memória.", "O token de acesso expirou."):
            self.assertEqual(scrub_secrets(text), text)


class CommandLine(unittest.TestCase):
    def test_defect_flags(self):
        for argv in (["--openai-api-" + "key", S], ["--auth-" + T, S], ["--github-" + T, S], ["--pass", S],
                     ["--senha", S], ["--credential", S], ["-u", "ana:" + S], ["--user", "ana:" + S],
                     ["-b", "sid=" + S], ["--cookie=sid=" + S], ["--header=X: " + S], ["-HX-Any: " + S],
                     ["https://ana:" + S + "@example.org"], ["sh", "-c", "run --api-" + "key " + S],
                     ["--config", f'{{"{K}":"{S}"}}']):
            self.assertFalse(leaks(" ".join(redact_argv(argv))), argv[0])

    def test_control_ordinary_flags_keep_their_value(self):
        for argv in (["claude", "-p", "--model", "m1"], ["python", "-u", "run.py"], ["--user", "ana"],
                     ["--max-tokens", "900"], ["ollama", "run", "m1"]):
            self.assertEqual(redact_argv(argv), argv)


class UserText(unittest.TestCase):
    TEXT = "A diretora Marina pediu a revisão do contrato antes da reunião. O prazo termina na sexta."

    def test_defect_the_sentence_with_other_case_spaces_or_quotes(self):
        for said in ("a diretora marina pediu a revisão do contrato", "A diretora  Marina\npediu a revisão do contrato",
                     "«A diretora Marina pediu»", "`A diretora Marina pediu`", "‘A diretora Marina pediu’",
                     "A diretora Marina pediu a revi...", "...retora Marina pediu a revisão do contrato"):
            out = scrub_message(f"claim not found: {said} (line 3)", [self.TEXT])
            for word in ("marina", "pediu", "revi", "retora"):
                self.assertNotIn(word, out.lower(), said)
            self.assertIn("claim not found", out)
            self.assertIn("(line 3)", out)

    def test_control_a_message_that_shares_few_words_stays(self):
        message = "timeout after 60 s: o prazo termina, tente de novo"
        self.assertEqual(scrub_message(message, [self.TEXT]), message)


class Paths(unittest.TestCase):
    def test_defect_the_home_folder_itself_and_file_addresses(self):
        for path in (W, W.replace("\\", "/"), H, W[2:].replace("\\", "/"), f"file://{H}/doc.txt",
                     "file:///" + W.replace("\\", "/") + "/doc.txt"):
            self.assertNotIn("marina", strip_paths(f"open {path}"), path)

    def test_control_the_file_name_stays(self):
        self.assertEqual(strip_paths(f"open {W}\\doc.txt"), "open <path>/doc.txt")
        self.assertIn("doc.txt", strip_paths(f"open file://{H}/doc.txt"))
        self.assertEqual(MASK, "<redacted>")


if __name__ == "__main__":
    unittest.main()

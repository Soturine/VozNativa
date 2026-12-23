"""Privacy of recorded runs (v0.3.0 M6.2, hardened in v0.4.0 M0.6).

Every secret below is fictitious. v0.3.0 --redact hid texts and raw answers
but stored the full model command (credentials included), error messages
that could quote the texts, the absolute path of the cases file and an
unkeyed sha256 that reverses a short text by guessing.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.providers import CommandProvider, ProviderError
from voznativa.redact import MASK, redact_argv, scrub_message, shield

SECRET_TEXT = "É importante destacar que o prazo SEGREDO-42 é sexta."
FAKE_KEY = "sk-ant-FAKE0123456789abcdefFAKE"
FAKE_TOKEN = "ghp_FAKEFAKEFAKEFAKEFAKE0123"

# Writer answers with the secret; the judge answers JSON whose claim quotes it with an
# invalid status (judge.validate's error message used to repeat the claim verbatim).
MODEL = f"""import json, sys
prompt = sys.stdin.read()
if "RESPONSE_SCHEMA" in prompt:
    print(json.dumps({{"verdict": "equivalent", "judge_id": "fake {FAKE_TOKEN}",
                       "claims": [{{"source": "o prazo SEGREDO-42", "status": "bogus"}}]}}))
else:
    print('<final>O prazo SEGREDO-42 é sexta.</final>')
"""
FAILING_MODEL = "import sys\nsys.stderr.write('echo: ' + sys.stdin.read())\nsys.exit(3)\n"


def run_integration(tmp: Path, model_source: str, label: str, *extra: str) -> tuple[subprocess.CompletedProcess, str]:
    model = tmp / "model.py"
    model.write_text(model_source, encoding="utf-8")
    cases = tmp / "private-cases-dir" / "cases.jsonl"
    cases.parent.mkdir()
    cases.write_text(json.dumps({"id": "p1", "genre": "corporate", "text": SECRET_TEXT}) + "\n", encoding="utf-8")
    command = [sys.executable, str(model), "--api-key", FAKE_KEY, f"ANTHROPIC_TOKEN={FAKE_TOKEN}",
               "-H", f"Authorization: Bearer {FAKE_TOKEN}"]
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / "llm_integration.py"), "--cases", str(cases),
                           "--cmd", json.dumps(command), "--model-label", label, "--attempts", "1",
                           "--out-dir", str(tmp / "reports"), *extra],
                          capture_output=True, text=True, cwd=ROOT)
    # Reports go to the test's temp dir: an interrupted run must not leave fake
    # integration reports in evals/integration, where they would read as real runs.
    reports = sorted((tmp / "reports").glob(f"*{label}*"))
    try:
        content = reports[-1].read_text(encoding="utf-8") if reports else ""
    finally:
        for report in reports:
            report.unlink()
    return done, content


class RedactedIntegrationReports(unittest.TestCase):
    def assert_nothing_sensitive(self, content: str, tmp: Path):
        # The path is checked raw and JSON-escaped: on Windows "C:\\Users\\..." is what the
        # report contains, and a raw-only check passed there by accident (found on Linux).
        for secret in ("SEGREDO-42", FAKE_KEY, FAKE_TOKEN, "private-cases-dir", str(tmp), json.dumps(str(tmp))[1:-1],
                       Path(tmp).name):
            self.assertNotIn(secret, content)
        # An unkeyed sha256 would let anyone confirm a guessed text.
        self.assertNotIn(hashlib.sha256(SECRET_TEXT.encode("utf-8")).hexdigest(), content)

    def test_redact_keeps_no_text_secret_or_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            done, content = run_integration(Path(tmp), MODEL, "privacy-unit-test", "--redact")
            self.assertEqual(done.returncode, 0, done.stderr)
            report = json.loads(content)
            self.assertTrue(report["redacted"])
            self.assertIn(MASK, json.dumps(report["command"]))
            # The fake judge quotes the secret in a claim with an invalid status: the rejection path must
            # run, or "no secret in the report" says nothing about it. (v0.11 audit: this line was
            # assertIn("judge", (judge_error or "") + "judge"), true whatever the run did.)
            self.assertIn("claim status must be one of", report["results"][0]["judge_error"] or "")
            self.assert_nothing_sensitive(content, Path(tmp))

    def test_provider_error_that_echoes_the_prompt_is_scrubbed(self):
        with tempfile.TemporaryDirectory() as tmp:
            done, content = run_integration(Path(tmp), FAILING_MODEL, "privacy-unit-fail", "--redact")
            self.assertEqual(json.loads(content)["results"][0]["outcome"], "provider_error")
            self.assert_nothing_sensitive(content, Path(tmp))

    def test_credentials_are_masked_even_without_redact(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, content = run_integration(Path(tmp), MODEL, "privacy-unit-plain")
            self.assertNotIn(FAKE_KEY, content)
            self.assertNotIn(FAKE_TOKEN, content)
            self.assertIn("SEGREDO-42", content)  # texts are kept on purpose without --redact

    def test_command_paths_are_stripped_even_without_redact(self):
        # v0.11 (V011-GAP-28): five published reports kept the model CLI's absolute path, with the user's profile
        # folder, because paths were stripped only with --redact. The path says nothing the basename does not.
        with tempfile.TemporaryDirectory() as tmp:
            _, content = run_integration(Path(tmp), MODEL, "privacy-unit-path")
            command = json.dumps(json.loads(content)["command"])
            for leak in (str(tmp), json.dumps(str(tmp))[1:-1], Path(tmp).name):
                self.assertNotIn(leak, command)
            self.assertIn("<path>/model.py", command)

    def test_cases_file_and_version_carry_no_absolute_path_without_redact(self):
        # Capability (v0.12 intake of local commit 0259dab): a run without --redact whose cases file lives outside
        # the checkout recorded the cases file as an absolute path, and the CLI version line verbatim, so a
        # profile folder could still reach a published report after V011-GAP-28 cleaned the command.
        with tempfile.TemporaryDirectory() as tmp:
            version_cmd = json.dumps([sys.executable, "-c", f"print('cli 1.0 at ' + {str(Path(tmp) / 'bin')!r})"])
            done, content = run_integration(Path(tmp), MODEL, "privacy-unit-cases", "--version-cmd", version_cmd)
            self.assertEqual(done.returncode, 0, done.stderr)
            report = json.loads(content)
            self.assertEqual(report["cases_file"], "cases.jsonl")
            self.assertTrue(report["cli_version"].startswith("cli 1.0 at "), report["cli_version"])
            for leak in (str(tmp), json.dumps(str(tmp))[1:-1], Path(tmp).name):
                self.assertNotIn(leak, content)

    def test_redact_key_makes_hashes_comparable_across_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp, "redact.key")
            hashes = []
            for label in ("privacy-unit-k1", "privacy-unit-k2"):
                sub = Path(tmp, label)
                sub.mkdir()
                _, content = run_integration(sub, MODEL, label, "--redact", "--redact-key", str(key))
                hashes.append(json.loads(content)["results"][0]["original"]["hmac_sha256"])
            self.assertEqual(hashes[0], hashes[1])
            self.assertNotIn(key.read_text(encoding="ascii"), content)


class RedactionHelpers(unittest.TestCase):
    def test_argv_masks_flags_assignments_and_known_formats(self):
        argv = ["claude", "-p", "--api-key", FAKE_KEY, "--token=abc123", "OPENAI_API_KEY=xyz",
                "-H", "Authorization: Bearer abc", f"--note={FAKE_TOKEN}", "--model", "claude-sonnet-5-5"]
        out = redact_argv(argv)
        self.assertEqual(out[:3], ["claude", "-p", "--api-key"])
        self.assertNotIn(FAKE_KEY, " ".join(out))
        self.assertNotIn("abc123", " ".join(out))
        self.assertNotIn("xyz", " ".join(out))
        self.assertNotIn("Bearer abc", " ".join(out))
        self.assertNotIn(FAKE_TOKEN, " ".join(out))
        self.assertEqual(out[-2:], ["--model", "claude-sonnet-5-5"])

    def test_messages_lose_secrets_quotes_and_known_sentences(self):
        message = f"claim status must be one of [...]: {{'source': 'o prazo SEGREDO-42'}} key={FAKE_KEY} " \
                  f"while reading: {SECRET_TEXT}"
        out = scrub_message(message, [SECRET_TEXT])
        self.assertNotIn("SEGREDO-42", out)
        self.assertNotIn(FAKE_KEY, out)
        self.assertIn("claim status must be one of", out)

    def test_absolute_paths_keep_only_the_file_name(self):
        from voznativa.redact import strip_paths
        self.assertEqual(strip_paths(r"C:\Users\ana\AppData\Local\Temp\x\model.py"), "<path>/model.py")
        self.assertEqual(strip_paths("command:/usr/bin/python /home/ana/m.py"), "command:<path>/python <path>/m.py")
        for keep in ("vence em 18/10/2026", "https://example.org/a/b", "e/ou"):
            self.assertEqual(strip_paths(keep), keep)

    def test_a_folder_may_start_with_any_character(self):
        from voznativa.redact import strip_paths
        for path in (r"C:\Users\ana\2026-cliente\model.py", "C:/Users/ana/2026-cliente/model.py",
                     "/home/ana/2026-cliente/model.py", r"C:\Users\ana\Área\model.py", "/home/ana/Área/model.py",
                     r"C:\2026\ana\model.py", "/2026/ana/model.py", "/Área/ana/model.py",
                     r"\\servidor\2026\ana\model.py", r"C:\Users\ana\(novo)\-x\@y\model.py"):
            with self.subTest(path=path):
                self.assertEqual(strip_paths(path), "<path>/model.py")
                self.assertEqual(strip_paths(f"erro em {path}: falhou"), "erro em <path>/model.py: falhou")

    def test_a_folder_name_may_have_spaces(self):
        from voznativa.redact import strip_paths
        for path in (r"C:\Users\Ana Maria\x\model.py", "C:/Users/Ana Maria/x/model.py", "C:/Users/Ana Maria\\x\\model.py",
                     "/Users/Ana Maria/x/model.py",
                     r"C:\Users\Ana Maria\2026 - cliente novo\model.py", r"C:\Meus Projetos\model.py",
                     r"\\servidor\Ana Maria\model.py", r"C:\Users\ana.lu silva\model.py"):
            with self.subTest(path=path):
                self.assertEqual(strip_paths(path), "<path>/model.py")
                self.assertEqual(strip_paths(f"--arquivo={path}"), "--arquivo=<path>/model.py")
                self.assertEqual(strip_paths(f"erro em {path}: falhou"), "erro em <path>/model.py: falhou")

    def test_separators_may_change_after_a_name_with_spaces(self):
        from voznativa.redact import strip_paths
        for path in (r"C:\Users\Ana Maria/x/model.py", r"C:\Users\ana/Meus Projetos/model.py",
                     r"C:\Meus Projetos/Ana Maria\x/model.py", r"\\servidor\Ana Maria/x/model.py"):
            with self.subTest(path=path):
                self.assertEqual(strip_paths(path), "<path>/model.py")
                self.assertEqual(strip_paths(f"erro em {path}: falhou"), "erro em <path>/model.py: falhou")
        for text, expected in (
                (r"C:\a\m.py em 10/12/2026", "<path>/m.py em 10/12/2026"),
                (r"C:\a\m.py e docs/nota.md", "<path>/m.py e docs/nota.md"),
                ("/home/ana/pasta e/ou arquivo", "<path>/pasta e/ou arquivo"),
                (r"C:\a\folder and/or file", "<path>/folder and/or file")):
            with self.subTest(text=text):
                self.assertEqual(strip_paths(text), expected)

    def test_a_folder_name_may_have_an_apostrophe(self):
        from voznativa.redact import strip_paths
        for path in (r"C:\Users\D'Ávila\x\model.py", "C:/Users/D'Ávila/x/model.py", "/home/D'Ávila/x/model.py",
                     r"C:\Users\Ana D'Ávila\x\model.py", "/Users/Ana D'Ávila/caixa d'água/model.py",
                     r"\\servidor\D'Ávila\model.py", r"C:\Users\D'Ávila'\x\model.py", "/home/Ana D'Ávila'/x/model.py",
                     r"C:\Users\'t Ávila\x\model.py"):
            with self.subTest(path=path):
                self.assertEqual(strip_paths(path), "<path>/model.py")
                self.assertEqual(strip_paths(f"erro em '{path}': falhou"), "erro em '<path>/model.py': falhou")
                for message in (f"erro em {path}: falhou", f"erro em '{path}': falhou", f"can't open {path}",
                                f'erro em "{path}": falhou'):
                    self.assertNotIn("vila", scrub_message(message))

    def test_a_quote_still_ends_a_path(self):
        from voznativa.redact import strip_paths
        for text, expected in (
                ("['/home/ana/m.py', 'docs/a']", "['<path>/m.py', 'docs/a']"),
                (r"'C:\a\m.py' e 'C:\b\n.py'", "'<path>/m.py' e '<path>/n.py'"),
                ("/home/ana/d'agua.txt", "<path>/d'agua.txt"),
                ("a caixa d'água e/ou o balde", "a caixa d'água e/ou o balde")):
            with self.subTest(text=text):
                self.assertEqual(strip_paths(text), expected)
        self.assertNotIn("SEGREDO", scrub_message("erro: 'texto SEGREDO' em '/home/ana/m.py'"))

    def test_text_after_a_path_is_kept(self):
        from voznativa.redact import strip_paths
        for text, expected in (
                (r"leia C:\a b\m.py e C:\c d\n.py", "leia <path>/m.py e <path>/n.py"),
                ("/usr/bin/python /home/Ana Maria/m.py", "<path>/python <path>/m.py"),
                (r"\\srv\a\m.py \\srv\b\n.py", "<path>/m.py <path>/n.py"),
                ("/home/ana/m.py em 10/12/2026", "<path>/m.py em 10/12/2026"),
                (r"C:\a\pasta e/ou arquivo", "<path>/pasta e/ou arquivo"),
                ("abra /home/ana/m.py\ne docs/nota.md", "abra <path>/m.py\ne docs/nota.md"),
                ("prazo /10 dias úteis e/ou acordo", "prazo /10 dias úteis e/ou acordo")):
            with self.subTest(text=text):
                self.assertEqual(strip_paths(text), expected)

    def test_dates_fractions_and_links_are_not_paths(self):
        from voznativa.redact import strip_paths
        for keep in ("10/12/2026", "de 1/2/2026 a 3/4/2026", "dia /10/2026", "3/4 de xícara", "24/7", "e/ou",
                     "razão 16:9/4", "às 10:30/11:30", "https://example.org/2026/12/a", "docs/2026/nota.md"):
            with self.subTest(keep=keep):
                self.assertEqual(strip_paths(keep), keep)

    def test_short_texts_are_not_reversible_by_plain_hash(self):
        a, b = shield("sim", b"k1"), shield("sim", b"k2")
        self.assertNotEqual(a["hmac_sha256"], b["hmac_sha256"])
        self.assertNotEqual(a["hmac_sha256"], hashlib.sha256(b"sim").hexdigest())

    def test_provider_id_and_errors_carry_no_credential(self):
        provider = CommandProvider([sys.executable, "--api-key", FAKE_KEY, "-c", "import sys; sys.exit(2)"],
                                   retries=0)
        self.assertNotIn(FAKE_KEY, provider.id)
        failing = CommandProvider([sys.executable, "-c", f"import sys; sys.stderr.write('token {FAKE_TOKEN}');"
                                                         "sys.exit(2)"], retries=0)
        with self.assertRaises(ProviderError) as caught:
            failing.generate("x")
        self.assertNotIn(FAKE_TOKEN, str(caught.exception))


if __name__ == "__main__":
    unittest.main()


class ReviewKeyCreation(unittest.TestCase):
    """H6: the HMAC review key is created with mode 0600 in one step (it used
    to be written world-readable and chmod-ed after), and a pre-existing file
    is read, never overwritten."""

    def test_new_key_is_private_from_creation(self):
        import os
        import stat
        from voznativa.review import _load_key
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "keys" / "review.key"
            os.environ["VOZNATIVA_REVIEW_KEY"] = str(path)
            try:
                key = _load_key(create=True)
                self.assertEqual(len(key), 32)
                self.assertEqual(bytes.fromhex(path.read_text(encoding="ascii")), key)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                self.assertEqual(_load_key(create=True), key)  # existing key reused, not replaced
            finally:
                os.environ.pop("VOZNATIVA_REVIEW_KEY", None)


class AssuranceRecordSanitizer(unittest.TestCase):
    """CP0 tool: recorded tool output is published only after the home, temp
    and project directories are replaced, in every spelling tools print."""

    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("assurance_record", ROOT / "scripts" / "assurance_record.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def test_every_spelling_of_a_directory_is_replaced(self):
        rules = [(p, label) for p, label in self.mod.sanitizer(Path(r"C:\Users\ana\proj"))]
        # Synthetic spellings of a Windows project path (the rules come from the real
        # home/temp too, so only the project rule is asserted here).
        project_rules = [(p, l) for p, l in rules if l == "<PROJECT>"]
        for text in (r"C:\Users\ana\proj\voznativa\x.py", "C:/Users/ana/proj/voznativa/x.py",
                     r'"C:\Users\ana\proj\voznativa\x.py"', "/c/Users/ana/proj/voznativa/x.py",
                     r"c:\users\ana\PROJ\voznativa\x.py"):
            out = self.mod.sanitize(text, project_rules)
            self.assertNotIn("ana", out, text)
            self.assertIn("<PROJECT>", out, text)

    def test_a_path_escaped_twice_is_replaced(self):
        # CP16: a skip reason holding a Windows path, serialised inside JSON twice.
        rules = [(p, l) for p, l in self.mod.sanitizer(Path(r"C:\Users\ana\proj")) if l == "<PROJECT>"]
        twice = json.dumps(json.dumps(r"C:\Users\ana\proj\voznativa\x.py"))
        out = self.mod.sanitize(twice, rules)
        self.assertNotIn("ana", out, twice)
        self.assertIn("<PROJECT>", out)

    def test_home_and_temp_of_this_machine_are_replaced(self):
        import tempfile as tf
        rules = self.mod.sanitizer(ROOT)
        for path in (str(Path.home() / "secret-folder" / "a.txt"), str(Path(tf.gettempdir()) / "run" / "b.json")):
            out = self.mod.sanitize(path + " | " + path.replace("\\", "/") + " | " + json.dumps(path), rules)
            self.assertNotIn(Path.home().name, out.replace("<HOME>", "").replace("<TMP>", "").replace("<PROJECT>", ""),
                             out)

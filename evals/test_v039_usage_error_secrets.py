"""v0.39: a usage error repeats what was typed. A key typed in the wrong place must not reach the terminal or a CI log."""
import contextlib
import io
import unittest

from voznativa.cli import main

KEY = "sk-" + "exemploFICTICIO1234567890"


class UsageErrors(unittest.TestCase):
    def test_a_key_in_the_wrong_place_is_masked(self):
        for argv in (["analyze", "texto.txt", "--token=" + KEY], ["analyze", "texto.txt", "--api-token", KEY], [KEY]):
            with self.subTest(argv[-1][:8]):
                err = io.StringIO()
                with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stop:
                    main(argv)
                self.assertEqual(stop.exception.code, 64)
                self.assertNotIn(KEY, err.getvalue())
                self.assertIn("<redacted>", err.getvalue())

    def test_an_ordinary_mistake_is_still_explained(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            main(["analyze", "texto.txt", "--formato", "curto"])
        self.assertIn("--formato", err.getvalue())


if __name__ == "__main__":
    unittest.main()

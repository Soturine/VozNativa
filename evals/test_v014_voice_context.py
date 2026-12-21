"""Voice by context, conflict not forced, quotations left out, features the author switches off (v0.14, CP4 / B6).

Samples are SYNTHETIC. The same author writes with emoji to friends and none in work email: the profile keeps
both, the contract uses the matching one, and for a destination with no samples it follows the source text
instead of an average that fits neither.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from voznativa import profile as voice
from voznativa.contract import resolve
from voznativa.router import route

ROOT = Path(__file__).resolve().parents[1]

CHAT = ["oi gente!! chego umas oito 😄 levo o bolo 🎂 e vcs levam o refri?",
        "gente, atrasei um pouco 😅 mas tô indo! guardem um lugar pra mim 🙏",
        "chegueiii 🎉 cadê vcs? tô perto da entrada, do lado do quiosque 😄"]
MAIL = ["Prezados, envio em anexo a planilha revisada. Os valores do segundo trimestre foram conferidos.",
        "Bom dia. Confirmo a reunião de quinta-feira às 14h. Peço que tragam o cronograma atualizado.",
        "Olá, equipe. A entrega foi adiada para a próxima semana. O motivo está descrito no relatório."]


def samples():
    return ([{"text": t, "channel": "whatsapp", "genre": "mensagem"} for t in CHAT]
            + [{"text": t, "channel": "email", "genre": "email-trabalho"} for t in MAIL])


def contract_for(prof, channel, text="Mensagem curta de teste."):
    ctx = route(text, channel=channel)
    return resolve(ctx, prof, None, text)


class Strata(unittest.TestCase):
    def setUp(self):
        self.prof = voice.build(samples() * 2)   # twelve samples: enough maturity, two channels, two genres

    def test_profile_keeps_one_stratum_per_declared_context(self):
        self.assertEqual(set(self.prof["strata"]["channel"]), {"whatsapp", "email"})
        self.assertEqual(set(self.prof["strata"]["genre"]), {"mensagem", "email-trabalho"})
        self.assertEqual(voice.validate(self.prof), [])

    def test_matching_channel_uses_that_voice(self):
        chat = contract_for(self.prof, "whatsapp")["features"]["emoji"]
        mail = contract_for(self.prof, "email")["features"]["emoji"]
        self.assertEqual((chat["value"], mail["value"]), ("frequent", "none"))
        self.assertIn("whatsapp", chat["source"])

    def test_destination_without_samples_does_not_get_a_forced_average(self):
        c = contract_for(self.prof, "social")
        self.assertEqual(c["features"]["emoji"]["value"], "follow_source")
        self.assertIn("varies by channel", c["features"]["emoji"]["source"])
        self.assertTrue(any(v["feature"] == "emoji" and v["dimension"] == "channel"
                            for v in c["profile"]["voice_conflicts"]))

    def test_a_feature_the_author_switched_off_follows_the_source(self):
        prof = voice.build(samples() * 2, disabled=["emoji"])
        self.assertEqual(contract_for(prof, "whatsapp")["features"]["emoji"],
                         {"value": "follow_source", "source": "disabled by the author", "confidence": None})

    def test_character_profile_is_labelled(self):
        prof = voice.build(samples() * 2, subject="character:narradora")
        c = contract_for(prof, "whatsapp")
        self.assertEqual(c["profile"]["subject"], "character:narradora")
        self.assertTrue(any("not the author's own voice" in w for w in c["warnings"]))

    def test_few_samples_still_apply_nothing(self):
        c = contract_for(voice.build(samples()[:2]), "whatsapp")
        self.assertFalse(c["profile"]["used"])


class Quotations(unittest.TestCase):
    def test_quoted_passages_are_not_the_authors_style(self):
        own = "Acho que dá para fechar amanhã. Vou conferir os números antes."
        quoted = own + " Ele escreveu: “Nada — absolutamente nada — será aprovado sem o parecer — repito — final.”"
        clean, removed = voice.strip_quotations(quoted)
        self.assertNotIn("—", clean)
        self.assertGreaterEqual(removed, 7)
        prof = voice.build([{"text": quoted}] * 3)
        self.assertEqual(prof["style"]["em_dash_per_100w"]["mean"], 0)
        self.assertGreater(prof["source"]["excluded_quoted_words"], 0)

    def test_short_quotes_and_email_replies_are_handled(self):
        text = "Ela disse “tá bom” e saiu.\n> linha citada do e-mail anterior — com travessão\nMinha resposta."
        clean, _ = voice.strip_quotations(text)
        self.assertIn("“tá bom”", clean)
        self.assertNotIn("linha citada", clean)


class Cli(unittest.TestCase):
    def test_manifest_builds_a_multi_context_profile_with_no_raw_text(self):
        folder = Path(tempfile.mkdtemp())
        items = []
        for i, s in enumerate(samples() * 2):
            (folder / f"a{i}.txt").write_text(s["text"], encoding="utf-8")
            items.append({"path": f"a{i}.txt", "channel": s["channel"], "genre": s["genre"]})
        (folder / "m.json").write_text(json.dumps(items), encoding="utf-8")
        out = subprocess.run([sys.executable, "-X", "utf8", "-m", "voznativa", "profile", "--manifest",
                              str(folder / "m.json"), "--disable", "em_dash"], cwd=ROOT, capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        prof = json.loads(out.stdout)
        self.assertEqual(set(prof["strata"]["channel"]), {"whatsapp", "email"})
        self.assertEqual(prof["overrides"]["disabled"], ["em_dash"])
        self.assertNotIn("planilha", out.stdout)


if __name__ == "__main__":
    unittest.main()

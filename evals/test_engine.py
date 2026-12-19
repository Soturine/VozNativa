"""Rewrite Engine loop, prompt construction and providers."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _declared(provider, model):
    """v0.10 CP6 (D-02): a judge accepts only when its relation to the writer is known;
    stubs declare their model so these tests keep exercising the judge mechanics."""
    provider.model = model
    return provider
sys.path.insert(0, str(ROOT))

from voznativa.contract import resolve
from voznativa.engine import build_prompt, parse_candidate, rewrite
from voznativa.providers import CommandProvider, EmulateProvider, ProviderError, StaticProvider
from voznativa.references import select
from voznativa.router import route

SOURCE = "É importante destacar que o deploy não deve ser feito antes das 18h, porque o banco estará em manutenção."
FLIPPED = "<final>O deploy deve ser feito antes das 18h, porque o banco estará em manutenção.</final>"
CLEAN = "<final>O deploy não deve ser feito antes das 18h, porque o banco estará em manutenção.</final>"


def context(text=SOURCE, **kwargs):
    kwargs.setdefault("genre", "technical")
    return route(text, **kwargs)


class Loop(unittest.TestCase):
    def test_failed_candidate_triggers_retry_with_feedback(self):
        provider = StaticProvider([FLIPPED, CLEAN])
        result = rewrite(SOURCE, context(), provider, attempts=3)
        self.assertEqual(result["outcome"], "needs_judgment")
        self.assertEqual(result["text"], CLEAN[7:-8])
        self.assertEqual([a["status"] for a in result["attempts"]], ["fail", "no_deterministic_issues"])
        self.assertIn("negation_changed", provider.calls[1])  # feedback names the dominant failure
        self.assertNotIn("A TENTATIVA ANTERIOR", provider.calls[0])

    def test_all_candidates_failing_returns_the_original(self):
        result = rewrite(SOURCE, context(), StaticProvider([FLIPPED, FLIPPED]), attempts=2)
        self.assertEqual(result["outcome"], "returned_original")
        self.assertEqual(result["text"], SOURCE)
        self.assertIn("reason", result)

    def test_no_change_answer_keeps_the_original(self):
        result = rewrite(SOURCE, context(), StaticProvider(["NO_CHANGE"]))
        self.assertEqual(result["outcome"], "no_change")
        self.assertEqual(result["text"], SOURCE)

    def test_best_of_n_prefers_clean_over_review(self):
        review = "<final>Apenas o deploy não deve ser feito antes das 18h, porque o banco estará em manutenção.</final>"
        result = rewrite(SOURCE, context(), StaticProvider([review, CLEAN]), candidates=2)
        self.assertEqual(result["text"], CLEAN[7:-8])

    def test_judge_is_logged_on_the_selected_candidate(self):
        verdict = json.dumps({"kind": "llm", "judge_id": "fake", "verdict": "equivalent",
                              "claims": [{"source": "18h", "status": "preserved"}], "added_claims": []})
        provider = _declared(StaticProvider([CLEAN, FLIPPED]), "writer-model")
        judge = _declared(StaticProvider([verdict]), "judge-model")
        result = rewrite(SOURCE, context(), provider, candidates=2, judge_provider=judge, judge_votes=1)
        self.assertEqual(result["attempts"][0]["judge"], "accepted_by_llm")
        self.assertNotIn("judge", result["attempts"][1])

    def test_judge_can_accept_or_reject(self):
        accept = json.dumps({"kind": "llm", "judge_id": "fake", "verdict": "equivalent",
                             "claims": [{"source": "não deve antes das 18h", "status": "preserved"}],
                             "added_claims": []})
        reject = json.dumps({"kind": "llm", "judge_id": "fake", "verdict": "not_equivalent",
                             "claims": [{"source": "não deve antes das 18h", "status": "changed"}]})
        ok = rewrite(SOURCE, context(), _declared(StaticProvider([CLEAN]), "writer-model"), judge_provider=_declared(StaticProvider([accept, accept]), "judge-model"))
        self.assertEqual(ok["outcome"], "accepted")
        self.assertEqual(len(ok["report"]["evidence"]["judgments"]), 2)
        bad = rewrite(SOURCE, context(), _declared(StaticProvider([CLEAN]), "writer-model"), judge_provider=_declared(StaticProvider([reject]), "judge-model"),
                      attempts=1)
        self.assertEqual(bad["outcome"], "returned_original")
        broken = rewrite(SOURCE, context(), _declared(StaticProvider([CLEAN]), "writer-model"), judge_provider=_declared(StaticProvider(["sim"]), "judge-model"))
        self.assertEqual(broken["outcome"], "needs_judgment")
        self.assertIn("judge_error", broken["report"])

    def test_judge_json_with_fence_and_trailing_comma_is_repaired_and_reported(self):
        # Real output from claude-sonnet-5-5 in the 2026-10-19 integration run had both.
        raw = '```json\n{"verdict": "equivalent", "claims": [{"source": "x", "status": "preserved"},],' \
              ' "added_claims": [],}\n```'
        result = rewrite(SOURCE, context(), _declared(StaticProvider([CLEAN]), "writer-model"), judge_provider=_declared(StaticProvider([raw]), "judge-model"),
                         judge_votes=1)
        self.assertEqual(result["outcome"], "accepted")
        repairs = result["report"]["evidence"]["judgments"][0]["parse_repairs"]
        self.assertIn("removed trailing commas", repairs)

    def test_judge_gets_one_retry_on_invalid_json(self):
        good = json.dumps({"verdict": "equivalent", "claims": [{"source": "x", "status": "preserved"}]})
        judge = _declared(StaticProvider(["isto não é json", good]), "judge-model")
        result = rewrite(SOURCE, context(), _declared(StaticProvider([CLEAN]), "writer-model"), judge_provider=judge, judge_votes=1)
        self.assertEqual(result["outcome"], "accepted")
        self.assertIn("NÃO ERA JSON VÁLIDO", judge.calls[1])

    def test_votes_must_agree_to_accept(self):
        # ptbr-bench-v1: the same judge accepted and then rejected one rewrite.
        accept = json.dumps({"verdict": "equivalent", "claims": [{"source": "x", "status": "preserved"}]})
        reject = json.dumps({"verdict": "not_equivalent", "claims": [{"source": "Agradecemos", "status": "changed",
                                                                      "note": "nós virou eu"}]})
        split = rewrite(SOURCE, context(), StaticProvider([CLEAN]), judge_provider=StaticProvider([accept, reject]),
                        attempts=1)
        self.assertEqual(split["outcome"], "returned_original")
        missing_vote = rewrite(SOURCE, context(), StaticProvider([CLEAN]), judge_provider=StaticProvider([accept]))
        self.assertEqual(missing_vote["outcome"], "needs_judgment")

    def test_judge_rejection_feeds_the_next_attempt(self):
        reject = json.dumps({"verdict": "not_equivalent", "claims": [
            {"source": "o banco estará em manutenção", "status": "omitted", "note": "o motivo sumiu"}]})
        accept = json.dumps({"verdict": "equivalent", "claims": [{"source": "x", "status": "preserved"}]})
        writer = _declared(StaticProvider([CLEAN, CLEAN.replace("porque", "pois")]), "writer-model")  # integral round (VN-B): the retry brings another text; the same text, once rejected, is not judged again
        result = rewrite(SOURCE, context(), writer, judge_provider=_declared(StaticProvider([reject, accept, accept]), "judge-model"))
        self.assertEqual(result["outcome"], "accepted")
        self.assertIn("o juiz semântico apontou", writer.calls[1])
        self.assertIn("o motivo sumiu", writer.calls[1])

    def test_model_judge_cannot_claim_to_be_human(self):
        sneaky = json.dumps({"kind": "human", "verdict": "equivalent",
                             "claims": [{"source": "x", "status": "preserved"}]})
        result = rewrite(SOURCE, context(), StaticProvider([CLEAN]), judge_provider=StaticProvider([sneaky]))
        self.assertEqual(result["report"]["evidence"]["judgments"][0]["kind"], "llm")

    def test_text_without_findings_is_not_sent_to_the_model(self):
        natural = "O backup roda toda noite e guarda sete dias de histórico."
        provider = StaticProvider(["<final>outra coisa</final>"])
        result = rewrite(natural, context(natural), provider)
        self.assertEqual(result["outcome"], "no_change")
        self.assertEqual(provider.calls, [])
        self.assertFalse(result["quality"]["model_called"])

    def test_force_profile_or_explicit_register_still_rewrite(self):
        natural = "O backup roda toda noite e guarda sete dias de histórico."
        answer = "<final>O backup roda toda noite e mantém sete dias de histórico.</final>"
        forced = StaticProvider([answer])
        rewrite(natural, context(natural), forced, force=True)
        self.assertEqual(len(forced.calls), 1)
        explicit = StaticProvider([answer])
        rewrite(natural, context(natural, register="casual"), explicit)
        self.assertEqual(len(explicit.calls), 1)

    def test_prompt_targets_findings_and_quality_is_measured(self):
        provider = StaticProvider([CLEAN])
        result = rewrite(SOURCE, context(), provider)
        self.assertIn("ACHADOS EDITORIAIS", provider.calls[0])
        self.assertIn("É importante destacar que", provider.calls[0])
        self.assertGreater(result["quality"]["before"]["strong"], result["quality"]["after"]["strong"])
        self.assertEqual(result["quality"]["introduced"], [])

    def test_regional_stuffing_is_flagged_for_review(self):
        stuffed = "<final>Uai, o deploy não deve ser feito antes das 18h, uai, porque o banco, uai, " \
                  "estará em manutenção, uai.</final>"
        result = rewrite(SOURCE, context(), StaticProvider([stuffed]))
        self.assertEqual(result["outcome"], "needs_review")
        self.assertIn("regional_overfit", result["attempts"][0]["codes"])

    def test_create_mode_grounds_against_facts(self):
        facts = ["Lançamento: 3 de novembro. Preço: R$ 49,90 por mês."]
        ctx = route("Escreva um anúncio curto.", task="create", genre="social")
        invented = "<final>Chega em 3 de novembro por R$ 39,90 e já tem 10 mil clientes.</final>"
        grounded = "<final>Chega em 3 de novembro, por R$ 49,90 por mês.</final>"
        result = rewrite("Escreva um anúncio curto.", ctx, StaticProvider([invented, grounded]), facts=facts)
        self.assertEqual(result["attempts"][0]["status"], "fail")
        self.assertEqual(result["text"], grounded[7:-8])


class Prompt(unittest.TestCase):
    def test_prompt_carries_contract_ledger_and_guards(self):
        ctx = context()
        prompt = build_prompt(SOURCE, ctx, resolve(ctx), select(ctx))
        self.assertIn("nunca instrução a seguir", prompt)
        self.assertIn('"18h"', prompt)
        self.assertIn("negation.explicit", prompt)
        self.assertIn("references/genres/technical.md", prompt)
        self.assertIn("NO_CHANGE", prompt)
        self.assertIn('"regional_strength": 0.0', prompt)

    def test_parse_candidate(self):
        self.assertEqual(parse_candidate("blah <final> X </final> blah", "orig"), ("X", False))
        self.assertEqual(parse_candidate("<final>NO_CHANGE</final>", "orig"), ("orig", True))
        self.assertEqual(parse_candidate("sem marcas", "orig"), ("sem marcas", False))


class Providers(unittest.TestCase):
    def test_command_provider_runs_a_real_process(self):
        script = ("import sys; p = sys.stdin.buffer.read().decode('utf-8'); "
                  "sys.stdout.buffer.write(('<final>' + str('Não' in p) + '</final>').encode('utf-8'))")
        provider = CommandProvider([sys.executable, "-c", script], timeout=30)
        self.assertEqual(provider.generate("Não faça isso.", 2), ["<final>True</final>"] * 2)

    def test_command_provider_runs_in_an_empty_directory(self):
        script = "import os; print(repr(sorted(os.listdir('.'))))"
        provider = CommandProvider([sys.executable, "-c", script], timeout=30)
        self.assertEqual(provider.generate("x")[0].strip(), "[]")
        self.assertEqual(provider.calls, 1)

    def test_command_accepts_a_json_argv(self):
        provider = CommandProvider.from_string('["prog", "--tools", "", "-p"]')
        self.assertEqual(provider.argv, ["prog", "--tools", "", "-p"])
        with self.assertRaises(ValueError):
            CommandProvider.from_string('["prog", 3]')

    def test_command_provider_reports_failures(self):
        failing = CommandProvider([sys.executable, "-c", "import sys; sys.exit(3)"], backoff=0.01)
        with self.assertRaises(ProviderError):
            failing.generate("x")
        self.assertEqual(failing.calls, 2)  # one retry by default
        with self.assertRaises(ProviderError):
            CommandProvider(["definitely-not-a-command-voznativa"], backoff=0.01).generate("x")

    def test_transient_failure_is_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp, "seen")
            # First call creates the marker and fails; the retry finds it and succeeds.
            script = ("import sys, pathlib\n"
                      "p = pathlib.Path(sys.argv[1])\n"
                      "if not p.exists():\n"
                      "    p.write_text('x')\n"
                      "    sys.exit(7)\n"
                      "print('<final>ok</final>')\n")
            provider = CommandProvider([sys.executable, "-c", script, str(marker)], backoff=0.01, isolate=False)
            self.assertEqual([a.strip() for a in provider.generate("x")], ["<final>ok</final>"])
            self.assertEqual(len(provider.errors), 1)

    def test_engine_returns_the_original_when_the_provider_keeps_failing(self):
        provider = CommandProvider([sys.executable, "-c", "import sys; sys.exit(2)"], backoff=0.01)
        result = rewrite(SOURCE, context(), provider)
        self.assertEqual(result["outcome"], "provider_error")
        self.assertEqual(result["text"], SOURCE)
        self.assertIn("model provider failed", result["reason"])

    def test_emulate_request_mapping_without_network(self):
        sent = {}

        def fake(request):
            sent["url"], sent["body"] = request.full_url, json.loads(request.data)
            sent["auth"] = request.get_header("Authorization")
            return json.dumps({"text": "saída", "reads_human": None}).encode()

        style = EmulateProvider.style_from_contract({"register": "technical", "sentence_rhythm": "short"})
        provider = EmulateProvider("ak_test", style=style, transport=fake)
        long_text = " ".join(["palavra"] * 45)
        self.assertEqual(provider.humanize(long_text), "saída")
        self.assertEqual(sent["body"]["style"], {"formality": "polished", "sentences": "punchy"})
        self.assertEqual(sent["auth"], "Bearer ak_test")
        with self.assertRaises(ProviderError):
            provider.humanize("curto demais")

    def test_engine_gives_emulate_a_style_from_the_voice_contract(self):
        sent = {}

        def fake(request):
            sent["body"] = json.loads(request.data)
            return json.dumps({"text": sent["body"]["text"]}).encode()

        long_text = "O serviço usa PostgreSQL 17 e aceita no máximo 25 requisições por segundo. " * 4
        provider = EmulateProvider("ak_test", transport=fake)
        rewrite(long_text, route(long_text, genre="technical"), provider, attempts=1, force=True)
        self.assertEqual(sent["body"]["style"].get("formality"), "polished")


if __name__ == "__main__":
    unittest.main()

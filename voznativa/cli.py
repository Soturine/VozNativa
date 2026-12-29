"""``voznativa`` command line.

Exit codes for ``compare`` and ``ground`` (usable as a gate in scripts and CI):
  0  identical, or accepted with a recorded judgment
  1  fail: deterministic violation
  2  review_required: a human must look
  3  no_deterministic_issues: equivalence unverified, a semantic judgment is required
Usage errors (unknown flag, missing argument) and unreadable input exit 64 for
every command, so a gate never reads a typo as one of the statuses above.
Other commands exit 0 on success.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

from . import __version__

EXIT_BY_STATUS = {"identical": 0, "accepted_by_llm": 0, "accepted_by_human": 0, "fail": 1,
                  "review_required": 2, "human_review_claimed": 2, "no_deterministic_issues": 3}


def cmd_review(args):
    """Interactive human review; refuses to run without a terminal."""
    from .compare import apply_judgment, compare
    from .review import interactive_review, key_path
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("voznativa review needs an interactive terminal: a person must answer it. "
                         "Agents and scripts cannot record a human review.")
    original, candidate = _read(args.original), _read(args.candidate)
    report = compare(original, candidate)
    judgment = interactive_review(original, candidate, report, args.reviewer, ssh_key=args.ssh_key,
                                  principal=args.principal)
    Path(args.out).write_text(json.dumps(judgment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    from .judge import validate
    final = apply_judgment(report, validate(judgment, original, candidate))
    signer = args.ssh_key or key_path()
    sys.stdout.write(f"saved {args.out} (signed with {signer}); status: {final['status']}\n")
    return EXIT_BY_STATUS.get(final["status"], 2)


def _read(path: str) -> str:
    if path == "-":
        # Console code pages (cp1252/cp850 on Windows) would corrupt "não".
        data = sys.stdin.buffer.read() if hasattr(sys.stdin, "buffer") else sys.stdin.read()
        return data.decode("utf-8-sig") if isinstance(data, bytes) else data
    if str(path).lower().endswith((".docx", ".pdf")):
        raise ValueError(f"este comando lê só texto; `diagnose` e `compare` leem {Path(path).suffix.lower()} direto. Para os outros, tire o texto antes: "
                         f"{Path(path).suffix.lower()[1:]} extract ARQUIVO --text texto.txt")
    from . import files
    return files.text(path)


def _json(path: str):
    """v0.109: a file of JSON, and where it breaks when it does."""
    said = _read(path)
    try:
        return json.loads(said)
    except json.JSONDecodeError as error:
        near = said[max(0, error.pos - 30):error.pos + 10].replace("\n", " ")
        raise ValueError(f"{Path(path).name}: JSON inválido na linha {error.lineno}, coluna {error.colno}, perto de «{near}» ({error.msg}). "
                         'Aspas retas dentro de um texto levam barra antes: \\"') from None


def _read_any(path: str) -> tuple[str, dict | None]:
    """v0.103: a text file, or the text of a ``.docx`` or ``.pdf`` with where each paragraph is."""
    from . import documents
    return documents.read(path) if documents.is_document(path) else (_read(path), None)


def _emit(data, as_text: str | None = None) -> None:
    if as_text is not None:
        sys.stdout.write(as_text if as_text.endswith("\n") else as_text + "\n")
        return
    sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def _protected(args) -> list[str]:
    """--protect TERM (repeatable) and --protect-file (one term per line, # comments)."""
    terms = list(getattr(args, "protect", None) or [])
    if getattr(args, "protect_file", None):
        terms += [line.strip() for line in _read(args.protect_file).splitlines()
                  if line.strip() and not line.strip().startswith("#")]
    return terms


def _shorten_arg(p):
    p.add_argument("--shorten-request", metavar="PEDIDO", help="the user's words that ask for a shorter text: what was left out "
                   "becomes a question (review), never an approval; a value that changed still fails")


def _protect_args(p):
    p.add_argument("--protect", action="append", help="term that must survive verbatim (repeatable)")
    p.add_argument("--protect-file", help="file with one protected term per line")


def _html_args(parser, *, editorial=False):
    parser.add_argument("--html-out", help="write a new standalone editorial report (.html)")
    if editorial:
        parser.add_argument("--editorial-notes", help="JSON list of literal before/after excerpts and a reason")
        parser.add_argument("--delivery-reason", default="", help="editorial decision or reason for keeping the original")


def _write_editorial_html(args, original, candidate, report, *, notes=None, **delivery):
    if not args.html_out:
        return
    from .editorial_report import render, write
    notes_path = getattr(args, "editorial_notes", None)
    if notes_path:
        notes = _json(notes_path)
        if notes is None:
            raise ValueError("--editorial-notes exige uma lista JSON")
    reason = delivery.pop("reason", "") or getattr(args, "delivery_reason", "")
    write(args.html_out, render(original, candidate, report, notes=notes, reason=reason, **delivery))


def cmd_ledger(args):
    from .ledger import build
    _emit(build(_read(args.text), _protected(args)).as_dict())


def _within_compare_limit(*texts: str) -> None:
    """Fail closed on inputs larger than a document plan accepts (v0.8 CP13):
    ``compare`` is not linear, so a huge file would run for many minutes."""
    from .document import Limits
    limit = Limits().max_words
    for text in texts:
        words = len(text.split())
        if words > limit:
            raise ValueError(f"texto grande demais para o compare: {words} palavras > {limit}. "
                             "Divida o documento ou use `rewrite --long-form`, que valida por unidades.")


def _declared_judgment(raw: str) -> dict:
    """A judgment read from a file: its generator_relation is what its author wrote, never observed by the engine
    (v0.10.5 V105-GAP-11, found by the Derivanta Framework audit). The file cannot claim otherwise."""
    judgment = json.loads(raw)
    if isinstance(judgment, dict):
        judgment["relation_evidence"] = "DECLARED"
    return judgment


def _shorten_request(args) -> dict | None:
    """v0.39 C8: the user's words that ask for a shorter text, in the form the engine gives its judge. What the request leaves
    out becomes a question; a value that changed still fails."""
    if args.shorten_request is None:
        return None
    if not args.shorten_request.strip():
        raise ValueError("--shorten-request needs the words of the user that ask for a shorter text")
    return {"mode": "ADAPT", "pedido": args.shorten_request.strip(), "destination": [], "omission_allowed": True}


def cmd_compare(args):
    from . import documents
    from .compare import apply_judgment, compare
    from .judge import validate
    (original, first), (candidate, second) = _read_any(args.original), _read_any(args.candidate)
    _within_compare_limit(original, candidate)
    request = _shorten_request(args)
    report = compare(original, candidate, _protected(args), omission_allowed=bool(request))
    if request:
        report["requested_omission"] = {"request": request["pedido"], "left_out": [
            i["text"] for i in report["issues"] if i.get("rewording") == "omission_under_request" and i.get("text")]}
    if first or second:
        report["sources"] = [documents.summary(about) for about in (first, second) if about]
    for path in args.judgment or []:
        report = apply_judgment(report, validate(_declared_judgment(_read(path)), original, candidate, request))
    _write_editorial_html(args, original, candidate, report, kept_original=args.kept_original)
    from .plain import page
    _emit(report, page(report, bool(request)) if args.plain else None)
    return EXIT_BY_STATUS.get(report["status"], 2)


def cmd_judge_prompt(args):
    from .compare import compare
    from .judge import grounding_prompt, prompt
    original, candidate = _read(args.original), _read(args.candidate)
    if args.fact or args.repo:
        # Create mode: the first argument is the request; the judge checks the
        # candidate against every authorized source, not only the request.
        from .engine import authorized_sources
        from .project import ground, scan
        facts, project = [_read(f) for f in args.fact or []], scan(args.repo) if args.repo else None
        _emit(None, grounding_prompt(authorized_sources(original, facts, project), candidate,
                                     ground(candidate, None, facts + [original], project)))
        return
    request = _shorten_request(args)
    _emit(None, prompt(original, candidate, compare(original, candidate, omission_allowed=bool(request)), request))


def cmd_analyze(args):
    from .analyze import analyze
    _emit(analyze(_read(args.text)))


def cmd_audit(args):
    from .audit import audit
    profile = _json(args.profile) if args.profile else None
    _emit(audit(_read(args.text), _read(args.original) if args.original else None, profile))


def cmd_region(args):
    from .region import inspect
    _emit(inspect(_read(args.text), args.region))


def cmd_regional(args):
    """Regional Evidence Packs: list them, or say for a text and a requested
    region what a pack may inform and why the system abstains otherwise."""
    from .regional import activate, load_packs, pack_summary
    if args.action == "packs":
        _emit({"kind": "voznativa.regional_packs", "packs": [pack_summary(p) for p in load_packs()]})
        return 0
    if not args.text:
        raise ValueError("regional check needs a text")
    from .router import route
    text = _read(args.text)
    profile = _json(args.profile) if args.profile else None
    context = route(text, genre=args.genre, channel=args.channel, region=args.region,
                    region_strength=args.region_strength)
    result = activate(context, text, profile)
    if args.region:
        # v0.14: the atlas speaks for attested forms the packs do not cover (option, ambiguous or abstain)
        from .atlas import NON_EXCLUSIVE, in_text
        result["atlas"] = {"place": args.region, "period": args.period,
                           "referents": in_text(text, args.region, period=args.period), "note": NON_EXCLUSIVE}
        # v0.20 (live test Q1): the top-level status is the packs' only; an agent read "abstain" there and missed
        # an atlas option. The summary names both sources.
        refs = result["atlas"]["referents"]
        result["summary"] = {"packs": result["status"], "atlas": {r["referent_id"]: r["status"] for r in refs},
                             "read": "two sources: the packs' status above, and the atlas per referent; an atlas "
                                     "option stands when the packs abstain, and the author's form still wins "
                                     "unless the request asks for the place's form"}
    _emit(result)
    return 0


def cmd_drift(args):
    from .drift import inspect
    profile = _json(args.profile) if args.profile else None
    _emit(inspect(_read(args.text), profile=profile))


def cmd_eval(args):
    from .evals import run
    report = run(Path(args.cases), require_frozen=args.require_frozen)
    _emit(report)
    return 0 if report["passed"] == report["cases"] else 1


def cmd_benchmark(args):
    from .benchmark import run
    report = run(Path(args.cases), Path(args.outputs), Path(args.manifest) if args.manifest else None)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_path:
        Path(args.json_path).write_text(payload + "\n", encoding="utf-8")
    _emit(report)


def _contract_args(p):
    from .modes import TASKS
    p.add_argument("--task", default="rewrite", choices=TASKS)
    p.add_argument("--genre")
    p.add_argument("--channel")
    p.add_argument("--register")
    p.add_argument("--audience")
    p.add_argument("--region")
    p.add_argument("--region-strength", type=float, default=0.0)
    p.add_argument("--community")
    p.add_argument("--slang-strength", type=float, default=0.0)
    p.add_argument("--epoch", help="reader's period: current, a year (1995) or a range (1994-1996)")
    p.add_argument("--fact", action="append", help="fact source file (repeatable); never used for voice")
    p.add_argument("--voice-sample", action="append", help="text the author wrote (repeatable); never used for facts")
    p.add_argument("--voice-channel")
    p.add_argument("--repo", help="repository used as a fact source")
    p.add_argument("--document-profile", help="JSON file describing the document (type, authority, series, event year, submission date); attaches the applicable standards")
    p.add_argument("--attr", action="append", metavar="NAME=VALUE",
                   help="open task attribute (repeatable), any name: tone=cordial, genre=roteiro de podcast, "
                        "purpose=convidar; a comma makes a list (genre=e-mail,post), except in pedido=..., the "
                        "request, which is free text read by the writer and the judge. Context for the writer, "
                        "never a rule that edits text; safety fields (facts, protect, judge…) are refused")
    p.add_argument("--attrs-file", help="JSON object of open task attributes (same rules as --attr)")
    p.add_argument("--request-file", help="the user's request (pedido) read from a UTF-8 file, line breaks kept; "
                                          "the same as --attr pedido=... for long or structured requests")
    p.add_argument("--context-proposal", help="JSON answer to `voznativa context --interpret-prompt` from an "
                                              "agent; attributes without evidence are dropped and never "
                                              "override the user's")


def _task_attributes(args) -> tuple[dict, dict | None]:
    from .task_context import parse_pairs, validate_proposal
    attrs = {}
    if getattr(args, "attrs_file", None):
        data = _json(args.attrs_file)
        if not isinstance(data, dict):
            raise ValueError("--attrs-file must hold a JSON object")
        attrs.update(data)
    attrs.update(parse_pairs(getattr(args, "attr", None)))
    if getattr(args, "request_file", None):
        request = _read(args.request_file)
        given = {k: v for k, v in attrs.items() if k.strip().lower() == "pedido"}
        if any(str(v).strip() != request.strip() for v in given.values()):
            raise ValueError("pedido given twice with different texts (--request-file and --attr/--attrs-file)")
        for k in given:
            del attrs[k]
        attrs["pedido"] = request
    proposal = (validate_proposal(_json(args.context_proposal))
                if getattr(args, "context_proposal", None) else None)
    return attrs, proposal


def _route(args, text: str | None = None):
    from .router import route
    text = _read(args.text) if text is None else text
    contract = route(text, task=args.task, genre=args.genre, channel=args.channel,
                     register=args.register, audience=args.audience, region=args.region,
                     region_strength=args.region_strength, community=args.community,
                     slang_strength=args.slang_strength, epoch=args.epoch, fact_sources=args.fact,
                     voice_samples=args.voice_sample, voice_channel=args.voice_channel, repo=args.repo,
                     document_profile=_json(args.document_profile)
                     if getattr(args, "document_profile", None) else None)
    attrs, proposal = _task_attributes(args)
    if attrs or proposal:
        # v0.10 CP2: open attributes travel with the contract; without them the contract is unchanged.
        from .task_context import build
        contract["task_context"] = build(text, contract, attributes=attrs, agent_proposal=proposal)
    return contract


def cmd_context(args):
    from .task_context import build, interpret_prompt
    text = _read(args.text)
    contract = _route(args, text)
    if args.interpret_prompt:
        _emit(None, interpret_prompt(text, contract))
        return
    _emit(contract.get("task_context") or build(text, contract))


def cmd_route(args):
    _emit(_route(args))


def cmd_refs(args):
    from .references import select
    contract = _json(args.contract) if args.contract else _route(args)
    _emit(select(contract, budget_words=args.budget))


def cmd_project(args):
    from .project import scan
    _emit(scan(args.path).summary())


def cmd_ground(args):
    from .compare import apply_judgment
    from .project import ground, scan
    candidate = _read(args.candidate)
    original = _read(args.original) if args.original else None
    request = _read(args.request) if args.request else ""
    facts, project = [_read(f) for f in args.fact or []], scan(args.repo) if args.repo else None
    report = ground(candidate, original, facts + ([request] if request.strip() else []), project)
    if args.judgment:
        from .engine import authorized_sources
        from .judge import validate_grounding
        sources = authorized_sources(request, facts, project, original=original)
        for path in args.judgment:
            report = apply_judgment(report, validate_grounding(_declared_judgment(_read(path)), sources, candidate))
    _write_editorial_html(args, original, candidate, report)
    _emit(report)
    return EXIT_BY_STATUS.get(report["status"], 2)


def cmd_profile(args):
    from .profile import build
    samples = [{"text": _read(path), "channel": args.channel, "date": args.date, "genre": args.genre,
                "purpose": args.purpose, "period": args.period} for path in args.samples]
    if args.manifest:
        from .profile import STRATA
        base = Path(args.manifest).expanduser().resolve().parent
        for item in _json(args.manifest):
            samples.append({"text": _read(str(base / item["path"])),
                            **{k: item.get(k) for k in (*STRATA, "date")}})
    if not samples:
        raise ValueError("give sample files or --manifest")
    _emit(build(samples, subject=args.subject, disabled=args.disable))


def cmd_contract(args):
    from .contract import compact, resolve
    from .profile import validate
    text = _read(args.text) if args.text is not None else None
    context = _json(args.context) if args.context else _route(args, text)
    profile = _json(args.profile) if args.profile else None
    if profile:
        errors = validate(profile)
        if errors:
            raise ValueError("invalid voice profile: " + "; ".join(errors))
    explicit = json.loads(args.set) if args.set else None
    contract = resolve(context, profile, explicit, text)
    _emit(compact(contract) if args.compact else contract)


def _voice_inputs(args):
    from .profile import validate
    profile = _json(args.profile) if args.profile else None
    if profile and validate(profile):
        raise ValueError("invalid voice profile: " + "; ".join(validate(profile)))
    explicit = json.loads(args.set) if args.set else None
    return profile, explicit


def cmd_rewrite_prompt(args):
    from .engine import skill_prompt
    from .project import scan
    text = _read(args.text)
    context = _route(args, text)
    profile, explicit = _voice_inputs(args)
    facts = [_read(f) for f in args.fact or []]
    _emit(None, skill_prompt(text, context, profile, explicit, protect=_protected(args), facts=facts,
                             budget_words=args.budget, inline_references=args.inline_refs,
                             project=scan(args.repo) if args.repo else None, mode=args.mode))


def _provider(spec: str | None, candidates_files: list[str] | None, timeout: float, env: str = "inherit",
              env_allow: list[str] | None = None):
    from .providers import CommandProvider, EmulateProvider, StaticProvider
    if candidates_files:
        return StaticProvider([_read(f) for f in candidates_files])
    if not spec:
        raise ValueError("--cmd, --api-url/--api-model, --emulate or --candidate is required (rewrite needs a provider; to see the cycle "
                         "without a model, run `voznativa demo` or use the stub in examples/quickstart)")
    if spec == "emulate":
        import os
        key = os.environ.get("EMULATE_API_KEY")
        if not key:
            raise ValueError("set EMULATE_API_KEY to use the Emulate provider")
        return EmulateProvider(key, timeout=timeout)
    return CommandProvider.from_string(spec, timeout, env=env, env_allow=tuple(env_allow or ()))


CONFIG_KEYS = ("cmd", "judge_cmd", "provider_env", "provider_env_allow", "api_url", "api_model", "api_key_env",
               "api_allow_remote", "judge_api_url", "judge_api_model", "timeout", "attempts", "candidates",
               "judge_votes", "max_calls", "segment_words", "long_form", "genre", "channel", "register", "protect")


def _apply_config(args) -> dict:
    """Fill every rewrite option not given on the command line from the project
    file, then the user file, then the built-in default (v0.9 CP1). Returns the
    resolution (value and source per key) for the report."""
    from .config import resolve
    resolved = resolve({k: getattr(args, k, None) for k in CONFIG_KEYS})
    for key in CONFIG_KEYS:
        setattr(args, key, resolved[key]["value"])
    return resolved


_DETERMINISTIC_MODES = ("PRESERVE", "REVIEW", "PROOFREAD")


def _has_writer(args) -> bool:
    return bool(args.cmd or args.api_url or args.api_model or args.emulate or args.candidate)


def _model_free(args) -> bool:
    """PRESERVE and REVIEW never call a model. PROOFREAD calls one only when a writer is configured, and
    only for confirmed formal errors it cannot fix deterministically (V011-GAP-12)."""
    return args.mode in ("PRESERVE", "REVIEW") or (args.mode == "PROOFREAD" and not _has_writer(args))


def _pending_formal_errors(diagnosis: dict) -> list[dict]:
    """Confirmed formal errors with no deterministic fix ("nós vai": the form to use needs the sentence)."""
    return [{k: d.get(k) for k in ("type", "text", "start", "end", "message")} for d in diagnosis["diagnostics"]
            if d["class"] == "formal_error" and d.get("status", "ERROR_CONFIRMED") == "ERROR_CONFIRMED"
            and d["action"] != "auto_fix"]


def _call_budget(args, long_form: bool) -> dict:
    """Upper bound of provider calls this rewrite may make (generation, retries and judge)."""
    if _model_free(args):
        return {"max_provider_calls": 0, "counted": "deterministic mode"}
    from .engine import JUDGE_TRIES
    judge = args.judge_votes * JUDGE_TRIES if (args.judge_cmd or args.judge_api_url or args.judge_api_model) else 0
    if long_form:
        return {"max_provider_calls": args.max_calls, "counted": "generation + judge, all units (DF-01)"}
    # VN-B (integral round): the judge may read every eligible candidate of an attempt, one after another
    return {"max_provider_calls": args.attempts * args.candidates * (1 + judge),
            "counted": "attempts x candidates x (1 generation + maximum judge calls per candidate)"}


def _providers(args):
    """Writer and judge from the resolved options. One source per role:
    --cmd, --api-url/--api-model, --emulate or --candidate for the writer;
    --judge-cmd or --judge-api-url/--judge-api-model for the judge."""
    from .providers import ChatAPIProvider
    writers = [n for n, v in (("--cmd", args.cmd), ("--api-url", args.api_url), ("--emulate", args.emulate))
               if v] + (["--candidate"] if args.candidate else [])
    if len(writers) > 1:
        raise ValueError(f"choose one provider, got {' and '.join(writers)}")
    if args.api_url or args.api_model:
        if not (args.api_url and args.api_model):
            raise ValueError("--api-url and --api-model go together (e.g. http://localhost:11434/v1 and a model)")
        provider = ChatAPIProvider(args.api_url, args.api_model, timeout=args.timeout, api_key_env=args.api_key_env,
                                   allow_remote=bool(args.api_allow_remote))
    else:
        provider = _provider("emulate" if args.emulate else args.cmd, args.candidate, args.timeout,
                             args.provider_env, args.provider_env_allow)
    if args.judge_cmd and (args.judge_api_url or args.judge_api_model):
        raise ValueError("choose one judge: --judge-cmd or --judge-api-url/--judge-api-model")
    judge = None
    if args.judge_api_url or args.judge_api_model:
        judge = ChatAPIProvider(args.judge_api_url or args.api_url, args.judge_api_model or args.api_model,
                                timeout=args.timeout, api_key_env=args.api_key_env,
                                allow_remote=bool(args.api_allow_remote))
    elif args.judge_cmd:
        judge = _provider(args.judge_cmd, None, args.timeout, args.provider_env, args.provider_env_allow)
    return provider, judge


def cmd_rewrite(args):
    if args.html_out and args.dry_run:
        raise ValueError("--html-out exige uma execução de rewrite sem --dry-run")
    if str(args.text).lower().endswith(".docx"):
        return _rewrite_docx(args)
    return _rewrite_text(args)


def _rewrite_docx(args):
    """``rewrite FILE.docx --docx-out NEW.docx`` (v0.9 CP5): the editable paragraphs
    go through the long-form engine as blocks (headings as context), and the
    rewritten text is applied to a new file only if every block came back;
    closed paragraphs never reach the model. A new text that does not fit around the citation fields, links and formats of its
    paragraph is left out, and ``kept_original`` says which (v0.99). The original is never written."""
    import tempfile

    from . import docx
    if not args.docx_out:
        raise ValueError("a .docx input needs --docx-out NEW.docx (the original is never written)")
    source = Path(args.text)
    ir = docx.extract(source)
    text, ids = docx.to_text(ir)
    with tempfile.TemporaryDirectory(prefix="voznativa-docx-") as tmp:
        plain = Path(tmp) / (source.stem + ".txt")
        plain.write_text(text, encoding="utf-8")
        args.text = str(plain)
        if args.long_form is None:
            args.long_form = "on"
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = _rewrite_text(args, text_only=False, render_html=False)
    result = json.loads(buffer.getvalue())
    report = {"input": source.name, "elements": ir["summary"], "applied": False, "output": None}
    if result.get("outcome") in ("accepted", "needs_judgment", "needs_review") and result["text"] != text:
        try:
            edits = docx.from_text(ir, ids, result["text"])
            edits, kept = docx.fitting(source, edits, track=args.track)
            if kept:
                report["kept_original"] = kept
            if not edits:
                raise docx.DocxError("no new text fits around the formatting, fields and links of its paragraph")
            written = docx.apply(source, edits, args.docx_out, track=args.author if args.track else None)
            report.update(applied=True, output=written["output"], edited=written["edited"],
                          check=docx.check(source, args.docx_out, allowed=written["edited"]))
        except docx.DocxError as error:
            report["reason"] = str(error)
    else:
        report["reason"] = f"nothing to apply (outcome {result.get('outcome')})"
    result["docx"] = report
    if args.html_out:
        if result["text"] != text and not report["applied"]:
            _write_editorial_html(args, text, result["text"], result.get("report") or result.get("global_report") or {},
                                  kept_original=True, reason=report["reason"])
        else:
            _rewrite_html(args, text, result)
    if args.text_only:
        _emit(None, result["text"])
    else:
        _emit(result)
    return code


def _track_flags(parser):
    parser.add_argument("--track", action="store_true", help="Word: write the changes as tracked changes, to accept or refuse one by one")
    parser.add_argument("--author", default="VozNativa", help="the name shown beside each tracked change and comment (default: VozNativa)")


def cmd_docx(args):
    from . import docx
    if args.docx_command == "extract":
        from . import documents
        if args.list or args.warnings or args.start:
            sys.stdout.write(documents.listing(args.file, args.start, args.warnings) + "\n")
            return 0
        ir = docx.extract(args.file, other_parts=args.other_parts)
        if args.text:
            Path(args.text).write_text(documents.read(args.file)[0], encoding="utf-8")
        if args.out:
            Path(args.out).write_text(json.dumps(ir, ensure_ascii=False, indent=2), encoding="utf-8")
            _emit({k: ir[k] for k in ("kind", "source", "summary")})
        else:
            _emit(ir)
        return 0
    if args.docx_command == "comment":
        notes = _json(args.notes)
        if not notes or isinstance(notes, dict) and not any(notes.values()):
            raise ValueError(f"{Path(args.notes).name}: não há comentário nenhum na lista")
        written = docx.apply(args.file, {}, args.out, comments=notes, author=args.author)
        _emit({k: written[k] for k in ("output", "comments", "source_sha256", "output_sha256")} | {"check": written["verified"]})
        return 0
    if args.docx_command == "apply":
        edits = _json(args.edits)
        if isinstance(edits, dict) and "elements" in edits:       # an edited IR: take the changed texts
            fresh = docx.extract(args.file, other_parts="other_parts" in edits)
            # integral round (CP3): headers, footers, notes and comments are read only; a change there is
            # refused, never dropped in silence
            was = {e["id"]: e for e in fresh.get("other_parts", [])}
            asked = {e.get("id"): e.get("text") for e in edits.get("other_parts") or [] if was.get(e.get("id"), {}).get("text") != e.get("text")}
            notes = {pid: text for pid, text in asked.items() if pid in was and (was[pid]["editable"] or was[pid].get("in_place"))}       # v0.101
            changed = sorted(str(pid) for pid in asked if pid not in notes)
            if changed:
                raise docx.DocxError(f"read-only part(s) changed: {', '.join(changed)}; headers, footers and "
                                     "comments are not edited (suggest the change in the review report instead)")
            base = {e["id"]: e["text"] for e in fresh["elements"]}
            edits = {e["id"]: e["text"] for e in edits["elements"] if e["text"] != base.get(e["id"])} | notes
        written = docx.apply(args.file, edits, args.out, track=args.author if args.track else None, author=args.author, overwrite=args.overwrite,
                             comments=_json(args.comments) if args.comments else None)
        written["check"] = docx.check(args.file, args.out, allowed=written["edited"])
        if not args.comments:                                   # v0.107: said here because this is what is read just before the answer is written
            written["before_you_answer"] = ("Vai contar à pessoa uma dúvida ou sugestão sobre um trecho? Ponha também num comentário da cópia: repita o comando com --overwrite e "
                                            '--comments notas.json, {"p12": [["palavras do texto corrigido", "Dúvida: ..."]]}. Se não há dúvida, a cópia está pronta.')
        _emit(written)
        return 0 if written["check"]["status"] == "PASS" else 1
    report = docx.check(args.original, args.candidate)
    _emit(report)
    return 0 if report["status"] == "PASS" else 1


def cmd_packs(args):
    from . import packs
    if args.packs_command == "validate":
        reports = [packs.validate_file(f, external=True) for f in args.files]
        _emit({"kind": "voznativa.pack_validation", "envelope_version": packs.ENVELOPE_VERSION, "reports": reports})
        return 0 if all(r["status"] == "valid" for r in reports) else 1
    inv = packs.inventory()
    if args.json:
        _emit(inv)
    else:
        lines = [f"envelope v{inv['envelope_version']}" + (f"; externos em {inv['external_dir']}"
                                                            if inv.get("external_dir") else "")]
        for r in inv["packs"]:
            lines.append(f"  [{r['status']:<7}] {r['source']:<8} {r.get('kind') or '?':<34} {r.get('id') or r['file']}")
            lines += [f"           erro: {e}" for e in r["errors"]] + [f"           aviso: {w}" for w in r["warnings"]]
        _emit(None, "\n".join(lines))
    return 0 if all(r["status"] == "valid" for r in inv["packs"]) else 1


def cmd_knowledge(args):
    from . import knowledge
    if args.knowledge_command in ("sources", "check", "status", "proposals"):
        from . import watcher
        if args.knowledge_command == "sources":
            _emit({"kind": "voznativa.watch_sources", "sources": watcher.load_sources()})
            return 0
        if args.knowledge_command == "proposals":
            _emit({"kind": "voznativa.change_proposals", "state_dir": str(watcher.state_dir()),
                   "proposals": watcher.list_proposals()})
            return 0
        offline = args.knowledge_command == "status" or args.offline
        report = watcher.check(mode="report" if args.knowledge_command == "status" else args.mode,
                               offline=offline, force=getattr(args, "force", False), only=getattr(args, "only", None))
        _emit(report)
        return 1 if any(r["status"] == "error" for r in report["results"]) else 0
    if args.knowledge_command == "select":
        text = _read(args.text)
        _emit(knowledge.for_text(text, _route(args, text), budget_chars=args.budget))
        return 0
    registry, errors = knowledge.load()
    if args.json:
        _emit({"kind": "voznativa.knowledge_inventory", "sources": registry["sources"],
               "entries": registry["entries"], "errors": list(errors)})
    else:
        lines = [f"{len(registry['entries'])} entradas, {len(registry['sources'])} fontes"]
        for e in registry["entries"]:
            lines.append(f"  {e['id']:<28} {','.join(e['phenomena'])}  [{e['origin']}]")
        lines += [f"  fonte {s['id']:<20} {s['nature']:<12} {s['access']:<17} {s['title'][:60]}"
                  for s in registry["sources"].values()]
        lines += [f"  erro: {e}" for e in errors]
        _emit(None, "\n".join(lines))
    return 1 if errors else 0


def cmd_pdf(args):
    from . import pdf
    try:
        if args.pdf_command == "extract":
            if args.list or args.warnings or args.start:
                from . import documents
                sys.stdout.write(documents.listing(args.file, args.start, args.warnings) + "\n")
                return 0
            ir = pdf.extract(args.file)
            if args.text:
                Path(args.text).write_text(pdf.to_text(ir), encoding="utf-8")
            if args.out:
                Path(args.out).write_text(json.dumps(ir, ensure_ascii=False, indent=2), encoding="utf-8")
                _emit({k: ir[k] for k in ("kind", "source", "summary", "limits")})
            else:
                _emit(ir)
            return 0
        _emit(pdf.annotate(args.file, _json(args.notes), args.out, author=args.author))
        return 0
    except pdf.PdfUnavailable as error:
        sys.stderr.write(f"voznativa: {error}\n")
        return 69                       # sysexits EX_UNAVAILABLE: an optional component is missing


def _rewrite_html(args, original: str | None, result: dict) -> None:
    if not args.html_out:
        return
    outcome = result["outcome"]
    if outcome in ("provider_error", "returned_original", "no_change") and original is None:
        candidate = ""
    else:
        candidate = result["text"]
    notes = []
    for fix in result.get("applied", [])[:30]:
        before, after = fix["before"], fix["after"]
        if original is not None and before in original and after in candidate and before != after:
            notes.append({"before": before, "after": after,
                          "reason": f"Correção formal detectada pelo PROOFREAD ({fix['type']})."})
    _write_editorial_html(
        args, original, candidate, result.get("report") or result.get("global_report") or {}, outcome=outcome,
        kept_original=original is not None and outcome == "returned_original", reason=result.get("reason", ""),
        attempts=result.get("attempts") or [], units=result.get("units") or [], notes=notes,
    )


def _rewrite_text(args, text_only: bool | None = None, *, render_html: bool = True):
    from .engine import rewrite
    from .project import scan
    resolved = _apply_config(args)
    text_only = args.text_only if text_only is None else text_only
    text = _read(args.text)
    context = _route(args, text)
    if args.dry_run:
        return _rewrite_dry_run(args, text, context, resolved)
    profile, explicit = _voice_inputs(args)
    original = None if context["task"] == "create" else text
    facts, protect = [_read(f) for f in args.fact or []], _protected(args)
    if args.mode:
        moded = _mode_result(text, context, args.mode, facts, protect, writer=_has_writer(args))
        if moded is not None:
            if render_html:
                _rewrite_html(args, original, moded)
            if text_only:
                for d in moded.get("left_to_a_person", []):
                    sys.stderr.write(f"voznativa: not changed, a person decides: {d['text']!r} (position {d['start']})\n")
            _emit(None, moded["text"]) if text_only else _emit(moded)
            return {"accepted": 0, "no_change": 0, "needs_judgment": 3, "needs_review": 2,
                    "returned_original": 1}[moded["outcome"]]
    provider, judge = _providers(args)
    for warning in (getattr(provider, "warnings", []) or []) + (getattr(judge, "warnings", []) or []):
        sys.stderr.write(f"voznativa: warning: {warning}\n")
    # v0.10.5 (V105-GAP-08, fire trial): an explicit POLISH or ADAPT is the user asking for an edit. Before,
    # a text without detector findings and without a destination came back as no_change and the model was
    # never asked ("revise este resumo para clareza" with --mode POLISH). The model may still answer NO_CHANGE.
    force = bool(args.force) or (args.mode or "").upper() in ("POLISH", "ADAPT")
    common = dict(candidates=args.candidates, judge_provider=judge, facts=facts,
                  project=scan(args.repo) if args.repo else None, budget_words=args.budget,
                  protect=protect, force=force, judge_votes=args.judge_votes,
                  mode=(args.mode or "").upper() if (args.mode or "").upper() in ("POLISH", "ADAPT", "PROOFREAD")
                  else None)
    long_form = context["task"] != "create" and (
        args.long_form == "on" or (args.long_form == "auto" and len(text.split()) > 1.5 * args.segment_words))
    if long_form:
        from .document import Limits
        from .engine import rewrite_document
        limits = Limits(segment_words=args.segment_words, attempts_per_unit=args.attempts,
                        max_provider_calls=args.max_calls)
        result = rewrite_document(text, context, provider, profile, limits=limits, explicit=explicit,
                                  verse_explicit=args.rewrite_verse, **common)
        result.pop("resume_state", None)    # holds candidate texts; the report keeps hashes only
    else:
        result = rewrite(text, context, provider, profile, explicit=explicit, attempts=args.attempts, **common)
    from . import __version__
    from .integrity import provenance_record
    called = bool(result.get("attempts")) or bool(result.get("provider_calls"))
    result["provenance"] = provenance_record(text, result["text"], tool_version=__version__, operation="rewrite",
                                             provider=result.get("provider") if called else None,
                                             outcome=result.get("outcome"))
    from .providers import identity
    usage = {role: {**identity(p), **({"tokens_reported": dict(p.usage)} if isinstance(getattr(p, "usage", None),
                                                                                    dict) else {})}
             for role, p in (("writer", provider), ("judge", judge)) if p is not None}
    result["provider_identity"] = usage   # program and model as configured, tokens only when the server reports them
    if render_html:
        _rewrite_html(args, original, result)
    if text_only:
        _emit(None, result["text"])
    else:
        _emit(result)
    return {"accepted": 0, "no_change": 0, "needs_judgment": 3, "needs_review": 2, "returned_original": 1,
            "provider_error": 1}[
        result["outcome"]]


def _rewrite_dry_run(args, text: str, context: dict, resolved: dict) -> int:
    """What ``rewrite`` would do, without starting any provider (v0.9 CP1):
    the plan, the units of a long document, the call budget and the
    effective configuration. Nothing is sent anywhere."""
    from .planner import plan
    deterministic = _model_free(args)
    long_form = not deterministic and context["task"] != "create" and (
        args.long_form == "on" or (args.long_form == "auto" and len(text.split()) > 1.5 * args.segment_words))
    mode = (args.mode or "").upper()
    the_plan = plan(text, context, mode=mode if mode in ("POLISH", "ADAPT", "PROOFREAD") else None)
    if mode == "PROOFREAD":
        from .diagnose import diagnose
        would_call = not deterministic and (bool(_pending_formal_errors(diagnose(text, context)))
                                            or bool(_request_of(context)))
    else:
        would_call = not deterministic and (context["task"] == "create" or the_plan["decision"] != "no_change"
                                            or bool(args.force) or args.mode in ("POLISH", "ADAPT")
                                            or bool(_request_of(context)))
    report = {"kind": "voznativa.rewrite.dry_run", "schema_version": 1, "provider_called": False,
              "decision": the_plan["decision"], "summary": the_plan.get("summary"),
              "would_call_model": would_call,
              "long_form": long_form, "budget": _call_budget(args, long_form),
              "provider": {"cmd": bool(args.cmd), "api": bool(args.api_url), "emulate": bool(args.emulate),
                           "judge": bool(args.judge_cmd or args.judge_api_url or args.judge_api_model),
                           "candidate_files": len(args.candidate or []),
                           "env": args.provider_env},
              # where each non-default option came from; values are not echoed (a command line may hold a path)
              "config_sources": {k: v["source"] for k, v in resolved.items() if v["source"] != "default"}}
    requested = _request_of(context)
    if requested:
        # V011-GAP-29: the request is never cut; it is sent whole in every writer call and judge vote, so its
        # size multiplies by the call budget. The text itself is not echoed.
        from .task_context import MAX_FREE_TEXT_CHARS
        report["request"] = {"chars": len(requested), "lines": requested.count("\n") + 1,
                             "limit_chars": MAX_FREE_TEXT_CHARS, "sent_whole_in_every_call": True}
    if long_form:
        from .document import Limits, build_plan
        doc = build_plan(text, context, Limits(segment_words=args.segment_words), verse_explicit=args.rewrite_verse)
        units = doc["units"]
        report["units"] = {"total": len(units),
                           "rewritable": sum(1 for u in units if u.get("action") == "rewrite"),
                           "protected": sum(1 for u in units if u.get("action") != "rewrite")}
    if not deterministic and not (args.cmd or args.api_url or args.emulate or args.candidate):
        report["note"] = "no provider configured: a real run needs --cmd, --api-url/--api-model, --emulate or --candidate"
    _emit(report)
    return 0



def cmd_integrity(args):
    from .integrity import audit, clean
    text = _read(args.text)
    if args.clean:
        result = clean(text, tuple(args.policy) if args.policy else
                       ("tags", "bidi_unbalanced", "zero_width_outside_emoji", "controls"))
        if args.text_only:
            _emit(None, result["text"])
            return 0
        _emit(result)
        return 0
    report = audit(text)
    _emit(report)
    return 2 if report["suspicious"] else 0


def cmd_diagnose(args):
    from . import documents
    from .diagnose import diagnose, mode_policy
    text, about = _read_any(args.text)
    report = diagnose(text, _route(args, text), [_read_any(f)[0] for f in args.fact or []])
    if about:
        report["source"] = documents.summary(about)
        for d in report["diagnostics"]:
            d["place"] = documents.place(about, d["start"])
    report["mode"] = mode_policy(args.mode)
    _emit(report)


def _request_of(context: dict) -> str | None:
    """The user's request (``--attr pedido=...``), if any."""
    from .task_context import request_text
    attributes = (context.get("task_context") or {}).get("attributes") or {}
    return request_text((attributes.get("pedido") or {}).get("value"))


def _mode_result(text: str, context: dict, mode: str, facts: list[str], protect: list[str],
                 writer: bool = False) -> dict | None:
    """PRESERVE/REVIEW never change the text; PROOFREAD applies the authorised deterministic formal fixes,
    checked by compare. A confirmed formal error with no deterministic fix goes to the writer when one is
    configured (None: the engine runs with a PROOFREAD plan); without one, the result names it. Other
    modes: None."""
    from .compare import compare
    from .diagnose import diagnose, mode_policy, proofread
    if mode not in _DETERMINISTIC_MODES:
        return None
    diagnosis = diagnose(text, context, facts)
    base = {"kind": "voznativa.rewrite_result", "mode": mode_policy(mode), "diagnosis": diagnosis,
            "provider": None, "attempts": []}
    if mode != "PROOFREAD":
        return dict(base, outcome="no_change", text=text, reason=f"mode {mode} never changes the text")
    pending = _pending_formal_errors(diagnosis)
    if pending and writer:
        return None
    # v0.11 (prospective P01, V011-GAP-20): "Atualize a ortografia para a norma atual" in PROOFREAD found no
    # formal error and came back unchanged, the request unread. An explicit request is the agent's to read:
    # with a writer it goes to the engine (form-only contract, gate); without one, the result says so.
    requested = _request_of(context)
    if requested and writer:
        return None
    if pending:
        base["pending_formal_errors"] = pending
    # v0.35: a doubled word is not fixed alone any more, so the result names it: a person who only reads the text would miss it
    left = [{k: d[k] for k in ("type", "text", "start", "end", "message")} for d in diagnosis["diagnostics"]
            if d["type"] == "repeated_word"]
    if left:
        base["left_to_a_person"] = left
    fixed = proofread(text, diagnosis, mode)
    if not fixed["applied"]:
        if pending:
            types = ", ".join(sorted({p["type"] for p in pending}))
            return dict(base, outcome="no_change", text=text,
                        reason=f"{len(pending)} confirmed formal error(s) without a deterministic fix ({types}): "
                               "PROOFREAD fixes them only through a writer (--cmd, --api-url/--api-model); "
                               "or apply the diagnosis suggestions")
        if requested:
            return dict(base, outcome="no_change", text=text, request_not_read=requested,
                        reason="no authorised formal fix; the request is read only through a writer "
                               "(--cmd, --api-url/--api-model)")
        return dict(base, outcome="no_change", text=text, reason="no authorised formal fix" + (
            "; a person decides about the repeated word: " + ", ".join(repr(d["text"]) for d in left) if left else ""))
    report = compare(text, fixed["text"], protect)
    if report["status"] == "fail":
        return dict(base, outcome="returned_original", text=text, report=report,
                    reason="a formal fix failed the semantic gate; nothing applied")
    return dict(base, outcome="needs_judgment" if report["status"] != "review_required" else "needs_review",
                text=fixed["text"], applied=fixed["applied"], report=report)


def cmd_plan(args):
    from .planner import plan
    profile, explicit = _voice_inputs(args)
    text = _read(args.text)
    _emit(plan(text, _route(args, text), profile, explicit, _protected(args), mode=args.mode))


def cmd_patterns(args):
    from .patterns import detect
    from .router import infer_genre
    text = _read(args.text)
    genre = args.genre or infer_genre(text)["value"]
    _emit(detect(text, genre, args.channel, args.register))



def cmd_blind_tasks(args):
    from .blind import build_tasks
    tasks = build_tasks(_json(args.run), focus=args.focus, seed=args.seed)
    Path(args.out).write_text(json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(f"{len(tasks['tasks'])} blind tasks written to {args.out}\n")


def cmd_blind_review(args):
    from .blind import review
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("blind-review needs an interactive terminal: a person must answer it")
    answers = review(_json(args.tasks), args.reviewer, limit=args.limit, ssh_key=args.ssh_key,
                     principal=args.principal)
    with open(args.out, "a", encoding="utf-8") as handle:
        for answer in answers:
            handle.write(json.dumps(answer, ensure_ascii=False) + "\n")
    sys.stdout.write(f"{len(answers)} signed answers appended to {args.out}\n")


def cmd_blind_summary(args):
    from .blind import load_jsonl, summarize
    _emit(summarize(_json(args.tasks), load_jsonl(Path(args.answers)),
                    Path(args.reviewers) if args.reviewers else None))


def _signing_args(p):
    p.add_argument("--ssh-key", help="sign with your own SSH private key (ssh-keygen -Y) instead of the local "
                                     "HMAC key; the project verifies it with the public key in its registry")
    p.add_argument("--principal", help="name of your key in allowed_signers (default: --reviewer)")


EXIT_USAGE = 64
EXIT_NOPERM = 77   # sysexits EX_NOPERM: the data policy refused the operation


class _Parser(argparse.ArgumentParser):
    """argparse exits 2 on a usage error, which is compare's ``review_required``.
    Subparsers inherit this class, so every command exits EXIT_USAGE instead."""

    def error(self, message):
        from .redact import scrub_secrets
        message = scrub_secrets(message)       # v0.39: it repeats what was typed, a key in the wrong place included
        self.print_usage(sys.stderr)
        self.exit(EXIT_USAGE, f"{self.prog}: error: {message}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="voznativa", description="VozNativa PT-BR voice engine")
    parser.add_argument("--version", action="version", version=f"voznativa {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("doctor", help="check the installation (no network, reads no text); exit 1 when "
                                      "something will not work")
    p.add_argument("--json", action="store_true", help="JSON report instead of text")
    p.add_argument("--probe-provider", action="store_true",
                   help="also send one short prompt to the configured provider command (may cost money; "
                        "uses the network if the provider does)")
    p.set_defaults(func=cmd_doctor)
    p = sub.add_parser("docx", help="Word documents: extract the editable paragraphs, apply edits to a new copy, "
                                    "check a copy against its original (the original is never written)")
    ds = p.add_subparsers(dest="docx_command", required=True)
    q = ds.add_parser("extract", help="intermediate representation: paragraphs, types, editable, open to a correction in place, or protected (why)")
    q.add_argument("file")
    q.add_argument("--out", help="write the JSON here instead of printing it")
    q.add_argument("--list", action="store_true", help="short form to read: a line per paragraph with its id, in pages of 24,000 letters, instead of the JSON")
    q.add_argument("--warnings", action="store_true", help="with --list: what `diagnose` says, below each paragraph")
    q.add_argument("--from", dest="start", metavar="ID", help="with --list: start at this paragraph")
    q.add_argument("--text", help="write the text here too, one paragraph per block, with the notes at the end")
    q.add_argument("--other-parts", action="store_true",
                   help="also give the text of footnotes and endnotes, open to correction, and of headers, footers and comments, read only")
    q = ds.add_parser("apply", help="write a NEW file with the edited paragraphs; a change to a protected piece is refused")
    q.add_argument("file")
    q.add_argument("edits", help='JSON {"p3": [["as it is", "as it should be"], ...], "p4": "whole new text"} or an edited extract')
    q.add_argument("--out", required=True, help="new .docx (must not be the original nor exist)")
    _track_flags(q)
    q.add_argument("--comments", metavar="FILE", help='also put comments over words of the corrected text: JSON {"p3": [["words as they are", "the comment"]]}')
    q.add_argument("--overwrite", action="store_true", help="replace a copy made before (never the original)")
    q = ds.add_parser("comment", help="write a NEW file with comments over the quoted words; the text stays as it is")
    q.add_argument("file")
    q.add_argument("notes", help='JSON {"p3": [["words as they are", "the comment"], ...], "p4": "a comment on the whole paragraph"}')
    q.add_argument("--out", required=True, help="new .docx (must not be the original nor exist)")
    q.add_argument("--author", default="VozNativa", help="the name shown in each comment (default: VozNativa)")
    q = ds.add_parser("check", help="integrity of a copy: parts, bytes outside document.xml, protected paragraphs")
    q.add_argument("original")
    q.add_argument("candidate")
    p.set_defaults(func=cmd_docx)
    p = sub.add_parser("packs", help="linguistic packs: list bundled and external ones (VOZNATIVA_PACKS_DIR), "
                                     "validate a pack file against the contract; exit 1 when a pack is invalid")
    ks = p.add_subparsers(dest="packs_command", required=True)
    q = ks.add_parser("list", help="every pack with status, errors and warnings")
    q.add_argument("--json", action="store_true")
    q = ks.add_parser("validate", help="validate pack files as external contributions (strict envelope)")
    q.add_argument("files", nargs="+")
    p.set_defaults(func=cmd_packs)
    p = sub.add_parser("knowledge", help="Linguistic Knowledge Registry: entries and sources (nature, licence, "
                                         "access), what a text would retrieve and why; reference only, never a gate")
    ks = p.add_subparsers(dest="knowledge_command", required=True)
    q = ks.add_parser("list", help="entries and sources of the registry (bundled + VOZNATIVA_KNOWLEDGE_DIR)")
    q.add_argument("--json", action="store_true")
    q = ks.add_parser("select", help="entries this text calls for, within a character budget, with the reason")
    q.add_argument("text")
    q.add_argument("--budget", type=int, default=900)
    _contract_args(q)
    # v0.10 CP8: Knowledge Watcher (report/propose only; never changes the repository)
    q = ks.add_parser("sources", help="watched sources: official host, access, cost, what a change would affect")
    q = ks.add_parser("check", help="ask due sources whether they changed (conditional GET, private addresses "
                                    "refused); --mode propose stores snapshots and Change Proposals in "
                                    "VOZNATIVA_WATCH_DIR (default ~/.voznativa/watch); nothing is applied")
    q.add_argument("--mode", choices=["report", "propose"], default="report")
    q.add_argument("--offline", action="store_true", help="fetch nothing: last snapshot and its age per source")
    q.add_argument("--force", action="store_true", help="check sources that are not due yet")
    q.add_argument("--only", action="append", help="source id (repeatable)")
    q = ks.add_parser("status", help="offline view: last check and staleness of each source")
    q = ks.add_parser("proposals", help="stored Change Proposals (state, difference, what they affect)")
    p.set_defaults(func=cmd_knowledge)
    p = sub.add_parser("pdf", help="PDF (optional: pypdfium2 to read, pypdf to annotate): traceable text extraction with protected "
                                   "equations/code, and annotated copies; no editing of the PDF itself")
    ps = p.add_subparsers(dest="pdf_command", required=True)
    q = ps.add_parser("extract", help="paragraphs per page; equation and code lines become protected placeholders")
    q.add_argument("file")
    q.add_argument("--out", help="write the JSON here")
    q.add_argument("--text", help="also write the plain text (blocks) here, for rewrite/compare")
    q.add_argument("--list", action="store_true", help="short form to read: a line per paragraph with its page, in pages of 24,000 letters, instead of the JSON")
    q.add_argument("--warnings", action="store_true", help="the list, with what diagnose says below each paragraph")
    q.add_argument("--from", dest="start", metavar="ID", help="the list from this paragraph on")
    q = ps.add_parser("annotate", help='a NEW PDF with comments: JSON [{"page": 3, "quote": "a few words of the page", "text": "the comment"}, ...]; '
                                             'the quoted words are highlighted, and without "quote" the comment is a note on the page')
    q.add_argument("file")
    q.add_argument("notes")
    q.add_argument("--out", required=True)
    q.add_argument("--author", default="VozNativa", help="the name shown in each highlight (default: VozNativa)")
    p.set_defaults(func=cmd_pdf)
    p = sub.add_parser("config", help="effective rewrite configuration: value and source of each option "
                                      "(flag > project .voznativa.toml > user file > default); writes nothing")
    p.add_argument("--json", action="store_true", help="JSON instead of text")
    p.set_defaults(func=cmd_config)
    p = sub.add_parser("demo", help="offline tour of compare, plan and diagnose on bundled texts (no model, "
                                    "no key, no file written)")
    p.add_argument("--json", action="store_true", help="JSON result instead of text")
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("rubric", help="criteria of the standard that applies to a document: objective checks only where verified, subjective ones listed for judgment; never a score")
    p.add_argument("text")
    p.add_argument("--document-profile", help="JSON file: document_type, submission_date, authority/series, event_year")
    p.add_argument("--document-type", help="instead of a profile file: the document type (see standards list)")
    p.add_argument("--authority", help="the destination (journal, exam board) as standards list names it")
    p.add_argument("--submission-date", help="ISO date the document is for (default: today, or the year of the exam when given)")
    p.add_argument("--event-year", type=int, help="year of the exam: the essay follows the rules of that year, not of the newest booklet")
    p.add_argument("--own", metavar="DIR", help="folder with your own standards (.yml), such as the manual of a course; it is read, never copied")
    p.add_argument("--plain", action="store_true", help="one page in Portuguese instead of the JSON")
    p.set_defaults(func=cmd_rubric)

    p = sub.add_parser("standards", help="Standards Registry: registered editais, manuals, norms and rubrics, and which edition applies to a document (never the latest by default)")
    p.add_argument("--own", metavar="DIR", help="folder with your own standards (.yml), read together with the registered ones")
    ss = p.add_subparsers(dest="standards_command", required=True)
    q = ss.add_parser("list", help="registered sources with edition, validity and verification")
    q.add_argument("--plain", action="store_true", help="a line for each kind of document, with its years, instead of the JSON")
    q.set_defaults(func=cmd_standards)
    q = ss.add_parser("show", help="one registered source with its criteria and how each is checked")
    q.add_argument("id")
    q.set_defaults(func=cmd_standards)
    q = ss.add_parser("resolve", help="which source applies to a document on its submission date")
    q.add_argument("--document-type", required=True)
    q.add_argument("--submission-date", help="YYYY-MM-DD; needed unless --event-year is given")
    q.add_argument("--authority")
    q.add_argument("--series")
    q.add_argument("--event-year", type=int)
    q.set_defaults(func=cmd_standards)
    q = ss.add_parser("changes", help="which criteria came in, left or changed between two editions")
    q.add_argument("old")
    q.add_argument("new")
    q.set_defaults(func=cmd_standards)

    p = sub.add_parser("genres", help="open genre catalogue: conventions (what to keep, what is legitimate, what "
                                      "an edit breaks) for any genre named in free text; reference, never a rule")
    sg = p.add_subparsers(dest="genres_command", required=True)
    q = sg.add_parser("resolve", help="catalogue entries a free-text genre resembles (several for a hybrid, none "
                                      "for a new one, with the generic path); exit 2 when unknown")
    q.add_argument("genre", help='e.g. "crônica de humor para newsletter"')
    q.set_defaults(func=cmd_genres)
    q = sg.add_parser("list", help="catalogue entries by family")
    q.set_defaults(func=cmd_genres)

    p = sub.add_parser("atlas", help="linguistic atlas: attested variation by place, period and modality, with "
                                     "sources; abstains where the evidence does not reach; dated spelling markers")
    sa = p.add_subparsers(dest="atlas_command", required=True)
    q = sa.add_parser("query", help="attestations for a form or referent in a place and period, and what the atlas "
                                    "cannot say")
    q.add_argument("--form")
    q.add_argument("--referent", help="referent id or words of its description")
    q.add_argument("--place", help="state (UF), capital, state name, macro region, named region, or a smaller place "
                                   "with its state ('Petrolina, PE')")
    q.add_argument("--period", help="year, range (1920-1960), 'século XIX' or 'atual'")
    q.add_argument("--modality", choices=("spoken", "written"))
    q.set_defaults(func=cmd_atlas)
    q = sa.add_parser("suggest", help="most frequent attested form for a referent in an explicitly requested place "
                                      "(E2+ evidence): an option, never a rule; exit 2 when it abstains")
    q.add_argument("--referent", required=True)
    q.add_argument("--place", required=True)
    q.add_argument("--period")
    q.set_defaults(func=cmd_atlas)
    q = sa.add_parser("coverage", help="attestations per state and macro region; where the atlas knows nothing")
    q.set_defaults(func=cmd_atlas)
    q = sa.add_parser("places", help="places the atlas can address")
    q.set_defaults(func=cmd_atlas)
    q = sa.add_parser("orthography", help="dated Brazilian spelling markers in a text; with --year, those outside "
                                          "the regime in force that year (signals, never errors)")
    q.add_argument("text", help="file path or '-' for stdin")
    q.add_argument("--year", type=int)
    q.set_defaults(func=cmd_atlas)

    p = sub.add_parser("evaluate", help="evaluation core: a dataset spec with splits, axes, provenance and "
                                        "integrity (eval runs a single legacy suite); exit 0 COMPLETE, 1 INVALID or "
                                        "INCOMPLETE")
    p.add_argument("dataset", nargs="?", help="voznativa.eval_dataset JSON (paths relative to --root)")
    p.add_argument("--root", default=".", help="repository root the dataset paths are relative to")
    p.add_argument("--out", help="write the run record (JSON) here")
    p.add_argument("--report", help="write the readable report (Markdown) here")
    p.add_argument("--verify", metavar="RUN", help="check a recorded run's internal consistency (digest and "
                                                   "metrics); not authenticity")
    p.add_argument("--replay", metavar="RUN", help="re-execute a recorded run with the code and inputs of its "
                                                   "revision; exit 0 REPRODUCED, 1 DIFFERENT, 3 NOT_REPLAYABLE")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("ledger", help="build the Semantic Ledger of a text")
    p.add_argument("text", help="file path or - for stdin")
    _protect_args(p)
    p.set_defaults(func=cmd_ledger)

    p = sub.add_parser("compare", help="compare a candidate against its source (gate)")
    p.add_argument("original", help="text, .docx or .pdf")
    p.add_argument("candidate", help="text, .docx or .pdf")
    p.add_argument("--judgment", action="append", help="judgment JSON from an LLM or human (repeatable)")
    _protect_args(p)
    _html_args(p, editorial=True)
    p.add_argument("--plain", action="store_true", help="the same alerts in everyday Portuguese, grouped, instead of the JSON record")
    p.add_argument("--kept-original", action="store_true", help="state in the HTML that the original was delivered")
    _shorten_arg(p)
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("review", help="record a signed human review (interactive terminal only)")
    p.add_argument("original")
    p.add_argument("candidate")
    p.add_argument("--reviewer", required=True, help="who is reviewing (a declared name; not verified)")
    p.add_argument("--out", required=True, help="where to save the signed judgment JSON")
    _signing_args(p)
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("blind-tasks", help="build blind pairwise review tasks from a benchmark run")
    p.add_argument("run", help="benchmark run JSON (benchmarks/runs/...)")
    p.add_argument("--out", required=True)
    p.add_argument("--focus", help="only pairs that include this arm")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_blind_tasks)

    p = sub.add_parser("blind-review", help="answer blind tasks (interactive terminal only; signed)")
    p.add_argument("tasks")
    p.add_argument("--reviewer", required=True)
    p.add_argument("--out", required=True, help="JSONL file to append signed answers to")
    p.add_argument("--limit", type=int)
    _signing_args(p)
    p.set_defaults(func=cmd_blind_review)

    p = sub.add_parser("blind-summary", help="wins per arm from verified human answers")
    p.add_argument("tasks")
    p.add_argument("answers")
    p.add_argument("--reviewers", help="reviewer registry dir (allowed_signers + registry.json) for SSH signatures")
    p.set_defaults(func=cmd_blind_summary)

    p = sub.add_parser("judge-prompt", help="print the semantic-judge prompt for any LLM or reviewer")
    p.add_argument("original", help="the original text, or the request when --fact/--repo is given")
    p.add_argument("candidate")
    p.add_argument("--fact", action="append", help="fact source (repeatable): judge grounding instead of equivalence")
    p.add_argument("--repo", help="repository used as a fact source (grounding mode)")
    _shorten_arg(p)
    p.set_defaults(func=cmd_judge_prompt)

    p = sub.add_parser("plan", help="rewrite plan: what to change, why, how much (no model call)")
    p.add_argument("text")
    from .modes import MODES as _PLAN_MODES
    p.add_argument("--mode", choices=[m for m in _PLAN_MODES if m != "CREATE"],
                   help="editorial mode chosen from the user's request: POLISH/ADAPT open every prose sentence to "
                        "the requested change, PROOFREAD acts only on formal errors, REVIEW/PRESERVE edit nothing")
    p.add_argument("--profile")
    p.add_argument("--set", help="explicit voice instruction as JSON")
    _contract_args(p)
    _protect_args(p)
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("integrity", help="character-level integrity audit (invisible, bidi, tag, control, "
                                         "homoglyph); not a watermark detector. Exit 2 when something is suspicious")
    p.add_argument("text")
    p.add_argument("--clean", action="store_true", help="remove only the classes named by --policy")
    from .integrity import CLEAN_POLICIES
    p.add_argument("--policy", action="append", choices=list(CLEAN_POLICIES))
    p.add_argument("--text-only", action="store_true")
    p.set_defaults(func=cmd_integrity)

    p = sub.add_parser("diagnose", help="typed diagnostics of the source: errors, contradictions, legitimate "
                                        "choices, ambiguities (no model call, nothing changed)")
    p.add_argument("text", help="text, .docx or .pdf; from a document, each warning says its paragraph or page")
    from .modes import MODES
    p.add_argument("--mode", choices=list(MODES),
                   help="report what this editorial mode would authorise")
    _contract_args(p)
    p.set_defaults(func=cmd_diagnose)

    p = sub.add_parser("patterns", help="editorial pattern findings (genre-aware; not an authorship score)")
    p.add_argument("text")
    p.add_argument("--genre", help="genre for exemptions (default: inferred)")
    p.add_argument("--channel", help="channel for exemptions (whatsapp, email, linkedin...)")
    p.add_argument("--register", help="target register (orality and forms of address are judged against it)")
    p.set_defaults(func=cmd_patterns)

    p = sub.add_parser("analyze", help="descriptive text measurements")
    p.add_argument("text")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("audit", help="diagnostics; add --original for semantic risk")
    p.add_argument("text")
    p.add_argument("--original")
    p.add_argument("--profile", help="Voice Profile JSON for drift against the author")
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("region", help="regional overfit / dialect mixing baseline")
    p.add_argument("text")
    p.add_argument("--region")
    p.set_defaults(func=cmd_region)

    p = sub.add_parser("regional", help="Regional Evidence Packs: list them or check what a requested region allows")
    p.add_argument("action", choices=["packs", "check"])
    p.add_argument("text", nargs="?", help="file path or - for stdin (check)")
    p.add_argument("--region", help="macro region (norte, nordeste, ...) or state code; never inferred")
    p.add_argument("--region-strength", type=float, default=0.25)
    p.add_argument("--genre")
    p.add_argument("--channel")
    p.add_argument("--profile", help="Voice Profile JSON: forms the author uses win over the pack")
    p.add_argument("--period", help="period the text is set in or written for (1950, 1920-1960, 'século XIX', "
                   "'atual' for today): atlas evidence outside it gives no option")
    p.set_defaults(func=cmd_regional)

    p = sub.add_parser("drift", help="voice drift across windows or against a profile")
    p.add_argument("text")
    p.add_argument("--profile")
    p.set_defaults(func=cmd_drift)

    p = sub.add_parser("eval", help="run a behavioral eval suite (JSONL)")
    p.add_argument("cases")
    p.add_argument("--require-frozen", action="store_true",
                   help="refuse to run unless MANIFEST.json lists the suite as frozen with a matching sha256")
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("benchmark", help="score frozen benchmark outputs (deterministic tier)")
    p.add_argument("cases")
    p.add_argument("outputs")
    p.add_argument("--json", dest="json_path")
    p.add_argument("--manifest", help="JSON with system versions, models and run settings")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("route", help="build the Context Contract (genre, register, sources, flags)")
    p.add_argument("text")
    _contract_args(p)
    p.set_defaults(func=cmd_route)

    p = sub.add_parser("context", help="open TaskContext: router dimensions plus any attribute (--attr), with "
                                       "provenance, unknown/mixed/conflicts and the conservative choices made; "
                                       "--interpret-prompt prints the prompt an agent answers to propose one")
    p.add_argument("text")
    p.add_argument("--interpret-prompt", action="store_true",
                   help="print the prompt for an agent to propose attributes (answer with --context-proposal)")
    _contract_args(p)
    p.set_defaults(func=cmd_context)

    p = sub.add_parser("refs", help="select references for a contract (progressive disclosure)")
    p.add_argument("text", nargs="?", default="-")
    p.add_argument("--contract", help="existing contract JSON instead of routing the text")
    p.add_argument("--budget", type=int, default=6000, help="word budget for loaded references")
    _contract_args(p)
    p.set_defaults(func=cmd_refs)

    p = sub.add_parser("project", help="index a repository as a fact source")
    p.add_argument("path")
    p.set_defaults(func=cmd_project)

    p = sub.add_parser("ground", help="check that protected values in a text come from fact sources")
    p.add_argument("candidate")
    p.add_argument("--original")
    p.add_argument("--fact", action="append")
    p.add_argument("--repo")
    p.add_argument("--request", help="the request the text was written for; a source only for facts it states")
    p.add_argument("--judgment", action="append", help="grounding judgment JSON (from judge-prompt --fact)")
    _html_args(p, editorial=True)
    p.set_defaults(func=cmd_ground)

    p = sub.add_parser("profile", help="build a Voice Profile v2 from authorized samples (no raw text stored)")
    p.add_argument("samples", nargs="*")
    p.add_argument("--channel", help="channel of these samples (whatsapp, github_docs, email...)")
    p.add_argument("--date", help="ISO date of the samples")
    p.add_argument("--genre", help="genre of these samples (free text)")
    p.add_argument("--purpose", help="purpose of these samples (free text: pedir, informar, convencer...)")
    p.add_argument("--period", help="period the samples were written in (e.g. 2019, anos 2000)")
    p.add_argument("--manifest", help="JSON list of {path, channel, genre, purpose, period, date}: samples from "
                                      "several contexts, one entry each; paths relative to the manifest")
    p.add_argument("--subject", default="author",
                   help="whose voice: 'author' (default) or 'character:<label>' for a character the author writes")
    p.add_argument("--disable", action="append", default=[], metavar="FEATURE",
                   help="a contract feature the author does not want applied (em_dash, emoji...); repeatable")
    p.set_defaults(func=cmd_profile)

    from .corpus.cli import register as register_corpus
    register_corpus(sub)

    p = sub.add_parser("contract", help="resolve the Voice Contract (VOICE_STACK precedence)")
    p.add_argument("text", nargs="?", default="-")
    p.add_argument("--context", help="Context Contract JSON instead of routing the text")
    p.add_argument("--profile", help="Voice Profile JSON")
    p.add_argument("--set", help='explicit instruction as JSON, e.g. {"emoji": "none"}')
    p.add_argument("--compact", action="store_true", help="flat feature -> value view for prompts")
    _contract_args(p)
    p.set_defaults(func=cmd_contract)

    for name, helptext in (("rewrite-prompt", "print the rewrite prompt for the current agent to answer"),
                           ("rewrite", "run the generate -> validate -> retry loop with a provider")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("text", help="text to rewrite (or the request, with --task create)")
        p.add_argument("--profile")
        p.add_argument("--set", help="explicit voice instruction as JSON")
        p.add_argument("--budget", type=int, default=6000)
        _contract_args(p)
        _protect_args(p)
        if name == "rewrite-prompt":
            p.add_argument("--inline-refs", action="store_true", help="embed reference text instead of paths")
            p.add_argument("--mode", choices=[m for m in _PLAN_MODES if m != "CREATE"],
                           help="editorial mode chosen from the user's request; shapes the plan in the prompt "
                                "(POLISH/ADAPT allow changing prose sentences, they do not require it)")
            p.set_defaults(func=cmd_rewrite_prompt)
        else:
            # v0.9 CP1: options that a config file can set default to None here ("not given");
            # _apply_config fills them as flag > project file > user file > built-in default.
            p.add_argument("--cmd", help='model command reading the prompt on stdin, e.g. "claude -p" '
                                         "(or 'cmd' in the user config file)")
            p.add_argument("--emulate", action="store_true", help="system baseline via EMULATE_API_KEY")
            p.add_argument("--candidate", action="append", help="pre-written candidate file (offline)")
            p.add_argument("--judge-cmd", help="command used as semantic judge")
            p.add_argument("--api-url", help="chat-completions server, e.g. http://localhost:11434/v1 (Ollama) or "
                                             "http://localhost:8080/v1 (llama.cpp); local addresses only unless "
                                             "--api-allow-remote")
            p.add_argument("--api-model", help="model name for --api-url")
            p.add_argument("--api-key-env", help="environment variable holding the API key, if the server needs one")
            p.add_argument("--api-allow-remote", action="store_true", default=None,
                           help="allow --api-url to name a non-local host (the text leaves this machine)")
            p.add_argument("--judge-api-url", help="chat-completions server for the judge (default: --api-url)")
            p.add_argument("--judge-api-model", help="model for the judge on a chat-completions server")
            p.add_argument("--attempts", type=int, help="tries per text or unit (default 3)")
            p.add_argument("--candidates", type=int, help="candidates per try (default 1)")
            p.add_argument("--timeout", type=float, help="seconds per provider call (default 300)")
            p.add_argument("--provider-env", choices=["inherit", "minimal"],
                           help="environment for --cmd/--judge-cmd: only what a CLI needs to start (default minimal, since "
                                "0.11) or all variables (inherit); minimal keeps unrelated credentials out of the "
                                "model process")
            p.add_argument("--provider-env-allow", action="append",
                           help="variable kept with --provider-env minimal (repeatable), e.g. ANTHROPIC_API_KEY")
            p.add_argument("--text-only", action="store_true")
            p.add_argument("--judge-votes", type=int,
                           help="independent judge calls that must all say equivalent (default 2)")
            p.add_argument("--force", action="store_true",
                           help="call the model even when the text has no editorial findings")
            p.add_argument("--long-form", choices=["auto", "on", "off"],
                           help="rewrite unit by unit with a global validation (default auto: texts longer than "
                                "1.5x --segment-words); protected blocks never reach the model")
            p.add_argument("--segment-words", type=int, help="target words per unit (long form; default 600)")
            p.add_argument("--max-calls", type=int, help="provider call budget for a long document (default 800)")
            p.add_argument("--docx-out", help="with a .docx input: the new .docx to write (the original is never "
                                              "written; protected paragraphs never reach the model)")
            _track_flags(p)
            p.add_argument("--dry-run", action="store_true",
                           help="show the plan, units, call budget and effective configuration; start no provider")
            p.add_argument("--mode", choices=[m for m in MODES if m != "CREATE"],
                           help="editorial mode: PRESERVE/REVIEW never change the text and call no model; "
                                "PROOFREAD applies high-confidence formal fixes, and sends a confirmed formal error with "
                                "no deterministic fix to the writer when one is configured; POLISH/ADAPT rewrite")
            p.add_argument("--rewrite-verse", action="store_true",
                           help="allow verse blocks to be rewritten (otherwise they are protected)")
            _html_args(p)
            p.set_defaults(func=cmd_rewrite)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)
    from .corpus.policy import GuardRefused, PolicyDenied
    try:
        if getattr(args, "html_out", None):
            from .editorial_report import check_destination
            check_destination(args.html_out)
        code = args.func(args)
    except (PolicyDenied, GuardRefused) as error:
        # The data policy (or a personal-data guard) refused: not a usage error.
        sys.stderr.write(f"voznativa: {error}\n")
        return EXIT_NOPERM
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        sys.stderr.write(f"voznativa: {_explain(error)}\n")
        return 64
    return code or 0


def _explain(error: Exception) -> str:
    """Expected input problems in plain words, with what to do (v0.8 CP3). The
    exit code stays 64; anything else keeps the original message."""
    if isinstance(error, FileNotFoundError) and error.filename:
        return (f"arquivo não encontrado: {error.filename} (diretório atual: {Path.cwd()}). "
                "Confira o caminho; caminhos com espaço vão entre aspas.")
    if isinstance(error, IsADirectoryError) or (isinstance(error, PermissionError) and error.filename
                                                and Path(str(error.filename)).is_dir()):
        return f"{error.filename} é uma pasta; passe o caminho de um arquivo de texto."
    if isinstance(error, PermissionError) and getattr(error, "filename2", None):
        return f"não deu para gravar {error.filename2}. Se ele está aberto no Word ou em outro programa, feche e tente de novo, ou dê outro nome à cópia."
    if isinstance(error, PermissionError) and error.filename:
        if str(error.filename).endswith(".partial"):
            return f"sem permissão para gravar na pasta {Path(str(error.filename)).parent}; escolha outra."
        return f"sem permissão para ler {error.filename}. Se ele está aberto no Word ou em outro programa, feche e tente de novo."
    if isinstance(error, UnicodeDecodeError):
        return ("o arquivo não está em UTF-8 (byte inválido na posição "
                f"{error.start}). Salve-o como UTF-8 e tente de novo.")
    return str(error)


def cmd_rubric(args):
    from .rubric import evaluate
    if args.document_profile:
        profile = _json(args.document_profile)
    elif args.document_type:
        from datetime import date
        # v0.81: the year of the exam names the edition; today's date would say that an essay of 2019 has none
        profile = {"document_type": args.document_type, "authority": args.authority, "event_year": args.event_year,
                   "submission_date": args.submission_date or (None if args.event_year else date.today().isoformat())}
        profile = {k: v for k, v in profile.items() if v}
    else:
        raise ValueError("rubric needs --document-profile or --document-type (see standards list)")
    from .standards import with_own
    entries = with_own(args.own)
    report = evaluate(_read(args.text), profile, entries)
    if args.plain:
        from .rubric import page
        print(page(report, entries))
    else:
        _emit(report)
    return 1 if report["counts"]["NOT_MET"] else 0


def cmd_genres(args):
    from . import genres
    if args.genres_command == "list":
        data = genres.catalogue()
        _emit({"kind": "voznativa.genre_catalogue_list", "evidence_level": data["evidence_level"],
               "entries": [{"id": e["id"], "family": e["family"], "names": e["names"]} for e in data["entries"]]})
        return 0
    result = genres.resolve(args.genre)
    _emit(result)
    return 0 if result["matches"] else 2


def cmd_atlas(args):
    from . import atlas
    command = args.atlas_command
    try:
        if command == "query":
            result = atlas.query(form=args.form, referent=args.referent, place=args.place, period=args.period,
                                 modality=args.modality)
            _emit(result)
            return 0 if result["attestations"] else 2
        if command == "suggest":
            result = atlas.suggest(args.referent, args.place, args.period)
            _emit(result)
            return 0 if result["status"] == "option" else 2
    except ValueError as error:
        print(f"voznativa atlas: {error}", file=sys.stderr)
        return 64
    if command == "coverage":
        _emit(atlas.coverage())
        return 0
    if command == "places":
        _emit(dict(atlas.places(), kind="voznativa.atlas_places"))
        return 0
    from . import oldspelling
    text = _read(args.text)
    # v0.40: before the reform of 1943, which spellings were in use is not a matter of rule but of evidence
    old = args.year < 1943 if args.year is not None else oldspelling.has_old_spelling(text)
    period = {"period_spelling": oldspelling.period_spelling(text)} if old else {}
    if args.year is None:
        if not old:      # said, so that it is not read as "no slip found"
            period = {"period_spelling": None, "period_spelling_note": "not looked up: no old spelling was recognised by its form. If the text is "
                                                                       "from before 1943, run it again with --year and an approximate year"}
        _emit({"kind": "voznativa.atlas_orthography", **period, **atlas.orthography_window(text)})
        return 0
    found = atlas.anachronisms(text, args.year)
    _emit({"kind": "voznativa.atlas_anachronisms", "year": args.year, **period, "signals": found,
           "note": "signals for the agent: a modernized edition, a quotation, European Portuguese or a name are "
                   "legitimate; nothing is corrected automatically"})
    return 0


def cmd_standards(args):
    from . import standards
    entries = standards.with_own(args.own)
    if args.standards_command == "changes":
        by_id = {e["id"]: e for e in entries}
        if missing := [i for i in (args.old, args.new) if i not in by_id]:
            raise ValueError(f"no registered source {missing} (see standards list)")
        _emit(dict(standards.changes(by_id[args.old], by_id[args.new]), kind="voznativa.standards_changes"))
        return 0
    if args.standards_command == "list" and args.plain:
        print(standards.listing(entries))
        return 0
    if args.standards_command == "list":
        _emit({"kind": "voznativa.standards_list", "sources": [
            {k: e[k] for k in ("id", "authority", "series", "category", "edition", "published", "validity")}
            | {"document_types": e["applies_to"]["document_types"],
               "requires_authority": bool(e["applies_to"].get("requires_authority")),
               "verification": e["verification"]["status"], "criteria": len(e["criteria"])}
            for e in entries]})
        return 0
    if args.standards_command == "show":
        entry = next((e for e in entries if e["id"] == args.id), None)
        if entry is None:
            raise ValueError(f"no registered source {args.id!r} (see standards list)")
        _emit(dict(entry, kind="voznativa.standards_entry"))
        return 0
    profile = {"document_type": args.document_type,
               **{k: v for k, v in (("submission_date", args.submission_date), ("authority", args.authority), ("series", args.series),
                                    ("event_year", args.event_year)) if v is not None}}
    result = standards.resolve(profile, entries)
    _emit(dict(result, kind="voznativa.standards_resolution", profile=profile))
    return 0 if result["decision"] in ("APPLICABLE", "APPLICABLE_UNVERIFIED") else 2


def cmd_evaluate(args):
    from . import evaluation
    if args.verify:
        problems = evaluation.verify_run(_json(args.verify))
        _emit({"kind": "voznativa.eval_run_verification", "run": args.verify, "consistent": not problems,
               "problems": problems,
               "scope": "internal consistency only (digest and metrics); not authenticity: the digest is not a "
                        "signature. --replay re-executes the run at its revision."})
        return 0 if not problems else 1
    if args.replay:
        result = evaluation.replay_run(_json(args.replay), Path(args.root).resolve())
        _emit(result)
        return {"REPRODUCED": 0, "DIFFERENT": 1}.get(result["status"], 3)
    if not args.dataset:
        raise ValueError("evaluate needs a dataset spec (e.g. evals/v08/datasets/gate-and-planner.json) or --verify RUN")
    record = evaluation.run(_json(args.dataset), Path(args.root).resolve())
    if args.out:
        Path(args.out).write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.report:
        Path(args.report).write_text(evaluation.render(record), encoding="utf-8")
    _emit({k: record[k] for k in ("kind", "dataset", "status", "problems", "revision", "dirty", "metrics",
                                  "results_sha256")})
    return 0 if record["status"] == "COMPLETE" else 1


def cmd_doctor(args):
    from .onboarding import doctor, render_doctor
    report = doctor(probe_provider=args.probe_provider)
    _emit(report) if args.json else _emit(None, render_doctor(report))
    return 1 if report["status"] == "FAIL" else 0


def cmd_config(args):
    from .config import describe
    report = describe()
    if args.json:
        _emit(report)
        return 0
    lines = [f"Precedência: {' > '.join(report['precedence'])}",
             f"arquivo do usuário: {report['user_file']['path']} "
             f"({'presente' if report['user_file']['present'] else 'ausente'})",
             f"arquivo do projeto: {report['project_file']['path'] or report['project_file']['name'] + ' (ausente)'}",
             f"recusadas no arquivo do projeto: {', '.join(report['project_refused_keys'])}", ""]
    for key, item in report["effective"].items():
        lines.append(f"  {key:<20} {item['value']!r:<40} ({item['source']})")
    _emit(None, "\n".join(lines))
    return 0


def cmd_demo(args):
    from .onboarding import demo, render_demo
    result = demo()
    _emit(result) if args.json else _emit(None, render_demo(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

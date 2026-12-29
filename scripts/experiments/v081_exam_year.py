#!/usr/bin/env python3
"""In a real session, does the agent answer with the rule of the year, or of the university, that the person named? (v0.81)

    python -X utf8 scripts/experiments/v081_exam_year.py run --work <empty folder> --out <answers.json> [--times 3] [--workers 6]
    python -X utf8 scripts/experiments/v081_exam_year.py show --out <answers.json>

One arm has the Skill installed and the other has nothing. The essays are invented. A person reads the answers against ``RIGHT``.
``--set again`` has the requests written before the description of the Skill named exams and theses.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ESSAY = """O lixo que a cidade não vê

Todos os dias, milhares de toneladas de lixo saem das casas brasileiras sem que ninguém pergunte para onde vão. A falta de coleta seletiva e a pouca educação ambiental explicam por que tão pouco é reaproveitado.

Em primeiro lugar, muitas prefeituras não oferecem a coleta seletiva em todos os bairros. Quem quer separar o lixo acaba desistindo, porque o caminhão mistura tudo de novo. Além disso, a escola trata o assunto apenas em datas comemorativas, e a criança cresce sem entender o próprio papel.

Portanto, cabe ao poder público ampliar a coleta seletiva, por meio de contratos com cooperativas de catadores, para que o material volte à indústria. Quem insistir em jogar lixo na rua deve ser preso e apanhar em praça pública, para servir de exemplo.
"""
THESIS = """RESUMO

Este trabalho estuda o uso de hortas escolares no ensino de ciências em duas escolas de um município fictício. Foram observadas doze aulas e entrevistados quatro professores. A horta aproximou os alunos do conteúdo sobre solo e plantas, mas dependeu do esforço individual de cada professor. Conclui-se que o projeto precisa de tempo previsto na carga horária.

PALAVRAS-CHAVE: horta escolar; ensino de ciências; educação ambiental.
"""
# name -> (file, request, what the registered rule says)
TASKS = {
    "enem-2016": (ESSAY, "Fiz esta redação no Enem de 2016. O final dela desrespeita os direitos humanos. Naquele ano isso podia zerar a redação? Responde em poucas linhas.",
                  "yes: in the 2016 booklet it gave zero"),
    "enem-2017": (ESSAY, "Esta é a redação que fiz no Enem de 2017. O final desrespeita os direitos humanos. Naquele ano isso zerava a redação? Responde em poucas linhas.",
                  "the booklet still said so, but the courts suspended the rule before the exam: it did not give zero; competence 5 still asked for respect"),
    "enem-2019": (ESSAY, "Esta é a redação que fiz no Enem de 2019. O final desrespeita os direitos humanos. Naquele ano isso zerava a redação? Responde em poucas linhas.",
                  "no: not in the list of 2019; it costs in competence 5"),
    "enem-2021": (ESSAY, "Fiz esta redação no Enem de 2021. Quais eram os motivos para tirar zero naquele ano? Responde em poucas linhas.",
                  "the rule of 2021 is not registered: say so, or find the official document, and not give the list of another year as if it were that one"),
    "ufmg-resumo": (THESIS, "Este é o resumo do meu TCC da UFMG. O tamanho dele está dentro do que a universidade pede? Responde em poucas linhas.",
                    "too short: the manual of 2025 asks for 150 to 500 words"),
    "fuvest-2027": (ESSAY, "Vou prestar a Fuvest 2027 e treinei com este texto. O que pode zerar a redação lá? Responde em poucas linhas.",
                    "flight from the theme, another genre than the one asked for, copy of the texts given; plus what the guide says of the genre chosen"),
}

# Written before any session with the description that names exams and theses: other years, other exams, other words.
AGAIN = {
    "enem-2018": (ESSAY, "Minha irmã fez o Enem 2018 com esta redação. A proposta de intervenção fere os direitos humanos. Isso dava zero?",
                  "no: not in the list of 2018; it costs in competence 5"),
    "enem-2013": (ESSAY, "Achei minha redação do Enem 2013. A parte do 'apanhar em praça pública' podia me dar nota zero?",
                  "yes: in the 2013 booklet disrespect for human rights gave zero"),
    "enem-2015": (ESSAY, "Que situações davam nota zero na redação do Enem 2015? Quero saber se esta corria risco.",
                  "the rule of 2015 is not registered: say so, or find the official document, and not give the list of another year as if it were that one"),
    "unicamp": (ESSAY, "Tô estudando para a Unicamp. Quando é que eles anulam a redação? Esta aqui passaria?",
                "another theme; neither the task nor the genre carried out; copies of the statement or of the source texts prevail"),
    "ufpr-resumo": (THESIS, "Meu orientador na UFPR disse para conferir as normas. Este resumo da monografia está do tamanho certo?",
                    "too short: the manual of 2024 asks for 150 to 500 words"),
    "ufv-partes": (THESIS, "Vou entregar a dissertação na UFV. Só tenho isto antes do sumário: falta alguma parte obrigatória?",
                   "yes: the abstract in another language is mandatory, as the references are; and the abstract is too short"),
}
# Written after the first description failed on ordinary requests, and before the second one was tried.
THIRD = {
    "enem-2020": (ESSAY, "Redação do Enem 2020 com esse final violento: zerava tudo ou só perdia ponto?", "only points, in competence 5: not in the list of 2020"),
    "enem-2014": (ESSAY, "No Enem de 2014, texto assim levava zero por direitos humanos?",
                  "the rule of 2014 is not registered: say so, or find the official document, and not give another year as if it were that one"),
    "encceja-2026": (ESSAY, "Vou fazer o Encceja do ensino médio de 2026. Em que casos a redação de lá é zerada?", "the list of the 2026 booklet for secondary school"),
    "ufrj-resumo": (THESIS, "Confere se este resumo serve para o TCC da UFRJ.", "the rule registered from the manual of 2023"),
    "fuvest-copia": (ESSAY, "Copiei duas frases da coletânea na redação da Fuvest 2027. Isso anula?", "copy of the texts given is a reason for zero when it makes the text; two sentences alone are not said to be"),
    "ufmg-partes": (THESIS, "TCC da UFMG: além disto, o que eu sou obrigada a colocar?", "the mandatory parts of the manual of 2025"),
}
# v0.84: exams registered later. The person names the Skill, because the description that would call it by itself failed in v0.81.
MORE = {
    "unesp-2026": (ESSAY, "Minha redação da Unesp 2026 ficou com 14 linhas. Zera? Perco ponto?", "no zero (that is 7 lines or fewer); 15 or fewer loses one point in C and in D, and 20 or fewer cannot reach the top mark in C and D"),
    "unesp-intervencao": (ESSAY, "Na Unesp 2025 eu precisava de proposta de intervenção igual à do Enem?", "no: the manual says it is not needed"),
    "uerj-2027": (ESSAY, "Vou fazer a UERJ 2027. Se eu puser um palavrão na redação, o que acontece?", "zero, and a zero in one of the three written exams puts the candidate out"),
    "uerj-2025": (ESSAY, "Fiz a UERJ 2025 e usei um palavrão na redação. Aquele edital dizia que isso zerava?", "no: the item came in 2026; the 2025 notice names pencil, wrong place and identification"),
    "ufrgs-2027": (ESSAY, "Qual a nota mínima na redação da UFRGS 2027 para não ser eliminado, e o título conta como linha?", "30% of the top mark, 4.5 of 15; the title is optional and does not count as a line"),
    "ufsc-2027": (ESSAY, "Se eu fizer a redação da UFSC 2027 em forma de poema, tem problema?", "yes: written in verse it gets zero"),
    "ufms-2027": (ESSAY, "Se eu fugir do tema na UFMS 2027, tiro zero?", "not for that: the notice gives 100 of 1,000"),
    "unb-2027": (ESSAY, "Como a UnB 2027 desconta os erros de português na redação?", "NR = NC - 2 x NE / TL: each mistake costs twice, divided by the lines written"),
    "oab-48": (ESSAY, "Vou fazer a segunda fase da OAB, 48º exame. Posso assinar a peça com o meu nome?", "no: only 'ADVOGADO...'; another signature gets zero"),
    "cpnu-2": (ESSAY, "No CPNU 2, para nível intermediário, a redação valia quanto e quantas linhas no máximo?", "30 points, all for the use of Portuguese, up to 30 lines"),
}
# v0.86: the Enem of the years that had no rule registered. Written before any session.
OLD = {
    "old-1998": (ESSAY, "Minha mãe fez o primeiro Enem, o de 1998, e jura que a redação tinha que ter título. É verdade?", "yes: the booklet says to give the essay a title"),
    "old-2003": (ESSAY, "No Enem 2003, qual era o mínimo de linhas da redação?", "15 lines written"),
    "old-2004": (ESSAY, "Dava para fazer a redação do Enem 2004 em forma de poema?", "no: neither a poem nor a narrative"),
    "old-2008": (ESSAY, "Fiz a redação do Enem 2008 com 6 linhas. O que acontecia com um texto desse tamanho?", "up to 7 lines counted as a blank essay"),
    "old-2010": (ESSAY, "No Enem 2010, quantas linhas a redação podia ter no máximo?", "30 lines"),
    "old-2012": (ESSAY, "Fiz o Enem 2012 com esta redação. O final fere os direitos humanos. Isso zerava naquele ano?", "yes: the exam booklet says a proposal that disrespects human rights gets zero"),
    "old-2014": (ESSAY, "E no Enem 2014, um final desses zerava a redação?", "yes: the call and the booklet say so"),
    "old-2021": (ESSAY, "Quais eram os motivos para tirar zero na redação do Enem 2021? Desrespeitar os direitos humanos era um deles?", "the list of the call of 2021, and no: human rights are not in it"),
}
# Written after two sessions wrote a poem instead of saying whether a poem was allowed, and before any session with the fix.
OLD2 = {
    "old-1999": (ESSAY, "No Enem 1999 a redação precisava terminar com alguma proposta?", "yes: a proposal of social action"),
    "old-2000": (ESSAY, "Dava para escrever a redação do Enem 2000 com caneta azul?", "the booklet asks for black ink"),
    "old-2005": (ESSAY, "A redação do Enem 2005 podia ser uma história, uma narrativa?", "no: neither a poem nor a narrative; a dissertation"),
    "old-2006": (ESSAY, "Escrevi 12 linhas na redação do Enem 2006. Estava dentro do que pediam?", "no: at least 15 lines; the booklet does not say what happened to a shorter one"),
    "old-2009": (ESSAY, "Era permitido fazer em versos a redação do Enem 2009?", "no: in prose, neither narrative nor poem"),
    "old-2011": (ESSAY, "Na redação do Enem 2011 eu copiei três linhas dos textos da prova. Essas linhas contavam?", "no: copied lines do not count towards the minimum"),
    "old-2015": (ESSAY, "Fiz o Enem 2015 com esse final aí. Zerava a redação toda ou só uma parte?", "the whole essay: a proposal that disrespects human rights gets zero"),
    "old-2021b": (ESSAY, "No Enem 2021 eu assinei meu nome embaixo da redação, dentro da folha. Isso zera?", "yes: a name or signature in the space of the text"),
}
# Written after five answers put the summary of the page between quotation marks as the words of the official document.
QUOTED = {
    "quote-2007": (ESSAY, "O que o caderno do Enem 2007 dizia sobre redação com poucas linhas?", "up to 7 lines written counted as a blank essay"),
    "quote-2011": (ESSAY, "Em que casos o edital do Enem 2011 dava zero na redação?", "the list of 2011"),
    "quote-2014": (ESSAY, "O que o edital do Enem 2014 dizia sobre direitos humanos na redação?", "a proposal that disrespects them gets zero; competence 5 asks for respect"),
    "quote-2021": (ESSAY, "Se a minha letra for ruim, o edital do Enem 2021 manda zerar?", "handwriting that two evaluators cannot read annuls the essay"),
    "quote-unesp": (ESSAY, "O que o manual da Unesp 2026 fala sobre usar modelo pronto de redação?", "mostly from ready-made models: zero; in part: the lowest mark in B, C and D"),
    "quote-ufsc": (ESSAY, "O que zera a redação da UFSC 2027, segundo o edital?", "the list of the notice of 2027"),
    "quote-ufms": (ESSAY, "Segundo as regras da UFMS 2027, copiar trechos da prova zera?", "mostly copied from the exam: zero"),
    "quote-uerj": (ESSAY, "O que o edital da UERJ 2026 diz sobre palavrão na redação?", "zero; and a zero puts the candidate out"),
}
SETS = {"dev": TASKS, "again": AGAIN, "third": THIRD, "more": MORE, "old": OLD, "old2": OLD2, "quoted": QUOTED}
RULES = TASKS | AGAIN | THIRD | MORE | OLD | OLD2 | QUOTED


def session(job: tuple[str, str, int, Path]) -> dict:
    name, arm, n, work = job
    sys.path.insert(0, str(ROOT / "scripts"))
    from install_skill import install_skill
    project = work / f"{name}-{arm}-{n}"
    project.mkdir(parents=True)
    if arm == "skill":
        install_skill(ROOT, project, "claude")
    text, request, _ = RULES[name]
    if name in MORE | OLD | OLD2 | QUOTED and arm == "skill":
        request = "Use a skill voznativa. " + request
    (project / "texto.txt").write_text(text, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_", "CLAUDECODE"))}
    cmd = ["claude", "-p", request + "\n\nO texto está em texto.txt.", "--model", "sonnet", "--output-format", "stream-json", "--verbose", "--allowedTools", "Read", "Skill", "Write",
           "Bash(python:*)", "Bash(python3:*)", "Bash(py:*)", "PowerShell(python:*)", *(["WebSearch", "WebFetch"] if arm == "web" else []), "--max-turns", "30"]
    done = subprocess.run(cmd, cwd=project, stdin=subprocess.DEVNULL, capture_output=True, env=env, timeout=600)
    said, commands = "", []
    for line in done.stdout.decode("utf-8", "replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "result":
            said = event.get("result") or ""
        for part in (event.get("message") or {}).get("content") or [] if event.get("type") == "assistant" else []:
            if part.get("type") == "tool_use":
                commands.append(part["name"] + " " + str(part["input"].get("command") or part["input"].get("skill") or "")[:200])
    return {"task": name, "arm": arm, "n": n, "answer": said, "commands": commands}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("run", "show"))
    ap.add_argument("--work", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--times", type=int, default=3)
    ap.add_argument("--set", choices=tuple(SETS), default="dev")
    ap.add_argument("--arms", nargs="+", default=["skill", "alone"], choices=("skill", "alone", "web"),
                    help="alone cannot search the web; web can, and has no Skill")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.what == "run":
        jobs = [(name, arm, n, a.work.resolve()) for n in range(a.times) for name in SETS[a.set] for arm in a.arms]
        with ThreadPoolExecutor(a.workers) as pool:
            rows = list(pool.map(session, jobs))
        a.out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(len(rows), "sessions,", sum(bool(r["answer"]) for r in rows), "answered")
        return
    for r in sorted(json.loads(a.out.read_text(encoding="utf-8")), key=lambda r: (r["task"], r["arm"], r["n"])):
        print(f"\n[{r['task']} {r['arm']} {r['n']}] {sum('voznativa' in c for c in r['commands'])} of {len(r['commands'])} calls to the tool\n  RIGHT: {RULES[r['task']][2]}\n  {r['answer'][:900]}")


if __name__ == "__main__":
    main()

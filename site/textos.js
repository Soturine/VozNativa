"use strict";
/* Tudo o que a página diz por meio do app.js, nas duas línguas. Os exemplos ficam em português: é a língua que a ferramenta revisa. */
window.TEXTOS = {
  pt: {
    numero: n => n.toLocaleString("pt-BR"), decimal: n => String(n).replace(".", ","),
    ditos: {
      date: "A data mudou: a do original sumiu e apareceu outra.", money: "O valor mudou: o do original sumiu e apareceu outro.",
      negation_changed: "A negação sumiu: um limite virou permissão.",
      predicate_missing: "A ação de encaminhar sumiu: sobrou um verbo que não diz o que será feito."},
    sentencas: {
      no_deterministic_issues: ["Nada encontrado", ["Os fatos continuam lá. Isso não prova que o sentido é o mesmo: falta um juiz ou uma pessoa confirmar."]],
      review_required: ["Vai para revisão", []], fail: ["Reprovada", []]},
    naoEntregue: "Esta versão não seria entregue. Você receberia o texto original.",
    pode: [["formal_error", "Erros formais"], ["formula", "Fórmulas vazias"], ["style", "Estilo e ritmo"], ["destination", "Canal e público"]],
    modos: [
      ["PRESERVE", "Preservar", "Não toca no texto. Só confere e relata.", "Texto igual ao recebido."],
      ["REVIEW", "Revisar", "Aponta o que está errado e deixa a decisão com você.", "O erro que o diagnóstico confirmou está sublinhado."],
      ["PROOFREAD", "Corrigir", "Conserta só erro formal de alta confiança. Não chama modelo nenhum.", "Saída real do comando rewrite neste modo."],
      ["POLISH", "Polir", "Tira fórmulas e melhora o ritmo, com o mesmo conteúdo.", null],
      ["ADAPT", "Adaptar", "Leva o texto para outro canal ou público. Aqui, uma mensagem de WhatsApp.", null],
      ["CREATE", "Criar", "Escreve um texto novo só com as fontes que você entrega. O que falta vira pergunta.", "Precisa das suas fontes: notas, dados ou um repositório."]],
    aMao: "Versão escrita à mão para este exemplo. O verificador comparou com o original e não encontrou problema.",
    comparar: "Comparar",
    funcoes: {
      diagnosis: ["Separa erro de gosto", d => `Ela sugere trocar <strong>${d.found[0].text}</strong> por “Faz”: com tempo decorrido, o verbo fica no singular. Já “tem muita gente” passa, porque é uma variante legítima do português do Brasil.`],
      summary: ["Confere um resumo que você pediu", ["Notícia", "Resumo certo", "Resumo errado"],
        ["Uma notícia inventada. Num resumo, ficar mais curto não é defeito.", "Sem reprovação. O que ficou de fora aparece como <strong>pergunta</strong>: era para cortar?", "Um “não” que a notícia não diz <strong>reprova</strong> o resumo, mesmo com todos os nomes e valores certos."]],
      science: ["Não deixa hipótese virar certeza", ["Original", "Reescrita"],
        ["Num estudo, “sugerem” e “pode estar associado” são parte do resultado.", "“Sugerem” virou “comprovam”, e “associado” virou “causa”. A reescrita é <strong>reprovada</strong>."]],
      quotation: ["Guarda citações como foram ditas", ["Original", "Reescrita"],
        ["A fala inteira fica protegida, de qualquer tamanho. Se tiver um deslize, ela só sugere.", "Uma palavra trocada dentro das aspas <strong>reprova</strong> a reescrita."]],
      literature: ["Deixa a literatura em paz", d => `“${d.kept}” é a voz do narrador, não um erro de plural. Num texto literário, a decisão é <strong>não mudar nada</strong>.`],
      atlas: ["Só usa palavra regional com prova", (forma, parte) => `No Norte, <strong>${parte}% das respostas</strong> de uma pesquisa de fala feita até 2013 dizem “${forma}”. É uma opção, com fonte e data.`,
        "Sem registro para São Paulo no período, ela <strong>se abstém</strong>. Não adivinha regionalismo."],
      spelling: ["Reconhece grafia de época", (palavra, ate) => `<strong>${palavra}</strong> não é erro: é grafia usada até ${ate}. Em texto antigo, ela preserva.`],
      integrity: ["Acha caractere escondido", n => `Parece uma frase comum. Ela encontra <strong>${n} problemas</strong>: um “е” que vem do alfabeto cirílico e um espaço de largura zero depois de “sexta”.`],
      long: ["Divide documento longo sem perder nada", (total, livres, fixas) => `No documento de exemplo, o texto vira ${total} partes. <strong>${livres} podem ser reescritas</strong>. As outras ${fixas}, um bloco de código e uma tabela, nunca vão para o modelo. No fim, o documento inteiro é conferido de novo.`]},
    contagem: n => n < 83 ? `A versão 0.25 percebeu ${n} das 83 mudanças.` : "A versão 0.26 percebeu as 83.",
    versao: v => "versão " + v, maisDe: n => "mais de " + n,
    lugares: [["Claude Code", "Depois é só pedir: “revise este e-mail sem mudar os prazos”."], ["Codex", "Depois é só pedir a revisão citando a skill: $voznativa."],
      ["Gemini CLI", "O teste de ponta a ponta neste agente ainda não foi feito."],
      ["Linha de comando", "O comando demo mostra a comparação, o plano e o diagnóstico sem chamar modelo. O pacote não está no PyPI."]],
    copiar: ["Copiar", "Copiado", "Selecionado"]
  },
  en: {
    numero: n => n.toLocaleString("en-US"), decimal: n => String(n),
    ditos: {
      date: "The date changed: the original one is gone and another took its place.", money: "The amount changed: the original one is gone and another took its place.",
      negation_changed: "The “não” is gone: a limit became a permission.",
      predicate_missing: "The action of sending is gone: the verb left does not say what will be done."},
    sentencas: {
      no_deterministic_issues: ["Nothing found", ["The facts are still there. That does not prove the meaning is the same: a judge or a person still has to confirm it."]],
      review_required: ["Goes to review", []], fail: ["Rejected", []]},
    naoEntregue: "This version would not be delivered. You would get the original text back.",
    pode: [["formal_error", "Formal errors"], ["formula", "Empty phrases"], ["style", "Style and rhythm"], ["destination", "Channel and audience"]],
    modos: [
      ["PRESERVE", "Preserve", "Does not touch the text. Only checks and reports.", "The text exactly as received."],
      ["REVIEW", "Review", "Points out what is wrong and leaves the decision to you.", "The error the diagnosis confirmed is underlined."],
      ["PROOFREAD", "Proofread", "Fixes only formal errors it is highly confident about. No model is called.", "Real output of the rewrite command in this mode."],
      ["POLISH", "Polish", "Removes empty phrases and improves the rhythm, with the same content.", null],
      ["ADAPT", "Adapt", "Takes the text to another channel or audience. Here, a WhatsApp message.", null],
      ["CREATE", "Create", "Writes a new text only from the sources you hand over. What is missing becomes a question.", "Needs your sources: notes, data or a repository."]],
    aMao: "Written by hand for this example. The checker compared it with the original and found no problem.",
    comparar: "Compare",
    funcoes: {
      diagnosis: ["Tells an error from a preference", d => `It suggests “Faz” instead of <strong>${d.found[0].text}</strong>: for elapsed time, the verb stays in the singular. “Tem muita gente” is left alone, because it is a legitimate variant of Brazilian Portuguese.`],
      summary: ["Checks a summary you asked for", ["News", "Right summary", "Wrong summary"],
        ["An invented news item. In a summary, being shorter is not a defect.", "Not rejected. What was left out comes back as a <strong>question</strong>: was it meant to go?", "A “não” (not) the news never said gets the summary <strong>rejected</strong>, even with every name and amount right."]],
      science: ["Keeps a hypothesis from becoming a fact", ["Original", "Rewrite"],
        ["In a study, “sugerem” (suggest) and “pode estar associado” (may be associated) are part of the finding.", "“Suggest” became “prove”, and “associated” became “causes”. The rewrite is <strong>rejected</strong>."]],
      quotation: ["Keeps quotations as they were said", ["Original", "Rewrite"],
        ["The whole quotation is protected, whatever its length. If it has a slip, the tool only suggests.", "One word changed inside the quotation marks gets the rewrite <strong>rejected</strong>: “ninguém” (nobody) became “alguém” (somebody)."]],
      literature: ["Leaves literature alone", d => `“${d.kept}” is the narrator's voice, not a plural error. In a literary text, the decision is to <strong>change nothing</strong>.`],
      atlas: ["Uses a regional word only with evidence", (forma, parte) => `In the North of Brazil, <strong>${parte}% of the answers</strong> of a speech survey carried out until 2013 say “${forma}”. It is an option, with source and date.`,
        "With no record for São Paulo in the period, it <strong>abstains</strong>. It does not guess regional words."],
      spelling: ["Recognizes the spelling of a period", (palavra, ate) => `<strong>${palavra}</strong> is not an error: it was spelled that way until ${ate}. In an old text, the tool keeps it.`],
      integrity: ["Finds hidden characters", n => `It looks like an ordinary sentence. The tool finds <strong>${n} problems</strong>: an “е” from the Cyrillic alphabet and a zero-width space after “sexta”.`],
      long: ["Splits a long document and loses nothing", (total, livres, fixas) => `The example document becomes ${total} parts. <strong>${livres} may be rewritten</strong>. The other ${fixas}, a code block and a table, never go to the model. At the end, the whole document is checked again.`]},
    contagem: n => n < 83 ? `Version 0.25 noticed ${n} of the 83 changes.` : "Version 0.26 noticed all 83.",
    versao: v => "version " + v, maisDe: n => "more than " + n,
    lugares: [["Claude Code", "Then just ask, in Portuguese: “revise este e-mail sem mudar os prazos”."], ["Codex", "Then ask for the revision naming the skill: $voznativa."],
      ["Gemini CLI", "The end-to-end test on this agent has not been done yet."],
      ["Command line", "The demo command shows the comparison, the plan and the diagnosis without calling a model. The package is not on PyPI."]],
    copiar: ["Copy", "Copied", "Selected"]
  }
};

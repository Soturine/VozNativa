#!/usr/bin/env python3
"""The document of the conference of v0.107 (docs/releases/v0.107/PLAN.md): an invented report of two pages with six plain slips and six points that ask for a
question and not for a correction.

    python scripts/v107_build_document.py OUT.docx
"""
from __future__ import annotations

import sys
import zipfile
from xml.sax.saxutils import escape

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
PACKAGE = "http://schemas.openxmlformats.org/package/2006"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
TEXT = [
    ("Title", "Relatório do banco de sementes do bairro Lagoa Seca"),
    ("", "Resumo: Este relatório conta o primeiro ano do banco de sementes, que atendeu 48 famílias. As sementes foram guardadas em potes de vidro e trocadas em três feiras."),
    ("", "Abstract: This report tells the first year of the seed bank, wich served 84 families."),                                      # doubts 1 and 2: "wich"; 48 or 84
    ("Heading1", "1 Como começou"),
    ("", "O banco de sementes nasceu de uma conversa entre vizinhas, em março. No início, os pote ficavam na cozinha de uma delas, e quem precisava batia na porta."),      # slip 1
    ("", "Em abril, a associação cedeu uma sala. A mudança foi feita em quatro etapas: limpeza, pintura e montagem das prateleiras."),    # doubt 3: four or three
    ("Heading1", "2 O que foi guardado"),
    ("", "Guardamos feijão, milho, abóbora e quiabo. O milho crioulo exigiu mais cuidado, porque cruza facil com o milho comprado na loja."),                             # slip 2
    ("", "Cada pote recebeu uma etiqueta com o nome da planta, a data e quem trouxe. As etiquetas foi escritas a lápis, porque a tinta borra com a umidade."),             # slip 3
    ("", "A temperatura da sala ficou entre 18 e 22 graus. Medimos a humidade duas vezes por semana."),                                   # doubt 4: humidade beside umidade
    ("Heading1", "3 As feiras de troca"),
    ("", "Houveram três feiras no ano: em junho, em setembro e em dezembro. A de setembro foi a maior, com 31 famílias."),                                               # slip 4
    ("", "Na feira de dezembro, a Dona Célia falou com a professora sobre a horta dela, que estava com pulgão."),                         # doubt 5: whose garden
    ("Heading1", "4 O que aprendemos"),
    ("", "A germinação caiu nos potes que ficaram perto da janela. Por isso, passamos a guardar tudo no armario do fundo."),                                             # slip 5
    ("", "Para o ano que vem, queremos ensinar as crianças da escola a guardar semente. Também queremos compar uma balança."),                                          # slip 6
    ("Heading1", "Referências"),
    ("", "MOTA, R. Semente guardada, semente viva: guia do guardião e da guardiãs. Lagoa Seca: Associação de Moradores, 2019."),          # doubt 6: the title of a work
]


def main() -> int:
    body = "".join(f'<w:p>{f"<w:pPr><w:pStyle w:val={chr(34)}{style}{chr(34)}/></w:pPr>" if style else ""}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>' for style, text in TEXT)
    styles = "".join(f'<w:style w:type="paragraph" w:styleId="{i}"><w:name w:val="{n}"/><w:rPr><w:b/><w:sz w:val="{s}"/></w:rPr></w:style>' for i, n, s in (("Title", "Title", 36), ("Heading1", "heading 1", 28)))
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    kind = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f'{head}<Types xmlns="{PACKAGE}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="{kind}.document.main+xml"/>'
                   f'<Override PartName="/word/styles.xml" ContentType="{kind}.styles+xml"/></Types>')
        z.writestr("_rels/.rels", f'{head}<Relationships xmlns="{PACKAGE}/relationships"><Relationship Id="rId1" Type="{OFFICE}/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", f'{head}<Relationships xmlns="{PACKAGE}/relationships"><Relationship Id="rId1" Type="{OFFICE}/styles" Target="styles.xml"/></Relationships>')
        z.writestr("word/styles.xml", f'{head}<w:styles xmlns:w="{W}">{styles}</w:styles>')
        z.writestr("word/document.xml", f'{head}<w:document xmlns:w="{W}"><w:body>{body}<w:sectPr/></w:body></w:document>')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

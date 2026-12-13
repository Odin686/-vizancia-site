#!/usr/bin/env python3
"""Build the Garden investigation from the classroom page model.

With --publish, generate release filenames in output/pdf for local proofing.
Copy to teachers/activity only after reviewing each page.
"""
from pathlib import Path
import json
import hashlib
import os
import sys
from datetime import datetime, timezone
from html import escape

from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfdoc import PDFString
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'data/evidence-to-action-studio.json').read_text())
OUT = ROOT / 'output/pdf'
PROOFS = ROOT / 'tmp/pdfs'
ASSETS = ROOT / 'scripts/pdf_assets'
os.environ.setdefault('SOURCE_DATE_EPOCH', str(int(datetime(2026, 12, 13, tzinfo=timezone.utc).timestamp())))
for weight in ('Regular', 'Bold'):
    pdfmetrics.registerFont(TTFont(weight, str(ASSETS / f'inter/Inter-{weight}.ttf')))

INK, TEXT, GREEN, BLUE, RUST = '#191734', '#3F4452', '#005744', '#4936A7', '#943B16'
PAPER, RULE, MINT, CREAM, LILAC = '#FFFFFF', '#AFB9C0', '#EAF5ED', '#FFF5D9', '#F1EFFE'
L, W = 46, 520
LOG = []


def para(value, size, lead, colour=INK, bold=False):
    style = ParagraphStyle('body', fontName='Bold' if bold else 'Regular',
                           fontSize=size, leading=lead, textColor=colors.HexColor(colour))
    return Paragraph(escape(value).replace('\n', '<br/>'), style)


class Page:
    def __init__(self, c, p, teacher_only):
        self.c, self.p, self.code = c, p, p['code']
        self.student = self.code.startswith('S')
        self.colour = BLUE if self.student else GREEN
        self.number = int(self.code[1:])
        self.teacher_only = teacher_only
        self.boxes = []

    def box(self, x, y, w, h, colour, radius=0):
        self.c.setFillColor(colors.HexColor(colour))
        self.c.roundRect(x, y-h, w, h, radius, fill=1, stroke=0)

    def rule(self, y, x=L, w=W, colour=RULE, weight=.65):
        self.box(x, y, w, weight, colour)

    def text(self, value, y, size=11.25, lead=15.5, colour=INK, bold=False,
             x=L, width=W, align=0, footer=False):
        p = para(value, size, lead, colour, bold)
        p.style.alignment = align
        _, h = p.wrap(width, 900)
        if y-h < (20 if footer else 50):
            raise ValueError(f'{self.code}: text overflow at {y-h}: {value[:60]}')
        p.drawOn(self.c, x, y-h)
        self.boxes.append((x, y-h, width, h, value))
        return y-h

    def label(self, value, y, colour, x=L, width=W):
        return self.text(value.upper(), y, 9.4, 12, colour, True, x, width)

    def header(self):
        section = self.p['section'].split(' / ')[-1]
        if self.student:
            session = next(i for i, n in enumerate([0, 4, 7, 11, 14]) if self.number <= n)
            section = ('Starting task' if session == 0 else f'Session {session}') + '   /   ' + section
        elif 5 <= self.number <= 8:
            section = f'Session {self.number-4}   /   ' + section
        self.box(L, 755, 45, 25, self.colour, 5)
        self.text(self.code, 750, 11, 14, PAPER, True, L, 45, 1)
        self.label(section, 748, self.colour, L+56, 340)
        self.text('Vizancia', 754, 16, 20, INK, True, 468, 98, 2)
        self.rule(719)
        y = self.text(self.p['title'], 703, 26.5, 32, INK, True) - 6
        return self.text(self.p['subtitle'], y, 11.7, 16.5, TEXT) - 20

    def footer(self):
        self.rule(44)
        who = 'Student handouts' if self.student else 'Teacher guide'
        self.text(f'Evidence to Action     /     {who}     /     December 2026', 34,
                  9, 12, TEXT, True, width=377, footer=True)
        self.text(f'{self.code}     •     {self.number+1} of 15', 34, 9, 12,
                  self.colour, True, 441, 125, 2, footer=True)

    def cover(self):
        self.text('Vizancia', 750, 20, 24, INK, True)
        self.text('GRADES 6–8     /     EDUCATOR PILOT', 744, 10, 14, GREEN, True, 256, 310, 2)
        self.rule(709, colour=GREEN, weight=1.5)
        self.text('Evidence to Action', 693, 52, 62, GREEN, True)
        self.text(self.p['subtitle'], 621, 20, 25, INK, True)
        self.garden()
        self.label('Teacher guide' if self.teacher_only else 'Complete classroom packet', 273, GREEN)
        self.text('4 × 45 minutes    +    8-minute starting task', 250, 18, 23, INK, True)
        self.text('Use paper and the prepared AI replies. No student accounts or devices needed.',
                  220, 11.3, 16, TEXT)
        self.rule(186)
        for i, (title, subtitle) in enumerate([('01   Prepare', 'Print S00 to S14\none-sided. See T03.'),
                                                ('02   Start', 'Give out S00 before\nany discussion.'),
                                                ('03   Teach', 'Follow the lesson plans\non T05 to T08.')]):
            x = L+i*178
            self.text(title, 165, 13, 17, GREEN, True, x, 164)
            self.text(subtitle, 140, 11, 15, TEXT, x=x, width=164)
        self.text('Teacher pages T00–T14' + ('. Download student sheets separately.' if self.teacher_only else
                  '   /   Student sheets S00–S14 begin on page 16.'), 76, 10.25, 14, TEXT, True)
        return 62

    def garden(self):
        # The cover is a scaled chart of the fictional S03 record. No bitmap needed.
        self.box(L, 576, W, 282, '#003F39', 4)
        self.label('Campus garden    /    Field record 03', 549, '#A5F6CB', L+24, W-48)
        self.text('Water used in two days', 520, 24, 30, PAPER, True, L+24, W-48)
        for row, (tag, litres, colour) in enumerate([
            ('Usual schedule', 20, '#B3C7FF'), ('AI system', 10, '#74F0BA')
        ]):
            y = 463-row*68
            self.text(tag, y, 12, 16, PAPER, True, L+24, 210)
            self.text(f'{litres} L', y+3, 16, 20, PAPER, True, L+300, 196, 2)
            for k in range(20):
                self.box(L+24+k*23.7, y-25, 21, 21, colour if k < litres else '#30665F', 1)
        self.text('Two similar beds. What can this comparison tell us?', 335, 11.8, 16,
                  PAPER, x=L+24, width=W-48)

    def note(self, block, y):
        tint, ink = {'teacher': (CREAM, RUST), 'check': (MINT, GREEN),
                     'human': (MINT, GREEN), 'ai': (LILAC, BLUE)}[block.get('kind', 'human')]
        size, lead = (10.5, 14) if block.get('bodyStyle') == 'small' else (11.15, 15.4)
        height = 42 + para(block['text'], size, lead).wrap(W-32, 900)[1]
        self.box(L, y, W, height, tint, 6)
        self.box(L, y, 3, height, ink)
        base = self.label(block['label'], y-11, ink, L+15, W-30)
        self.text(block['text'], base-6, size, lead, x=L+15, width=W-32)
        return y-height

    def steps(self, block, y):
        for i, (title, body) in enumerate(block['rows'], 1):
            if i < len(block['rows']):
                self.box(L+16, y-32, 1, 38, GREEN)
            self.box(L, y, 33, 33, GREEN, 16)
            self.text(str(i), y-7, 14, 18, PAPER, True, L, 33, 1)
            self.text(title, y, 14.4, 18, GREEN, True, L+49, W-49)
            self.text(body, y-22, 11.5, 15.7, INK, False, L+49, W-49)
            y -= 69
        return y

    def table(self, block, y):
        rows = [block['headers']] + block['rows']
        widths = block.get('widths') or [W/len(rows[0])]*len(rows[0])
        assert abs(sum(widths)-W) < .1
        cells = []
        for r, row in enumerate(rows):
            cells.append([para(v, 10 if not r else 10.65, 14.3,
                               PAPER if not r else self.colour if not i else INK,
                               not r or (not i and len(v) < 60)) for i, v in enumerate(row)])
        t = Table(cells, colWidths=widths)
        padding = 11 if 5 <= self.number <= 8 and not self.student else 9
        t.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), padding),
            ('BOTTOMPADDING', (0, 0), (-1, -1), padding),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(self.colour)),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F5F8F6'), colors.white]),
            ('LINEBELOW', (0, 1), (-1, -1), .55, colors.HexColor(RULE))]))
        _, h = t.wrap(W, 900)
        if y-h < 50:
            raise ValueError(f'{self.code}: table overflow {y-h}')
        t.drawOn(self.c, L, y-h)
        return y-h

    def field(self, block, y, number, extra):
        label = block['label'].split(' / ', 1)[-1]
        self.box(L, y, 22, 22, LILAC, 5)
        self.text(str(number), y-3, 11, 14, BLUE, True, L, 22, 1)
        y = self.text(label, y-1, 12.7, 16, INK, True, L+31, W-31) - 4
        if block.get('prompt'):
            y = self.text(block['prompt'], y, 10.9, 14.6, TEXT, x=L+31, width=W-31) - 3
        height = block['height'] + extra
        count = max(2, round(height/25))
        for i in range(count):
            self.rule(y-height*(i+1)/count, L+31, W-31, '#95A5AF', .65)
        return y-height

    def source(self, block, y):
        ai = 'Authored simulation' in block['source']
        ink = BLUE if ai else GREEN
        letter, title = block['label'].split('. ', 1)
        self.box(L, y, 32, 32, LILAC if ai else MINT, 8)
        self.text(letter, y-6, 15, 18, ink, True, L, 32, 1)
        x, w = L+46, W-46
        y = self.text(title, y, 14.4, 18, ink, True, x, w) - 4
        y = self.text(block['source'], y, 10, 13, TEXT, False, x, w) - 10
        y = self.text(block['text'], y, 12, 17, INK, False, x, w) - 17
        if self.code == 'S03' and letter == 'A':
            for tag, litres, colour in [('Usual schedule', 20, BLUE), ('New system', 10, GREEN)]:
                self.text(tag, y, 10, 13, INK, True, x, 105)
                self.box(x+109, y-2, 14*litres, 11, colour, 2)
                self.text(f'{litres} L', y, 10.5, 13, INK, True, x+120+14*litres, 52)
                y -= 22
            y -= 7
        self.rule(y)
        return y-6

    def references(self, y):
        for i, ref in enumerate(DATA['evidenceSources'], start=1):
            title = f'[{i}]  {ref["label"]}'
            self.text(title, y, 10.1, 14, GREEN, True)
            w = pdfmetrics.stringWidth(title, 'Bold', 10.1)
            self.rule(y-13, w=w, colour=GREEN, weight=.4)
            self.c.linkURL(ref['url'], (L, y-15, L+w, y), relative=0)
            y -= 17
        return y

    def blocks(self, y, extra):
        index = 0
        for block in self.p['blocks']:
            kind = block['type']
            if kind == 'table':
                y = self.table(block, y)
            elif kind == 'steps':
                y = self.steps(block, y)
            elif kind == 'note':
                y = self.note(block, y)
            elif kind == 'text':
                y = self.text(block['label'], y, 12.6, 16, self.colour, True) - 5
                y = self.text(block['text'], y)
            elif kind == 'field':
                index += 1
                y = self.field(block, y, index, extra)
            elif kind == 'source':
                y = self.source(block, y)
            else:
                raise ValueError(kind)
            y -= 16
        return y+16

    def render(self):
        if self.code == 'T00':
            y = self.cover()
        else:
            y = self.header()
            if 'opening' in self.p:
                self.label('Opening question', y, GREEN)
                y = self.text(self.p['opening'], y-17, 12, 16.5, INK, True) - 18
            fields = sum(b['type'] == 'field' for b in self.p['blocks'])
            extra = 0
            if fields:
                # Measure before drawing and distribute spare space across handwriting lines.
                active, self.c = self.c, canvas.Canvas(None, pagesize=(612, 792))
                count = len(self.boxes)
                bottom = self.blocks(y, 0)
                extra = max(0, (bottom-66)/fields)
                self.c = active
                del self.boxes[count:]
            y = self.blocks(y, extra)
            if 'collect' in self.p:
                y = self.text(self.p['collect'], y-16, 11.1, 15, GREEN, True)
            if self.code == 'T14':
                y = self.references(y-11)
        if y < 50:
            raise ValueError(f'{self.code}: margins at {y}')
        self.footer()
        LOG.append(dict(code=self.code, bottom=y, boxes=self.boxes))


def build(name, pages, publish):
    teacher_only = len(pages) == DATA['teacherPages'] and pages[0]['code'] == 'T00'
    title = 'Teacher guide' if teacher_only else 'Student handouts' if pages[0]['code'] == 'S00' else 'Complete classroom packet'
    c = canvas.Canvas(str(OUT/name), pagesize=(612, 792), pageCompression=1, invariant=1)
    c.setTitle('Evidence to Action / ' + title + ('' if publish else ' / Proof'))
    c.setAuthor('Vizancia Incorporated')
    c.setCreator('Vizancia classroom publishing')
    c.setSubject('Garden investigation / Grades 6–8 / Educator pilot')
    c._doc.Catalog.Lang = PDFString('en-CA')
    c.setViewerPreference('DisplayDocTitle', 'true')
    for p in pages:
        c.bookmarkPage(p['code'])
        c.addOutlineEntry(p['code']+' / '+p['title'], p['code'], 0)
        Page(c, p, teacher_only).render()
        c.showPage()
    c.save()
    return dict(file=name, pages=len(pages), sha256=hashlib.sha256((OUT/name).read_bytes()).hexdigest())


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    PROOFS.mkdir(parents=True, exist_ok=True)
    publish = '--publish' in sys.argv
    split = DATA['teacherPages']
    exports = [('complete', 'studio', DATA['pages']),
               ('teacher-guide', 'teacher-studio', DATA['pages'][:split]),
               ('student-handouts', 'student-studio', DATA['pages'][split:])]
    files = []
    for final, draft, pages in exports:
        name = 'evidence-to-action-' + (final if publish else draft+'-draft') + '.pdf'
        files.append(build(name, pages, publish))
        print(name, len(pages), 'pages')
    manifest = dict(edition=DATA['edition'], publication=DATA['publication'] if publish else 'Local proof',
                    figma='https://www.figma.com/design/'+DATA['figmaFileKey'], files=files)
    (OUT/'studio-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (PROOFS/'studio-layout-log.json').write_text(json.dumps(LOG, indent=2)+'\n')

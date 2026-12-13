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

for face in ('Caslon', 'Caslon-Italic'):
    pdfmetrics.registerFont(TTFont(face, str(ROOT / 'assets/fonts/caslon' / (face + '.ttf'))))

INK, TEXT = '#1F302B', '#47564F'
PINE, CLAY, NAVY = '#224D3D', '#87402C', '#10213F'
BLUE_PAPER = '#EFF3F9'
WORDMARK = str(ROOT / 'assets/vizancia-logo-horizontal-1200.png')
PAPER, RULE, SAGE, LINEN = '#FFFFFF', '#A4B1A5', '#EFF3ED', '#F8F3E9'
PLATE = str(ASSETS / 'pisum-sativum.jpg')
L, W = 46, 520
LOG = []


def para(value, size, lead, colour=INK, bold=False, face=None):
    style = ParagraphStyle('body', fontName=face or ('Bold' if bold else 'Regular'),
                           fontSize=size, leading=lead, textColor=colors.HexColor(colour))
    return Paragraph(escape(value).replace('\n', '<br/>'), style)


def wordmark(c, x, centre_y, size):
    """Align the visible 280px emblem within the 1200 by 360 brand artwork."""
    unit = size / 280
    c.drawImage(WORDMARK, x-40*unit, centre_y-180*unit, 1200*unit, 360*unit, mask='auto')


def garden_plate(c, centre, bottom, height):
    """Place the entire historical plate with its original aspect ratio."""
    width = height * 1559 / 2478
    c.drawImage(PLATE, centre-width/2, bottom, width=width, height=height)


def edition_line(c, centre, baseline, value, ink):
    # Track capitals without inserting spaces into selectable text.
    spacing = 1.6
    width = pdfmetrics.stringWidth(value, 'Bold', 9.5) + (len(value)-1)*spacing
    line = c.beginText(centre-width/2, baseline)
    line.setFont('Bold', 9.5)
    line.setFillColor(colors.HexColor(ink))
    line.setCharSpace(spacing)
    line.textOut(value)
    line.setCharSpace(0)
    c.drawText(line)


class Page:
    def __init__(self, c, p, teacher_only):
        self.c, self.p, self.code = c, p, p['code']
        self.student = self.code.startswith('S')
        self.colour = CLAY if self.student else PINE
        self.number = int(self.code[1:])
        self.teacher_only = teacher_only
        self.boxes = []

    def box(self, x, y, w, h, colour):
        self.c.setFillColor(colors.HexColor(colour))
        self.c.rect(x, y-h, w, h, fill=1, stroke=0)

    def rule(self, y, x=L, w=W, colour=RULE, weight=.65):
        self.box(x, y, w, weight, colour)

    def text(self, value, y, size=11.25, lead=15.5, colour=INK, bold=False,
             x=L, width=W, align=0, footer=False, face=None):
        p = para(value, size, lead, colour, bold, face)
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
            section = ('Starting task' if session == 0 else f'Session {session}') + '    /    ' + section
        elif 5 <= self.number <= 8:
            section = f'Session {self.number-4}    /    ' + section
        self.text(self.code, 755, 12, 16, self.colour, True, width=36)
        self.label(section, 753, self.colour, L+44, 395)
        wordmark(self.c, L+W-63, 747, 20)
        self.rule(728, colour=self.colour)
        y = self.text(self.p['title'], 707, 29, 36, INK, face='Caslon') - 5
        return self.text(self.p['subtitle'], y, 11.7, 16.5, TEXT) - 21

    def footer(self):
        self.rule(44)
        who = 'Student handouts' if self.student else 'Teacher guide'
        self.text('vizancia.com/teachers', 34, 9, 12, NAVY, True, width=120, footer=True)
        self.text('Evidence to Action     /     ' + who, 34, 9, 12, self.colour, x=L+120, width=W-240,
                  align=1, footer=True)
        self.text(f'{self.code}     /     {self.number+1} of 15', 34, 9, 12,
                  self.colour, True, 441, 125, 2, footer=True)

    def cover(self):
        wordmark(self.c, L, 745, 28)
        self.text('GRADES 6-8     /     EDUCATOR PILOT', 751, 9.5, 14, PINE, True, 256, 310, 2)
        self.rule(719, colour=PINE)
        edition_line(self.c, 306, 681, 'TEACHER GUIDE' if self.teacher_only else 'CLASSROOM EDITION',
                     PINE if self.teacher_only else NAVY)
        self.text('Evidence to Action', 657, 51, 65, PINE, align=1, face='Caslon')
        self.text(self.p['subtitle'], 583, 17, 23, INK, align=1, face='Caslon-Italic')
        garden_plate(self.c, 306, 204, 330)
        self.text('Garden pea     /     Pisum sativum     /     O. W. Thomé, 1885', 197, 9, 13,
                  TEXT, align=1)
        self.rule(166, colour=PINE)
        for i, (title, caption) in enumerate([
                ('Preparation', 'Print S00 to S14 on one side. See T03 for the order.'),
                ('First task', 'Allow eight minutes for S00 before discussion.'),
                ('Four lessons', 'Plan 45 minutes for each. See T05 to T08.')]):
            x = L+i*180
            self.text(title, 150, 15, 20, PINE, x=x, width=160, face='Caslon')
            self.text(caption, 123, 10.5, 14, TEXT, x=x, width=156)
        self.text('T00 to T14   /   Teacher guide', 76, 10, 14, PINE, True, width=208)
        sheets = 'Student sheets available separately' if self.teacher_only else 'Student sheets start on page 16'
        self.text('S00 to S14   /   ' + sheets, 76, 10, 14, CLAY, True, L+208, W-208, 2)
        return 62

    def note(self, block, y):
        if block.get('kind') == 'ai':
            tint, ink = BLUE_PAPER, NAVY
        else:
            tint, ink = (LINEN, CLAY) if self.student else (SAGE, PINE)
        size, lead = (10.5, 14) if block.get('bodyStyle') == 'small' else (11.15, 15.4)
        height = 42 + para(block['text'], size, lead).wrap(W-32, 900)[1]
        self.box(L, y, W, height, tint)
        self.rule(y, colour=ink)
        base = self.label(block['label'], y-11, ink, L+15, W-30)
        self.text(block['text'], base-6, size, lead, x=L+15, width=W-32)
        return y-height

    def steps(self, block, y):
        for i, (title, body) in enumerate(block['rows'], 1):
            self.text(f'{i:02}', y, 19, 23, PINE, width=38, face='Caslon-Italic')
            self.text(title, y, 15.5, 19, PINE, x=L+49, width=W-49, face='Caslon')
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
                               self.colour if not r or not i else INK,
                               not r or (not i and len(v) < 60)) for i, v in enumerate(row)])
        t = Table(cells, colWidths=widths)
        padding = 11 if 5 <= self.number <= 8 and not self.student else 9
        t.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), padding),
            ('BOTTOMPADDING', (0, 0), (-1, -1), padding),
            ('LINEABOVE', (0, 0), (-1, 0), .75, colors.HexColor(self.colour)),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(LINEN if self.student else SAGE)),
            ('LINEBELOW', (0, 0), (-1, 0), .6, colors.HexColor(self.colour)),
            ('LINEBELOW', (0, 1), (-1, -1), .55, colors.HexColor(RULE))]))
        _, h = t.wrap(W, 900)
        if y-h < 50:
            raise ValueError(f'{self.code}: table overflow {y-h}')
        t.drawOn(self.c, L, y-h)
        return y-h

    def field(self, block, y, number, extra):
        label = block['label'].split(' / ', 1)[-1]
        self.text(f'{number:02}', y+1, 14, 18, CLAY, width=28, face='Caslon-Italic')
        y = self.text(label, y, 12.5, 16, INK, True, L+31, W-31) - 4
        if block.get('prompt'):
            y = self.text(block['prompt'], y, 10.9, 14.6, TEXT, x=L+31, width=W-31) - 3
        height = block['height'] + extra
        count = max(2, round(height/25))
        for i in range(count):
            self.rule(y-height*(i+1)/count, L+31, W-31, '#96A198', .65)
        return y-height

    def source(self, block, y):
        ai = 'Authored simulation' in block['source']
        ink = NAVY if ai else INK
        letter, title = block['label'].split('. ', 1)
        self.text(letter + '.', y+2, 21, 25, ink, width=36, face='Caslon-Italic')
        x, w = L+46, W-46
        y = self.text(title, y, 14, 18, ink, x=x, width=w, face='Caslon') - 4
        y = self.text(block['source'], y, 10, 13, TEXT, False, x, w) - 10
        y = self.text(block['text'], y, 12, 17, INK, False, x, w) - 17
        if self.code == 'S03' and letter == 'A':
            for tag, litres, colour in [('Usual schedule', 20, NAVY), ('New system', 10, PINE)]:
                self.text(tag, y, 10, 13, INK, True, x, 105)
                self.box(x+109, y-2, 14*litres, 11, colour)
                self.text(f'{litres} L', y, 10.5, 13, INK, True, x+120+14*litres, 52)
                y -= 22
            y -= 7
        self.rule(y)
        return y-6

    def references(self, y):
        for i, ref in enumerate(DATA['evidenceSources'], start=1):
            title = f'[{i}]  {ref["label"]}'
            self.text(title, y, 10.1, 14, PINE, True)
            w = pdfmetrics.stringWidth(title, 'Bold', 10.1)
            self.rule(y-13, w=w, colour=PINE, weight=.4)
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
                y = self.text(block['label'], y, 14, 18, self.colour, face='Caslon') - 5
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
                self.label('Opening question', y, PINE)
                y = self.text(self.p['opening'], y-17, 13, 17.5, INK, face='Caslon-Italic') - 18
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
                y = self.text(self.p['collect'], y-16, 11.1, 15, PINE, True)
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



def build_pamphlet(name, publish):
    """Letter landscape, short-edge duplex. Fold between panels 4|1 and 2|3."""
    c = canvas.Canvas(str(OUT/name), pagesize=(792, 612), pageCompression=1, invariant=1)
    c.setTitle('The school garden / A folded investigation' + ('' if publish else ' / Proof'))
    c.setAuthor('Vizancia Incorporated')
    c.setSubject('Evidence to Action / One-sheet activity for Grades 6-8')
    c._doc.Catalog.Lang = PDFString('en-CA')
    c.setViewerPreference('DisplayDocTitle', 'true')
    left, width = 34, 328

    def text(value, y, size=11.8, lead=16.5, colour=INK, face='Regular', centre=False):
        p = para(value, size, lead, colour, face=face)
        p.style.alignment = int(centre)
        _, h = p.wrap(width, 612)
        if y-h < 20:
            raise ValueError('Pamphlet text overflow: ' + value)
        p.drawOn(c, left, y-h)
        return y-h

    def line(y, ink=RULE):
        c.setLineWidth(.64)
        c.setStrokeColor(colors.HexColor(ink))
        c.line(left, y, left+width, y)

    def writing(y, lines):
        for i in range(lines):
            line(y-25*(i+1))

    def begin(number, section, heading):
        c.saveState()
        c.translate(396 if number in (1, 3) else 0, 0)
        line(553, CLAY)
        if number == 1:
            wordmark(c, left, 573, 21)
            c.setFont('Bold', 9.5)
            c.setFillColor(colors.HexColor(CLAY))
            c.drawRightString(left+width, 569, 'STUDENT ACTIVITY    /    GRADES 6-8')
        else:
            text(f'0{number}     /     ' + section.upper(), 581, 9.6, 13, CLAY, 'Bold')
            text(heading, 533, 25, 32, PINE, 'Caslon')
            line(54)
            text('vizancia.com/teachers     /     Evidence to Action', 43, 9.5, 12, NAVY)

    def side(key, label):
        c.bookmarkPage(key)
        c.addOutlineEntry(label, key)
        c.setStrokeColor(colors.HexColor(RULE))
        c.setLineWidth(.6)
        for edge in (20, 580):
            c.line(396, edge, 396, edge+12)

    side('outside', 'Outside / Fold the cover to the front')
    begin(4, 'Decide', 'A note to the garden club')
    text('Should the school buy the system, run another test, try a timer or wait? Give a reason from the log.', 484)
    text('Dear garden club,', 416, 15, 20, PINE, 'Caslon-Italic')
    writing(392, 7)
    text('What would you measure next, and why?', 187, 12, 17, CLAY, 'Bold')
    writing(163, 3)
    c.restoreState()

    begin(1, '', '')
    text('The school garden', 533, 34, 44, PINE, 'Caslon', True)
    text('Should we let AI water our plants?', 478, 15, 20, CLAY, 'Caslon-Italic', True)
    garden_plate(c, 198, 138, 300)
    text('Garden pea    /    Pisum sativum    /    O. W. Thomé, 1885', 127, 9, 13, TEXT, centre=True)
    line(95, PINE)
    text('Evidence to Action', 81, 15.5, 21, PINE, 'Caslon', True)
    text('A classroom investigation', 54, 10, 14, TEXT, centre=True)
    c.restoreState()
    c.showPage()

    side('inside', 'Inside / Measure the difference and check a claim')
    begin(2, 'Observe', 'Two beds, two days')
    text('Our school wants to save water and keep its plants healthy. The groundskeeper tried a new AI watering system on one of two similar garden beds.', 483)
    text('From the groundskeeper’s log', 398, 15, 20, PINE, 'Caslon-Italic')
    text('Colour one square for each litre of water used.', 366)
    for i, (record, volume) in enumerate([('Usual watering schedule', 20), ('New watering system', 10)]):
        y = 322 - i*77
        text(f'{record}    /    {volume} litres', y, 11.75, 16, INK, 'Bold')
        c.setLineWidth(.75)
        c.setStrokeColor(colors.HexColor(PINE if i else NAVY))
        for k in range(20):
            c.rect(left+k*16.5, y-42, 14, 14, stroke=1, fill=0)
    text('How many litres did the new system save in this test? Show how you worked it out.', 171)
    writing(137, 2)
    c.restoreState()

    begin(3, 'Question', 'Read the claim closely')
    text('A student reads this prepared AI reply about the same two beds.', 483)
    text('“The AI system guarantees a 50% saving in every garden.”', 422, 20, 27, NAVY, 'Caslon-Italic')
    text('Underline the part you can check with the squares. Circle any words that go beyond the test.', 335)
    text('What can you say for certain?', 264, 12, 17, CLAY, 'Bold')
    writing(243, 2)
    text('What did the groundskeeper leave unmeasured?', 161, 12, 17, CLAY, 'Bold')
    writing(143, 2)
    text('Fictional records from S03 and S05', 73, 9, 12, TEXT)
    c.restoreState()
    c.showPage()
    c.save()
    return dict(file=name, pages=2, sha256=hashlib.sha256((OUT/name).read_bytes()).hexdigest())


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
    name = 'school-garden-pamphlet' + ('' if publish else '-draft') + '.pdf'
    pamphlet = build_pamphlet(name, publish)
    print(name, '2 sides / 4 panels')
    manifest = dict(pamphlet=pamphlet, edition=DATA['edition'], publication=DATA['publication'] if publish else 'Local proof',
                    figma='https://www.figma.com/design/'+DATA['figmaFileKey'], files=files)
    (OUT/'studio-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (PROOFS/'studio-layout-log.json').write_text(json.dumps(LOG, indent=2)+'\n')

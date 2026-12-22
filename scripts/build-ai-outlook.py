"""Render the seven-page Learning Hub issue to output/pdf using the repository fonts."""
from html import unescape
from pathlib import Path
import re

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/pdf"
OUTPUT.mkdir(parents=True, exist_ok=True)
H, W = 792, 612
NAVY, BLUE, TEAL = "#10213F", "#1D54CA", "#006E68"
LIGHT, SKY, LINE = "#EEF4FF", "#9BDDEB", "#CEDBEC"
INK, DIM, WHITE = "#2B415E", "#506682", "#FFFFFF"
BASE = "https://vizancia.com/resources/"
PAGES = ["ai-adoption-canada", "claude-openai-judgment", "ai-predictions-2027",
         "typing-coding-ai-literacy", "learn-ai-without-the-answer"]
for font, weight in [("Inter", "Regular"), ("InterB", "Bold")]:
    path = ROOT / "scripts/pdf_assets/inter" / f"Inter-{weight}.ttf"
    pdfmetrics.registerFont(TTFont(font, str(path)))
pdfmetrics.registerFontFamily("Inter", normal="Inter", bold="InterB")


def document(filename, title):
    global c
    c = Canvas(str(OUTPUT / filename), pagesize=(W, H), invariant=True, lang="en-CA")
    c.setTitle(title)
    c.setAuthor("Vizancia Incorporated")


def rect(x, y, w, h, colour):
    c.setFillColor(HexColor(colour))
    c.rect(x, H-y-h, w, h, fill=1, stroke=0)


def rule(y, x=44, end=568, colour=LINE):
    rect(x, y, end-x, .75, colour)


def label(x, y, string, size=11, colour=NAVY, weight="InterB", right=False):
    c.setFillColor(HexColor(colour))
    c.setFont(weight, size)
    width = pdfmetrics.stringWidth(string, weight, size)
    assert width <= (x if right else W-x)-23, (string, width)
    (c.drawRightString if right else c.drawString)(x, H-y, string)
    return width


def para(x, top, width, string, size=11.5, leading=16, colour=INK, limit=None):
    style = ParagraphStyle("Body", fontName="Inter", textColor=HexColor(colour),
                           fontSize=size, leading=leading, splitLongWords=False)
    p = Paragraph(string, style)
    _, height = p.wrap(width, H)
    bottom = top + height
    assert bottom <= (limit or 750), (string, bottom, limit)
    p.drawOn(c, x, H-bottom)
    return bottom


def link(x, y, string, url, size=9, colour=BLUE):
    width = label(x, y, string, size, colour)
    rect(x, y+2, width, .48, colour)
    c.linkURL(url, (x, H-y-3, x+width, H-y+size+1), relative=0, thickness=0)


def badge(dark=False):
    c.drawImage(str(ROOT / "assets/apple-touch-icon.png"), 44, H-51, 25, 25, mask="auto")
    label(77, 44, "Vizancia", 15, WHITE if dark else NAVY)


def page(num, section, headline, standfirst):
    badge()
    c.bookmarkPage(f"section{num}")
    c.addOutlineEntry(section, f"section{num}")
    label(568, 43, section.upper(), 9, BLUE, right=True)
    rule(63)
    for i, line in enumerate(headline.split("|")):
        label(44, 103+i*31, line, 26)
    para(44, 149, 521, standfirst, 12, 17, DIM, 203)
    rule(752)
    label(44, 771, "VIZANCIA   /   AI LITERACY OUTLOOK     2027", 8.5, DIM)
    label(568, 771, f"22 DEC 2026      /      {num:02d}", 8.5, DIM, right=True)


def box(y, title, body, height=92):
    rect(44, y, 524, height, LIGHT)
    rect(44, y, 3, height, BLUE)
    label(60, y+22, title, 11, BLUE)
    para(60, y+31, 492, body, 11, 15, INK, y+height-6)


def article_sources(index):
    slug = PAGES[index]
    html = (ROOT / "resources" / (slug+".html")).read_text()
    urls = re.findall(r'<li id="source-\d+"><a href="([^"]+)"', html)
    return [unescape(url) for url in urls]


def sources(index, labels):
    slug = PAGES[index]
    urls = article_sources(index)
    assert len(urls) >= len(labels)
    rule(678)
    label(44, 696, "SOURCES", 8.5, DIM)
    link(440, 696, "Read the article online", BASE+slug+".html", 9.2)
    for row, text in enumerate(labels):
        link(44, 711+row*15, f"[{row+1}]  {text}", urls[row], 8.8)
    c.showPage()


def cover():
    rect(0, 0, W, 353, NAVY)
    # Concentric arcs use the two colours on the Vizancia app mark.
    for radius, colour in [(87, SKY), (108, "#3C75EE"), (129, "#284C84"), (150, "#203E72")]:
        c.setLineWidth(8 if radius == 87 else 2)
        c.setStrokeColor(HexColor(colour))
        c.circle(576, H-225, radius, stroke=1)
    rect(0, 353, W, 32, WHITE)
    badge(True)
    label(568, 43, "RESEARCH BRIEFING     /     DECEMBER 2026", 9, SKY, right=True)
    label(44, 121, "AI literacy", 45, WHITE)
    label(44, 173, "outlook 2027", 45, SKY)
    para(46, 213, 365, "What can a learner still do after closing the AI tool?", 20, 26, WHITE, 280)
    label(46, 321, "FIVE BRIEFS     /     ONE CLASSROOM EXERCISE", 9, SKY)
    label(44, 393, "Our recommendation", 17)
    para(44, 407, 521, "Give learners two chances to show their work. First, ask them to explain a choice made with assistance. Then change one fact and let them try alone. Compare the reasoning in the two answers before deciding where a learner needs help.", 12, 17, INK, 468)
    rows = [
        ("02", "Adoption", "What a Canadian workplace survey can tell us"),
        ("03", "Decision-making", "What Anthropic and OpenAI learned about oversight"),
        ("04", "2027 outlook", "Three benchmarks for interpreting future data"),
        ("05", "Education history", "A typist, a programmer and the problem of checking"),
        ("06", "Learning science", "Why a good assignment can be a weak signal"),
        ("07", "Practice sheet", "What does a workplace survey actually measure?"),
    ]
    for i, (num, name, desc) in enumerate(rows):
        y = 492 + 32*i
        rule(y-19)
        label(44, y, num, 10.2, BLUE)
        label(79, y, name, 10.2)
        label(207, y, desc, 10, INK, "Inter")
        c.linkRect("", "section"+str(i+2), (44, H-y-8, 568, H-y+15), thickness=0)
    rule(665)
    para(44, 684, 510, "Vizancia Incorporated  /  December 22, 2026. AI assisted with research and drafting. Human editorial review is pending. This edition replaces our earlier predictions with published benchmarks. The teaching recommendations are our own.", 9.3, 13, DIM)
    link(44, 747, "Visit the Learning Hub", BASE+"#research", 10)
    link(451, 747, "Editorial policy", "https://vizancia.com/editorial-policy.html", 10)
    c.showPage()


def adoption():
    page(2, "01    /    Adoption in Canada", "Annual use tells us little about|how often people rely on AI",
         "In March 2026, 35.9% of workers in the Canadian survey reported using generative AI at work in the prior year. Decisions about staff training require more detail about the frequency, purpose and quality of that use. [1]")
    label(44, 222, "Use of generative AI at work", 15.5)
    para(44, 232, 512, "Workers aged 15 to 69 in Canada’s provinces. The survey asked about the respondent’s primary job or business over the preceding 12 months. Selected sectors and the overall estimate. [1]", 10, 14, DIM)
    for i, (name, value) in enumerate([("Professional, scientific and technical services", 65.6),
                                      ("Educational services", 53.0), ("All industries", 35.9),
                                      ("Accommodation and food services", 16.3)]):
        y = 290+i*32
        label(44, y, name, 9.4, INK)
        rect(274, y-10, 246, 11, LIGHT)
        rect(274, y-10, 2.46*value, 11, TEAL if i == 1 else BLUE)
        label(568, y, f"{value:.1f}%", 10.5, right=True)
    for pc in (0, 25, 50, 75, 100):
        label(273+2.46*pc-3, 411, str(pc)+"%", 8.5, DIM, "Inter")
    rule(429)
    label(44, 456, "Who is in the 53%?", 13.5)
    para(44, 466, 241, "The survey classifies workers by industry. Educational services include a range of occupations. Both occasional and frequent use count. The 53.0% figure cannot establish daily use by teachers. [1]", 10.7, 15.2, limit=577)
    label(314, 456, "Who checks another source?", 13.5)
    para(314, 466, 254, "In a 2026 Canadian panel of 2,000 adult internet users, CIRA asked 907 past-year generative AI users about verification. Of these, 49% said they often or always checked another source. This includes the 19% who said always. [2]", 10.7, 15.2, limit=577)
    box(581, "Put the finding to work", "Ask which staff members use AI for which tasks. Then ask them to verify one claim against the original record. A survey can describe a reported habit. Observing a source check gives you a separate way to assess that skill.", 84)
    sources(0, ["Statistics Canada, Labour Force Survey supplement, March 2026. Released July 30, 2026.",
                "The Strategic Counsel for CIRA, Trends in Internet Use and Attitudes, April 2026, PDF pp. 4, 68, 84."])


def judgement():
    page(3, "02    /    Decisions and oversight", "An AI assistant can shape a decision|before it makes a recommendation",
         "Two lab studies point to questions a reviewer can ask before relying on an AI-assisted analysis. Who chose the measure? Can the person in charge explain that choice later?")
    for x, org, value, statement, context in [
            (44, "ANTHROPIC   /   INFLUENCE", "86%",
             "of analytical choices aligned with the preference assigned to Claude Code. [1]",
             "Of 61 participants, 50 used the tool for a simulated farm study. The researchers randomly steered the assistant on four choices. Agreement on the outcome measure alone reached 92%."),
            (315, "OPENAI   /   COMPREHENSION", "45%",
             "of attempted questions about recent agent decisions were answered correctly. [2]",
             "Across 540 questions, 94 OpenAI researchers attempted 266 after skips, uncertainty and confusion were excluded. A later answer depends partly on memory.")]:
        rect(x, 210, 253, 226, LIGHT)
        label(x+14, 235, org, 9.2, BLUE)
        label(x+13, 279, value, 34)
        para(x+14, 292, 224, "<b>"+statement+"</b>", 10.5, 14, INK, 340)
        para(x+14, 343, 224, context, 10.1, 13.8, DIM, 433)
    para(44, 451, 523, "<b>Limit.</b> Anthropic deliberately steered the tool. OpenAI sampled its own researchers. The percentages measure different outcomes, so they cannot rank the two systems.", 10.8, 15, INK, 492)
    label(44, 515, "Which measure fits the decision?", 15)
    para(44, 527, 518, "Anthropic’s analysts could assess crop output per hectare or per unit of operating cost. The first measure describes land productivity. The second relates output to spending. A reviewer needs to know which objective the cooperative values before endorsing a recommendation. [1]", 11.2, 15.3, limit=580)
    box(593, "Ask for a decision note", "Before seeing a suggestion, write down the goal. After seeing it, record the measure, the alternative and one fact that would reverse the decision.", 72)
    sources(1, ["Anthropic, How AI agents shape experts’ judgment calls, October 27, 2026.",
                "OpenAI, Staying in the loop, December 18, 2026."])


def outlook():
    page(4, "03    /    2027 outlook", "Three benchmarks for assessing|AI adoption in 2027",
         "The surveys below describe intentions, perceptions and reported uses. Each answers a distinct question. Compare a future result with its own baseline only after checking the population, period and wording.")
    for i, (region, base, measure, text) in enumerate([
            ("CANADA   /   BUSINESSES   [1]", "25.2%", "Planned use over the next year",
             "In the third quarter of 2026, 25.2% of businesses intended to use AI in production or service delivery within a year. The corresponding figure in 2025 was 14.5%. A future survey of actual use would answer a different question. Separate estimates cannot show whether individual businesses followed through."),
            ("UK   /   UNDERGRADUATES   [2]", "48%", "Perceived career preparation",
             "HEPI surveyed 1,054 full-time students in December 2025 through Savanta. Of those answering the relevant question, 48% agreed that teaching staff helped them build AI skills for work. The calculation excludes unsure and inapplicable answers. Assess practical skills separately."),
            ("EU   /   ENTERPRISES USING AI   [3]", "41.2% and 40.0%", "Business functions using AI",
             "In 2026, 41.2% of AI users reported marketing or sales uses. The share for administration or management was 40.0%. Enterprises could name several uses. Eurostat covers selected sectors and enterprises with at least ten people employed. These shares do not measure spending or time saved.")]):
        y = 210+122*i
        rule(y)
        label(44, y+21, region, 9, BLUE)
        label(44, y+47, base, 14)
        label(218, y+47, measure, 14, TEAL)
        para(44, y+56, 520, text, 10.6, 14.3, INK, y+120)
    box(583, "How to use the next release", "Check the exact question and who answered it. Record any change in coverage or definitions. If the measure has changed, present the results separately. This edition withdraws the earlier predictions because these sources do not establish future outcomes.", 86)
    sources(2, ["Statistics Canada, Analysis on planned use of AI by businesses, Q3 2026, Table 1.",
                "HEPI, Student Generative AI Survey 2026, Figure 21. Fieldwork in December 2025.",
                "Eurostat, Use of artificial intelligence in enterprises, 2026 data, Figure 5."])


def history():
    page(5, "04    /    Education history", "How typing and programming courses|taught students to check their work",
         "A perfect copy can contain a bad instruction. A working program can fail on a second input. Both lessons are useful when a fluent AI summary changes a fact.")
    rect(73, 232, 1.5, 267, LINE)
    for i, (when, title, detail) in enumerate([
            ("1959", "A proofreading lesson in Georgia",
             "A Georgia teaching guide gives a striking example. A booklet contains only 64 pages, yet a reader is directed to page 96. A second reader can confirm that the instruction was copied accurately. Checking the booklet itself exposes the error. [1]"),
            ("1967", "A programming assignment at Dartmouth",
             "The BASIC assignment PIE asks students to approximate pi. One exercise follows a sequence of polygons with 6, 12 and 24 sides. Students submit a program listing, an example run and the result of a test. Each item gives the instructor different evidence. [2]"),
            ("Today", "A two-person check for AI writing",
             "Our adaptation starts with the source. Ask one reader to trace a summary to a particular passage. Ask a second reader to check what the passage establishes. For a calculation, predict the effect of a changed input before running it again.")]):
        y = 216 + i*118
        rect(44, y, 61, 29, BLUE if i<2 else TEAL)
        label(55, y+19, when, 11, WHITE)
        label(122, y+18, title, 14)
        para(122, y+29, 446, detail, 11.1, 15.4, INK, y+111)
    box(565, "What these examples establish", "The original documents describe teaching practices in two settings. They do not measure how well the practices transfer to AI literacy. To evaluate a lesson, ask learners to apply the same check to a new source and explain their reasoning without the original example.", 100)
    sources(3, ["Georgia Division of Vocational Education Service, typewriting guide, 1959, Proofreading, section II.",
                "Kemeny and Kurtz, The Dartmouth Time-Sharing Computing System, June 1967, Appendix III, PDF p. 58."])


def learning():
    page(6, "05    /    Learning science", "Strong practice scores can hide|a weak independent result",
         "In a Turkish high school in autumn 2023, nearly 1,000 students in grades 9 to 11 took part in a math experiment. The randomised study tested students without assistance in the same session. [1]")
    label(44, 226, "Average performance relative to the group without AI", 14)
    rect(44, 245, 524, 35, NAVY)
    for x, head in [(55, "Tool during practice"), (252, "Practice"), (370, "Later exam without AI")]:
        label(x, 267, head, 10.1, WHITE)
    for i, (tool, practice, exam) in enumerate([("Standard AI chat", "48% higher", "17% lower"),
                                                ("Tutor with teacher input", "127% higher", "No significant difference")]):
        y = 280+43*i
        if i == 0:
            rect(44, y, 524, 43, LIGHT)
        label(55, y+26, tool, 10.7)
        label(252, y+26, practice, 10.7, TEAL)
        label(370, y+26, exam, 10.7, INK)
    rule(366)
    para(44, 378, 524, "Bastani et al., Table 1. The 17% relative exam gap was 5.4 percentage points. Each column uses its own comparison group mean. Subtracting columns cannot tell us how far any student fell. [1]", 9.8, 13.7, DIM, 422)
    label(44, 453, "Separate the work from what the learner can explain", 14)
    para(44, 464, 521, "The tutor used guidance and solutions prepared by teachers. Its practice advantage did not translate into a clear exam gain. This study addresses two tools in one school. It cannot tell us what students retained months later. [1]", 11.2, 15.4, limit=519)
    para(44, 522, 521, "In a study of 1,053 first-year students, researchers estimated a 0.86-point advantage for ChatGPT alone on a five-point marketing task scale. The estimate fell after accounting for features of the text. The study evaluated the submission. [2]", 11.2, 15.4, limit=585)
    box(580, "Assess the same skill independently", "Alternate a worked example with independent practice. Later, change the setting and ask for an explanation without the example. Page 7 provides a task using published data. [3]", 86)
    sources(4, ["Bastani et al., Generative AI without guardrails can harm learning, PNAS, 2025, Table 1.",
                "Asirvatham et al., Training novices to think, or giving them LLMs? August 2026, PDF pp. 4, 8 and 12.",
                "US Institute of Education Sciences, practice guide on organising instruction, recommendations 1 and 2."])


def worksheet():
    page(7, "06    /    Classroom exercise", "Can a workplace survey tell us|how often teachers use AI?",
         "Use the published figures below to check a claim about schools. The data cover workers aged 15 to 69 in Canada’s provinces. The March 2026 survey asked about generative AI use in each person’s primary job or business over the prior year. [1]")
    rect(44, 214, 524, 35, NAVY)
    label(57, 236, "Industry group", 11, WHITE)
    label(548, 236, "Workers reporting use", 11, WHITE, right=True)
    for i, (name, value) in enumerate([("All industries", "35.9%"), ("Educational services", "53.0%")]):
        y = 274+37*i
        label(57, y, name, 11.5)
        label(548, y, value, 11.5, TEAL, right=True)
        rule(y+12)
    link(44, 348, "[1] Statistics Canada, July 30, 2026. See the industry breakdown and note to readers.",
         article_sources(0)[0], 9.2)
    for i, prompt in enumerate(["1. Who is counted in the second row? What time period does it cover?",
                                "2. How many percentage points separate the two estimates?",
                                "3. Which two additional details would you need to describe daily use by teachers?"]):
        label(44, 389+68*i, prompt, 11)
        rule(429+i*68)
    label(44, 599, "Fold this section under until you finish", 9.5, BLUE)
    rule(609, colour=BLUE)
    para(44, 621, 521, "<b>Answer key.</b> The second row covers workers in educational services across occupations. It counts use at any point in the prior 12 months. The difference is 17.1 percentage points (53.0 minus 35.9). To measure daily use by teachers, we need occupation and frequency. Both estimates include education workers, so the difference is not a comparison with all other industries.", 11, 15.3, limit=710)
    link(44, 727, "Open the full Canadian adoption article", BASE + PAGES[0] + ".html", 10)
    c.showPage()


if __name__ == "__main__":
    document("ai-literacy-outlook-2027.pdf", "AI literacy outlook 2027")
    for draw in [cover, adoption, judgement, outlook, history, learning, worksheet]:
        draw()
    c.save()

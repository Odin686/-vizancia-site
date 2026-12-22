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


def sources(index, labels):
    slug = PAGES[index]
    html = (ROOT / "resources" / (slug+".html")).read_text()
    urls = re.findall(r'<li id="source-\d+"><a href="([^"]+)"', html)
    assert len(urls) >= len(labels)
    rule(678)
    label(44, 696, "SOURCES", 8.5, DIM)
    link(440, 696, "Read the article online", BASE+slug+".html", 9.2)
    for row, text in enumerate(labels):
        link(44, 711+row*15, f"[{row+1}]  {text}", unescape(urls[row]), 8.8)
    c.showPage()


def cover():
    rect(0, 0, W, 353, NAVY)
    # Concentric arcs use the two colours on the Vizancia app mark.
    for radius, colour in [(87, SKY), (108, "#3C75EE"), (129, "#284C84"), (150, "#203E72")]:
        c.setLineWidth(8 if radius == 87 else 2)
        c.setStrokeColor(HexColor(colour))
        c.circle(576, H-225, radius, stroke=1)
    rect(0, 353, W, 24, WHITE)
    badge(True)
    label(568, 43, "RESEARCH BRIEFING     /     DECEMBER 2026", 9, SKY, right=True)
    label(44, 121, "AI literacy", 45, WHITE)
    label(44, 173, "outlook 2027", 45, SKY)
    para(46, 213, 365, "What can a learner still do after closing the AI tool?", 20, 26, WHITE, 280)
    label(46, 321, "FIVE BRIEFS     /     ONE CLASSROOM EXERCISE", 9, SKY)
    label(44, 393, "Our recommendation", 17)
    para(44, 407, 521, "Give learners two chances to show their work. First, ask them to explain a choice made with assistance. Then change one fact and let them try alone. The second answer reveals which parts of the first they understood.", 12, 17, INK, 468)
    rows = [
        ("02", "Adoption", "What a Canadian workplace survey can tell us"),
        ("03", "Decision-making", "What Anthropic and OpenAI learned about oversight"),
        ("04", "2027 forecasts", "Three predictions with a date and a test"),
        ("05", "Education history", "A typist, a programmer and the problem of checking"),
        ("06", "Learning science", "Why a good assignment can be a weak signal"),
        ("07", "Practice sheet", "Which route should the class take?"),
    ]
    for i, (num, name, desc) in enumerate(rows):
        y = 492 + 32*i
        rule(y-19)
        label(44, y, num, 10.2, BLUE)
        label(79, y, name, 10.2)
        label(207, y, desc, 10, INK, "Inter")
        c.linkRect("", "section"+str(i+2), (44, H-y-8, 568, H-y+15), thickness=0)
    rule(665)
    para(44, 684, 510, "Vizancia Incorporated  /  December 22, 2026. AI assisted with research and drafting. Human editorial review is pending. Forecasts are Vizancia judgments. The linked sources report the underlying data.", 9.3, 13, DIM)
    link(44, 747, "Visit the Learning Hub", BASE+"#research", 10)
    link(451, 747, "Editorial policy", "https://vizancia.com/editorial-policy.html", 10)
    c.showPage()


def adoption():
    page(2, "01    /    Adoption in Canada", "The same survey can describe a|daily user and a one-time visitor",
         "A year of use fits into one survey answer. Before buying training or writing a school policy, ask which task people tried, how often they tried it and how they checked it.")
    label(44, 222, "Use of generative AI at work", 15.5)
    para(44, 232, 512, "Share of workers aged 15 to 69 in Canada’s provinces reporting use in their main job or business in the prior 12 months, March 2026. Selected sectors and overall estimate. [1]", 10, 14, DIM)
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
    label(44, 456, "Why the headline matters", 13.5)
    para(44, 466, 241, "An educational services employee can be a teacher or a payroll specialist. A person who tried a writing tool once counts alongside someone using it daily. The 53.0% figure cannot establish daily use by teachers.", 10.7, 15.2, limit=577)
    label(314, 456, "Who checks another source?", 13.5)
    para(314, 466, 254, "Among 907 past-year generative AI users in CIRA’s 2026 panel of 2,000 adult Canadian internet users, 49% said often or always. Only 19% said always. These self-reports come from a different population and do not measure accuracy. [2]", 10.7, 15.2, limit=577)
    box(581, "Put the finding to work", "Give a learner the headline “Half of teachers use AI every day.” Ask them to fix the occupation and the time period. Then ask what new survey question could support the original headline.", 84)
    sources(0, ["Statistics Canada, Labour Force Survey supplement, March 2026. Released July 30, 2026.",
                "CIRA, Internet Trends 2026, survey method and verification question, pp. 4 and 84."])


def judgement():
    page(3, "02    /    Decisions and oversight", "An AI assistant can shape a decision|before it makes a recommendation",
         "A recommendation depends on dozens of smaller choices. Two lab reports suggest practical questions for a reviewer. Who chose the measure? Can the person in charge explain that choice later?")
    for x, org, value, statement, context in [
            (44, "ANTHROPIC   /   INFLUENCE", "86%",
             "of analytical choices aligned with the preference assigned to Claude Code. [1]",
             "Fifty analysts used the tool on fictional farm data. Researchers varied the assistant’s preference across four decisions. On the outcome measure alone, agreement reached 92%."),
            (315, "OPENAI   /   RECALL", "45%",
             "of attempted questions about recent agent decisions were answered correctly. [2]",
             "Across 540 questions, 94 OpenAI researchers attempted 266 after skips, uncertainty and confusion were excluded. A later answer depends partly on memory.")]:
        rect(x, 210, 253, 226, LIGHT)
        label(x+14, 235, org, 9.2, BLUE)
        label(x+13, 279, value, 34)
        para(x+14, 292, 224, "<b>"+statement+"</b>", 10.5, 14, INK, 340)
        para(x+14, 343, 224, context, 10.1, 13.8, DIM, 433)
    para(44, 451, 523, "<b>Limit.</b> Anthropic deliberately steered the tool. OpenAI sampled its own researchers. The percentages measure different outcomes, so they cannot rank the two systems.", 10.8, 15, INK, 492)
    label(44, 515, "Give a student one grant to award", 15)
    para(44, 527, 518, "In a fictional school, Art recruited 40 students and 10 returned. Robotics recruited 20 and 15 returned. Give the grant to Art for reach. Choose Robotics for return rate, 75% against 25%. A perfectly accurate count can answer the wrong question.", 11.2, 15.3, limit=580)
    box(593, "Ask for a decision note", "Before seeing a suggestion, write down the goal. After seeing it, record the measure, the alternative and one fact that would reverse the decision.", 72)
    sources(1, ["Anthropic, How AI agents shape experts’ judgment calls, October 27, 2026.",
                "OpenAI, Staying in the loop, December 18, 2026."])


def outlook():
    page(4, "03    /    2027 outlook", "Three predictions we can put|to a test in 2027",
         "These are Vizancia judgments as of December 22, 2026. Each threshold is a prediction we chose. The research organisations supply the benchmarks. The populations differ across rows.")
    for i, (region, base, forecast, text) in enumerate([
            ("CANADA   /   BUSINESSES   [1]", "25.2% planned", "Above 25.2% actual use",
             "Q3 2026 plans cover AI use to make goods or deliver services over the next year. We expect Q2 2027 past-year use to exceed that share as familiar software adds AI. Costs could slow uptake. These windows differ and the survey does not follow individual firms."),
            ("UK   /   UNDERGRADUATES   [2]", "48% agreed", "At least 55% agree",
             "HEPI’s 2026 survey of 1,054 full-time UK undergraduates asked if staff helped develop career AI skills. We expect more visible practice in assessed work. Score with the same 2027 question, excluding unsure and inapplicable responses. This measures perceptions."),
            ("EU   /   ENTERPRISES USING AI   [3]", "40.0% vs 41.2%", "Administration takes the lead",
             "In 2026, administration or management trailed marketing or sales by 1.2 points. Shared tasks like writing minutes could close the gap. A tie in 2027 misses. Eurostat covers selected sectors with at least ten people employed. Respondents can choose both uses.")]):
        y = 210+122*i
        rule(y)
        label(44, y+21, region, 9, BLUE)
        label(44, y+47, base, 14)
        label(247, y+47, forecast, 14, TEAL)
        para(44, y+56, 520, text, 10.6, 14.3, INK, y+120)
    box(583, "How to score on December 31, 2027", "Use the first comparable release available by the deadline. Call a miss when the result falls short. Mark a forecast untested if the result is unavailable or the question, population or definition has changed materially.", 86)
    sources(2, ["Statistics Canada, Analysis on planned use of AI by businesses, Q3 2026, Table 1.",
                "HEPI, Student Generative AI Survey 2026, Figure 21. Fieldwork in December 2025.",
                "Eurostat, Use of artificial intelligence in enterprises, 2026 data, Figure 5."])


def history():
    page(5, "04    /    Education history", "The best drill starts with a result|that looks right",
         "A perfect copy can contain a bad instruction. A working program can fail on a second input. Both lessons are useful when a fluent AI summary changes a fact.")
    rect(73, 232, 1.5, 267, LINE)
    for i, (when, title, detail) in enumerate([
            ("1959", "A proofreading lesson in Georgia",
             "A typewriting manual asks teachers to look for contradictions. A letter sends the reader to page 96 of a 64-page booklet. Even a flawless copy should be queried. A partner can check the wording, but someone also has to inspect the booklet. [1]"),
            ("1967", "A programming assignment at Dartmouth",
             "A BASIC assignment uses polygons inside a circle to approximate pi. Students move from 6 to 12 to 24 sides and use a test routine. A familiar-looking printout is only the first check. Double the side count. How does each side change? [2]"),
            ("Today", "A two-person check for AI writing",
             "Our adaptation begins with the original notice. One reader marks every added commitment in the summary. The other changes one detail in the source. Predict the exact edit the summary needs and look for changes that have no justification.")]):
        y = 216 + i*118
        rect(44, y, 61, 29, BLUE if i<2 else TEAL)
        label(55, y+19, when, 11, WHITE)
        label(122, y+18, title, 14)
        para(122, y+29, 446, detail, 11.1, 15.4, INK, y+111)
    box(565, "Try it with the owl walk", "A fictional notice says the walk starts this Friday at 7 p.m. at the east gate if the trail is dry. A summary promises a walk every Friday, rain or shine. Restore the single date and the weather condition. If the organiser later moves the meeting to the west gate, only the location should change.", 100)
    sources(3, ["Georgia Department of Education, A Guide for the Improvement of Typewriting Instruction, 1959.",
                "Dartmouth College, computing report, 1967, Appendix III, BASIC assignments."])


def learning():
    page(6, "05    /    Learning science", "Strong practice scores can hide|a weak independent result",
         "In a Turkish high school in autumn 2023, nearly 1,000 students in grades 9 to 11 took part in a math experiment. Classes were randomly assigned to different ways of practising. [1]")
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
    para(44, 464, 521, "The tutor used teacher-supplied hints and solutions. Its practice advantage did not translate into a clear exam gain. This experiment concerned two tools in one school and one subject. It cannot settle the effects of all AI tutoring.", 11.2, 15.4, limit=519)
    para(44, 522, 521, "A separate OpenAI and Bocconi study of 1,053 first-year students found an estimated 0.86-point advantage for ChatGPT alone on a five-point marketing task measure. That finding describes the submission. Independent learning needs its own test. [2]", 11.2, 15.4, limit=585)
    box(580, "Try a second problem a week later", "Alternate a worked example with independent practice. Later, change the setting and ask for an explanation without the example. The next page gives a ready-to-use task. [3]", 86)
    sources(4, ["Bastani et al., Generative AI without guardrails can harm learning, PNAS, 2025, Table 1.",
                "OpenAI and Bocconi researchers, university marketing experiment, 2026, pp. 2-3.",
                "US Institute of Education Sciences, practice guide on organising instruction, recommendations 1 and 2."])


def worksheet():
    page(7, "06    /    Classroom exercise", "Which route should the class take?|A ten-minute check on AI advice",
         "Use a pencil and the fictional timetable below. The class has to reach the museum by 9:20 a.m. The teacher also wants the shortest journey among routes that arrive on time.")
    rect(44, 214, 524, 35, NAVY)
    for x, name in [(57, "Bus"), (185, "Leaves school"), (364, "Arrives at museum")]:
        label(x, 236, name, 11, WHITE)
    for i, row in enumerate([("A", "8:50 a.m.", "9:15 a.m."), ("B", "9:05 a.m.", "9:25 a.m.")]):
        y = 274+37*i
        for x, item in zip([57, 185, 364], row):
            label(x, y, item, 11.5)
        rule(y+12)
    box(341, "A simulated AI recommendation", "“Choose bus B. It takes just 20 minutes, so the class will get there in time.”", 60)
    for i, prompt in enumerate(["1. Which part of that advice is accurate? Show how you checked it.",
                                "2. Which route meets the teacher’s rule? Explain the decision in one sentence.",
                                "3. The museum moves the deadline to 9:30 a.m. Which route wins now? Why?"]):
        label(44, 431+61*i, prompt, 11.4)
        rule(467+i*61)
    label(44, 619, "Fold this section under until you finish", 9.5, BLUE)
    rule(630, colour=BLUE)
    para(44, 642, 521, "<b>Answer key.</b> B takes 20 minutes, five fewer than A. For a 9:20 deadline, only A arrives on time. When the deadline moves to 9:30, both qualify and B is faster. Award one point for each explanation that names the relevant time or rule.", 11.2, 15.3, limit=697)
    link(44, 726, "Get the free four-lesson Evidence to Action classroom packet", "https://vizancia.com/teachers/", 10)
    c.showPage()


if __name__ == "__main__":
    document("ai-literacy-outlook-2027.pdf", "AI literacy outlook 2027")
    for draw in [cover, adoption, judgement, outlook, history, learning, worksheet]:
        draw()
    c.save()

#!/usr/bin/env python3
"""Build the MYP personal-project deck.

The file is a widescreen PowerPoint. Google Slides opens it with
File → Import slides, or by uploading it to Drive and choosing Google Slides.
"""

from __future__ import annotations

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

# The site is black and white. Gold is only for pitch, scores, and labels.
BLACK = RGBColor(0x00, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY = RGBColor(0xE4, 0xE4, 0xE4)
MUTED = RGBColor(0xA8, 0xA8, 0xA8)
GOLD = RGBColor(0xE8, 0xB9, 0x3A)
LINE = RGBColor(0xFF, 0xFF, 0xFF)

W = 13.333333
H = 7.5
FONT = "Arial"
TOTAL = 16


def _anchor(name: str) -> str:
    return {"top": "t", "middle": "ctr", "bottom": "b"}[name]


def style_run(run, size: float, bold: bool, color: RGBColor, spacing: int | None = None) -> None:
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = False
    run.font.color.rgb = color
    r_pr = run._r.get_or_add_rPr()
    if spacing is not None:
        r_pr.set("spc", str(spacing))
    for tag in ("latin", "ea", "cs"):
        el = r_pr.find(qn(f"a:{tag}"))
        if el is None:
            el = etree.SubElement(r_pr, qn(f"a:{tag}"))
        el.set("typeface", FONT)


def write(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    paragraphs: list[dict],
    align: str = "left",
    anchor: str = "top",
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    body_pr = tf._txBody.bodyPr
    body_pr.set("anchor", _anchor(anchor))
    alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alignment
        p.line_spacing = para.get("leading", 1.0)
        if "before" in para:
            p.space_before = Pt(para["before"])
        if "after" in para:
            p.space_after = Pt(para["after"])
        for text, size, bold, color, *rest in para["runs"]:
            run = p.add_run()
            run.text = text
            style_run(run, size, bold, color, rest[0] if rest else None)
    return box


def text(slide, x, y, w, h, value, size, bold, color, align="left", anchor="top", leading=1.0, spacing=None):
    return write(
        slide,
        x,
        y,
        w,
        h,
        [{"runs": [(value, size, bold, color, spacing)] if spacing else [(value, size, bold, color)], "leading": leading}],
        align=align,
        anchor=anchor,
    )


def rect(slide, x, y, w, h, fill, line=None, sw=1.25):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(sw)
    return shape


def notes(slide, value: str) -> None:
    slide.notes_slide.notes_text_frame.text = value.strip()


def blank(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background
    background.fill.solid()
    background.fill.fore_color.rgb = BLACK
    rect(slide, 0, 0, W, H, BLACK)
    rect(slide, 0, 0, W, 0.045, GOLD)
    return slide


def kicker(slide, label: str) -> None:
    text(slide, 0.62, 0.22, 10, 0.28, label, 12, True, GOLD, spacing=180)


def title(slide, value: str) -> None:
    text(slide, 0.62, 0.5, 12.1, 0.62, value, 30, True, WHITE, leading=0.95)


def footer(slide, num: int) -> None:
    text(slide, 0.62, 7.1, 7.2, 0.26, "GRAPH SONIFICATION", 11, True, GOLD, anchor="middle", spacing=120)
    text(slide, 8.4, 7.1, 4.3, 0.26, f"{num:02d}   /   {TOTAL:02d}", 11, False, MUTED, align="right", anchor="middle")


def connector(slide, x1, y1, x2, y2, color, width):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(width)
    return line


def dot(slide, cx, cy, r, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - r), Inches(cy - r), Inches(2 * r), Inches(2 * r))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def build() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "Graph Sonification — MYP 5 Personal Project"
    prs.core_properties.author = "Ajai"
    prs.core_properties.subject = "Hearing the shape of a coordinate graph"
    prs.core_properties.category = "MYP Personal Project"

    title_slide(blank(prs))
    problem_slide(blank(prs))
    goal_slide(blank(prs))
    product_slide(blank(prs))
    sound_slide(blank(prs))
    equations_slide(blank(prs))
    keyboard_slide(blank(prs))
    design_slide(blank(prs))
    criteria_slide(blank(prs))
    plan_slide(blank(prs))
    skills_slide(blank(prs))
    testing_slide(blank(prs))
    reflection_slide(blank(prs))
    score_slide(blank(prs))
    demo_slide(blank(prs))
    close_slide(blank(prs))

    for i, slide in enumerate(prs.slides, start=1):
        if i == 1:
            continue
        footer(slide, i)
    return prs


def title_slide(slide) -> None:
    text(slide, 0.72, 1.28, 7.4, 0.32, "MYP 5   ·   PERSONAL PROJECT", 13, True, GOLD, spacing=200)
    text(slide, 0.7, 1.72, 7.6, 2.15, "Graph\nSonification", 60, True, WHITE, leading=0.92)
    rect(slide, 0.74, 4.05, 2.15, 0.035, GOLD)
    text(slide, 0.72, 4.25, 7.3, 0.46, "A line on a grid, played as sound.", 22, False, WHITE)
    text(
        slide,
        0.72,
        4.82,
        7.15,
        0.9,
        "A free website for Grade 9 coordinate geometry. Students hear the shape of a graph they cannot see.",
        16,
        False,
        BODY,
        leading=1.15,
    )
    text(slide, 0.72, 6.45, 7.2, 0.3, "Ajai", 14, True, WHITE)
    text(slide, 0.72, 6.78, 7.2, 0.28, "Fairness and Development    ·    Audiograph", 13, False, MUTED)

    rect(slide, 8.85, 1.35, 3.85, 5.15, BLACK, WHITE, 1.5)
    text(slide, 9.1, 1.55, 3.4, 0.28, "PITCH FOLLOWS HEIGHT", 11, True, GOLD, align="center", spacing=140)
    # Axes
    connector(slide, 9.35, 5.35, 12.25, 5.35, WHITE, 1.25)
    connector(slide, 9.35, 2.15, 9.35, 5.35, WHITE, 1.25)
    # Rising line y = 2x + 3, stylised
    connector(slide, 9.55, 5.05, 12.05, 2.45, GOLD, 2.25)
    for cx, cy in ((9.7, 4.86), (10.45, 4.15), (11.2, 3.4), (11.95, 2.58)):
        dot(slide, cx, cy, 0.055, GOLD)
    text(slide, 9.15, 5.5, 3.3, 0.28, "y  =  2x  +  3", 16, True, WHITE, align="center")
    text(slide, 9.15, 5.88, 3.3, 0.4, "Higher on the grid.\nA higher note.", 13, False, MUTED, align="center", leading=1.05)
    notes(
        slide,
        """
Introduce yourself and the global context, Fairness and Development.
One sentence for the product: Audiograph plays a coordinate graph as sound, so a student who cannot see the grid can still learn its shape.
Say you will cover why you built it, how the sound works, the success criteria, and how the finished page scored.
""",
    )


def problem_slide(slide) -> None:
    kicker(slide, "WHERE IT STARTED")
    title(slide, "Coordinate geometry is taught as a picture.")
    cards = [
        ("THE CLASS", "A straight line has a slope. A quadratic draws a parabola. In Grade 9, the picture is the lesson."),
        ("WHO IT LEAVES OUT", "Students with visual impairments do not get that picture. They miss the shape, and a large part of the topic with it."),
        ("ANOTHER SENSE", "Hearing can carry height, direction, and the intercepts. Sonification means the graph is played, not only shown."),
    ]
    for i, (head, body) in enumerate(cards):
        x = 0.62 + i * 4.15
        rect(slide, x, 1.5, 3.95, 3.35, BLACK, WHITE, 1.5)
        text(slide, x + 0.24, 1.7, 3.47, 0.55, head, 14, True, GOLD, spacing=80)
        text(slide, x + 0.24, 2.35, 3.47, 2.2, body, 16, False, BODY, leading=1.12)
    rect(slide, 0.62, 5.05, 12.1, 1.8, BLACK, WHITE, 1.5)
    text(
        slide,
        0.88,
        5.28,
        11.6,
        1.35,
        "A firecracker injury took the sight in one eye for more than 90 hours. That short loss made a daily barrier feel personal, and it set the goal for the project.",
        16,
        False,
        WHITE,
        anchor="middle",
        leading=1.15,
    )
    notes(
        slide,
        """
Maths in Grade 9 starts to live on graphs. Linear equations make straight lines. Quadratics make parabolas. If you cannot see the diagram, you miss the idea.
Tell the firecracker story briefly and without drama. You depended on sight for those four days, and it changed how you thought about students who face that every day.
The turn is hearing. Sonification swaps the main sense from sight to sound.
""",
    )


def goal_slide(slide) -> None:
    kicker(slide, "CRITERIA A    ·    LEARNING GOAL")
    title(slide, "Learn to turn a graph into sound.")
    rect(slide, 0.62, 1.5, 7.35, 5.2, BLACK, WHITE, 1.5)
    text(slide, 0.9, 1.78, 6.8, 0.3, "THE GOAL", 13, True, GOLD, spacing=140)
    text(
        slide,
        0.9,
        2.3,
        6.8,
        2.3,
        "Learn how to convert linear and quadratic graphs into sound, on a website.",
        26,
        True,
        WHITE,
        leading=1.05,
    )
    text(
        slide,
        0.9,
        4.85,
        6.8,
        1.4,
        "Not a new skill on its own. A page a student can use to learn a topic they care about.",
        16,
        False,
        BODY,
        leading=1.15,
    )
    reasons = [
        ("01", "Maths, already personal", "Story competitions and mathematical art. The subject had room for making, not only for answers."),
        ("02", "Code that helps someone", "A weather alert, built in lockdown, warned the family about storms. Programming was a way to be useful."),
        ("03", "Two subjects, one job", "The project puts mathematics and programming to work for students who cannot use the diagram."),
    ]
    for i, (num, head, body) in enumerate(reasons):
        y = 1.5 + i * 1.78
        rect(slide, 8.17, y, 4.54, 1.66, BLACK, WHITE, 1.25)
        text(slide, 8.38, y + 0.14, 0.7, 0.36, num, 14, True, GOLD)
        text(slide, 9.05, y + 0.14, 3.4, 0.36, head, 14, True, WHITE)
        text(slide, 8.38, y + 0.58, 4.1, 0.9, body, 13, False, BODY, leading=1.08)
    notes(
        slide,
        """
Read the learning goal out loud. It is specific: linear and quadratic graphs, turned into sound, on a website.
The personal interest is older than the project. Maths competitions, then programming, then a weather detector for the family.
The new part is the audience. This time the useful thing is for students who are left out of a visual topic.
""",
    )


def product_slide(slide) -> None:
    kicker(slide, "CRITERIA A    ·    THE PRODUCT")
    title(slide, "A website you can use by ear.")
    rect(slide, 0.62, 1.48, 12.1, 1.35, BLACK, WHITE, 1.5)
    text(slide, 0.88, 1.62, 11.6, 0.28, "PRODUCT GOAL", 12, True, GOLD, spacing=140)
    text(
        slide,
        0.88,
        1.95,
        11.6,
        0.68,
        "A free site that helps visually impaired Grade 9 students understand graphs through sound.",
        20,
        True,
        WHITE,
        anchor="middle",
    )
    items = [
        ("01", "Hear the line", "Type an equation. The page traces it from left to right as a tone."),
        ("02", "Height is pitch", "A high y-value plays a higher note. A low y-value plays a lower note."),
        ("03", "The grid stays", "A classmate or teacher can still see the drawing and help."),
        ("04", "No extra barriers", "Keyboard only. No mouse, no account, nothing to install."),
        ("05", "A safe number range", "Real numbers only, held between −10 and 10."),
        ("06", "Plain language", "No sound-design jargon. A student or a teacher can start immediately."),
    ]
    for i, (num, head, body) in enumerate(items):
        col = i % 3
        row = i // 3
        x = 0.62 + col * 4.15
        y = 3.05 + row * 1.9
        rect(slide, x, y, 3.95, 1.75, BLACK, WHITE, 1.25)
        text(slide, x + 0.2, y + 0.16, 0.6, 0.32, num, 13, True, GOLD)
        text(slide, x + 0.8, y + 0.16, 2.9, 0.32, head, 15, True, WHITE)
        text(slide, x + 0.2, y + 0.62, 3.55, 0.9, body, 14, False, BODY, leading=1.08)
    notes(
        slide,
        """
The product goal is the learning goal turned into something a student can open.
Walk the six promises. The important ones for the audience are: the sound traces the line, a sighted peer can still see the graph, and there is no account to create.
Say why the range stops at 10. Wider values would push the pitch out of the safe band you set with your guitar teacher.
""",
    )


def sound_slide(slide) -> None:
    kicker(slide, "HOW THE SOUND WORKS")
    title(slide, "Three mappings. Nothing else to memorise.")
    cards = [
        ("HEIGHT  →  PITCH", "About 200 to 800 Hz.", "The top of the grid is the high note. The bottom is the low note. If the line leaves the grid, the note holds. It does not get louder."),
        ("LEFT  →  RIGHT", "The scan crosses the page.", "Playback walks from the left edge to the right edge. The left side is the left ear. The right side is the right ear."),
        ("MARKS YOU CAN HEAR", "Intercepts are events.", "A tick on each grid line. A brighter tick, and a spoken cue, at the y-intercept. A low tick when the line crosses the x-axis."),
    ]
    for i, (head, sub, body) in enumerate(cards):
        x = 0.62 + i * 4.15
        rect(slide, x, 1.48, 3.95, 4.15, BLACK, WHITE, 1.5)
        rect(slide, x, 1.48, 3.95, 0.08, GOLD)
        text(slide, x + 0.22, 1.72, 3.5, 0.55, head, 14, True, GOLD, leading=1.0)
        text(slide, x + 0.22, 2.35, 3.5, 0.7, sub, 18, True, WHITE, leading=1.05)
        text(slide, x + 0.22, 3.15, 3.5, 2.2, body, 15, False, BODY, leading=1.1)
    text(
        slide,
        0.62,
        5.8,
        12.1,
        1.05,
        "The pitch band came from a guitar teacher of four years, then it was checked in the browser. A master volume cap keeps a long tone near conversation level.",
        14,
        False,
        MUTED,
        leading=1.1,
    )
    notes(
        slide,
        """
Do this slide slowly. It is the idea of the whole product.
Height becomes pitch, between about 200 and 800 hertz. Left to right becomes a scan, and on the current page it also moves from the left ear to the right ear.
Off the grid, the note stays at the limit and does not get louder. That was an ear-safety decision, not a musical one.
Name the two intercepts. Students are learning what those words mean, so the sound has to mark them.
Mention the guitar teacher here. Primary research decided the range. You did not guess it.
""",
    )


def equations_slide(slide) -> None:
    kicker(slide, "WHAT THE PAGE CAN PLAY")
    title(slide, "Six equations checked. Six lines on the keys.")
    rect(slide, 0.62, 1.48, 6.0, 5.35, BLACK, WHITE, 1.5)
    text(slide, 0.86, 1.66, 5.5, 0.28, "PROJECT CHECKS", 12, True, GOLD, spacing=140)
    text(slide, 0.86, 2.02, 5.5, 0.5, "Three linear. Three quadratic.", 16, True, WHITE)
    checks = [
        ("L", "y  =  2x  +  3"),
        ("L", "y  =  −x  +  2"),
        ("L", "y  =  0.5x"),
        ("Q", "y  =  x²  −  4"),
        ("Q", "y  =  −0.5x²  +  5"),
        ("Q", "y  =  2x²  +  1"),
    ]
    for i, (kind, eq) in enumerate(checks):
        y = 2.62 + i * 0.64
        text(slide, 0.9, y, 0.4, 0.4, kind, 14, True, GOLD, anchor="middle")
        text(slide, 1.45, y, 4.8, 0.4, eq, 18, False, WHITE, anchor="middle")

    rect(slide, 6.82, 1.48, 5.9, 5.35, BLACK, WHITE, 1.5)
    text(slide, 7.06, 1.66, 5.45, 0.28, "PRACTICE LINES IN AUDIOGRAPH", 12, True, GOLD, spacing=80)
    text(slide, 7.06, 2.02, 5.45, 0.4, "Number keys 1 to 6. No typing.", 16, True, WHITE)
    presets = [
        ("1", "Slope 2, constant 3. Rises, crosses at 3."),
        ("2", "Slope 1, constant 0. Through the centre."),
        ("3", "Slope −2, constant 4. Falls, crosses at 4."),
        ("4", "Slope 0, constant 5. Flat, above the axis."),
        ("5", "Slope 4, constant −2. A steep rise."),
        ("6", "Slope −1, constant −3. Falls below the centre."),
    ]
    for i, (key, desc) in enumerate(presets):
        y = 2.58 + i * 0.64
        text(slide, 7.1, y, 0.4, 0.42, key, 16, True, GOLD, anchor="middle")
        text(slide, 7.6, y, 4.85, 0.42, desc, 13, False, BODY, anchor="middle")
    notes(
        slide,
        """
The left column is what the personal project promised to check: three linear equations and three quadratic equations, all inside the safe range.
The right column is what the number keys do on Audiograph today. Key 1 is the same line as the first project check, y = 2x + 3. The other keys are further practice lines: steep, flat, rising, and falling.
If you are demoing, load key 1, play it, then show a falling line on key 3 so the pitch drop is obvious.
You can also type your own slope and constant, or switch the page to a flat line, a line through the centre, or a sine wave.
""",
    )


def keyboard_slide(slide) -> None:
    kicker(slide, "NO MOUSE")
    title(slide, "The page talks. The keys do the work.")
    keys = [
        ("H", "Tutorial", "The guide speaks when the page opens. H plays it again."),
        ("Space", "Play or pause", "Reads the line from the left edge to the right edge."),
        ("R", "Reset", "A flat line. Slope 0, constant 0, scan stopped."),
        ("X", "Slope", "Jump to the slope box. The number stays between −10 and 10."),
        ("Y", "Constant", "Jump to the constant. That is the height at the y-intercept."),
        ("1 – 6", "Practice", "Load a line without typing it."),
    ]
    for i, (key, label, body) in enumerate(keys):
        col = i % 3
        row = i // 3
        x = 0.62 + col * 4.15
        y = 1.5 + row * 2.45
        rect(slide, x, y, 3.95, 2.28, BLACK, WHITE, 1.5)
        text(slide, x + 0.22, y + 0.18, 3.5, 0.46, key, 22, True, GOLD)
        text(slide, x + 0.22, y + 0.72, 3.5, 0.36, label, 16, True, WHITE)
        text(slide, x + 0.22, y + 1.16, 3.5, 0.9, body, 14, False, BODY, leading=1.08)
    text(
        slide,
        0.62,
        6.5,
        12.1,
        0.4,
        "Escape stops the voice and the scan. The picture of the grid is optional. The sound is the lesson.",
        15,
        False,
        MUTED,
    )
    notes(
        slide,
        """
Stand on this slide if you are about to demo.
Escape stops the voice and the scan. Say that before you press anything, so the audience knows how you will quiet the page.
The same tutorial is written at the bottom of the page. A screen reader can read it, and a deaf student in the class can read it too.
You do not need to see the grid. The picture is there for everyone else.
""",
    )


def design_slide(slide) -> None:
    kicker(slide, "DESIGN LIMITS")
    title(slide, "Safe to hear. Possible to read up close.")
    rect(slide, 0.62, 1.5, 6.0, 5.3, BLACK, WHITE, 1.5)
    text(slide, 0.88, 1.72, 5.5, 0.3, "EAR SAFETY", 13, True, GOLD, spacing=140)
    rows = [
        ("Pitch band", "About 200 to 800 Hz. No jump into a painful high note."),
        ("Volume cap", "A gain limit keeps a long tone near conversation level, about 75 dBA."),
        ("Hard range", "Numbers outside −10 to 10 are pulled back, and the page says so."),
        ("Off the grid", "The note holds at the highest or lowest pitch. It does not get louder."),
    ]
    for i, (head, body) in enumerate(rows):
        y = 2.25 + i * 1.05
        text(slide, 0.88, y, 5.5, 0.3, head, 16, True, WHITE)
        text(slide, 0.88, y + 0.34, 5.5, 0.55, body, 14, False, BODY)
    rect(slide, 6.82, 1.5, 5.9, 5.3, BLACK, WHITE, 1.5)
    text(slide, 7.08, 1.72, 5.4, 0.3, "LOW VISION", 13, True, GOLD, spacing=140)
    rows = [
        ("Black and white", "About 21:1 contrast. WCAG 2.1 AAA asks for 7:1."),
        ("Focus you can see", "A keyboard outline shows which control is active."),
        ("Same words, two ways", "The tutorial is spoken and written on the page."),
        ("Lighthouse", "Accessibility score 92. Plain on purpose. Decoration was not the goal."),
    ]
    for i, (head, body) in enumerate(rows):
        y = 2.25 + i * 1.05
        text(slide, 7.08, y, 5.4, 0.3, head, 16, True, WHITE)
        text(slide, 7.08, y + 0.34, 5.4, 0.55, body, 14, False, BODY)
    notes(
        slide,
        """
Ear safety is one of the two criteria you marked completely met. Credit the guitar teacher, and the decision to cap both pitch and loudness.
Contrast is the other completely met criterion. 21 to 1 is well above the AAA requirement. Say the page is plain because decoration got in the way.
Lighthouse scored the page 92 for accessibility. Mention it as support, not as the whole argument.
""",
    )


def criteria_slide(slide) -> None:
    kicker(slide, "CRITERIA A    ·    SUCCESS CRITERIA")
    title(slide, "Six ways to know if it worked.")
    items = [
        ("01", "Aesthetics", "High contrast, a simple layout, and a focus state you can see."),
        ("02", "Keyboard", "Every control usable without a mouse. Voice was part of the original aim."),
        ("03", "Ear safety", "A comfortable pitch band, and a hard limit on loudness."),
        ("04", "Equations", "Six checked equations, linear and quadratic, from −10 to 10."),
        ("05", "Free access", "No account, no download. Open it in a browser."),
        ("06", "Testing", "Try it with the people it is for, then change it from their notes."),
    ]
    for i, (num, head, body) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.35
        y = 1.5 + row * 1.75
        rect(slide, x, y, 6.15, 1.6, BLACK, WHITE, 1.25)
        text(slide, x + 0.22, y + 0.28, 0.7, 0.4, num, 18, True, GOLD, anchor="middle")
        text(slide, x + 1.05, y + 0.22, 4.8, 0.4, head, 18, True, WHITE)
        text(slide, x + 1.05, y + 0.72, 4.8, 0.65, body, 14, False, BODY)
    notes(
        slide,
        """
These criteria were written before the build, from WCAG, from the guitar teacher, and from the decision that a signup page would be another barrier.
Tell the audience you will come back to them with a score. Do not score them yet. Let this slide be the promise.
""",
    )


def plan_slide(slide) -> None:
    kicker(slide, "CRITERIA A    ·    THE PLAN")
    title(slide, "Seven stages. Then the plan had to bend.")
    steps = [
        ("1", "Build the page", "Layout, contrast, and a place to type the equation."),
        ("2", "Sound engine", "Walk the graph. Map height to pitch."),
        ("3", "Mouseless navigation", "Reach every control from the keyboard."),
        ("4", "Safety checks", "Cap the volume. Hold numbers inside −10 to 10."),
        ("5", "Tutorial and shortcuts", "A guide that speaks, and keys for the repeated actions."),
        ("6", "Test the equations", "The six checked lines, listened to, not only drawn."),
        ("7", "Launch", "Put it online for free, then test it again."),
    ]
    for i, (num, head, body) in enumerate(steps):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        x = 0.62 + col * 6.35
        y = 1.48 + row * 1.22
        text(slide, x, y, 0.45, 0.4, num, 20, True, GOLD)
        text(slide, x + 0.55, y, 5.5, 0.36, head, 16, True, WHITE)
        text(slide, x + 0.55, y + 0.38, 5.5, 0.5, body, 13, False, MUTED)
    rect(slide, 0.62, 6.2, 12.1, 0.75, BLACK, WHITE, 1.25)
    text(
        slide,
        0.84,
        6.2,
        11.7,
        0.75,
        "Where it bent. Schoolwork pushed the layout later than planned. Voice commands finished early, then came out: across accents they were not reliable enough to keep.",
        14,
        False,
        WHITE,
        anchor="middle",
    )
    notes(
        slide,
        """
The plan kept the work from depending on memory. Name the seven stages quickly. Do not read every line.
Then say where it bent. Schoolwork pushed the CSS later than you wanted. Voice commands were finished early, and then removed, because they were not reliable.
The point of the strand is that the plan was detailed, and that you changed it on purpose when the evidence changed.
""",
    )


def skills_slide(slide) -> None:
    kicker(slide, "CRITERIA B    ·    ATL SKILLS")
    title(slide, "Four skills, and the decision each one forced.")
    cards = [
        (
            "RESEARCH",
            "WCAG 2.1 for access. MDN for the Web Audio API. Studies of mathematical sonification for the idea. AudioGraphs, from 2014, scanned a picture. This project takes the numbers and traces the line.",
        ),
        (
            "CREATIVE THINKING",
            "A different way into coordinate geometry. The shape is heard. The same graph stays on the page for anyone who can see it, so a class can use one tool together.",
        ),
        (
            "CRITICAL THINKING",
            "Voice input was in the plan. Across accents it missed about 75 percent of spoken numbers. It was removed, rather than shipped as a front door that fails.",
        ),
        (
            "TRANSFER",
            "Each feature was checked with eyes closed. If it only made sense when you could see it, it was not finished. Access decided the design. It was not added at the end.",
        ),
    ]
    for i, (head, body) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.35
        y = 1.48 + row * 2.7
        rect(slide, x, y, 6.15, 2.55, BLACK, WHITE, 1.5)
        text(slide, x + 0.24, y + 0.18, 5.7, 0.36, head, 14, True, GOLD, spacing=100)
        text(slide, x + 0.24, y + 0.68, 5.7, 1.65, body, 14, False, BODY, leading=1.08)
    notes(
        slide,
        """
Research had different jobs. WCAG told you how the page should behave. MDN told you how a browser makes a tone. AudioGraphs showed another answer to the same problem: scan an image. You chose numbers, because Grade 9 students are learning the equation, not a picture of it.
The critical-thinking example is the voice feature. About three quarters of spoken numbers were missed. Keeping it would have looked complete and worked badly.
Transfer is the eyes-closed test. You learn maths visually. The audience does not. That gap had to be designed for from the start.
Hands-on coding taught you more than reading the specification first. Mention that if you have time. LeetCode and the Pomodoro sessions belong in one sentence, not their own slide.
""",
    )


def testing_slide(slide) -> None:
    kicker(slide, "CRITERIA B    ·    WITH USERS")
    title(slide, "A working page can still be hard to use.")
    rect(slide, 0.62, 1.48, 6.0, 5.3, BLACK, WHITE, 1.5)
    text(slide, 0.88, 1.7, 5.5, 0.3, "WHO TRIED IT", 13, True, GOLD, spacing=120)
    people = [
        ("A relative with high myopia", "About 7 to 8 diopters. Partial sight, not blindness. The closest test you could arrange."),
        ("Eleven friends with myopia", "A second round, after the first notes had changed the page."),
        ("A letter to NIEPVD", "A letter to the Director of the National Institute for the Empowerment of Persons with Visual Disabilities, asking to test with blind students."),
    ]
    for i, (head, body) in enumerate(people):
        y = 2.2 + i * 1.4
        text(slide, 0.88, y, 5.5, 0.32, head, 15, True, WHITE)
        text(slide, 0.88, y + 0.38, 5.5, 0.85, body, 13, False, BODY, leading=1.05)
    rect(slide, 6.82, 1.48, 5.9, 5.3, BLACK, WHITE, 1.5)
    text(slide, 7.08, 1.7, 5.4, 0.3, "WHAT THE NOTES CHANGED", 13, True, GOLD, spacing=80)
    changes = [
        ("The tutorial was too thin", "It now speaks when the page opens, replays with H, and is written out in full."),
        ("The intercept was easy to miss", "The y-intercept is a brighter tick and a spoken cue. The x-intercept is a low tick."),
        ("Judgement alone was not enough", "A feature can run correctly and still be unclear. The user is the test of that."),
    ]
    for i, (head, body) in enumerate(changes):
        y = 2.2 + i * 1.4
        text(slide, 7.08, y, 5.4, 0.32, head, 15, True, WHITE)
        text(slide, 7.08, y + 0.38, 5.4, 0.85, body, 13, False, BODY, leading=1.05)
    notes(
        slide,
        """
Be honest about the limit. The relative has high myopia, not total blindness. That is why testing scores 3, not 4. You looked for a closer audience and wrote to the director of the national institute.
Two pieces of feedback changed the product. The tutorial needed to be a real guide. The intercept sound needed to be obvious, and then spoken as well.
End on the sentence: a page can work technically and still be hard to understand.
""",
    )


def reflection_slide(slide) -> None:
    kicker(slide, "CRITERIA C    ·    REFLECTION")
    title(slide, "Equity is a design choice.")
    rect(slide, 0.62, 1.48, 6.0, 5.3, BLACK, WHITE, 1.5)
    text(slide, 0.88, 1.7, 5.5, 0.3, "WHAT IT CHANGED", 13, True, GOLD, spacing=120)
    lines = [
        "Accessibility stopped feeling like someone else's problem.",
        "The mathematics had to become a sound, not stay a calculation on paper.",
        "A weekly plan, and short focus sessions, kept one delay from taking the whole project.",
        "Risk-taker meant staying with an unfamiliar mix: maths, code, sound, and access. It also meant accepting criticism of an unfinished page.",
    ]
    for i, line in enumerate(lines):
        y = 2.2 + i * 1.05
        rect(slide, 0.9, y + 0.08, 0.12, 0.12, GOLD)
        text(slide, 1.2, y, 5.1, 0.95, line, 14, False, BODY, leading=1.05)
    rect(slide, 6.82, 1.48, 5.9, 5.3, BLACK, WHITE, 1.5)
    text(slide, 7.08, 1.7, 5.4, 0.3, "FAIRNESS AND DEVELOPMENT", 13, True, GOLD, spacing=60)
    text(
        slide,
        7.08,
        2.25,
        5.4,
        1.7,
        "Equal opportunity is not the same picture for every student.",
        22,
        True,
        WHITE,
        leading=1.05,
    )
    text(
        slide,
        7.08,
        4.15,
        5.4,
        2.1,
        "Sometimes it is a different way in. This project is a way in for students who want the mathematics and cannot use the diagram.",
        15,
        False,
        BODY,
        leading=1.12,
    )
    notes(
        slide,
        """
Learner profile: risk-taker. You chose a problem you do not live with, in a mix of subjects you had not combined. The email to the institute, and the decision to let a user criticise an unfinished page, are the evidence.
Global context: Fairness and Development. Equity is not an identical worksheet. It is a resource adapted to the need.
The personal change is the one to linger on. Before the project, access felt like someone else's job.
""",
    )


def score_slide(slide) -> None:
    kicker(slide, "CRITERIA C    ·    EVALUATION")
    title(slide, "How the finished page scored.")
    rows = [
        (4, "Aesthetics", "Completely met", "Black page, white type, about 21:1. Lighthouse accessibility 92."),
        (4, "Ear safety", "Completely met", "Pitch near 200–800 Hz. Volume capped. Out-of-range numbers are pulled back."),
        (3, "Keyboard", "Partially met", "Usable without a mouse. Voice input was cut after it missed most numbers."),
        (3, "Equations", "Partially met", "Six checked equations, from −10 to 10. Not every function a student might want."),
        (3, "Free access", "Partially met", "No account, no install, loads in under two seconds. The address is long."),
        (3, "Testing", "Partially met", "Tested with low vision, not yet with students who are blind."),
    ]
    for i, (score, name, verdict, reason) in enumerate(rows):
        y = 1.42 + i * 0.9
        rect(slide, 0.62, y, 12.1, 0.82, BLACK, WHITE, 1.0)
        text(slide, 0.78, y, 0.7, 0.82, str(score), 22, True, GOLD, anchor="middle")
        text(slide, 1.55, y + 0.08, 3.3, 0.36, name, 15, True, WHITE)
        text(slide, 1.55, y + 0.42, 7.3, 0.32, reason, 12, False, MUTED)
        text(slide, 8.9, y, 2.2, 0.82, verdict, 12, True, WHITE, align="right", anchor="middle")
        for p in range(4):
            px = 11.3 + p * 0.28
            rect(slide, px, y + 0.3, 0.18, 0.18, GOLD if p < score else RGBColor(0x2A, 0x2A, 0x2A))
    notes(
        slide,
        """
Read the pattern, not every row. Two criteria are completely met: how it looks for low vision, and ear safety. Four are partially met, and each one has a named reason.
Keyboard: voice control was removed. Equations: the page does what it promised inside −10 to 10, and it does not go further. Free access: it is online and free, and the GitHub Pages address is hard to remember. Testing: low vision, not blindness.
Do not apologise for the threes. A three means the criterion was met with a limit you can name.
""",
    )


def demo_slide(slide) -> None:
    kicker(slide, "USING IT")
    title(slide, "What a student actually does.")
    steps = [
        ("1", "Open the page.", "The tutorial speaks. The same words are written underneath."),
        ("2", "Press Escape, then H.", "Escape stops the voice. H plays the guide again, even while a number is being typed."),
        ("3", "Load a line.", "Keys 1 to 6 load a practice line. X and Y jump to slope and constant."),
        ("4", "Press Space.", "The line is read from left to right. Higher on the grid is a higher note. The left edge is the left ear."),
        ("5", "Listen for the marks.", "A brighter tick is the y-intercept. A low tick is the x-intercept. Escape stops the scan."),
    ]
    for i, (num, head, body) in enumerate(steps):
        y = 1.42 + i * 1.05
        text(slide, 0.62, y, 0.55, 0.85, num, 26, True, GOLD, anchor="middle")
        text(slide, 1.35, y + 0.02, 11.2, 0.36, head, 18, True, WHITE)
        text(slide, 1.35, y + 0.42, 11.2, 0.48, body, 14, False, BODY)
    notes(
        slide,
        """
This is the demo script. If sound is available, do it rather than reading it.
Open the page and let one sentence of the tutorial play, then Escape.
Press 1. Say: slope 2, constant 3, the line rises and crosses the vertical axis at 3.
Press Space. Point at the pitch rising, then at the brighter tick when it crosses the y-axis.
Press 3 for a falling line if you want a second example. Escape to stop.
Remind the audience that the drawing is optional. The sound is the lesson.
""",
    )


def close_slide(slide) -> None:
    kicker(slide, "WHAT COMES NEXT")
    text(slide, 0.62, 0.85, 12.1, 1.5, "A graph should not belong\nonly to students who can see it.", 32, True, WHITE, leading=0.98)
    items = [
        ("01", "Students who are blind", "Test with the audience the page was written for, not only with low vision."),
        ("02", "An address people remember", "It is free and it loads in under two seconds. The GitHub Pages link is the remaining barrier."),
        ("03", "A wider, still-safe set", "Clearer spoken confirmation for pause and reset. More curves, inside the same pitch band."),
    ]
    for i, (num, head, body) in enumerate(items):
        x = 0.62 + i * 4.15
        rect(slide, x, 2.7, 3.95, 2.7, BLACK, WHITE, 1.5)
        text(slide, x + 0.22, 2.88, 3.5, 0.32, num, 14, True, GOLD)
        text(slide, x + 0.22, 3.3, 3.5, 0.7, head, 16, True, WHITE, leading=1.0)
        text(slide, x + 0.22, 4.1, 3.5, 1.05, body, 13, False, BODY, leading=1.08)
    text(slide, 0.62, 5.65, 12.1, 0.7, "Questions.", 28, True, WHITE)
    notes(
        slide,
        """
Close on the sentence, then stop. The three next steps are the honest limits: who has tested it, how easy it is to find, and how far the equations go.
Invite questions. If someone asks about voice control, say it was built, it failed across accents, and it was removed on purpose.
If someone asks about quadratics, the project checks include y = x² − 4, y = −0.5x² + 5, and y = 2x² + 1. Audiograph's live keyboard also plays straight lines, flat lines, lines through the centre, and a sine wave.
""",
    )


if __name__ == "__main__":
    out = __file__.replace("build_slides.py", "Graph-Sonification.pptx")
    build().save(out)
    print(out)

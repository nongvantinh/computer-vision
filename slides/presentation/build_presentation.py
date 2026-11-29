#!/usr/bin/env python
"""Build research_presentation.pptx (16:9, speaker notes embedded), presentation_script.md and
presentation_qa.md. Chart data is read from results/ (read-only); notes come from content.py.

    .venv-exp/bin/python slides/presentation/build_presentation.py
"""
import csv
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from content import SLIDES  # noqa: E402

ASSETS = HERE / "assets"
BG, INK, MUTED = RGBColor(0xF7, 0xF8, 0xFA), RGBColor(0x1B, 0x24, 0x30), RGBColor(0x5B, 0x66, 0x73)
BLUE, ORANGE, GRAY = RGBColor(0x2F, 0x5F, 0xB3), RGBColor(0xE0, 0x8E, 0x0B), RGBColor(0xA9, 0xB4, 0xC0)
LIGHT, RED, GREEN, WHITE = RGBColor(0xE6, 0xEB, 0xF2), RGBColor(0xB4, 0x3A, 0x2F), RGBColor(0x2E, 0x7D, 0x4F), RGBColor(255, 255, 255)
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- data (read-only) ----------
def rates():
    rows = {(r["condition"], round(float(r["epsilon"]) * 255)): r
            for r in csv.DictReader(open(ROOT / "results/confirmatory_matched/rates.csv"))}
    return {k: float(v["rate"]) * 100 for k, v in rows.items()}, {k: (int(v["k"]), int(v["n"])) for k, v in rows.items()}


RATE, COUNT = rates()
TESTS = json.load(open(ROOT / "results/confirmatory_matched/tests.json"))["tests"]
CONV = [r for r in csv.DictReader(open(ROOT / "results/convergence/success_by_step.csv")) if r["attack"] == "jpeg50"]
CLEAN = {(r["run"], r["defense"]): r for r in json.load(open(ROOT / "results/corrected/clean_task.json"))}


# ---------------------------------------------------------------- helpers ------------------
def text(slide, x, y, w, h, s, size=18, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = s if isinstance(s, list) else [s]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, FONT
        r.font.color.rgb = color
        p.space_after = Pt(6)
    return tb


def box(slide, x, y, w, h, s="", fill=LIGHT, color=INK, size=16, bold=False, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.5)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right"):
        setattr(tf, m, Inches(0.1))
    lines = s if isinstance(s, list) else [s]
    for i, line_ in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line_
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, FONT
        r.font.color.rgb = color
    return sh


def arrow(slide, x, y, w=0.5, h=0.35, color=MUTED):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid()
    a.fill.fore_color.rgb = color
    a.line.fill.background()
    a.shadow.inherit = False
    return a


def pic(slide, name, x, y, w):
    return slide.shapes.add_picture(str(ASSETS / name), Inches(x), Inches(y), width=Inches(w))


def new_slide(title, kicker=None):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), prs.slide_height)
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
    if kicker:
        text(s, 0.6, 0.3, 12, 0.35, kicker.upper(), 12, True, BLUE)
    text(s, 0.6, 0.6, 12.2, 1.0, title, 30, True, INK)
    return s


def footnote(s, t):
    text(s, 0.6, 6.85, 12.2, 0.5, t, 11, False, MUTED)


def style_chart(chart, legend=True):
    chart.font.size, chart.font.name = Pt(14), FONT
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False


# ---------------------------------------------------------------- slides -------------------
def s_title():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = INK
    text(s, 0.9, 1.7, 11.5, 2.4, "Can cleaning an image protect a vision-language model from adversarial attacks?",
         38, True, WHITE)
    text(s, 0.9, 4.1, 11.5, 0.9, "Defense-aware attacks on Content Disarm and Reconstruction (Dangerzone) and JPEG", 20, False, GRAY)
    text(s, 0.9, 5.5, 11.5, 0.9, ["Nông Văn Tình", "Advanced Computer Vision"], 18, False, WHITE)
    return s


def s_why():
    s = new_slide("When an AI system sees the wrong thing, it says the wrong thing", "Why it matters")
    for i, t in enumerate(["Describes photos", "Reads documents", "Answers customers"]):
        box(s, 0.8 + i * 2.7, 2.0, 2.4, 1.2, t, LIGHT, INK, 18, True)
    arrow(s, 9.0, 2.35, 0.7, 0.5)
    box(s, 9.9, 1.9, 2.9, 1.4, ["An attacker changes the image", "to choose the answer"], RGBColor(0xFB, 0xE9, 0xD0), INK, 16, True)
    text(s, 0.8, 3.9, 11.8, 2.4, ["In this study the attacker's goal is deliberately harmless: force one chosen word, for example a dog breed.",
                                  "Scope: targeted output manipulation. Not harmful content. Not every kind of prompt injection."],
         20, False, INK)
    return s


def s_vlm():
    s = new_slide("A vision-language model reads an image and a question, then answers in text", "Background")
    box(s, 0.8, 1.9, 2.6, 1.3, "Image", LIGHT, INK, 20, True)
    box(s, 0.8, 3.5, 2.6, 1.3, ['Question:', '"What is the main object in this image?"'], LIGHT, INK, 14)
    arrow(s, 3.6, 2.8, 0.7, 0.5)
    box(s, 4.5, 2.3, 3.6, 2.0, ["LLaVA-1.5-7B", "4-bit, on a free T4 GPU"], BLUE, WHITE, 20, True)
    arrow(s, 8.3, 2.8, 0.7, 0.5)
    box(s, 9.2, 2.5, 3.2, 1.6, ["Answer:", '"fish"'], LIGHT, INK, 22, True)
    text(s, 0.8, 5.4, 11.8, 1.2, "An image encoder turns the picture into tokens that the language model reads. Every pixel can influence the answer.", 20)
    return s


def s_adv():
    s = new_slide("A small change to the pixels can make the model say a different word", "Adversarial image")
    pic(s, "ex_clean.png", 0.8, 1.7, 3.5)
    pic(s, "ex_adaptive_delta_x8.png", 4.9, 1.7, 3.5)
    pic(s, "ex_oblivious_adv.png", 9.0, 1.7, 3.5)
    text(s, 0.8, 5.3, 3.5, 0.4, "Original", 16, True, INK, PP_ALIGN.CENTER)
    text(s, 4.9, 5.3, 3.5, 0.4, "Added change, magnified 8 times", 16, True, INK, PP_ALIGN.CENTER)
    text(s, 9.0, 5.3, 3.5, 0.4, "Attacked image", 16, True, INK, PP_ALIGN.CENTER)
    box(s, 1.3, 5.8, 2.5, 0.6, 'Model says: "Fish"', RGBColor(0xDD, 0xEE, 0xE3), INK, 16, True)
    box(s, 9.5, 5.8, 2.5, 0.6, 'Model says: "Shih-Tzu"', RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Real example, epsilon = 16/255 (each color channel moves at most 16 of 255 levels). Picked by a fixed rule; it shows how the attack works, not how often.")
    return s


def s_cdr():
    s = new_slide("Content Disarm and Reconstruction rebuilds a file instead of inspecting it", "Background")
    steps = ["Untrusted file", "Open in a sandbox", "Render to plain pixels", "Build a new, clean file"]
    for i, t in enumerate(steps):
        box(s, 0.7 + i * 3.15, 2.0, 2.6, 1.3, t, LIGHT, INK, 17, True)
        if i < 3:
            arrow(s, 3.35 + i * 3.15, 2.45, 0.45, 0.4)
    box(s, 0.7, 4.1, 5.8, 1.6, ["Designed to remove", "dangerous file content"], RGBColor(0xDD, 0xEE, 0xE3), INK, 20, True)
    box(s, 6.8, 4.1, 5.8, 1.6, ["Not designed to remove", "small pixel changes that fool an AI model"], RGBColor(0xFB, 0xE9, 0xD0), INK, 20, True)
    footnote(s, "Tool used: Dangerzone. We test whether its side effects (re-rendering) also weaken pixel attacks.")
    return s


def s_question():
    s = new_slide("Can document sanitization protect a vision-language model?", "Research question")
    qs = ["Does it reduce how often the attack succeeds?", "Is it better than plain JPEG compression?",
          "What changes when the attacker knows the defense?", "Do the answers depend on how long the attacker optimizes?"]
    for i, q in enumerate(qs):
        box(s, 0.8, 1.9 + i * 1.15, 0.7, 0.8, str(i + 1), BLUE, WHITE, 22, True, MSO_SHAPE.OVAL)
        text(s, 1.8, 1.95 + i * 1.15, 10.5, 0.8, q, 22, i == 2, INK, anchor=MSO_ANCHOR.MIDDLE)
    return s


def s_pipeline():
    s = new_slide("Three paths an image can take before the model sees it", "Defense pipelines")
    rows = [("No defense", ["Image"], GRAY), ("JPEG 50", ["Image", "JPEG, quality 50"], ORANGE),
            ("Dangerzone", ["Image", "PDF, no compression", "Dangerzone", "Plain pixels"], BLUE)]
    for r, (name, steps, col) in enumerate(rows):
        y = 1.8 + r * 1.55
        text(s, 0.7, y + 0.2, 2.1, 0.7, name, 20, True, INK)
        x = 2.7
        for t in steps:
            box(s, x, y, 1.55, 0.9, t, col, WHITE if col != GRAY else INK, 13, True)
            arrow(s, x + 1.58, y + 0.27, 0.32, 0.36)
            x += 1.95
        box(s, x, y, 1.55, 0.9, "LLaVA", INK, WHITE, 16, True)
    footnote(s, "The first Dangerzone adapter hid a JPEG 75 step. Every Dangerzone number in this talk uses the lossless adapter.")
    return s


def s_attackers():
    s = new_slide("Two kinds of attacker: one ignores the defense, one knows it", "The key idea")
    for i, (head, flow, res, col) in enumerate([
        ("Defense-unaware", ["Craft attack on the model alone", "Defense cleans the image", "Model answers"], "Most of the change is erased", GRAY),
        ("Defense-aware", ["Craft attack through the defense", "Defense cleans the image", "Model answers"], "The change is built to survive", ORANGE)]):
        x = 0.7 + i * 6.3
        text(s, x, 1.7, 5.9, 0.5, head, 24, True, INK)
        for j, t in enumerate(flow):
            box(s, x, 2.4 + j * 1.0, 5.6, 0.75, t, col if j == 0 else LIGHT, INK, 16, j == 0)
        box(s, x, 5.5, 5.6, 0.8, res, RGBColor(0xDD, 0xEE, 0xE3) if i == 0 else RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Like copying a key without knowing the lock was replaced, versus testing the key on the new lock.")
    return s


def s_setup():
    s = new_slide("Setup: one model, 200 images, two defenses, matched attack budgets", "Experiment")
    cards = [("Model", "LLaVA-1.5-7B, 4-bit"), ("Data", "200 ImageNet images, 20 classes"), ("Defenses", "JPEG 50 and Dangerzone (lossless adapter)"),
             ("Budget", "epsilon 8/255 and 16/255"), ("Attack", "500 steps, defense-aware or unaware"),
             ("Success", "Answer equals the target word exactly, scored through the real defense")]
    for i, (h, b) in enumerate(cards):
        x, y = 0.8 + (i % 3) * 4.1, 1.9 + (i // 3) * 2.3
        box(s, x, y, 3.8, 2.0, [h, b], LIGHT, INK, 17, False)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.color.rgb = BLUE
    return s


def s_attack():
    s = new_slide("How the attack works: repeat a small step 500 times", "Method")
    loop = ["Show the image to the model", "Measure the distance to the target word", "Find the pixel change that reduces it",
            "Change each pixel by 1/255", "Stay within the budget, repeat"]
    for i, t in enumerate(loop):
        box(s, 0.8, 1.8 + i * 0.95, 5.2, 0.8, f"{i + 1}. {t}", LIGHT, INK, 16)
    text(s, 6.6, 1.8, 6.0, 0.5, "The defense blocks the gradient. BPDA fixes that.", 20, True, INK)
    box(s, 6.6, 2.5, 6.0, 1.5, ["Forward pass:", "through the real JPEG, or a fitted stand-in for Dangerzone"], RGBColor(0xFB, 0xE9, 0xD0), INK, 16)
    box(s, 6.6, 4.2, 6.0, 1.5, ["Backward pass:", "through a smooth approximation of the defense"], RGBColor(0xE6, 0xEB, 0xF2), INK, 16)
    footnote(s, "The surrogate only guides the optimization. Every result is scored through the real Dangerzone. Surrogate check: 48.9 dB held out; direction cosine 0.993 / 0.977.")
    return s


def s_phase1():
    s = new_slide("The first results looked like a perfect defense, and were misleading", "Phase 1")
    pic(s, "ex_oblivious_adv.png", 0.8, 1.8, 2.6)
    pic(s, "ex_after_dangerzone.png", 4.0, 1.8, 2.6)
    arrow(s, 3.45, 2.8, 0.5, 0.4)
    text(s, 0.8, 4.5, 2.6, 0.7, 'Attack on, no defense: "Shih-Tzu"', 14, True, INK, PP_ALIGN.CENTER)
    text(s, 4.0, 4.5, 2.6, 0.7, 'After Dangerzone: "Cat"', 14, True, INK, PP_ALIGN.CENTER)
    box(s, 7.3, 1.8, 5.3, 1.3, ["Without any defense the attack works on", "21, 52 and 104 of 200 images (4, 8, 16/255)"], LIGHT, INK, 16)
    box(s, 7.3, 3.3, 5.3, 0.9, "Through JPEG or Dangerzone: about 0", LIGHT, INK, 16)
    box(s, 7.3, 4.5, 5.3, 0.8, "Problem 1: the attacker ignored the defense", RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    box(s, 7.3, 5.4, 5.3, 0.8, "Problem 2: the first adapter hid a JPEG 75", RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Phase 1 numbers: exact match, 200-step attack, no defense in the attack loop (results/corrected). Images: real example, unaware attack.")
    return s


def s_fair():
    s = new_slide("A fair comparison needs the same number of steps", "Correction")
    box(s, 0.8, 1.9, 5.7, 1.6, ["Before", "Aware attacker: 500 steps", "Unaware attacker: 200 steps"], RGBColor(0xF6, 0xD9, 0xD5), INK, 18)
    box(s, 6.9, 1.9, 5.7, 1.6, ["After", "Aware attacker: 500 steps", "Unaware attacker: 500 steps, rerun from scratch"], RGBColor(0xDD, 0xEE, 0xE3), INK, 18)
    text(s, 0.8, 3.9, 11.8, 0.5, "The 500-step unaware attacker is strong when nothing defends:", 20, True, INK)
    for i, (k, v) in enumerate([("No defense, 8/255", "68 / 200 (34%)"), ("No defense, 16/255", "167 / 200 (83.5%)"),
                                ("Through JPEG 50", "0 / 200 at both budgets"), ("Through Dangerzone", "1 / 200 at both budgets")]):
        box(s, 0.8 + i * 3.05, 4.6, 2.85, 1.5, [k, v], LIGHT, INK, 16, False)
    footnote(s, "Source: results/runs/obl500s_e08 and obl500s_e16, exact match. Continuing the 200-step arrays failed the equivalence check fixed in advance, so the control was rerun.")
    return s


def s_main():
    s = new_slide("An attacker who knows the defense succeeds far more often", "Main result")
    cd = CategoryChartData()
    cats = [("JPEG 50", "jpeg50", 8), ("Dangerzone", "dangerzone_ll", 8), ("JPEG 50", "jpeg50", 16), ("Dangerzone", "dangerzone_ll", 16)]
    cd.categories = [f"{n}, {e}/255" for n, _, e in cats]
    cd.add_series("Attacker ignores the defense", [round(RATE[(f"obl_{c}", e)], 1) for _, c, e in cats])
    cd.add_series("Attacker knows the defense", [round(RATE[(f"ada_{c}", e)], 1) for _, c, e in cats])
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(8.4), Inches(5.0), cd)
    ch = gf.chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Targeted success (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    ch.value_axis.major_gridlines.format.line.color.rgb = LIGHT
    for ser, col in zip(ch.plots[0].series, (GRAY, ORANGE)):
        ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
        ser.data_labels.show_value = True
        ser.data_labels.number_format, ser.data_labels.number_format_is_linked = '0.0"%"', False
        ser.data_labels.font.size = Pt(13)
        ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    box(s, 9.4, 1.9, 3.5, 1.9, [f"{k} of {n} images", "make the model say the attacker's word after real Dangerzone (73%, 16/255)"], LIGHT, INK, 16, False)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.size = Pt(22)
    text(s, 9.4, 4.0, 3.5, 2.6, ["N = 200 paired images, 500 steps each, exact match.", "All six paired tests are significant after Holm correction.",
                                 "JPEG 50 at 8/255 (+8.5 points) is a small effect."], 14, False, MUTED)
    return s


def s_sure():
    s = new_slide("How sure are we? Paired tests, intervals, and their limits", "Statistics in plain words")
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    rows = {(r["condition"], round(float(r["epsilon"]) * 255)): r
            for r in csv.DictReader(open(ROOT / "results/confirmatory_matched/rates.csv"))}
    r = rows[("ada_dangerzone_ll", 16)]
    cards = [("Paired test", "Each image is used with both attackers, so it is its own control. Exact McNemar counts only images where the two results differ."),
             ("Interval", f"Dangerzone, aware attacker, 16/255: {k} of {n} = {float(r['rate']) * 100:.0f}%. 95% interval {float(r['ci_lo']) * 100:.0f}% to {float(r['ci_hi']) * 100:.0f}%."),
             ("Six tests", "Holm correction keeps a lucky result from counting as significant.")]
    for i, (h, b) in enumerate(cards):
        box(s, 0.8 + i * 4.1, 1.9, 3.8, 2.8, [h, b], LIGHT, INK, 16, False)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.color.rgb = BLUE
    box(s, 0.8, 5.0, 11.9, 1.4, ["Significant means: unlikely to be chance on these 200 images.", "It does not mean large, and it does not mean it holds for other models or tasks."],
        RGBColor(0xFB, 0xE9, 0xD0), INK, 18, True)
    return s


def s_cdrvsjpeg():
    s = new_slide("Against the aware attacker, Dangerzone was easier to get past than JPEG 50", "Dangerzone versus JPEG")
    cd = CategoryChartData()
    cd.categories = ["8/255", "16/255"]
    cd.add_series("JPEG 50", [round(RATE[("ada_jpeg50", e)], 1) for e in (8, 16)])
    cd.add_series("Dangerzone (lossless adapter)", [round(RATE[("ada_dangerzone_ll", e)], 1) for e in (8, 16)])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(6.6), Inches(5.0), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.major_gridlines.format.line.color.rgb = LIGHT
    for ser, col in zip(ch.plots[0].series, (ORANGE, BLUE)):
        ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
        ser.data_labels.show_value = True
        ser.data_labels.number_format, ser.data_labels.number_format_is_linked = '0.0"%"', False
        ser.data_labels.font.size = Pt(13)
    d = {t["epsilon"]: t for t in TESTS if t["id"].startswith("cdr_vs_jpeg")}
    for i, (eps, lab) in enumerate(((0.031372549, "8/255"), (0.062745098, "16/255"))):
        t = d[eps]
        box(s, 7.6, 1.9 + i * 1.5, 5.2, 1.3, [f"{t['diff_a_minus_b'] * 100:+.1f} points at {lab}",
            f"95% interval {t['diff_ci95'][0] * 100:.1f} to {t['diff_ci95'][1] * 100:.1f}"], LIGHT, INK, 17, True)
    box(s, 7.6, 5.0, 5.2, 1.5, ["Not shown: that JPEG is always better.", "Different approximations, and the JPEG attack has not converged."],
        RGBColor(0xFB, 0xE9, 0xD0), INK, 15, False)
    return s


def s_converge():
    s = new_slide("If the attacker keeps going, success keeps rising", "Convergence")
    cd = CategoryChartData()
    cd.categories = [r["step"] for r in CONV]
    cd.add_series("Final iterate", [round(float(r["rate_final"]) * 100, 1) for r in CONV])
    cd.add_series("Best so far (ever succeeded)", [round(float(r["rate_best"]) * 100, 1) for r in CONV])
    ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.6), Inches(7.4), Inches(5.0), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 60, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Success through JPEG 50 (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    ch.category_axis.has_title = True
    ch.category_axis.axis_title.text_frame.text = "PGD steps (cumulative)"
    ch.category_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    for ser, col in zip(ch.plots[0].series, (ORANGE, RGBColor(0x7A, 0x5A, 0x1F))):
        ser.format.line.color.rgb = col
        ser.format.line.width = Pt(3)
        ser.data_labels.show_value = True
        ser.data_labels.number_format, ser.data_labels.number_format_is_linked = '0"%"', False
        ser.data_labels.font.size = Pt(13)
        ser.data_labels.position = XL_LABEL_POSITION.ABOVE
    box(s, 8.4, 1.9, 4.5, 1.6, ["21% at 500 steps", "37% at 2000 steps"], LIGHT, INK, 22, True)
    text(s, 8.4, 3.7, 4.5, 2.9, ["100 images, 16/255, JPEG 50 attack.", "The pre-set rule (gain above 15 points) fires: +16.",
                                 "So 500 steps is a budget, not a limit. The Dangerzone arm is still running."], 15, False, MUTED)
    return s


def s_clean():
    s = new_slide("On normal images, the defenses leave accuracy unchanged but change some answers", "Clean images")
    rows = [("No defense", "D0"), ("JPEG 50", "jpeg50"), ("Dangerzone (lossless)", "dangerzone_ll")]
    tbl = s.shapes.add_table(4, 4, Inches(0.8), Inches(1.9), Inches(11.7), Inches(3.0)).table
    for j, h in enumerate(["Condition", "Accuracy, accepted answers", "Accuracy, exact class name", "Same answer as undefended"]):
        tbl.cell(0, j).text = h
    for i, (lab, key) in enumerate(rows, 1):
        r = CLEAN[("conf_dz_ll_e16", key)]
        for j, v in enumerate([lab, f"{r['accuracy_accepted_set'] * 100:.1f}%", f"{r['accuracy_exact_class_name'] * 100:.1f}%",
                               f"{r['preservation_vs_clean_answer'] * 100:.1f}%"]):
            tbl.cell(i, j).text = v
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(17), FONT
    text(s, 0.8, 5.2, 11.7, 1.4, ["Exact class name is low because the model says \"dog\" for most breeds.",
                                  "The accepted-answer set was written after seeing the model's answers (disclosed)."], 16, False, MUTED)
    return s


def s_conclude():
    s = new_slide("What the experiments show, and what they do not", "Conclusions")
    box(s, 0.7, 1.7, 6.0, 0.7, "Shown", GREEN, WHITE, 20, True)
    text(s, 0.8, 2.6, 5.8, 3.8, ["An attacker who knows the defense succeeds much more often, through JPEG 50 and lossless Dangerzone.",
                                 "Under this attack, Dangerzone is easier to get past than JPEG 50.",
                                 "Success depends on how long the attacker optimizes."], 18)
    box(s, 6.9, 1.7, 5.8, 0.7, "Not shown", RED, WHITE, 20, True)
    text(s, 7.0, 2.6, 5.6, 3.8, ["That all CDR tools fail.", "That JPEG is always better than Dangerzone.",
                                 "Results for every kind of prompt injection.",
                                 "Results beyond one model, one task and these attack settings."], 18)
    return s


def s_takeaway():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = INK
    text(s, 0.9, 2.0, 11.5, 2.6, "Sanitizing an image is not the same as making an AI model robust to adversarial manipulation.", 36, True, WHITE)
    text(s, 0.9, 4.9, 11.5, 1.2, "Test an input filter against an attacker who knows the filter before calling it a defense.", 22, False, GRAY)
    return s


def s_questions():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    text(s, 0.9, 2.6, 11.5, 1.4, "Questions", 54, True, INK)
    text(s, 0.9, 4.2, 11.5, 1.0, "Backup slides: statistics, surrogate check, experiment status", 20, False, MUTED)
    return s


def s_a1():
    s = new_slide("Backup: the six registered paired tests", "Appendix A1")
    tbl = s.shapes.add_table(7, 5, Inches(0.6), Inches(1.7), Inches(12.2), Inches(4.4)).table
    for j, h in enumerate(["Comparison", "Budget", "Difference (points)", "95% interval", "Holm-adjusted p"]):
        tbl.cell(0, j).text = h
    order = sorted(TESTS, key=lambda t: (t["epsilon"], t["id"]))
    for i, t in enumerate(order, 1):
        name = t["id"].split("@")[0].replace("adaptive_vs_oblivious[", "Aware vs unaware, ").replace("cdr_vs_jpeg_adaptive[", "").replace("]", "")
        name = name.replace("dangerzone_ll vs jpeg50", "Dangerzone vs JPEG 50 (aware)").replace("jpeg50", "JPEG 50").replace("dangerzone_ll", "Dangerzone")
        for j, v in enumerate([name, f"{round(t['epsilon'] * 255)}/255", f"{t['diff_a_minus_b'] * 100:+.1f}",
                               f"{t['diff_ci95'][0] * 100:.1f} to {t['diff_ci95'][1] * 100:.1f}", f"{t['p_adjusted']:.1e}"]):
            tbl.cell(i, j).text = v
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(15), FONT
    footnote(s, "Exact McNemar on paired outcomes, Newcombe interval for the paired difference, Holm over six tests, N = 200. Source: results/confirmatory_matched/tests.json.")
    return s


def s_a2():
    s = new_slide("Backup: how the Dangerzone surrogate was checked", "Appendix A2")
    text(s, 0.8, 1.9, 11.8, 4.5, ["Output match on held-out images: 48.9 dB (clean), 48.1 dB (attacked).",
         "Direction check along the final perturbation: the real tool's response matches the surrogate's prediction with median cosine 0.993 (16/255) and 0.977 (8/255).",
         "An identity baseline gives about 0.78.",
         "Limit: this checks the directions the attack used, not the real tool's local gradient."], 20)
    footnote(s, "Source: results/surrogate_check/*.json and docs/phase3_plan.md.")
    return s


def s_a3():
    s = new_slide("Backup: status of the experiments on 29 November 2026", "Appendix A3")
    tbl = s.shapes.add_table(7, 2, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.2)).table
    items = [("Matched-budget control and six tests", "Finished"), ("JPEG 50 convergence, 100 images, to 2000 steps", "Finished"),
             ("Checkpoint scoring through real JPEG 50", "Running"), ("Dangerzone convergence arm", "Partial (30 of 100 attacked)"),
             ("Restart and optimizer probes", "Planned"), ("Dangerzone ablation, second model (Qwen2-VL-2B)", "Planned")]
    tbl.cell(0, 0).text, tbl.cell(0, 1).text = "Experiment", "Status"
    for i, (a, b) in enumerate(items, 1):
        tbl.cell(i, 0).text, tbl.cell(i, 1).text = a, b
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(17), FONT
    footnote(s, "Unfinished items are not part of the results tables. Source: docs/PROGRESS.md.")
    return s


BUILD = dict(title=s_title, why=s_why, vlm=s_vlm, adv=s_adv, cdr=s_cdr, question=s_question, pipeline=s_pipeline,
             attackers=s_attackers, setup=s_setup, attack=s_attack, phase1=s_phase1, fair=s_fair, main=s_main, sure=s_sure,
             cdrvsjpeg=s_cdrvsjpeg, converge=s_converge, clean=s_clean, conclude=s_conclude, takeaway=s_takeaway,
             questions=s_questions, a1=s_a1, a2=s_a2, a3=s_a3)


def notes_text(c):
    out = ["A. GIẢI THÍCH CHO NGƯỜI THUYẾT TRÌNH (TIẾNG VIỆT)", c["vi"], "",
           "B. LỜI THOẠI CHÍNH (ENGLISH)", c["en"], "",
           "C. HƯỚNG DẪN TRÌNH BÀY", c["guide"]]
    if c["qa"]:
        out += ["", "D. CÂU HỎI CÓ THỂ GẶP"]
        for q, a, vi in c["qa"]:
            out += [f"Q: {q}", f"A (English): {a}", f"Giải thích (tiếng Việt): {vi}", ""]
    return "\n".join(out).strip()


def main():
    for c in SLIDES:
        s = BUILD[c["id"]]()
        s.notes_slide.notes_text_frame.text = notes_text(c)
    prs.save(HERE / "research_presentation.pptx")

    words = 0
    script = ["# Presentation script (English)", "",
              "Read these lines in order. Each section matches one slide in `research_presentation.pptx`.", ""]
    for i, c in enumerate(SLIDES, 1):
        label = "Backup" if c.get("appendix") else f"Slide {i}"
        script += [f"## {label}: {c['id']}", "", c["en"], ""]
        if not c.get("appendix"):
            words += len(c["en"].split())
    script += ["---", f"Main-talk word count: {words}. At 130 to 140 words per minute this is about {words / 135:.0f} minutes."]
    (HERE / "presentation_script.md").write_text("\n".join(script) + "\n")

    qa = ["# Questions and answers", "", "Answers in English for speaking, explanations in Vietnamese for studying. "
          "Every answer stays within what the data shows. If a question goes beyond it, say: \"We did not test that.\"", ""]
    n = 0
    for c in SLIDES:
        for q, a, vi in c["qa"]:
            n += 1
            qa += [f"## {n}. {q}", f"*Slide: {c['id']}*", "", f"**Answer (English).** {a}", "", f"**Giải thích (tiếng Việt).** {vi}", ""]
    extra = json.load(open(HERE / "extra_qa.json")) if (HERE / "extra_qa.json").exists() else []
    for q, a, vi in extra:
        n += 1
        qa += [f"## {n}. {q}", "", f"**Answer (English).** {a}", "", f"**Giải thích (tiếng Việt).** {vi}", ""]
    (HERE / "presentation_qa.md").write_text("\n".join(qa) + "\n")
    print(f"slides {len(prs.slides)}, main-talk words {words} (~{words / 135:.1f} min), questions {n}")


if __name__ == "__main__":
    main()

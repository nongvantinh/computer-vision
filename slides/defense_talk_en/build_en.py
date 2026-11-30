#!/usr/bin/env python
"""Build defense_talk.pptx (16:9, light academic theme, speaker notes embedded), the script and Q&A.
Chart data come from results/ (read-only). Every text/background pair is checked against WCAG AA
while building; the build fails if a pair is below 4.5:1 (3:1 for large text) or a chart colour is
below 3:1 on the slide background.

    .venv-exp/bin/python slides/defense_talk/build_defense_talk.py
"""
import csv
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from content import SLIDES  # noqa: E402

ASSETS = ROOT / "slides" / "presentation" / "assets"
BG, INK, SEC, ACC, BORDER = "F8FAFC", "111827", "334155", "1D4ED8", "CBD5E1"
T_BLUE, T_AMBER, T_RED, T_GREEN, T_GRAY = "DBEAFE", "FEF3C7", "FEE2E2", "DCFCE7", "E2E8F0"
UNAWARE, AMBER_D, DARK = "475569", "B45309", "0B1220"
LIGHT_ON_DARK, MUTED_ON_DARK = "F8FAFC", "CBD5E1"
FONT = "Calibri"
rgb = lambda h: RGBColor.from_string(h)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
CHECKS: list = []


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(a, b):
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def check(fg, bg, size, bold=False, what=""):
    large = size >= 24 or (size >= 18.66 and bold)
    need = 3.0 if large else 4.5
    r = contrast(fg, bg)
    CHECKS.append((what, fg, bg, size, round(r, 2), r >= need))



import math
FITS = []


def est_height(lines, width_in, size, gap_pt=4, bold=False):
    cpl = max(1, int((width_in * 72) / (size * (0.53 if bold else 0.5))))
    n = 0
    for ln in lines:
        n += max(1, math.ceil(len(ln) / cpl))
    return (n * size * 1.2 + max(0, len(lines) - 1) * gap_pt) / 72


def fit_card(label, w, h, head, body, size, hsize):
    need = 0.16
    inner = w - 0.36
    if head:
        need += est_height([head], inner, hsize, 6, True) + (6 / 72 if body else 0)
    if body:
        need += est_height(body, inner, size)
    if need > h + 0.02:
        FITS.append((label, round(need, 2), h))


def fit_text(label, w, h, lines, size, gap=6):
    need = est_height(lines, w - 0.2, size, gap)
    if need > h + 0.02:
        FITS.append((label, round(need, 2), h))

def text(s, x, y, w, h, lines, size=22, bold=False, color=INK, bg=BG, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, gap=6):
    fit_text((lines if isinstance(lines, list) else [lines])[0][:25], w, h, lines if isinstance(lines, list) else [lines], size, gap)
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    lines = lines if isinstance(lines, list) else [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(gap)
        r = p.add_run()
        r.text = ln
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, FONT
        r.font.color.rgb = rgb(color)
        check(color, bg, size, bold, ln[:30])
    return tb


def card(s, x, y, w, h, head=None, body=None, fill=T_GRAY, color=INK, size=22, hsize=24, line=BORDER, align=PP_ALIGN.LEFT, hcolor=None):
    fit_card((head or (body or [''])[0])[:25], w, h, head, body if isinstance(body, list) else ([body] if body else []), size, hsize)
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.06
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Pt(1.25)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.18)
    tf.margin_top = tf.margin_bottom = Inches(0.08)
    first = True
    if head:
        p = tf.paragraphs[0]; first = False
        p.alignment = align; p.space_after = Pt(6)
        r = p.add_run(); r.text = head
        hc = hcolor or color
        r.font.size, r.font.bold, r.font.name = Pt(hsize), True, FONT
        r.font.color.rgb = rgb(hc)
        check(hc, fill, hsize, True, head[:30])
    for ln in (body if isinstance(body, list) else ([body] if body else [])):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment, p.space_after = align, Pt(4)
        r = p.add_run(); r.text = ln
        r.font.size, r.font.name = Pt(size), FONT
        r.font.color.rgb = rgb(color)
        check(color, fill, size, False, ln[:30])
    return sh


def arrow(s, x, y, w=0.45, h=0.4, color=SEC):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = rgb(color); a.line.fill.background(); a.shadow.inherit = False


def down(s, x, y, w=0.4, h=0.35, color=SEC):
    a = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = rgb(color); a.line.fill.background(); a.shadow.inherit = False


def pic(s, name, x, y, w):
    return s.shapes.add_picture(str(ASSETS / name), Inches(x), Inches(y), width=Inches(w))


def new(title, tag=None, dark=False):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(DARK if dark else BG)
    if not dark:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.16), prs.slide_height)
        bar.fill.solid(); bar.fill.fore_color.rgb = rgb(ACC); bar.line.fill.background()
        if tag:
            text(s, 0.6, 0.28, 9, 0.35, tag.upper(), 16, True, ACC)
        text(s, 0.6, 0.62, 12.2, 1.2, title, 32, True, INK)
    return s


def foot(s, t):
    text(s, 0.6, 6.85, 12.2, 0.5, t, 14, False, SEC)


def style_chart(ch, legend=True):
    ch.font.size, ch.font.name = Pt(16), FONT
    ch.font.color.rgb = rgb(INK)
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(16); ch.legend.font.color.rgb = rgb(INK)
    ch.value_axis.major_gridlines.format.line.color.rgb = rgb(BORDER)
    ch.value_axis.tick_labels.font.size = Pt(16)
    ch.category_axis.tick_labels.font.size = Pt(16)


def series_style(ser, color, fmt='0.0"%"'):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(color)
    ser.data_labels.show_value = True
    ser.data_labels.number_format, ser.data_labels.number_format_is_linked = fmt, False
    ser.data_labels.font.size = Pt(16); ser.data_labels.font.bold = True
    ser.data_labels.font.color.rgb = rgb(INK)
    ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    CHECKS.append(("chart series " + color, color, BG, 0, round(contrast(color, BG), 2), contrast(color, BG) >= 3))


def table(s, x, y, w, rows, widths, size=20, rowh=0.55):
    t = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(rowh * len(rows))).table
    for j, cw in enumerate(widths):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = v
            fill, fg = (ACC, "FFFFFF") if i == 0 else (("FFFFFF" if i % 2 else "F1F5F9"), INK)
            c.fill.solid(); c.fill.fore_color.rgb = rgb(fill)
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size, r.font.name, r.font.bold = Pt(size), FONT, (i == 0)
                    r.font.color.rgb = rgb(fg)
            check(fg, fill, size, i == 0, v[:30])


# ----------------------------------------------------------------------- data (read-only)
RATE = {}
COUNT = {}
for r in csv.DictReader(open(ROOT / "results/confirmatory_matched/rates.csv")):
    RATE[(r["condition"], round(float(r["epsilon"]) * 255))] = float(r["rate"]) * 100
    COUNT[(r["condition"], round(float(r["epsilon"]) * 255))] = (int(r["k"]), int(r["n"]))
TESTS = json.load(open(ROOT / "results/confirmatory_matched/tests.json"))["tests"]
CONV = [r for r in csv.DictReader(open(ROOT / "results/convergence/success_by_step.csv")) if r["attack"] == "jpeg50"]
CLEAN = {(r["run"], r["defense"]): r for r in json.load(open(ROOT / "results/corrected/clean_task.json"))}
vn = lambda x, d=1: f"{x:.{d}f}"


# ----------------------------------------------------------------------- slides (English)
def s_title():
    s = new("", dark=True)
    text(s, 0.9, 1.5, 11.6, 2.7, "Can Content Sanitization Defend Vision-Language Models Against Adversarial Images?", 40, True, LIGHT_ON_DARK, DARK)
    text(s, 0.9, 4.3, 11.6, 0.9, "An empirical evaluation of Dangerzone (CDR) and JPEG under defense-aware attacks", 24, False, MUTED_ON_DARK, DARK)
    text(s, 0.9, 5.6, 11.6, 1.0, ["Nông Văn Tình", "Advanced Computer Vision"], 24, False, LIGHT_ON_DARK, DARK)
    return s


def s_agenda():
    s = new("Presentation outline", "Outline")
    items = [("1", "Introduction & Research Problem", "Slides 3–4"), ("2", "Proposed Approach & Implementation", "Slides 5–8"),
             ("3", "Experimental Setup", "Slide 9"), ("4", "Results & Discussion", "Slides 10–12"),
             ("5", "Conclusion & Future Work", "Slides 13–14")]
    for i, (n, t, r) in enumerate(items):
        y = 1.6 + i * 1.0
        card(s, 0.6, y, 0.9, 0.82, n, None, ACC, "FFFFFF", 24, 28, line=ACC, align=PP_ALIGN.CENTER)
        card(s, 1.65, y, 8.1, 0.82, t, None, T_GRAY, INK, 24, 26)
        card(s, 9.9, y, 2.9, 0.82, r, None, "FFFFFF", INK, 22, 22, align=PP_ALIGN.CENTER)
    foot(s, "Slide 15: References.")
    return s


def s_problem():
    s = new("Small image perturbations can change a VLM's answer. Does sanitizing the image stop them?", "Background & Research Problem")
    card(s, 0.6, 1.95, 2.5, 0.85, "Image + question", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    arrow(s, 3.2, 2.2, 0.4, 0.35)
    card(s, 3.7, 1.95, 2.0, 0.85, "LLaVA [1]", None, ACC, "FFFFFF", 20, 22, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 5.8, 2.2, 0.4, 0.35)
    card(s, 6.3, 1.95, 1.7, 0.85, "Answer", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    pic(s, "ex_clean.png", 0.7, 3.1, 2.6)
    pic(s, "ex_oblivious_adv.png", 4.4, 3.1, 2.6)
    arrow(s, 3.5, 4.2, 0.7, 0.4)
    text(s, 0.6, 5.8, 3.4, 0.9, "Original: the model answers “fish”", 20, True, INK)
    text(s, 4.2, 5.8, 3.8, 0.9, "Perturbed: the model answers “Shih-Tzu”", 20, True, INK)
    text(s, 8.4, 1.9, 4.4, 2.2, ["Systems often compress or rebuild images before the model sees them.", "It is unclear whether this still works when the attacker knows the defense."], 20, False, INK, gap=8)
    card(s, 8.4, 4.2, 4.4, 2.55, "Research question", ["Can content sanitization reliably prevent adversarial manipulation of vision-language models?"], ACC, "FFFFFF", 22, 22, line=ACC)
    foot(s, "Real example, ε = 16/255, picked by a fixed rule. It illustrates the attack and says nothing about how often it succeeds.")
    return s


def s_objectives():
    s = new("Objective: measure how well JPEG and Dangerzone resist defense-aware attacks", "Objectives & Research Gap")
    card(s, 0.6, 1.95, 6.3, 3.7, "Research questions", ["1. Does sanitization reduce attack success?", "2. Is Dangerzone better than JPEG?",
         "3. What changes when the attacker knows the defense?", "4. Does the result depend on the optimization budget?"], T_BLUE, INK, 22, 24, hcolor=ACC)
    for i, (h, b) in enumerate([("Adaptive evaluation [4]", "attacks designed against the defense"), ("JPEG as a defense [5]", "proposed and evaluated before"), ("Image CDR [6]", "image-rebuilding systems already exist")]):
        card(s, 7.1, 1.95 + i * 1.25, 5.7, 1.1, h, [b], T_GRAY, INK, 20, 22)
    card(s, 0.6, 5.85, 12.2, 0.95, None, ["Gap: I found no evaluation of a deployed CDR tool under a defense-aware attack on a VLM (search not exhaustive)."], ACC, "FFFFFF", 22, 22, line=ACC)
    return s


def s_system():
    s = new("The framework takes an image, question, target word and budget, and returns an answer and metrics", "Input, Output & System Architecture")
    card(s, 0.6, 1.85, 3.95, 2.25, "INPUT", ["Image, fixed question", "Target word", "Perturbation budget (ε)", "Defense configuration"], T_BLUE, INK, 20, 24, hcolor=ACC)
    arrow(s, 4.6, 2.8, 0.4, 0.4)
    card(s, 5.05, 1.85, 3.2, 2.25, "PROCESS", ["Generate adversarial image", "Apply defense", "Run VLM, score"], T_GRAY, INK, 20, 24, hcolor=ACC)
    arrow(s, 8.3, 2.8, 0.4, 0.4)
    card(s, 8.75, 1.85, 4.05, 2.25, "OUTPUT", ["VLM answer", "Attack success or failure", "Clean accuracy, statistics"], T_GREEN, INK, 20, 24, hcolor="166534")
    card(s, 0.6, 4.55, 1.6, 1.6, "200 images", None, T_GRAY, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 2.25, 5.15, 0.3, 0.35)
    card(s, 2.6, 4.55, 2.2, 1.6, "Attacks", ["PGD; aware: per defense"], T_BLUE, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 4.85, 5.15, 0.3, 0.35)
    card(s, 5.2, 4.55, 3.5, 0.5, "No defense", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 5.2, 5.15, 3.5, 0.5, "JPEG 50", None, T_AMBER, INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 5.2, 5.75, 3.5, 0.5, "Dangerzone", None, T_BLUE, INK, 20, 20, align=PP_ALIGN.CENTER)
    arrow(s, 8.75, 5.15, 0.3, 0.35)
    card(s, 9.1, 4.55, 1.5, 1.6, "LLaVA", None, ACC, "FFFFFF", 20, 22, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 10.65, 5.15, 0.3, 0.35)
    card(s, 11.0, 4.55, 1.8, 1.6, "Scoring", ["+ statistics"], T_GREEN, INK, 20, 22, align=PP_ALIGN.CENTER)
    foot(s, "Model level: image + question → VLM → answer. Experiment level: the whole pipeline. Aware attacks are optimized per defense; every adversarial image is stored and scored through its real defense.")
    return s


def s_defenses():
    s = new("Removing hidden JPEG compression for a fairer Dangerzone evaluation", "JPEG & Dangerzone Defenses")
    card(s, 0.6, 1.8, 4.0, 1.95, "JPEG 50", ["Lossy compression, Pillow, quality 50"], T_AMBER, INK, 20, 24)
    card(s, 4.8, 1.8, 8.0, 1.95, "Dangerzone [7]", ["Sandbox, rasterize to pixels, rebuild a clean file", "A CDR tool, not a machine-learning model"], T_BLUE, INK, 20, 24)
    card(s, 0.6, 3.95, 6.0, 1.95, "Legacy adapter", ["Image → JPEG 75 → PDF → Dangerzone", "Hidden lossy step; confounded evaluation"], T_RED, INK, 20, 24)
    card(s, 6.8, 3.95, 6.0, 1.95, "Lossless adapter (used)", ["Image → lossless Flate PDF → Dangerzone", "No extra JPEG step; cleaner evaluation"], T_GREEN, INK, 20, 24, hcolor="166534")
    card(s, 0.6, 6.05, 12.2, 0.75, None, ["Lossless refers to the PDF embedding, not the whole Dangerzone transformation."], ACC, "FFFFFF", 20, 22, line=ACC)
    foot(s, "JPEG as a defense: [5] (only its JPEG step is used here, not all of SHIELD). Image CDR: [6].")
    return s


def s_method():
    s = new("A defense-aware attacker optimizes through the defense, using PGD with BPDA", "Threat Model & Attack Methodology")
    card(s, 0.6, 1.85, 6.0, 1.9, "Defense-unaware", ["Crafts the image against the model only", "Defense removes most of the perturbation"], T_GRAY, INK, 20, 24)
    card(s, 6.8, 1.85, 6.0, 1.9, "Defense-aware", ["Optimizes through the defense", "Perturbation is built to survive it"], T_BLUE, INK, 20, 24, hcolor=ACC)
    text(s, 0.6, 3.9, 12.2, 0.45, "PGD [2], 500 iterations:", 22, True, INK)
    chips = ["Image → model", "Compute loss", "Compute gradient", "Update pixels (1/255)", "Project to budget"]
    for i, c in enumerate(chips):
        card(s, 0.6 + i * 2.5, 4.4, 2.25, 0.85, None, [c], T_GRAY if i % 2 == 0 else "FFFFFF", INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 0.6, 5.5, 12.2, 1.3, "BPDA [3]: defenses block gradients", ["Forward: real JPEG, or a fitted linear surrogate for Dangerzone. Backward: a smooth approximation. All reported results are scored through the real defenses."], T_AMBER, INK, 20, 22)
    return s


def s_impl():
    s = new("I built the experimental framework and validation workflow; the core algorithms are existing tools", "Implementation & Contributions")
    card(s, 0.6, 1.95, 3.95, 4.7, "Existing methods and tools", ["LLaVA-1.5-7B [1]", "ImageNet", "Dangerzone [7], JPEG", "PGD [2], BPDA [3]"], T_GRAY, INK, 22, 24)
    card(s, 4.7, 1.95, 4.1, 4.7, "Engineering contributions", ["Differentiable LLaVA wrapper", "Lossless Dangerzone adapter", "PGD + BPDA integration, surrogate", "Resumable runs, reproducibility checks"], T_BLUE, INK, 20, 24, hcolor=ACC)
    card(s, 8.95, 1.95, 3.85, 4.7, "Research contributions", ["Matched-budget comparison", "Hidden JPEG 75 confound found and fixed", "Paired statistics, convergence study"], T_GREEN, INK, 20, 24, hcolor="166534")
    foot(s, "Verified against the repository (src/, scripts/, tests/). No algorithm was invented in this project.")
    return s


def s_setup():
    s = new("Setup: one VLM, 200 images, two defenses, and a 500-step budget for both attackers", "Experimental Setup")
    cards = [("Model", "LLaVA-1.5-7B [1], 4-bit"), ("Data", "200 ImageNet images, 20 classes"), ("Defenses", "JPEG 50 and Dangerzone"),
             ("Budget", "ε = 8/255 and 16/255; 500 steps"), ("Success", "Exact match with the target word"),
             ("Other metrics", "Clean accuracy, paired comparison, 95% CIs")]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + (i % 3) * 4.15, 1.95 + (i // 3) * 2.4, 3.95, 2.2, h, [b], T_GRAY, INK, 22, 24, hcolor=ACC)
    foot(s, "200 images because of GPU cost: 12 to 15 minutes per 500-step attack on a T4.")
    return s


def s_phase1():
    s = new("Two corrections made the comparison valid: hidden JPEG removed, equal 500-step budgets", "Initial Findings & Corrections")
    card(s, 0.6, 1.85, 12.2, 1.05, "Phase 1 (defense-unaware attacker)", ["No defense: 21, 52, 104 of 200 succeed. Through JPEG or Dangerzone: near 0."], T_GRAY, INK, 20, 22)
    card(s, 0.6, 3.05, 6.0, 1.3, "Problem 1: hidden JPEG 75", ["The legacy adapter alone removed 184 of 185 attacks"], T_RED, INK, 20, 22)
    card(s, 0.6, 4.5, 6.0, 1.0, "Fix 1", ["Lossless PDF adapter"], T_GREEN, INK, 20, 22, hcolor="166534")
    card(s, 6.8, 3.05, 6.0, 1.3, "Problem 2: unequal budgets", ["Aware: 500 steps. Unaware: 200 steps"], T_RED, INK, 20, 22)
    card(s, 6.8, 4.5, 6.0, 1.0, "Fix 2", ["Both attackers 500 steps; unaware rerun"], T_GREEN, INK, 20, 22, hcolor="166534")
    card(s, 0.6, 5.65, 12.2, 1.15, "Unaware attacker, 500 steps", ["No defense: 34% (8/255), 83.5% (16/255). JPEG 50: 0/200. Dangerzone: 1/200."], T_GRAY, INK, 20, 22)
    foot(s, "Source: results/corrected, results/runs/obl500s_e08 and obl500s_e16 (exact match).")
    return s


def s_main():
    s = new("Defense-aware attacks achieve substantially higher success than defense-unaware attacks", "Main Experimental Results")
    cats = [("JPEG 50", "jpeg50", 8), ("Dangerzone", "dangerzone_ll", 8), ("JPEG 50", "jpeg50", 16), ("Dangerzone", "dangerzone_ll", 16)]
    cd = CategoryChartData()
    cd.categories = [f"{n}, {e}/255" for n, _, e in cats]
    cd.add_series("Defense-unaware", [round(RATE[(f"obl_{c}", e)], 1) for _, c, e in cats])
    cd.add_series("Defense-aware", [round(RATE[(f"ada_{c}", e)], 1) for _, c, e in cats])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.85), Inches(8.7), Inches(5.0), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Attack success rate (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
    for ser, col in zip(ch.plots[0].series, (UNAWARE, ACC)):
        series_style(ser, col)
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    card(s, 9.5, 1.95, 3.3, 2.6, f"{k} of {n} images", ["Dangerzone, ε = 16/255: model outputs the attacker's target (73%)"], T_BLUE, INK, 20, 28, hcolor=ACC)
    text(s, 9.5, 4.7, 3.3, 2.1, ["Both attackers: 500 steps, 200 paired images, exact match.", "All six paired tests are significant (Holm).", "The JPEG effect at 8/255 (+8.5 points) is small."], 16, False, INK)
    return s


def s_analysis():
    s = new("Attack success grows with the optimization budget, so the defenses cannot be ranked conclusively", "Results Analysis & Limitations")
    cd = CategoryChartData()
    cd.categories = [r["step"] + " steps" for r in CONV]
    cd.add_series("Final iterate", [round(float(r["rate_final"]) * 100, 1) for r in CONV])
    cd.add_series("Best so far", [round(float(r["rate_best"]) * 100, 1) for r in CONV])
    text(s, 0.6, 1.8, 5.9, 0.5, "JPEG 50 attack, 100 images, ε = 16/255", 18, True, INK)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(2.3), Inches(6.0), Inches(4.55), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 60, 0
    for ser, col in zip(ch.plots[0].series, (AMBER_D, UNAWARE)):
        series_style(ser, col, '0"%"')
    d = {t["epsilon"]: t for t in TESTS if t["id"].startswith("cdr_vs_jpeg")}
    t8, t16 = d[0.031372549], d[0.062745098]
    card(s, 6.8, 1.85, 6.0, 1.05, "Dangerzone vs JPEG 50 (aware)", [f"+{vn(t8['diff_a_minus_b'] * 100)} pts (8/255), +{vn(t16['diff_a_minus_b'] * 100)} pts (16/255)"], T_BLUE, INK, 20, 22)
    card(s, 6.8, 2.95, 6.0, 1.05, "500 steps is a budget, not a limit", ["JPEG 50: 21% rises to 37% at 2000 steps"], T_AMBER, INK, 20, 22)
    card(s, 6.8, 4.05, 6.0, 1.65, "Clean images", ["Accepted-set accuracy 68.5%, same in all three conditions; answer set defined post hoc"], T_GRAY, INK, 20, 22)
    card(s, 6.8, 5.75, 6.0, 1.15, "Limitations", ["One VLM, one CDR tool, not converged"], T_RED, INK, 20, 22)
    return s


def s_conclude():
    s = new("Sanitizing a file is not the same as making a model robust", "Conclusion")
    cards = [("Main finding", ["Defense-aware attacks achieved substantially higher success than defense-unaware attacks"]),
             ("Not established", ["A general robustness ranking of Dangerzone and JPEG: attack strength and approximation quality may affect the comparison"]),
             ("Implication", ["Evaluate preprocessing defenses against sufficiently strong, defense-aware attacks"])]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + i * 4.15, 1.85, 3.95, 3.0, h, b, [T_GREEN, T_AMBER, T_BLUE][i], INK, 20, 24)
    card(s, 0.6, 5.05, 12.2, 1.85, "Content sanitization does not automatically guarantee adversarial robustness.", ["File sanitization and adversarial robustness are different security properties."], ACC, "FFFFFF", 22, 24, line=ACC)
    return s


def s_future():
    s = new("Future work: stronger attacks, other models, an ablation of the CDR pipeline, and broader evaluation", "Future Work")
    items = [("Stronger adaptive attacks", "Longer budgets, restarts, other optimizers; finish the Dangerzone convergence study", T_AMBER),
             ("Cross-model validation", "Repeat the experiments on another VLM, e.g. Qwen2-VL-2B", T_BLUE),
             ("CDR pipeline ablation", "Separate Dangerzone from PDF wrapping and rasterization", T_GRAY),
             ("Broader security evaluation", "More datasets, CDR tools and visual attack types", T_GREEN)]
    for i, (h, b, c) in enumerate(items):
        card(s, 0.6 + (i % 2) * 6.2, 1.95 + (i // 2) * 2.5, 6.0, 2.3, h, [b], c, INK, 22, 26)
    foot(s, "Convergence for Dangerzone has only the 500-step point so far, so no ranking conclusion is drawn.")
    return s


REFS = [
    "[1] H. Liu, C. Li, Y. Li, and Y. J. Lee, “Improved baselines with visual instruction tuning,” in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2024, pp. 26296–26306.",
    "[2] A. Madry, A. Makelov, L. Schmidt, D. Tsipras, and A. Vladu, “Towards deep learning models resistant to adversarial attacks,” arXiv:1706.06083, 2017.",
    "[3] A. Athalye, N. Carlini, and D. Wagner, “Obfuscated gradients give a false sense of security: Circumventing defenses to adversarial examples,” arXiv:1802.00420, 2018.",
    "[4] F. Tramèr, N. Carlini, W. Brendel, and A. Madry, “On adaptive attacks to adversarial example defenses,” arXiv:2002.08347, 2020.",
    "[5] N. Das et al., “Shield: Fast, practical defense and vaccination for deep learning using JPEG compression,” arXiv:1802.06816, 2018.",
    "[6] E. Belkind, R. Dubin, and A. Dvir, “Open image content disarm and reconstruction,” arXiv:2307.14057, 2023.",
    "[7] Freedom of the Press Foundation, “Dangerzone,” software, GitHub: https://github.com/freedomofpress/dangerzone.",
]


def s_refs():
    s = new("References", "References")
    text(s, 0.6, 1.5, 12.2, 5.2, REFS, 16, False, INK, gap=10)
    foot(s, "Project results are taken from results/ and are not listed here.")
    return s


BUILD = dict(title=s_title, agenda=s_agenda, problem=s_problem, objectives=s_objectives, system=s_system, defenses=s_defenses,
             method=s_method, impl=s_impl, setup=s_setup, phase1=s_phase1, main=s_main, analysis=s_analysis,
             conclude=s_conclude, future=s_future, refs=s_refs)


def notes_text(c):
    out = [f"THỜI LƯỢNG ĐỀ XUẤT: {c['dur']}", "", "A. GIẢI THÍCH (ĐIỀU CẦN HIỂU VÀ CHI TIẾT KỸ THUẬT)", c["gt"], "", "B. LỜI THOẠI (TIẾNG VIỆT)", c["lt"], "", "C. CÂU CHUYỂN SANG SLIDE SAU", c["tr"]]
    if c["qa"]:
        out += ["", "D. Q&A: CÂU HỎI CÓ THỂ GẶP"]
        for q, a in c["qa"]:
            out += [f"Hỏi: {q}", f"Trả lời: {a}", ""]
    return "\n".join(out).strip()


def main():
    for c in SLIDES:
        s = BUILD[c["id"]]()
        s.notes_slide.notes_text_frame.text = notes_text(c)
    fails = [c for c in CHECKS if not c[5]]
    print(f"contrast checks: {len(CHECKS)}, failures: {len(fails)}; fit warnings: {len(FITS)}")
    for f in fails:
        print("  CONTRAST", f)
    for f in FITS:
        print("  FIT", f)
    if fails or FITS:
        raise SystemExit(1)
    prs.save(HERE / "defense_talk_en.pptx")
    words = sum(len(c["lt"].split()) for c in SLIDES)
    print(f"slides {len(prs.slides)}, notes words {words} (~{words / 160:.1f} to {words / 140:.1f} min)")


if __name__ == "__main__":
    main()

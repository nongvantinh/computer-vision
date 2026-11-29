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


def text(s, x, y, w, h, lines, size=22, bold=False, color=INK, bg=BG, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, gap=6):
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
    text(s, 0.6, 6.88, 12.2, 0.45, t, 16, False, SEC)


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
vn = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")


# ----------------------------------------------------------------------- slides
def s_title():
    s = new("", dark=True)
    text(s, 0.9, 1.6, 11.6, 2.6, "Làm sạch ảnh có ngăn được thao túng đối kháng nhằm vào mô hình thị giác-ngôn ngữ không?", 40, True, LIGHT_ON_DARK, DARK)
    text(s, 0.9, 4.3, 11.6, 0.9, "Tấn công biết cơ chế phòng thủ nhằm vào CDR (Dangerzone) và nén JPEG", 24, False, MUTED_ON_DARK, DARK)
    text(s, 0.9, 5.6, 11.6, 1.0, ["Nông Văn Tình", "Thị giác máy tính nâng cao"], 24, False, LIGHT_ON_DARK, DARK)
    return s


def s_background():
    s = new("Mô hình thị giác-ngôn ngữ trả lời dựa trên ảnh, nên một ảnh bị can thiệp có thể làm câu trả lời sai", "Bối cảnh")
    card(s, 0.7, 1.95, 2.4, 1.0, "Ảnh", None, T_GRAY, INK, 22, 24, align=PP_ALIGN.CENTER)
    card(s, 0.7, 3.05, 2.4, 1.0, "Câu hỏi", None, T_GRAY, INK, 22, 24, align=PP_ALIGN.CENTER)
    arrow(s, 3.25, 2.85, 0.6, 0.45)
    card(s, 4.0, 2.2, 3.0, 1.55, "LLaVA-1.5-7B", ["mô hình thị giác-ngôn ngữ"], ACC, "FFFFFF", 20, 24, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 7.15, 2.85, 0.6, 0.45)
    card(s, 7.9, 2.35, 2.3, 1.25, "Câu trả lời", ["một từ"], T_GRAY, INK, 20, 24, align=PP_ALIGN.CENTER)
    text(s, 10.5, 2.1, 2.4, 1.8, "Ví dụ bên dưới là ảnh thật từ thí nghiệm.", 20, False, SEC)
    pic(s, "ex_clean.png", 0.9, 4.2, 2.2)
    pic(s, "ex_oblivious_adv.png", 6.4, 4.2, 2.2)
    text(s, 3.3, 4.45, 3.0, 1.4, ["Ảnh gốc:", "mô hình nói “fish”"], 22, True, INK)
    text(s, 8.8, 4.45, 4.2, 1.4, ["Sau khi đổi pixel rất nhẹ:", "mô hình nói “Shih-Tzu”"], 22, True, INK)
    foot(s, "Ví dụ thật, epsilon = 16/255, chọn theo quy tắc cố định: minh họa cách tấn công, không cho biết tần suất.")
    return s


def s_problem():
    s = new("Vấn đề: chưa rõ việc làm sạch ảnh có còn hiệu quả khi kẻ tấn công biết cách làm sạch", "Phát biểu vấn đề")
    text(s, 0.7, 1.95, 6.9, 4.5, ["Một thay đổi nhỏ ở pixel có thể đổi câu trả lời của AI.",
                                  "Hệ thống thường xử lý ảnh trước: nén, dựng lại tệp (CDR).",
                                  "Ta chưa thể mặc nhiên cho rằng bước đó chặn được kẻ tấn công biết nó.",
                                  "Cần đo, không giả định."], 24, False, INK, gap=14)
    card(s, 8.0, 1.95, 4.7, 4.3, "Câu hỏi nghiên cứu", ["Làm sạch nội dung có ngăn được thao túng đối kháng nhằm vào mô hình thị giác-ngôn ngữ một cách đáng tin cậy không?"],
         ACC, "FFFFFF", 24, 24, line=ACC)
    return s


def s_objectives():
    s = new("Mục tiêu: đo hiệu quả của hai cách làm sạch khi kẻ tấn công không biết và khi biết chúng", "Mục tiêu và câu hỏi")
    card(s, 0.7, 1.95, 7.2, 4.6, "Bốn câu hỏi nghiên cứu",
         ["1. Làm sạch có giảm tần suất tấn công thành công không?", "2. Dangerzone có tốt hơn nén JPEG không?",
          "3. Điều gì thay đổi khi kẻ tấn công biết phòng thủ?", "4. Kết quả có phụ thuộc vào thời gian tối ưu không?"], T_BLUE, INK, 22, 24)
    card(s, 8.2, 1.95, 4.5, 2.1, "Mục tiêu chính", ["Đo mức giảm hiệu quả của JPEG và Dangerzone trước kẻ tấn công biết phòng thủ."], T_GRAY, INK, 20, 22)
    card(s, 8.2, 4.25, 4.5, 2.3, "Phạm vi", ["Một mô hình, 200 ảnh, ép một từ vô hại đã chọn. Không kiểm tra nội dung có hại."], T_AMBER, INK, 20, 22)
    return s


def s_related():
    s = new("Tài liệu khuyến nghị đánh giá bằng tấn công thích ứng; chưa thấy đánh giá cho CDR đã triển khai trên VLM", "Nghiên cứu liên quan và khoảng trống")
    items = [("Đánh giá thích ứng", "Carlini và cs. 2019; Tramèr và cs. 2020: thử phòng thủ bằng tấn công thiết kế cho nó."),
             ("Biến đổi đầu vào", "Das và cs. 2018 (JPEG); Räber và cs. 2025: tấn công thích ứng phòng thủ dựa trên nén, trên ảnh."),
             ("Mô hình thị giác-ngôn ngữ", "Zhang và cs. 2026: tấn công VLM khớp với suy luận có nén token."),
             ("CDR", "Dangerzone: công cụ dùng thực tế, thiết kế chống mã độc trong tệp.")]
    for i, (h, b) in enumerate(items):
        card(s, 0.7 + (i % 2) * 6.15, 1.95 + (i // 2) * 1.95, 5.9, 1.8, h, [b], T_GRAY, INK, 20, 22)
    card(s, 0.7, 5.95, 12.05, 0.85, None, ["Khoảng trống: trong các bài đã đọc, chưa có bài đánh giá một công cụ CDR đã triển khai dưới tấn công biết phòng thủ trên VLM."],
         ACC, "FFFFFF", 22, 22, line=ACC)
    foot(s, "Phạm vi tìm kiếm chưa đầy đủ. Mỗi bài trích dẫn đã được mở và kiểm tra: docs/literature_notes.md.")
    return s


def s_io():
    s = new("Hệ thống nhận ảnh, câu hỏi, từ mục tiêu và ngân sách nhiễu, rồi trả về câu trả lời và các số đo", "Đầu vào và đầu ra")
    card(s, 0.6, 1.85, 3.7, 3.3, "ĐẦU VÀO", ["Ảnh gốc", "Câu hỏi cố định", "Từ mục tiêu", "Ngân sách nhiễu (epsilon)", "Cấu hình phòng thủ"], T_BLUE, INK, 22, 24, hcolor=ACC)
    arrow(s, 4.4, 3.3, 0.5, 0.45)
    card(s, 5.0, 1.85, 3.7, 3.3, "XỬ LÝ", ["1. Tạo ảnh đối kháng", "2. Đưa ảnh qua phòng thủ", "3. Chạy VLM", "4. Chấm kết quả"], T_GRAY, INK, 22, 24, hcolor=ACC)
    arrow(s, 8.8, 3.3, 0.5, 0.45)
    card(s, 9.4, 1.85, 3.4, 3.3, "ĐẦU RA", ["Câu trả lời của VLM", "Thành công hay thất bại", "Độ chính xác ảnh sạch", "So sánh thống kê"], T_GREEN, INK, 22, 24, hcolor="166534")
    card(s, 0.6, 5.4, 6.0, 1.35, "Cấp mô hình", ["Ảnh + câu hỏi → VLM → câu trả lời"], T_GRAY, INK, 22, 22)
    card(s, 6.8, 5.4, 6.0, 1.35, "Cấp thí nghiệm", ["Cả bốn bước ở trên, cho 200 ảnh"], T_GRAY, INK, 22, 22)
    return s


def s_arch():
    s = new("Kiến trúc: một tấn công được lưu một lần, rồi đi qua ba nhánh phòng thủ tới cùng một mô hình", "Kiến trúc hệ thống")
    card(s, 0.5, 2.6, 1.9, 1.6, "200 ảnh", ["ImageNet"], T_GRAY, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 2.45, 3.2, 0.35, 0.35)
    card(s, 2.85, 2.6, 2.1, 1.6, "Tạo tấn công", ["PGD, lưu mảng"], T_BLUE, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 5.0, 3.2, 0.35, 0.35)
    card(s, 5.4, 1.9, 3.3, 0.95, "Không phòng thủ", None, T_GRAY, INK, 20, 22, align=PP_ALIGN.CENTER)
    card(s, 5.4, 3.0, 3.3, 0.95, "JPEG 50", None, T_AMBER, INK, 20, 22, align=PP_ALIGN.CENTER)
    card(s, 5.4, 4.1, 3.3, 1.2, "Dangerzone", ["PDF không nén → ảnh điểm"], T_BLUE, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 8.75, 3.2, 0.35, 0.35)
    card(s, 9.15, 2.6, 1.7, 1.6, "LLaVA", None, ACC, "FFFFFF", 20, 22, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 10.9, 3.2, 0.35, 0.35)
    card(s, 11.3, 2.6, 1.6, 1.6, "Chấm điểm", ["thống kê"], T_GREEN, INK, 20, 22, align=PP_ALIGN.CENTER)
    text(s, 0.6, 5.55, 12.2, 1.2, ["Ảnh tấn công lưu không mất dữ liệu và dùng lại cho mọi phòng thủ.",
                                   "Mỗi công việc ghi kết quả riêng, nên Colab ngắt chỉ mất tối đa một công việc."], 20, False, INK)
    return s


def s_defenses():
    s = new("Hai phòng thủ khác bản chất: JPEG nén mất dữ liệu, Dangerzone dựng lại tệp từ ảnh điểm", "Cơ chế phòng thủ")
    card(s, 0.6, 1.95, 4.0, 3.6, "JPEG 50", ["Nén mất dữ liệu", "Bỏ chi tiết tần số cao", "Dùng Pillow, chất lượng 50"], T_AMBER, INK, 22, 24)
    card(s, 4.8, 1.95, 4.0, 3.6, "Dangerzone (CDR)", ["Mở tệp trong sandbox", "Chuyển thành ảnh điểm", "Dựng lại tệp sạch", "Không phải mô hình học máy"], T_BLUE, INK, 22, 24)
    card(s, 9.0, 1.95, 3.8, 3.6, "Adapter không nén", ["Dangerzone cần PDF", "Adapter đầu ngầm nén JPEG 75", "Adapter mới nhúng pixel nguyên vẹn"], T_GRAY, INK, 22, 24)
    card(s, 0.6, 5.8, 12.2, 0.9, None, ["Mọi số liệu Dangerzone trong bài dùng adapter không nén."], ACC, "FFFFFF", 22, 22, line=ACC)
    return s


def s_threat():
    s = new("Hai kẻ tấn công: một không biết cơ chế phòng thủ, một đưa nó vào quá trình tối ưu", "Mô hình đe dọa")
    for i, (head, steps, res, fill) in enumerate([
        ("Không biết phòng thủ", ["Tạo tấn công chỉ dựa trên mô hình", "Phòng thủ làm sạch ảnh", "Mô hình trả lời"], "Phần lớn thay đổi bị xóa", T_GRAY),
        ("Biết phòng thủ", ["Tạo tấn công xuyên qua phòng thủ", "Phòng thủ làm sạch ảnh", "Mô hình trả lời"], "Thay đổi được thiết kế để sống sót", T_BLUE)]):
        x = 0.6 + i * 6.3
        text(s, x, 1.9, 5.8, 0.5, head, 26, True, INK)
        for j, st in enumerate(steps):
            card(s, x, 2.5 + j * 1.05, 5.8, 0.9, None, [st], fill if j == 0 else "FFFFFF", INK, 22, 22)
        card(s, x, 5.75, 5.8, 0.85, None, [res], T_RED if i == 0 else T_GREEN, INK, 22, 22)
    foot(s, "Cả hai đều có trọng số mô hình (white-box). Giống sao chìa khóa khi ổ khóa đã đổi, so với thử chìa khóa trên đúng ổ khóa mới.")
    return s


def s_attack():
    s = new("Tấn công là một vòng lặp 500 lần; BPDA giúp vòng lặp chạy xuyên qua phòng thủ", "Phương pháp tấn công")
    steps = ["Ảnh → mô hình", "Đo khoảng cách tới từ mục tiêu (loss)", "Tìm hướng đổi pixel làm loss giảm (gradient)", "Đổi mỗi pixel 1/255", "Giữ trong ngân sách, lặp lại"]
    for i, t in enumerate(steps):
        card(s, 0.6, 1.9 + i * 0.85, 6.2, 0.72, None, [t], T_GRAY if i % 2 == 0 else "FFFFFF", INK, 20, 20)
    card(s, 0.6, 6.15, 6.2, 0.6, None, ["x ← clip( x − α · dấu(∇ loss) ),  α = 1/255"], T_BLUE, INK, 20, 20)
    text(s, 7.2, 1.9, 5.6, 0.8, "Phòng thủ chặn gradient. BPDA vượt qua:", 22, True, INK)
    card(s, 7.2, 2.7, 5.6, 1.6, "Chiều xuôi", ["qua JPEG thật, hoặc mô hình thay thế đã fit cho Dangerzone"], T_AMBER, INK, 20, 22)
    card(s, 7.2, 4.5, 5.6, 1.4, "Chiều ngược", ["qua một xấp xỉ trơn của phòng thủ"], T_GRAY, INK, 20, 22)
    text(s, 7.2, 6.05, 5.6, 0.8, "Mô hình thay thế chỉ dẫn đường. Kết quả cuối chấm qua Dangerzone thật.", 18, True, INK)
    return s


def s_impl():
    s = new("Tôi dựng hệ thống thí nghiệm và quy trình kiểm chứng; các thuật toán nền là công cụ có sẵn", "Triển khai và đóng góp")
    card(s, 0.6, 1.95, 4.6, 4.7, "Có sẵn", ["LLaVA-1.5-7B", "ImageNet", "Dangerzone, JPEG (Pillow)", "Thuật toán PGD và BPDA"], T_GRAY, INK, 22, 24)
    card(s, 5.4, 1.95, 7.4, 4.7, "Do tôi thực hiện trong dự án", ["Pipeline thí nghiệm chạy lại được, lưu theo công việc",
         "Bộ bọc LLaVA khả vi, adapter phòng thủ không nén", "Tích hợp PGD + BPDA, surrogate đã kiểm tra", "Chạy và tiếp tục thí nghiệm trên Colab",
         "Chấm điểm, thống kê, biểu đồ", "Phát hiện và sửa yếu tố gây nhiễu; kiểm tra tái lập"], T_BLUE, INK, 22, 24, hcolor=ACC)
    foot(s, "Đã kiểm chứng từ code: src/, scripts/, tests/ (186 kiểm thử). Không có thuật toán nào do tôi phát minh.")
    return s


def s_setup():
    s = new("Thiết lập: một mô hình, 200 ảnh, hai phòng thủ, và cùng 500 bước cho cả hai kẻ tấn công", "Thiết lập thí nghiệm")
    cards = [("Mô hình", "LLaVA-1.5-7B, 4-bit"), ("Dữ liệu", "200 ảnh ImageNet, 20 lớp"), ("Phòng thủ", "JPEG 50 và Dangerzone"),
             ("Ngân sách nhiễu", "epsilon 8/255 và 16/255"), ("Tấn công", "500 bước, biết hoặc không biết phòng thủ"), ("Thành công", "Đáp án trùng đúng từ mục tiêu")]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + (i % 3) * 4.15, 1.95 + (i // 3) * 2.45, 3.95, 2.25, h, [b], T_GRAY, INK, 22, 24, hcolor=ACC)
    foot(s, "200 ảnh vì chi phí GPU: 12 đến 15 phút cho mỗi tấn công 500 bước trên T4.")
    return s


def s_metrics():
    s = new("Năm thước đo cho biết tấn công có thành công không và phòng thủ có làm hỏng việc dùng bình thường không", "Thước đo đánh giá")
    cards = [("Tỷ lệ thành công", "đáp án trùng đúng từ mục tiêu"), ("Chính xác trên ảnh sạch", "tập đáp án chấp nhận; đúng tên lớp"),
             ("Giữ nguyên đáp án", "đáp án sạch có đổi không"), ("So sánh ghép cặp", "mỗi ảnh tự làm đối chứng"), ("Khoảng tin cậy 95%", "độ bất định của tỷ lệ")]
    for i, (h, b) in enumerate(cards):
        w = 3.95 if i < 3 else 6.0
        x = 0.6 + i * 4.15 if i < 3 else 0.6 + (i - 3) * 6.2
        y = 1.95 if i < 3 else 4.35
        card(s, x, y, w, 2.15, h, [b], T_GRAY, INK, 22, 24, hcolor=ACC)
    return s


def s_phase1():
    s = new("Giai đoạn 1: phòng thủ trông hoàn hảo, nhưng kẻ tấn công không biết phòng thủ và adapter có JPEG ẩn", "Phát hiện ban đầu")
    pic(s, "ex_oblivious_adv.png", 0.7, 1.95, 2.5)
    arrow(s, 3.3, 3.0, 0.5, 0.45)
    pic(s, "ex_after_dangerzone.png", 3.9, 1.95, 2.5)
    text(s, 0.6, 4.55, 2.9, 0.8, "Không phòng thủ: “Shih-Tzu”", 18, True, INK)
    text(s, 3.8, 4.55, 2.8, 0.8, "Sau Dangerzone: “Cat”", 18, True, INK)
    card(s, 7.0, 1.95, 5.8, 1.5, "Không phòng thủ: 21, 52, 104 trên 200 ảnh", ["Qua JPEG hoặc Dangerzone: gần 0"], T_GRAY, INK, 22, 24)
    card(s, 7.0, 3.65, 5.8, 1.3, "Vấn đề 1", ["Kẻ tấn công không biết phòng thủ"], T_AMBER, INK, 22, 24)
    card(s, 7.0, 5.15, 5.8, 1.5, "Vấn đề 2", ["Adapter đầu có JPEG 75 ẩn, riêng nó đã loại 184/185 tấn công"], T_RED, INK, 22, 24)
    foot(s, "Số liệu giai đoạn 1: so khớp chính xác, tấn công 200 bước, ngân sách 4, 8, 16/255 (results/corrected). Ảnh: ví dụ thật.")
    return s


def s_fixed():
    s = new("Sửa thiết kế: so tấn công biết và không biết phòng thủ ở cùng 500 bước", "Thiết kế đã hiệu chỉnh")
    card(s, 0.6, 1.95, 5.95, 1.6, "Trước", ["Biết phòng thủ: 500 bước", "Không biết: 200 bước"], T_RED, INK, 22, 24)
    card(s, 6.8, 1.95, 5.95, 1.6, "Sau", ["Biết phòng thủ: 500 bước", "Không biết: 500 bước, chạy lại"], T_GREEN, INK, 22, 24)
    text(s, 0.6, 3.8, 12.2, 0.5, "Kẻ tấn công 500 bước không biết phòng thủ vẫn mạnh khi không có gì cản:", 22, True, INK)
    stats = [("Không phòng thủ, 8/255", "68/200 (34%)"), ("Không phòng thủ, 16/255", "167/200 (83,5%)"), ("Qua JPEG 50", "0/200"), ("Qua Dangerzone", "1/200")]
    for i, (h, b) in enumerate(stats):
        card(s, 0.6 + i * 3.1, 4.5, 2.95, 1.9, h, [b], T_GRAY, INK, 24, 20)
    foot(s, "Nguồn: results/runs/obl500s_e08, obl500s_e16. Tiếp tục từ mảng 200 bước không đạt kiểm tra tương đương đặt trước.")
    return s


def s_main():
    s = new("Kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn, qua cả JPEG 50 và Dangerzone", "Kết quả chính")
    cats = [("JPEG 50", "jpeg50", 8), ("Dangerzone", "dangerzone_ll", 8), ("JPEG 50", "jpeg50", 16), ("Dangerzone", "dangerzone_ll", 16)]
    cd = CategoryChartData()
    cd.categories = [f"{n}, {e}/255" for n, _, e in cats]
    cd.add_series("Kẻ tấn công không biết phòng thủ", [round(RATE[(f"obl_{c}", e)], 1) for _, c, e in cats])
    cd.add_series("Kẻ tấn công biết phòng thủ", [round(RATE[(f"ada_{c}", e)], 1) for _, c, e in cats])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.9), Inches(8.6), Inches(4.9), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Tỷ lệ thành công (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
    for ser, col in zip(ch.plots[0].series, (UNAWARE, ACC)):
        series_style(ser, col)
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    card(s, 9.4, 1.95, 3.4, 2.2, f"{k} trên {n} ảnh", ["Dangerzone thật, 16/255: mô hình nói đúng từ của kẻ tấn công (73%)"], T_BLUE, INK, 20, 28, hcolor=ACC)
    text(s, 9.4, 4.4, 3.4, 2.4, ["N = 200 ảnh ghép cặp, 500 bước mỗi tấn công, so khớp chính xác.", "Cả sáu kiểm định đều có ý nghĩa (Holm)."], 18, False, INK)
    return s


def s_analysis():
    s = new("Dangerzone bị vượt qua dễ hơn JPEG 50 dưới tấn công này, nhưng chưa đủ để kết luận JPEG luôn mạnh hơn", "Phân tích kết quả")
    cd = CategoryChartData()
    cd.categories = ["8/255", "16/255"]
    cd.add_series("JPEG 50", [round(RATE[("ada_jpeg50", e)], 1) for e in (8, 16)])
    cd.add_series("Dangerzone (adapter không nén)", [round(RATE[("ada_dangerzone_ll", e)], 1) for e in (8, 16)])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.9), Inches(6.4), Inches(4.9), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.has_title = False
    for ser, col in zip(ch.plots[0].series, (AMBER_D, ACC)):
        series_style(ser, col)
    d = {t["epsilon"]: t for t in TESTS if t["id"].startswith("cdr_vs_jpeg")}
    t8, t16 = d[0.031372549], d[0.062745098]
    card(s, 7.2, 1.95, 5.6, 1.45, "Dangerzone hơn JPEG 50", [f"+{vn(t8['diff_a_minus_b'] * 100)} điểm ở 8/255, +{vn(t16['diff_a_minus_b'] * 100)} điểm ở 16/255"], T_BLUE, INK, 20, 22)
    card(s, 7.2, 3.55, 5.6, 1.4, "Biết phòng thủ có cải thiện?", [f"Có. JPEG: +{vn(8.5)} và +{vn(21.0)}. Dangerzone: +{vn(27.5)} và +{vn(72.5)} điểm"], T_GRAY, INK, 20, 22)
    card(s, 7.2, 5.1, 5.6, 1.65, "Giới hạn", ["Hai phòng thủ dùng hai xấp xỉ khác nhau, và tấn công JPEG chưa hội tụ"], T_AMBER, INK, 20, 22)
    return s


def s_converge():
    s = new("Nếu kẻ tấn công tối ưu lâu hơn, tỷ lệ thành công qua JPEG 50 tăng từ 21% lên 37%", "Ảnh hưởng của số bước")
    cd = CategoryChartData()
    cd.categories = [r["step"] + " bước" for r in CONV]
    cd.add_series("Ảnh cuối vòng lặp", [round(float(r["rate_final"]) * 100, 1) for r in CONV])
    cd.add_series("Tốt nhất từng đạt", [round(float(r["rate_best"]) * 100, 1) for r in CONV])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.9), Inches(7.4), Inches(4.9), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 60, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Thành công qua JPEG 50 (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
    for ser, col in zip(ch.plots[0].series, (AMBER_D, UNAWARE)):
        series_style(ser, col, '0"%"')
    card(s, 8.2, 1.95, 4.6, 1.7, "Quy tắc đặt trước", ["Tăng hơn 15 điểm nghĩa là 500 bước chưa đủ. Kết quả: +16."], T_AMBER, INK, 20, 22)
    card(s, 8.2, 3.85, 4.6, 1.5, "500 bước là một ngân sách", ["không phải giới hạn"], T_GRAY, INK, 22, 22)
    text(s, 8.2, 5.55, 4.6, 1.3, "100 ảnh, 16/255. Nhánh Dangerzone vẫn đang chạy.", 18, False, INK)
    return s


def s_discuss():
    s = new("Kết quả cho thấy khoảng cách giữa tấn công thường và tấn công biết phòng thủ; phạm vi còn hẹp", "Thảo luận và hạn chế")
    card(s, 0.6, 1.95, 4.0, 4.7, "Đã quan sát", ["Biết phòng thủ thành công nhiều hơn hẳn", "Dangerzone bị vượt qua dễ hơn JPEG 50 dưới tấn công này"], T_GREEN, INK, 22, 24)
    card(s, 4.8, 1.95, 4.0, 4.7, "Chưa chứng minh", ["Mọi CDR đều thất bại", "JPEG luôn tốt hơn", "Đúng với mô hình, tác vụ khác"], T_RED, INK, 22, 24)
    card(s, 9.0, 1.95, 3.8, 4.7, "Hạn chế", ["Một VLM, một tác vụ", "Một công cụ CDR", "Tấn công chưa hội tụ", "Chưa kiểm tra mọi prompt injection"], T_AMBER, INK, 22, 24)
    return s


def s_conclude():
    s = new("Làm sạch nội dung không tự động bảo đảm độ bền trước thao túng đối kháng", "Đóng góp và kết luận")
    cards = [("Đóng góp thực nghiệm", ["So sánh cùng 500 bước qua phòng thủ thật", "Phát hiện và sửa JPEG 75 ẩn"]),
             ("Đóng góp kỹ thuật", ["Pipeline chạy lại được", "Adapter không nén, surrogate đã kiểm tra"]),
             ("Kết luận khoa học", ["Làm sạch tệp khác với độ bền đối kháng", "Cần đánh giá bằng tấn công biết phòng thủ"])]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + i * 4.15, 1.95, 3.95, 3.5, h, b, T_BLUE if i < 2 else T_GREEN, INK, 22, 24)
    card(s, 0.6, 5.7, 12.2, 1.0, None, ["Không kết luận “CDR vô dụng” hay “JPEG luôn tốt hơn”."], ACC, "FFFFFF", 24, 24, line=ACC)
    return s


def s_future():
    s = new("Hướng phát triển: hoàn tất nhánh đang chạy, rồi mở rộng sang mô hình và phòng thủ khác", "Hướng phát triển")
    card(s, 0.6, 1.95, 3.9, 4.8, "Đã xong", ["So sánh 500 so với 500", "Kiểm tra surrogate", "Hội tụ JPEG 50"], T_GREEN, INK, 22, 24)
    card(s, 4.7, 1.95, 3.9, 4.8, "Đang chạy", ["Hội tụ Dangerzone (30/100 ảnh)", "Chấm checkpoint", "Khởi tạo lại, biến thể tối ưu"], T_AMBER, INK, 22, 24)
    card(s, 8.8, 1.95, 4.0, 4.8, "Dự kiến", ["(chưa có kết quả)", "Thêm VLM: Qwen2-VL-2B", "Tấn công mạnh hơn", "Tách Dangerzone khỏi PDF", "Thêm CDR, chữ trong ảnh, dữ liệu"], T_GRAY, INK, 22, 24)
    return s


def s_takeaway():
    s = new("", dark=True)
    text(s, 0.9, 0.8, 11.5, 0.8, "Ba thông điệp cần nhớ", 32, True, LIGHT_ON_DARK, DARK)
    for i, t in enumerate(["Làm sạch đầu vào và độ bền đối kháng là hai tính chất bảo mật khác nhau.", "Cần đánh giá phòng thủ bằng kẻ tấn công biết nó.",
                           "Tuyên bố về độ bền phải dựa trên thí nghiệm có kiểm soát."]):
        text(s, 0.9, 2.0 + i * 1.5, 11.5, 1.3, f"{i + 1}. {t}", 28, False, LIGHT_ON_DARK, DARK)
    return s


def s_a1():
    s = new("Phụ lục: sáu kiểm định cặp đã đăng ký đều bác bỏ giả thuyết không", "Phụ lục A1")
    order = sorted(TESTS, key=lambda t: (t["epsilon"], t["id"]))
    rows = [["So sánh", "Ngân sách", "Chênh lệch", "Khoảng tin cậy 95%", "p sau Holm"]]
    for t in order:
        n = t["id"].split("@")[0]
        n = n.replace("adaptive_vs_oblivious[", "Biết vs không biết, ").replace("cdr_vs_jpeg_adaptive[", "").replace("]", "")
        n = n.replace("dangerzone_ll vs jpeg50", "Dangerzone vs JPEG 50").replace("jpeg50", "JPEG 50").replace("dangerzone_ll", "Dangerzone")
        rows.append([n, f"{round(t['epsilon'] * 255)}/255", "+" + vn(t["diff_a_minus_b"] * 100), f"{vn(t['diff_ci95'][0] * 100)} đến {vn(t['diff_ci95'][1] * 100)}", f"{t['p_adjusted']:.1e}".replace(".", ",")])
    table(s, 0.6, 1.95, 12.2, rows, [4.6, 1.5, 1.8, 2.6, 1.7], 20, 0.62)
    foot(s, "McNemar chính xác, khoảng tin cậy Newcombe, Holm trên sáu kiểm định, N = 200. Nguồn: results/confirmatory_matched/tests.json.")
    return s


def s_a2():
    s = new("Phụ lục: surrogate của Dangerzone khớp công cụ thật ở đầu ra và theo hướng", "Phụ lục A2")
    card(s, 0.6, 1.95, 12.2, 1.2, "Độ giống đầu ra", ["48,9 dB (ảnh sạch) và 48,1 dB (ảnh bị tấn công), trên ảnh giữ lại"], T_GRAY, INK, 22, 24)
    card(s, 0.6, 3.3, 12.2, 1.5, "Kiểm tra hướng", ["Cosine trung vị 0,993 (16/255) và 0,977 (8/255); baseline đồng nhất khoảng 0,78"], T_GRAY, INK, 22, 24)
    card(s, 0.6, 4.95, 12.2, 1.5, "Giới hạn", ["Kiểm tra các hướng tấn công đã dùng, không phải gradient cục bộ của công cụ thật"], T_AMBER, INK, 22, 24)
    foot(s, "Nguồn: results/surrogate_check/*.json, docs/phase3_plan.md.")
    return s


def s_a3():
    s = new("Phụ lục: độ chính xác trên ảnh sạch không đổi, nhưng 6 đến 8% đáp án sạch bị đổi", "Phụ lục A3")
    rows = [["Điều kiện", "Chính xác (tập chấp nhận)", "Chính xác (đúng tên lớp)", "Giữ nguyên đáp án"]]
    for lab, key in (("Không phòng thủ", "D0"), ("JPEG 50", "jpeg50"), ("Dangerzone (không nén)", "dangerzone_ll")):
        r = CLEAN[("conf_dz_ll_e16", key)]
        rows.append([lab] + [f"{vn(r[k] * 100)}%" for k in ("accuracy_accepted_set", "accuracy_exact_class_name", "preservation_vs_clean_answer")])
    table(s, 0.6, 1.95, 12.2, rows, [3.6, 3.2, 2.9, 2.5], 22, 0.8)
    text(s, 0.6, 5.5, 12.2, 1.2, "Tập đáp án chấp nhận được viết sau khi xem câu trả lời của mô hình (đã công bố), nên có thể có lợi cho mô hình.", 20, False, INK)
    foot(s, "Nguồn: results/corrected/clean_task.json, lần chạy conf_dz_ll_e16, N = 200.")
    return s


def s_a4():
    s = new("Phụ lục: cách kiểm chứng kết quả và những điều đã được sửa hoặc báo cáo", "Phụ lục A4")
    items = ["Erratum cho giai đoạn 1: adapter đầu có JPEG 75; 39 hàng chấm trên pixel khác", "Kiểm tra tiếp tục tấn công không đạt, nên chạy lại 500 bước từ đầu",
             "Checksum SHA-256 cho 21 lần chạy; script phân tích chỉ đọc dữ liệu thô", "186 kiểm thử tự động",
             "Cổng G5 ban đầu không đạt (96,8% so với 99%) và vẫn được báo cáo"]
    text(s, 0.6, 1.95, 12.2, 4.8, items, 24, False, INK, gap=14)
    return s


BUILD = dict(title=s_title, background=s_background, problem=s_problem, objectives=s_objectives, related=s_related, io=s_io,
             arch=s_arch, defenses=s_defenses, threat=s_threat, attack=s_attack, impl=s_impl, setup=s_setup, metrics=s_metrics,
             phase1=s_phase1, fixed=s_fixed, main=s_main, analysis=s_analysis, converge=s_converge, discuss=s_discuss,
             conclude=s_conclude, future=s_future, takeaway=s_takeaway, a1=s_a1, a2=s_a2, a3=s_a3, a4=s_a4)


def notes_text(c):
    out = ["A. ĐIỀU CẦN HIỂU", c["gt"], "", "B. LỜI THOẠI (TIẾNG VIỆT)", c["lt"]]
    if c["tr"]:
        out += ["", "C. CÂU CHUYỂN SANG SLIDE SAU", c["tr"]]
    if c["qa"]:
        out += ["", "D. CÂU HỎI CÓ THỂ GẶP"]
        for q, a in c["qa"]:
            out += [f"Hỏi: {q}", f"Trả lời: {a}", ""]
    return "\n".join(out).strip()


def main():
    for c in SLIDES:
        s = BUILD[c["id"]]()
        s.notes_slide.notes_text_frame.text = notes_text(c)
    fails = [c for c in CHECKS if not c[5]]
    print(f"contrast checks: {len(CHECKS)}, failures: {len(fails)}")
    for f in fails:
        print("  FAIL", f)
    if fails:
        raise SystemExit(1)
    prs.save(HERE / "defense_talk.pptx")
    words = sum(len(c["lt"].split()) for c in SLIDES if not c.get("appendix"))
    script = ["# Lời thoại thuyết trình (tiếng Việt)", "", "Đọc theo thứ tự; mỗi mục khớp một slide của `defense_talk.pptx`. Câu cuối mỗi mục là câu chuyển.", ""]
    for i, c in enumerate(SLIDES, 1):
        label = "Slide phụ" if c.get("appendix") else f"Slide {i}"
        script += [f"## {label}: {c['id']}", "", c["lt"], ""] + ([f"*Chuyển:* {c['tr']}", ""] if c["tr"] else [])
    script += ["---", f"Bài chính: {words} từ (âm tiết). Ước tính {words / 190:.0f} đến {words / 160:.0f} phút ở 160 đến 190 từ mỗi phút; chưa đọc thử thành tiếng."]
    (HERE / "defense_talk_script.md").write_text("\n".join(script) + "\n")
    qa = ["# Câu hỏi phản biện và trả lời", "", "Trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, nói: \"Mình chưa kiểm tra điều đó.\"", ""]
    n = 0
    for c in SLIDES:
        for q, a in c["qa"]:
            n += 1
            qa += [f"## {n}. {q}", f"*Slide: {c['id']}*", "", a, ""]
    (HERE / "defense_talk_qa.md").write_text("\n".join(qa) + "\n")
    print(f"slides {len(prs.slides)}, từ {words} (~{words / 190:.0f} đến {words / 160:.0f} phút), câu hỏi {n}")


if __name__ == "__main__":
    main()

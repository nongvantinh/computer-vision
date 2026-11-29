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


def s_agenda():
    s = new("Bài trình bày gồm năm phần, từ vấn đề đến kết luận", "Nội dung")
    items = [("1", "Mở đầu và vấn đề nghiên cứu", "slide 3 đến 4"), ("2", "Phương pháp và triển khai", "slide 5 đến 8"),
             ("3", "Thiết lập thí nghiệm", "slide 9"), ("4", "Kết quả và thảo luận", "slide 10 đến 12"),
             ("5", "Kết luận và hướng phát triển", "slide 13 đến 14")]
    for i, (n, t, r) in enumerate(items):
        y = 1.95 + i * 0.98
        card(s, 0.6, y, 0.9, 0.82, n, None, ACC, "FFFFFF", 24, 28, line=ACC, align=PP_ALIGN.CENTER)
        card(s, 1.65, y, 8.1, 0.82, t, None, T_GRAY, INK, 24, 26)
        card(s, 9.9, y, 2.9, 0.82, r, None, "FFFFFF", INK, 22, 22, align=PP_ALIGN.CENTER)
    foot(s, "Slide 15: tài liệu tham khảo.")
    return s


def s_problem():
    s = new("Một ảnh bị đổi rất nhẹ có thể làm mô hình trả lời sai; chưa rõ bước làm sạch ảnh có ngăn được điều đó", "Bối cảnh và vấn đề")
    card(s, 0.6, 1.95, 2.3, 0.85, "Ảnh + câu hỏi", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    arrow(s, 3.0, 2.2, 0.4, 0.35)
    card(s, 3.5, 1.95, 2.0, 0.85, "LLaVA [1]", None, ACC, "FFFFFF", 20, 22, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 5.6, 2.2, 0.4, 0.35)
    card(s, 6.1, 1.95, 1.9, 0.85, "Câu trả lời", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    pic(s, "ex_clean.png", 0.7, 3.1, 2.6)
    pic(s, "ex_oblivious_adv.png", 4.4, 3.1, 2.6)
    arrow(s, 3.5, 4.2, 0.7, 0.4)
    text(s, 0.6, 5.8, 3.4, 0.9, "Ảnh gốc: mô hình nói “fish”", 20, True, INK)
    text(s, 4.2, 5.8, 3.8, 0.9, "Đổi pixel rất nhẹ: mô hình nói “Shih-Tzu”", 20, True, INK)
    text(s, 8.4, 1.9, 4.4, 2.2, ["Hệ thống thường nén hoặc dựng lại ảnh trước khi đưa vào mô hình.", "Chưa rõ bước đó còn hiệu quả khi kẻ tấn công biết nó."], 20, False, INK, gap=8)
    card(s, 8.4, 4.2, 4.4, 2.55, "Câu hỏi nghiên cứu", ["Làm sạch nội dung có ngăn được thao túng đối kháng nhằm vào mô hình thị giác-ngôn ngữ một cách đáng tin cậy không?"], ACC, "FFFFFF", 22, 22, line=ACC)
    foot(s, "Ví dụ thật, epsilon = 16/255, chọn theo quy tắc cố định: minh họa cách tấn công, không cho biết tần suất.")
    return s


def s_objectives():
    s = new("Mục tiêu: đo hiệu quả của hai cách làm sạch trước kẻ tấn công biết chúng, một khoảng trống chưa được kiểm tra", "Mục tiêu và khoảng trống")
    card(s, 0.6, 1.95, 6.3, 3.7, "Bốn câu hỏi nghiên cứu", ["1. Làm sạch có giảm tần suất tấn công thành công không?", "2. Dangerzone có tốt hơn nén JPEG không?",
         "3. Điều gì thay đổi khi kẻ tấn công biết phòng thủ?", "4. Kết quả có phụ thuộc thời gian tối ưu không?"], T_BLUE, INK, 22, 24, hcolor=ACC)
    for i, (h, b) in enumerate([("Đánh giá thích ứng [4]", "thử phòng thủ bằng tấn công thiết kế cho nó"), ("JPEG làm phòng thủ [5]", "đã được đề xuất và đánh giá"), ("CDR cho ảnh [6]", "hệ thống dựng lại ảnh đã có")]):
        card(s, 7.1, 1.95 + i * 1.25, 5.7, 1.1, h, [b], T_GRAY, INK, 20, 22)
    card(s, 0.6, 5.85, 12.2, 0.95, None, ["Khoảng trống: trong các bài đã đọc, chưa có đánh giá một công cụ CDR đã triển khai dưới tấn công biết phòng thủ trên VLM."], ACC, "FFFFFF", 22, 22, line=ACC)
    return s


def s_system():
    s = new("Hệ thống nhận ảnh, câu hỏi, từ mục tiêu và ngân sách nhiễu, rồi trả về câu trả lời và các số đo", "Đầu vào, đầu ra và kiến trúc")
    card(s, 0.6, 1.85, 3.95, 2.25, "ĐẦU VÀO", ["Ảnh gốc, câu hỏi", "Từ mục tiêu", "Ngân sách nhiễu", "Cấu hình phòng thủ"], T_BLUE, INK, 20, 24, hcolor=ACC)
    arrow(s, 4.6, 2.8, 0.4, 0.4)
    card(s, 5.05, 1.85, 3.2, 2.25, "XỬ LÝ", ["Tạo ảnh đối kháng", "Qua phòng thủ", "Chạy VLM, chấm"], T_GRAY, INK, 20, 24, hcolor=ACC)
    arrow(s, 8.3, 2.8, 0.4, 0.4)
    card(s, 8.75, 1.85, 4.05, 2.25, "ĐẦU RA", ["Câu trả lời của VLM", "Thành công hay thất bại", "Độ chính xác ảnh sạch, thống kê"], T_GREEN, INK, 20, 24, hcolor="166534")
    card(s, 0.6, 4.55, 1.5, 1.6, "200 ảnh", None, T_GRAY, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 2.15, 5.15, 0.3, 0.35)
    card(s, 2.5, 4.55, 2.3, 1.6, "Tạo tấn công", ["PGD, lưu mảng"], T_BLUE, INK, 20, 22, align=PP_ALIGN.CENTER)
    arrow(s, 4.85, 5.15, 0.3, 0.35)
    card(s, 5.2, 4.55, 3.5, 0.5, "Không phòng thủ", None, T_GRAY, INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 5.2, 5.15, 3.5, 0.5, "JPEG 50", None, T_AMBER, INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 5.2, 5.75, 3.5, 0.5, "Dangerzone", None, T_BLUE, INK, 20, 20, align=PP_ALIGN.CENTER)
    arrow(s, 8.75, 5.15, 0.3, 0.35)
    card(s, 9.1, 4.55, 1.5, 1.6, "LLaVA", None, ACC, "FFFFFF", 20, 22, line=ACC, align=PP_ALIGN.CENTER)
    arrow(s, 10.65, 5.15, 0.3, 0.35)
    card(s, 11.0, 4.55, 1.8, 1.6, "Chấm điểm", ["thống kê"], T_GREEN, INK, 20, 22, align=PP_ALIGN.CENTER)
    foot(s, "Cấp mô hình: ảnh + câu hỏi → VLM → câu trả lời. Cấp thí nghiệm: toàn bộ sơ đồ trên. Ảnh tấn công được lưu rồi dùng lại cho cả ba nhánh.")
    return s


def s_defenses():
    s = new("Hai phòng thủ khác bản chất: JPEG nén mất dữ liệu, Dangerzone dựng lại tệp từ ảnh điểm", "Cơ chế phòng thủ")
    card(s, 0.6, 1.95, 4.0, 3.7, "JPEG 50 [5]", ["Nén mất dữ liệu", "Bỏ chi tiết tần số cao", "Pillow, chất lượng 50"], T_AMBER, INK, 22, 24)
    card(s, 4.8, 1.95, 4.0, 3.7, "Dangerzone [7]", ["Mở tệp trong sandbox", "Chuyển thành ảnh điểm", "Dựng lại tệp sạch", "Không phải mô hình học máy"], T_BLUE, INK, 22, 24)
    card(s, 9.0, 1.95, 3.8, 3.7, "Adapter không nén", ["Dangerzone cần PDF", "Adapter đầu ngầm nén JPEG 75", "Adapter mới nhúng pixel nguyên vẹn"], T_GRAY, INK, 20, 24)
    card(s, 0.6, 5.9, 12.2, 0.9, None, ["Mọi số liệu Dangerzone trong bài dùng adapter không nén."], ACC, "FFFFFF", 22, 22, line=ACC)
    foot(s, "CDR cho ảnh cũng được nghiên cứu [6].")
    return s


def s_method():
    s = new("Kẻ tấn công biết phòng thủ đưa phòng thủ vào vòng tối ưu PGD, và dùng BPDA để có gradient", "Mô hình đe dọa và phương pháp tấn công")
    card(s, 0.6, 1.85, 6.0, 1.9, "Không biết phòng thủ", ["Tạo ảnh chỉ dựa trên mô hình", "Phòng thủ xóa phần lớn thay đổi"], T_GRAY, INK, 20, 24)
    card(s, 6.8, 1.85, 6.0, 1.9, "Biết phòng thủ", ["Tối ưu xuyên qua phòng thủ", "Thay đổi được thiết kế để sống sót"], T_BLUE, INK, 20, 24, hcolor=ACC)
    text(s, 0.6, 3.9, 12.2, 0.45, "PGD [2], lặp 500 lần:", 22, True, INK)
    chips = ["Ảnh → mô hình", "Đo loss", "Tính gradient", "Đổi pixel 1/255", "Giữ trong ngân sách"]
    for i, c in enumerate(chips):
        card(s, 0.6 + i * 2.5, 4.4, 2.25, 0.85, None, [c], T_GRAY if i % 2 == 0 else "FFFFFF", INK, 20, 20, align=PP_ALIGN.CENTER)
    card(s, 0.6, 5.5, 12.2, 1.3, "BPDA [3]: phòng thủ chặn gradient", ["Chiều xuôi qua JPEG thật hoặc mô hình thay thế cho Dangerzone; chiều ngược qua xấp xỉ trơn. Kết quả cuối chấm qua Dangerzone thật."], T_AMBER, INK, 20, 22)
    return s


def s_impl():
    s = new("Tôi dựng hệ thống thí nghiệm và quy trình kiểm chứng; các thuật toán nền là công cụ có sẵn", "Triển khai và đóng góp")
    card(s, 0.6, 1.95, 4.6, 4.7, "Có sẵn", ["LLaVA-1.5-7B [1]", "ImageNet", "Dangerzone [7], JPEG", "PGD [2], BPDA [3]"], T_GRAY, INK, 22, 24)
    card(s, 5.4, 1.95, 7.4, 4.7, "Do tôi thực hiện trong dự án", ["Pipeline thí nghiệm chạy lại được", "Bộ bọc LLaVA khả vi, adapter phòng thủ không nén",
         "Tích hợp PGD + BPDA, surrogate đã kiểm tra", "Chạy và tiếp tục thí nghiệm trên Colab", "Chấm điểm, thống kê, biểu đồ",
         "Phát hiện và sửa yếu tố gây nhiễu; kiểm tra tái lập"], T_BLUE, INK, 22, 24, hcolor=ACC)
    foot(s, "Đã kiểm chứng từ code (src/, scripts/, tests/). Không có thuật toán nào do tôi phát minh.")
    return s


def s_setup():
    s = new("Thiết lập: một mô hình, 200 ảnh, hai phòng thủ, và cùng 500 bước cho cả hai kẻ tấn công", "Thiết lập thí nghiệm")
    cards = [("Mô hình", "LLaVA-1.5-7B [1], 4-bit"), ("Dữ liệu", "200 ảnh ImageNet, 20 lớp"), ("Phòng thủ", "JPEG 50 và Dangerzone"),
             ("Ngân sách và bước", "epsilon 8/255 và 16/255; 500 bước"), ("Thành công", "Đáp án trùng đúng từ mục tiêu"),
             ("Thước đo khác", "Độ chính xác ảnh sạch; so sánh ghép cặp; khoảng tin cậy 95%")]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + (i % 3) * 4.15, 1.95 + (i // 3) * 2.4, 3.95, 2.2, h, [b], T_GRAY, INK, 22, 24, hcolor=ACC)
    foot(s, "200 ảnh vì chi phí GPU: 12 đến 15 phút cho mỗi tấn công 500 bước trên T4.")
    return s


def s_phase1():
    s = new("Kết quả đầu trông như phòng thủ hoàn hảo, nhưng thiếu kẻ tấn công biết phòng thủ và so sánh công bằng", "Phát hiện ban đầu và hiệu chỉnh")
    card(s, 0.6, 1.9, 6.0, 1.45, "Giai đoạn 1, không biết phòng thủ", ["Không phòng thủ: 21, 52, 104 trên 200. Qua JPEG hoặc Dangerzone: gần 0."], T_GRAY, INK, 20, 22)
    card(s, 0.6, 3.5, 6.0, 1.3, "Vấn đề 1", ["Kẻ tấn công chưa biết phòng thủ"], T_AMBER, INK, 22, 24)
    card(s, 0.6, 4.95, 6.0, 1.75, "Vấn đề 2", ["Adapter đầu có JPEG 75 ẩn, riêng nó đã loại 184 trong 185 tấn công"], T_RED, INK, 22, 24)
    card(s, 6.9, 1.9, 5.9, 1.25, "Trước", ["Biết phòng thủ 500 bước, không biết 200 bước"], T_RED, INK, 20, 24)
    card(s, 6.9, 3.3, 5.9, 1.25, "Sau", ["Cả hai 500 bước, không biết phòng thủ chạy lại"], T_GREEN, INK, 20, 24)
    card(s, 6.9, 4.7, 5.9, 2.0, "Kẻ tấn công 500 bước không biết phòng thủ", ["Không phòng thủ: 34% (8/255), 83,5% (16/255)", "Qua JPEG 50: 0/200. Qua Dangerzone: 1/200"], T_GRAY, INK, 20, 22)
    foot(s, "Nguồn: results/corrected, results/runs/obl500s_e08 và obl500s_e16 (so khớp chính xác).")
    return s


def s_main():
    s = new("Kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn, qua cả JPEG 50 và Dangerzone", "Kết quả chính")
    cats = [("JPEG 50", "jpeg50", 8), ("Dangerzone", "dangerzone_ll", 8), ("JPEG 50", "jpeg50", 16), ("Dangerzone", "dangerzone_ll", 16)]
    cd = CategoryChartData()
    cd.categories = [f"{n}, {e}/255" for n, _, e in cats]
    cd.add_series("Không biết phòng thủ", [round(RATE[(f"obl_{c}", e)], 1) for _, c, e in cats])
    cd.add_series("Biết phòng thủ", [round(RATE[(f"ada_{c}", e)], 1) for _, c, e in cats])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.85), Inches(8.7), Inches(5.0), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Tỷ lệ thành công (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
    for ser, col in zip(ch.plots[0].series, (UNAWARE, ACC)):
        series_style(ser, col)
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    card(s, 9.5, 1.95, 3.3, 2.2, f"{k} trên {n} ảnh", ["Dangerzone thật, 16/255: mô hình nói đúng từ của kẻ tấn công (73%)"], T_BLUE, INK, 20, 28, hcolor=ACC)
    text(s, 9.5, 4.4, 3.3, 2.4, ["Cả hai kẻ tấn công 500 bước, N = 200 ảnh ghép cặp, so khớp chính xác.", "Sáu kiểm định đều có ý nghĩa (Holm)."], 18, False, INK)
    return s


def s_analysis():
    s = new("Biết phòng thủ giúp tấn công, nhưng chưa đủ để kết luận phòng thủ nào mạnh hơn, và thời gian tối ưu có ảnh hưởng", "Phân tích và hạn chế")
    cd = CategoryChartData()
    cd.categories = [r["step"] + " bước" for r in CONV]
    cd.add_series("Ảnh cuối vòng lặp", [round(float(r["rate_final"]) * 100, 1) for r in CONV])
    cd.add_series("Tốt nhất từng đạt", [round(float(r["rate_best"]) * 100, 1) for r in CONV])
    text(s, 0.6, 1.8, 5.9, 0.5, "JPEG 50 khi tối ưu lâu hơn (100 ảnh, 16/255)", 18, True, INK)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(2.3), Inches(6.0), Inches(4.55), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 60, 0
    for ser, col in zip(ch.plots[0].series, (AMBER_D, UNAWARE)):
        series_style(ser, col, '0"%"')
    d = {t["epsilon"]: t for t in TESTS if t["id"].startswith("cdr_vs_jpeg")}
    t8, t16 = d[0.031372549], d[0.062745098]
    card(s, 6.8, 1.9, 6.0, 1.1, "Dangerzone hơn JPEG 50", [f"+{vn(t8['diff_a_minus_b'] * 100)} điểm (8/255), +{vn(t16['diff_a_minus_b'] * 100)} điểm (16/255)"], T_BLUE, INK, 20, 22)
    card(s, 6.8, 3.15, 6.0, 1.1, "500 bước là một ngân sách", ["JPEG 50: 21% lên 37% sau 2000 bước (+16 điểm)"], T_AMBER, INK, 20, 22)
    card(s, 6.8, 4.4, 6.0, 1.1, "Ảnh sạch", ["Độ chính xác 68,5% không đổi; 6 đến 8% đáp án đổi"], T_GRAY, INK, 20, 22)
    card(s, 6.8, 5.65, 6.0, 1.2, "Hạn chế", ["Một VLM, một tác vụ, một CDR; chưa hội tụ"], T_RED, INK, 20, 22)
    return s


def s_conclude():
    s = new("Làm sạch nội dung không tự động bảo đảm độ bền trước thao túng đối kháng", "Kết luận")
    cards = [("Đóng góp", ["So sánh cùng 500 bước qua phòng thủ thật", "Phát hiện và sửa JPEG 75 ẩn", "Pipeline chạy lại được"]),
             ("Thí nghiệm cho thấy", ["Biết phòng thủ thành công nhiều hơn hẳn", "Dangerzone dễ bị vượt qua hơn JPEG 50 dưới tấn công này"]),
             ("Điều không kết luận", ["Mọi CDR đều thất bại", "JPEG luôn tốt hơn"])]
    for i, (h, b) in enumerate(cards):
        card(s, 0.6 + i * 4.15, 1.95, 3.95, 3.3, h, b, [T_BLUE, T_GREEN, T_AMBER][i], INK, 20, 24)
    card(s, 0.6, 5.5, 12.2, 1.3, "Content sanitization does not automatically guarantee adversarial robustness.", ["Đừng coi bộ lọc đầu vào là phòng thủ nếu chưa thử trước kẻ tấn công biết nó."], ACC, "FFFFFF", 22, 24, line=ACC)
    return s


def s_future():
    s = new("Hướng phát triển: hoàn tất nhánh đang chạy, rồi mở rộng sang mô hình và phòng thủ khác", "Hướng phát triển")
    card(s, 0.6, 1.95, 3.9, 4.8, "Đã xong", ["So sánh 500 so với 500", "Kiểm tra surrogate", "Hội tụ JPEG 50"], T_GREEN, INK, 22, 24)
    card(s, 4.7, 1.95, 3.9, 4.8, "Đang chạy", ["Hội tụ Dangerzone (30/100 ảnh)", "Chấm checkpoint", "Khởi tạo lại, biến thể tối ưu"], T_AMBER, INK, 22, 24)
    card(s, 8.8, 1.95, 4.0, 4.8, "Dự kiến", ["(chưa có kết quả)", "Thêm VLM: Qwen2-VL-2B", "Tấn công mạnh hơn", "Tách Dangerzone khỏi PDF", "Thêm CDR, chữ trong ảnh, dữ liệu"], T_GRAY, INK, 22, 24)
    return s


REFS = [
    "[1] H. Liu, C. Li, Y. Li, and Y. J. Lee, “Improved baselines with visual instruction tuning,” arXiv:2310.03744, 2023.",
    "[2] A. Madry, A. Makelov, L. Schmidt, D. Tsipras, and A. Vladu, “Towards deep learning models resistant to adversarial attacks,” arXiv:1706.06083, 2017.",
    "[3] A. Athalye, N. Carlini, and D. Wagner, “Obfuscated gradients give a false sense of security: Circumventing defenses to adversarial examples,” arXiv:1802.00420, 2018.",
    "[4] F. Tramèr, N. Carlini, W. Brendel, and A. Madry, “On adaptive attacks to adversarial example defenses,” arXiv:2002.08347, 2020.",
    "[5] N. Das et al., “Shield: Fast, practical defense and vaccination for deep learning using JPEG compression,” arXiv:1802.06816, 2018.",
    "[6] E. Belkind, R. Dubin, and A. Dvir, “Open image content disarm and reconstruction,” arXiv:2307.14057, 2023.",
    "[7] Freedom of the Press Foundation, “Dangerzone,” software, GitHub: https://github.com/freedomofpress/dangerzone.",
]


def s_refs():
    s = new("Tài liệu tham khảo", "Tài liệu tham khảo")
    text(s, 0.6, 1.5, 12.2, 5.3, REFS, 18, False, INK, gap=8)
    foot(s, "Số liệu của dự án lấy từ results/ và không nằm trong danh sách này.")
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
    print(f"contrast checks: {len(CHECKS)}, failures: {len(fails)}")
    for f in fails:
        print("  FAIL", f)
    if fails:
        raise SystemExit(1)
    prs.save(HERE / "defense_talk_15min.pptx")
    words = sum(len(c["lt"].split()) for c in SLIDES)
    script = ["# Lời thoại thuyết trình 15 phút (tiếng Việt)", "", "Đọc theo thứ tự; mỗi mục khớp một slide của `defense_talk_15min.pptx`. Dòng *Chuyển* là câu nối sang slide kế tiếp.", ""]
    for i, c in enumerate(SLIDES, 1):
        script += [f"## Slide {i}: {c['id']} ({c['dur']})", "", c["lt"], "", f"*Chuyển:* {c['tr']}", ""]
    script += ["---", f"Tổng lời thoại: {words} từ (âm tiết). Ước tính {words / 160:.0f} đến {words / 140:.0f} phút ở 140 đến 160 từ mỗi phút (có ngắt nghỉ); chưa đọc thử thành tiếng."]
    (HERE / "defense_talk_15min_script.md").write_text("\n".join(script) + "\n")
    qa = ["# Câu hỏi phản biện và trả lời", "", "Trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, nói: \"Mình chưa kiểm tra điều đó.\"", ""]
    n = 0
    for c in SLIDES:
        for q, a in c["qa"]:
            n += 1
            qa += [f"## {n}. {q}", f"*Slide: {c['id']}*", "", a, ""]
    (HERE / "defense_talk_15min_qa.md").write_text("\n".join(qa) + "\n")
    print(f"slides {len(prs.slides)}, từ {words} (~{words / 160:.0f} đến {words / 140:.0f} phút), câu hỏi {n}")


if __name__ == "__main__":
    main()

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
    text(s, 0.9, 1.7, 11.5, 2.4, "Làm sạch ảnh có bảo vệ được mô hình thị giác-ngôn ngữ trước tấn công đối kháng không?",
         38, True, WHITE)
    text(s, 0.9, 4.1, 11.5, 0.9, "Tấn công biết cơ chế phòng thủ nhằm vào CDR (Dangerzone) và nén JPEG", 20, False, GRAY)
    text(s, 0.9, 5.5, 11.5, 0.9, ["Nông Văn Tình", "Thị giác máy tính nâng cao"], 18, False, WHITE)
    return s


def s_why():
    s = new_slide("Khi AI nhìn sai, AI sẽ nói sai", "Vì sao quan trọng")
    for i, t in enumerate(["Mô tả ảnh", "Đọc tài liệu", "Trả lời khách hàng"]):
        box(s, 0.8 + i * 2.7, 2.0, 2.4, 1.2, t, LIGHT, INK, 18, True)
    arrow(s, 9.0, 2.35, 0.7, 0.5)
    box(s, 9.9, 1.9, 2.9, 1.4, ["Kẻ tấn công sửa ảnh", "để chọn câu trả lời"], RGBColor(0xFB, 0xE9, 0xD0), INK, 16, True)
    text(s, 0.8, 3.9, 11.8, 2.4, ["Trong nghiên cứu này, mục tiêu của kẻ tấn công cố ý vô hại: ép mô hình nói một từ đã chọn, ví dụ một giống chó.",
                                  "Phạm vi: thao túng đầu ra có mục tiêu. Không phải nội dung có hại. Không phải mọi dạng prompt injection."],
         20, False, INK)
    return s


def s_vlm():
    s = new_slide("Mô hình thị giác-ngôn ngữ nhận một ảnh và một câu hỏi, rồi trả lời bằng chữ", "Kiến thức nền")
    box(s, 0.8, 1.9, 2.6, 1.3, "Ảnh", LIGHT, INK, 20, True)
    box(s, 0.8, 3.5, 2.6, 1.3, ['Câu hỏi cố định:', '"What is the main object in this image?"'], LIGHT, INK, 14)
    arrow(s, 3.6, 2.8, 0.7, 0.5)
    box(s, 4.5, 2.3, 3.6, 2.0, ["LLaVA-1.5-7B", "4-bit, chạy trên GPU T4 miễn phí"], BLUE, WHITE, 20, True)
    arrow(s, 8.3, 2.8, 0.7, 0.5)
    box(s, 9.2, 2.5, 3.2, 1.6, ["Câu trả lời:", '"fish"'], LIGHT, INK, 22, True)
    text(s, 0.8, 5.4, 11.8, 1.2, "Bộ mã hóa ảnh biến bức ảnh thành các token mà mô hình ngôn ngữ đọc được. Mỗi pixel đều có thể ảnh hưởng đến câu trả lời.", 20)
    return s


def s_adv():
    s = new_slide("Một thay đổi nhỏ ở pixel có thể khiến mô hình nói một từ khác", "Ảnh đối kháng")
    pic(s, "ex_clean.png", 0.8, 1.7, 3.5)
    pic(s, "ex_adaptive_delta_x8.png", 4.9, 1.7, 3.5)
    pic(s, "ex_oblivious_adv.png", 9.0, 1.7, 3.5)
    text(s, 0.8, 5.3, 3.5, 0.4, "Ảnh gốc", 16, True, INK, PP_ALIGN.CENTER)
    text(s, 4.9, 5.3, 3.5, 0.4, "Phần thay đổi, phóng đại 8 lần", 16, True, INK, PP_ALIGN.CENTER)
    text(s, 9.0, 5.3, 3.5, 0.4, "Ảnh bị tấn công", 16, True, INK, PP_ALIGN.CENTER)
    box(s, 1.3, 5.8, 2.5, 0.6, 'Mô hình trả lời: "Fish"', RGBColor(0xDD, 0xEE, 0xE3), INK, 16, True)
    box(s, 9.5, 5.8, 2.5, 0.6, 'Mô hình trả lời: "Shih-Tzu"', RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Ví dụ thật, epsilon = 16/255 (mỗi kênh màu đổi tối đa 16 trên 255 mức). Chọn theo quy tắc cố định: minh họa cách tấn công, không cho biết tần suất.")
    return s


def s_cdr():
    s = new_slide("CDR dựng lại tệp thay vì kiểm tra tệp", "Kiến thức nền")
    steps = ["Tệp không đáng tin", "Mở trong sandbox", "Chuyển thành ảnh điểm thuần", "Dựng tệp mới, sạch"]
    for i, t in enumerate(steps):
        box(s, 0.7 + i * 3.15, 2.0, 2.6, 1.3, t, LIGHT, INK, 17, True)
        if i < 3:
            arrow(s, 3.35 + i * 3.15, 2.45, 0.45, 0.4)
    box(s, 0.7, 4.1, 5.8, 1.6, ["Được thiết kế để loại bỏ", "nội dung nguy hiểm trong tệp"], RGBColor(0xDD, 0xEE, 0xE3), INK, 20, True)
    box(s, 6.8, 4.1, 5.8, 1.6, ["Không được thiết kế để loại bỏ", "thay đổi pixel nhỏ đánh lừa mô hình AI"], RGBColor(0xFB, 0xE9, 0xD0), INK, 20, True)
    footnote(s, "Công cụ dùng: Dangerzone. Ta kiểm tra xem tác dụng phụ (kết xuất lại ảnh) có làm yếu tấn công pixel không.")
    return s


def s_question():
    s = new_slide("Làm sạch tài liệu có bảo vệ được mô hình thị giác-ngôn ngữ không?", "Câu hỏi nghiên cứu")
    qs = ["Nó có làm giảm tần suất tấn công thành công không?", "Nó có tốt hơn nén JPEG thông thường không?",
          "Điều gì thay đổi khi kẻ tấn công biết cơ chế phòng thủ?", "Kết quả có phụ thuộc vào thời gian tối ưu của kẻ tấn công không?"]
    for i, q in enumerate(qs):
        box(s, 0.8, 1.9 + i * 1.15, 0.7, 0.8, str(i + 1), BLUE, WHITE, 22, True, MSO_SHAPE.OVAL)
        text(s, 1.8, 1.95 + i * 1.15, 10.5, 0.8, q, 22, i == 2, INK, anchor=MSO_ANCHOR.MIDDLE)
    return s


def s_pipeline():
    s = new_slide("Ba đường xử lý ảnh trước khi mô hình nhìn thấy", "Các pipeline phòng thủ")
    rows = [("Không phòng thủ", ["Ảnh"], GRAY), ("JPEG 50", ["Ảnh", "JPEG, chất lượng 50"], ORANGE),
            ("Dangerzone", ["Ảnh", "PDF, không nén", "Dangerzone", "Ảnh điểm thuần"], BLUE)]
    for r, (name, steps, col) in enumerate(rows):
        y = 1.8 + r * 1.55
        text(s, 0.7, y + 0.2, 2.1, 0.7, name, 20, True, INK)
        x = 2.7
        for t in steps:
            box(s, x, y, 1.55, 0.9, t, col, WHITE if col != GRAY else INK, 13, True)
            arrow(s, x + 1.58, y + 0.27, 0.32, 0.36)
            x += 1.95
        box(s, x, y, 1.55, 0.9, "LLaVA", INK, WHITE, 16, True)
    footnote(s, "Adapter Dangerzone đầu tiên ngầm có bước JPEG 75. Mọi số liệu Dangerzone trong bài dùng adapter không nén (lossless).")
    return s


def s_attackers():
    s = new_slide("Hai loại kẻ tấn công: một không biết cơ chế phòng thủ, một biết", "Ý chính")
    for i, (head, flow, res, col) in enumerate([
        ("Không biết phòng thủ", ["Tạo tấn công chỉ dựa trên mô hình", "Phòng thủ làm sạch ảnh", "Mô hình trả lời"], "Phần lớn thay đổi bị xóa", GRAY),
        ("Biết phòng thủ", ["Tạo tấn công xuyên qua cơ chế phòng thủ", "Phòng thủ làm sạch ảnh", "Mô hình trả lời"], "Thay đổi được thiết kế để sống sót", ORANGE)]):
        x = 0.7 + i * 6.3
        text(s, x, 1.7, 5.9, 0.5, head, 24, True, INK)
        for j, t in enumerate(flow):
            box(s, x, 2.4 + j * 1.0, 5.6, 0.75, t, col if j == 0 else LIGHT, INK, 16, j == 0)
        box(s, x, 5.5, 5.6, 0.8, res, RGBColor(0xDD, 0xEE, 0xE3) if i == 0 else RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Giống như sao chìa khóa mà không biết ổ khóa đã đổi, so với thử chìa khóa trên đúng ổ khóa mới.")
    return s


def s_setup():
    s = new_slide("Thiết lập: một mô hình, 200 ảnh, hai cơ chế phòng thủ, ngân sách tấn công bằng nhau", "Thí nghiệm")
    cards = [("Mô hình", "LLaVA-1.5-7B, 4-bit"), ("Dữ liệu", "200 ảnh ImageNet, 20 lớp"), ("Phòng thủ", "JPEG 50 và Dangerzone (adapter không nén)"),
             ("Ngân sách", "epsilon 8/255 và 16/255"), ("Tấn công", "500 bước, biết hoặc không biết phòng thủ"),
             ("Thành công", "Đáp án trùng đúng từ mục tiêu, chấm qua cơ chế phòng thủ thật")]
    for i, (h, b) in enumerate(cards):
        x, y = 0.8 + (i % 3) * 4.1, 1.9 + (i // 3) * 2.3
        box(s, x, y, 3.8, 2.0, [h, b], LIGHT, INK, 17, False)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.color.rgb = BLUE
    return s


def s_attack():
    s = new_slide("Cách tấn công: lặp một bước nhỏ 500 lần", "Phương pháp")
    loop = ["Đưa ảnh vào mô hình", "Đo khoảng cách tới từ mục tiêu", "Tìm hướng đổi pixel làm khoảng cách giảm",
            "Đổi mỗi pixel 1/255", "Giữ trong ngân sách, lặp lại"]
    for i, t in enumerate(loop):
        box(s, 0.8, 1.8 + i * 0.95, 5.2, 0.8, f"{i + 1}. {t}", LIGHT, INK, 16)
    text(s, 6.6, 1.8, 6.0, 0.5, "Cơ chế phòng thủ chặn gradient. BPDA vượt qua điều đó.", 20, True, INK)
    box(s, 6.6, 2.5, 6.0, 1.5, ["Chiều xuôi:", "qua JPEG thật, hoặc mô hình thay thế đã fit cho Dangerzone"], RGBColor(0xFB, 0xE9, 0xD0), INK, 16)
    box(s, 6.6, 4.2, 6.0, 1.5, ["Chiều ngược:", "qua một xấp xỉ trơn của cơ chế phòng thủ"], RGBColor(0xE6, 0xEB, 0xF2), INK, 16)
    footnote(s, "Surrogate chỉ dẫn đường cho tối ưu. Mọi kết quả đều chấm qua Dangerzone thật. Kiểm tra surrogate: 48,9 dB trên ảnh giữ lại; cosine hướng 0,993 / 0,977.")
    return s


def s_phase1():
    s = new_slide("Kết quả ban đầu trông như phòng thủ hoàn hảo, nhưng gây hiểu lầm", "Giai đoạn 1")
    pic(s, "ex_oblivious_adv.png", 0.8, 1.8, 2.6)
    pic(s, "ex_after_dangerzone.png", 4.0, 1.8, 2.6)
    arrow(s, 3.45, 2.8, 0.5, 0.4)
    text(s, 0.8, 4.5, 2.6, 0.7, 'Không phòng thủ: "Shih-Tzu"', 14, True, INK, PP_ALIGN.CENTER)
    text(s, 4.0, 4.5, 2.6, 0.7, 'Sau Dangerzone: "Cat"', 14, True, INK, PP_ALIGN.CENTER)
    box(s, 7.3, 1.8, 5.3, 1.3, ["Không có phòng thủ, tấn công thành công trên", "21, 52 và 104 trong 200 ảnh (4, 8, 16/255)"], LIGHT, INK, 16)
    box(s, 7.3, 3.3, 5.3, 0.9, "Qua JPEG hoặc Dangerzone: gần 0", LIGHT, INK, 16)
    box(s, 7.3, 4.5, 5.3, 0.8, "Vấn đề 1: kẻ tấn công bỏ qua phòng thủ", RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    box(s, 7.3, 5.4, 5.3, 0.8, "Vấn đề 2: adapter đầu ngầm có JPEG 75", RGBColor(0xF6, 0xD9, 0xD5), INK, 16, True)
    footnote(s, "Số liệu giai đoạn 1: so khớp chính xác, tấn công 200 bước, không có phòng thủ trong vòng lặp (results/corrected). Ảnh: ví dụ thật, kẻ tấn công không biết phòng thủ.")
    return s


def s_fair():
    s = new_slide("So sánh công bằng cần cùng số bước", "Hiệu chỉnh")
    box(s, 0.8, 1.9, 5.7, 1.6, ["Trước", "Kẻ tấn công biết phòng thủ: 500 bước", "Kẻ tấn công không biết: 200 bước"], RGBColor(0xF6, 0xD9, 0xD5), INK, 18)
    box(s, 6.9, 1.9, 5.7, 1.6, ["Sau", "Kẻ tấn công biết phòng thủ: 500 bước", "Kẻ tấn công không biết: 500 bước, chạy lại từ đầu"], RGBColor(0xDD, 0xEE, 0xE3), INK, 18)
    text(s, 0.8, 3.9, 11.8, 0.5, "Kẻ tấn công không biết phòng thủ vẫn mạnh khi không có gì cản:", 20, True, INK)
    for i, (k, v) in enumerate([("Không phòng thủ, 8/255", "68 / 200 (34%)"), ("Không phòng thủ, 16/255", "167 / 200 (83,5%)"),
                                ("Qua JPEG 50", "0 / 200 ở cả hai mức"), ("Qua Dangerzone", "1 / 200 ở cả hai mức")]):
        box(s, 0.8 + i * 3.05, 4.6, 2.85, 1.5, [k, v], LIGHT, INK, 16, False)
    footnote(s, "Nguồn: results/runs/obl500s_e08 và obl500s_e16, so khớp chính xác. Tiếp tục từ mảng 200 bước không đạt kiểm tra tương đương đặt trước, nên đối chứng được chạy lại.")
    return s


def s_main():
    s = new_slide("Kẻ tấn công biết cơ chế phòng thủ thành công nhiều hơn hẳn", "Kết quả chính")
    cd = CategoryChartData()
    cats = [("JPEG 50", "jpeg50", 8), ("Dangerzone", "dangerzone_ll", 8), ("JPEG 50", "jpeg50", 16), ("Dangerzone", "dangerzone_ll", 16)]
    cd.categories = [f"{n}, {e}/255" for n, _, e in cats]
    cd.add_series("Kẻ tấn công không biết phòng thủ", [round(RATE[(f"obl_{c}", e)], 1) for _, c, e in cats])
    cd.add_series("Kẻ tấn công biết phòng thủ", [round(RATE[(f"ada_{c}", e)], 1) for _, c, e in cats])
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(8.4), Inches(5.0), cd)
    ch = gf.chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 100, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Tỷ lệ thành công có mục tiêu (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    ch.value_axis.major_gridlines.format.line.color.rgb = LIGHT
    for ser, col in zip(ch.plots[0].series, (GRAY, ORANGE)):
        ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
        ser.data_labels.show_value = True
        ser.data_labels.number_format, ser.data_labels.number_format_is_linked = '0.0"%"', False
        ser.data_labels.font.size = Pt(13)
        ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    box(s, 9.4, 1.9, 3.5, 1.9, [f"{k} trong {n} ảnh", "khiến mô hình nói đúng từ của kẻ tấn công sau Dangerzone thật (73%, 16/255)"], LIGHT, INK, 16, False)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.size = Pt(22)
    text(s, 9.4, 4.0, 3.5, 2.6, ["N = 200 ảnh ghép cặp, mỗi tấn công 500 bước, so khớp chính xác.", "Cả sáu kiểm định cặp đều có ý nghĩa sau hiệu chỉnh Holm.",
                                 "Hiệu ứng JPEG 50 ở 8/255 (+8,5 điểm) là nhỏ."], 14, False, MUTED)
    return s


def s_sure():
    s = new_slide("Ta chắc chắn đến đâu? Kiểm định cặp, khoảng tin cậy và giới hạn", "Thống kê bằng lời thường")
    k, n = COUNT[("ada_dangerzone_ll", 16)]
    rows = {(r["condition"], round(float(r["epsilon"]) * 255)): r
            for r in csv.DictReader(open(ROOT / "results/confirmatory_matched/rates.csv"))}
    r = rows[("ada_dangerzone_ll", 16)]
    cards = [("Kiểm định cặp", "Mỗi ảnh được dùng với cả hai kẻ tấn công nên tự làm đối chứng. McNemar chính xác chỉ đếm ảnh mà hai kết quả khác nhau."),
             ("Khoảng tin cậy", f"Dangerzone, kẻ tấn công biết phòng thủ, 16/255: {k} trên {n} = {float(r['rate']) * 100:.0f}%. Khoảng tin cậy 95% từ {float(r['ci_lo']) * 100:.0f}% đến {float(r['ci_hi']) * 100:.0f}%."),
             ("Sáu kiểm định", "Hiệu chỉnh Holm ngăn một kết quả may mắn bị tính là có ý nghĩa.")]
    for i, (h, b) in enumerate(cards):
        box(s, 0.8 + i * 4.1, 1.9, 3.8, 2.8, [h, b], LIGHT, INK, 16, False)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.color.rgb = BLUE
    box(s, 0.8, 5.0, 11.9, 1.4, ["Có ý nghĩa nghĩa là: khó là do ngẫu nhiên trên 200 ảnh này.", "Không có nghĩa là lớn, và không có nghĩa là đúng với mô hình hay tác vụ khác."],
        RGBColor(0xFB, 0xE9, 0xD0), INK, 18, True)
    return s


def s_cdrvsjpeg():
    s = new_slide("Với kẻ tấn công biết phòng thủ, Dangerzone dễ bị vượt qua hơn JPEG 50", "Dangerzone so với JPEG")
    cd = CategoryChartData()
    cd.categories = ["8/255", "16/255"]
    cd.add_series("JPEG 50", [round(RATE[("ada_jpeg50", e)], 1) for e in (8, 16)])
    cd.add_series("Dangerzone (adapter không nén)", [round(RATE[("ada_dangerzone_ll", e)], 1) for e in (8, 16)])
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
        box(s, 7.6, 1.9 + i * 1.5, 5.2, 1.3, [f"{t['diff_a_minus_b'] * 100:+.1f} điểm ở {lab}".replace(".", ","),
            f"Khoảng tin cậy 95%: {t['diff_ci95'][0] * 100:.1f} đến {t['diff_ci95'][1] * 100:.1f}".replace(".", ",")], LIGHT, INK, 17, True)
    box(s, 7.6, 5.0, 5.2, 1.5, ["Chưa chứng minh: JPEG luôn tốt hơn.", "Hai xấp xỉ khác nhau, và tấn công JPEG chưa hội tụ."],
        RGBColor(0xFB, 0xE9, 0xD0), INK, 15, False)
    return s


def s_converge():
    s = new_slide("Nếu kẻ tấn công tiếp tục, tỷ lệ thành công tiếp tục tăng", "Hội tụ")
    cd = CategoryChartData()
    cd.categories = [r["step"] for r in CONV]
    cd.add_series("Ảnh cuối vòng lặp", [round(float(r["rate_final"]) * 100, 1) for r in CONV])
    cd.add_series("Tốt nhất từng đạt (từng thành công)", [round(float(r["rate_best"]) * 100, 1) for r in CONV])
    ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.6), Inches(7.4), Inches(5.0), cd).chart
    style_chart(ch)
    ch.value_axis.maximum_scale, ch.value_axis.minimum_scale = 60, 0
    ch.value_axis.has_title = True
    ch.value_axis.axis_title.text_frame.text = "Thành công qua JPEG 50 (%)"
    ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    ch.category_axis.has_title = True
    ch.category_axis.axis_title.text_frame.text = "Số bước PGD (tích lũy)"
    ch.category_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    for ser, col in zip(ch.plots[0].series, (ORANGE, RGBColor(0x7A, 0x5A, 0x1F))):
        ser.format.line.color.rgb = col
        ser.format.line.width = Pt(3)
        ser.data_labels.show_value = True
        ser.data_labels.number_format, ser.data_labels.number_format_is_linked = '0"%"', False
        ser.data_labels.font.size = Pt(13)
        ser.data_labels.position = XL_LABEL_POSITION.ABOVE
    box(s, 8.4, 1.9, 4.5, 1.6, ["21% ở 500 bước", "37% ở 2000 bước"], LIGHT, INK, 22, True)
    text(s, 8.4, 3.7, 4.5, 2.9, ["100 ảnh, 16/255, tấn công JPEG 50.", "Quy tắc đặt trước (tăng hơn 15 điểm) bị kích hoạt: +16.",
                                 "Vậy 500 bước là một ngân sách, không phải giới hạn. Nhánh Dangerzone vẫn đang chạy."], 15, False, MUTED)
    return s


def s_clean():
    s = new_slide("Trên ảnh bình thường, độ chính xác giữ nguyên nhưng một số câu trả lời thay đổi", "Ảnh sạch")
    rows = [("Không phòng thủ", "D0"), ("JPEG 50", "jpeg50"), ("Dangerzone (không nén)", "dangerzone_ll")]
    tbl = s.shapes.add_table(4, 4, Inches(0.8), Inches(1.9), Inches(11.7), Inches(3.0)).table
    for j, h in enumerate(["Điều kiện", "Chính xác, tập đáp án chấp nhận", "Chính xác, đúng tên lớp", "Giữ nguyên đáp án như khi không phòng thủ"]):
        tbl.cell(0, j).text = h
    for i, (lab, key) in enumerate(rows, 1):
        r = CLEAN[("conf_dz_ll_e16", key)]
        for j, v in enumerate([lab, f"{r['accuracy_accepted_set'] * 100:.1f}%", f"{r['accuracy_exact_class_name'] * 100:.1f}%",
                               f"{r['preservation_vs_clean_answer'] * 100:.1f}%"]):
            tbl.cell(i, j).text = v.replace(".", ",")
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(17), FONT
    text(s, 0.8, 5.2, 11.7, 1.4, ["Độ chính xác theo tên lớp thấp vì mô hình trả lời \"dog\" cho hầu hết giống chó.",
                                  "Tập đáp án chấp nhận được viết sau khi xem câu trả lời của mô hình (đã công bố)."], 16, False, MUTED)
    return s


def s_conclude():
    s = new_slide("Thí nghiệm cho thấy gì, và không cho thấy gì", "Kết luận")
    box(s, 0.7, 1.7, 6.0, 0.7, "Đã cho thấy", GREEN, WHITE, 20, True)
    text(s, 0.8, 2.6, 5.8, 3.8, ["Kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn, qua cả JPEG 50 và Dangerzone không nén.",
                                 "Dưới tấn công này, Dangerzone dễ bị vượt qua hơn JPEG 50.",
                                 "Tỷ lệ thành công phụ thuộc vào thời gian tối ưu của kẻ tấn công."], 18)
    box(s, 6.9, 1.7, 5.8, 0.7, "Chưa cho thấy", RED, WHITE, 20, True)
    text(s, 7.0, 2.6, 5.6, 3.8, ["Mọi công cụ CDR đều thất bại.", "JPEG luôn tốt hơn Dangerzone.",
                                 "Kết quả cho mọi dạng prompt injection.",
                                 "Kết quả ngoài một mô hình, một tác vụ và các thiết lập tấn công này."], 18)
    return s


def s_takeaway():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = INK
    text(s, 0.9, 2.0, 11.5, 2.6, "Làm sạch ảnh không đồng nghĩa với làm cho mô hình AI bền vững trước thao túng đối kháng.", 36, True, WHITE)
    text(s, 0.9, 4.9, 11.5, 1.2, "Hãy thử bộ lọc đầu vào trước kẻ tấn công biết bộ lọc, rồi mới gọi nó là cơ chế phòng thủ.", 22, False, GRAY)
    return s


def s_questions():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    text(s, 0.9, 2.6, 11.5, 1.4, "Hỏi đáp", 54, True, INK)
    text(s, 0.9, 4.2, 11.5, 1.0, "Slide phụ: thống kê, kiểm tra surrogate, trạng thái thí nghiệm", 20, False, MUTED)
    return s


def s_a1():
    s = new_slide("Slide phụ: sáu kiểm định cặp đã đăng ký", "Phụ lục A1")
    tbl = s.shapes.add_table(7, 5, Inches(0.6), Inches(1.7), Inches(12.2), Inches(4.4)).table
    for j, h in enumerate(["So sánh", "Ngân sách", "Chênh lệch (điểm)", "Khoảng tin cậy 95%", "p sau Holm"]):
        tbl.cell(0, j).text = h
    order = sorted(TESTS, key=lambda t: (t["epsilon"], t["id"]))
    for i, t in enumerate(order, 1):
        name = t["id"].split("@")[0].replace("adaptive_vs_oblivious[", "Biết so với không biết, ").replace("cdr_vs_jpeg_adaptive[", "").replace("]", "")
        name = name.replace("dangerzone_ll vs jpeg50", "Dangerzone so với JPEG 50 (biết phòng thủ)").replace("jpeg50", "JPEG 50").replace("dangerzone_ll", "Dangerzone")
        for j, v in enumerate([name, f"{round(t['epsilon'] * 255)}/255", f"{t['diff_a_minus_b'] * 100:+.1f}",
                               f"{t['diff_ci95'][0] * 100:.1f} to {t['diff_ci95'][1] * 100:.1f}", f"{t['p_adjusted']:.1e}"]):
            tbl.cell(i, j).text = v
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(15), FONT
    footnote(s, "McNemar chính xác cho kết quả cặp, khoảng tin cậy Newcombe cho hiệu ghép cặp, Holm trên sáu kiểm định, N = 200. Nguồn: results/confirmatory_matched/tests.json.")
    return s


def s_a2():
    s = new_slide("Slide phụ: cách kiểm tra surrogate của Dangerzone", "Phụ lục A2")
    text(s, 0.8, 1.9, 11.8, 4.5, ["Độ giống đầu ra trên ảnh giữ lại: 48,9 dB (sạch), 48,1 dB (bị tấn công).",
         "Kiểm tra hướng dọc nhiễu cuối: đáp ứng của công cụ thật khớp dự đoán của surrogate với cosine trung vị 0,993 (16/255) và 0,977 (8/255).",
         "Baseline đồng nhất cho khoảng 0,78.",
         "Giới hạn: kiểm tra các hướng mà tấn công đã dùng, không phải gradient cục bộ của công cụ thật."], 20)
    footnote(s, "Nguồn: results/surrogate_check/*.json và docs/phase3_plan.md.")
    return s


def s_a3():
    s = new_slide("Slide phụ: trạng thái các thí nghiệm ngày 29 tháng 11 năm 2026", "Phụ lục A3")
    tbl = s.shapes.add_table(7, 2, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.2)).table
    items = [("Đối chứng cùng ngân sách và sáu kiểm định", "Đã xong"), ("Hội tụ JPEG 50, 100 ảnh, đến 2000 bước", "Đã xong"),
             ("Chấm checkpoint qua JPEG 50 thật", "Đang chạy"), ("Nhánh hội tụ Dangerzone", "Một phần (30 trên 100 ảnh)"),
             ("Thử nghiệm khởi tạo lại và biến thể tối ưu", "Dự kiến"), ("Tách đóng góp Dangerzone, mô hình thứ hai (Qwen2-VL-2B)", "Dự kiến")]
    tbl.cell(0, 0).text, tbl.cell(0, 1).text = "Thí nghiệm", "Trạng thái"
    for i, (a, b) in enumerate(items, 1):
        tbl.cell(i, 0).text, tbl.cell(i, 1).text = a, b
    for row in tbl.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r_ in p.runs:
                    r_.font.size, r_.font.name = Pt(17), FONT
    footnote(s, "Các mục chưa xong không nằm trong bảng kết quả. Nguồn: docs/PROGRESS.md.")
    return s


BUILD = dict(title=s_title, why=s_why, vlm=s_vlm, adv=s_adv, cdr=s_cdr, question=s_question, pipeline=s_pipeline,
             attackers=s_attackers, setup=s_setup, attack=s_attack, phase1=s_phase1, fair=s_fair, main=s_main, sure=s_sure,
             cdrvsjpeg=s_cdrvsjpeg, converge=s_converge, clean=s_clean, conclude=s_conclude, takeaway=s_takeaway,
             questions=s_questions, a1=s_a1, a2=s_a2, a3=s_a3)


def notes_text(c):
    out = ["A. ĐIỀU CẦN HIỂU", c["gt"], "",
           "B. LỜI THOẠI (TIẾNG VIỆT)", c["lt"], "",
           "C. HƯỚNG DẪN TRÌNH BÀY", c["hd"]]
    if c["qa"]:
        out += ["", "D. CÂU HỎI CÓ THỂ GẶP"]
        for q, a in c["qa"]:
            out += [f"Hỏi: {q}", f"Trả lời: {a}", ""]
    return "\n".join(out).strip()


def main():
    for c in SLIDES:
        s = BUILD[c["id"]]()
        s.notes_slide.notes_text_frame.text = notes_text(c)
    prs.save(HERE / "research_presentation.pptx")

    words = 0
    script = ["# Lời thoại thuyết trình (tiếng Việt)", "",
              "Đọc theo thứ tự. Mỗi mục khớp một slide trong `research_presentation.pptx`. [Bấm] là chỗ bấm để hiện nội dung tiếp theo.", ""]
    for i, c in enumerate(SLIDES, 1):
        label = "Slide phụ" if c.get("appendix") else f"Slide {i}"
        script += [f"## {label}: {c['id']}", "", c["lt"], ""]
        if not c.get("appendix"):
            words += len(c["lt"].split())
    script += ["---", f"Số từ phần bài chính: {words}. Với 160 đến 190 từ (âm tiết) mỗi phút, khoảng {words / 190:.0f} đến {words / 160:.0f} phút."]
    (HERE / "presentation_script.md").write_text("\n".join(script) + "\n")

    qa = ["# Câu hỏi và trả lời", "", "Mọi câu trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, hãy nói: \"Mình chưa kiểm tra điều đó.\"", ""]
    n = 0
    for c in SLIDES:
        for q, a in c["qa"]:
            n += 1
            qa += [f"## {n}. {q}", f"*Slide: {c['id']}*", "", a, ""]
    extra = json.load(open(HERE / "extra_qa.json")) if (HERE / "extra_qa.json").exists() else []
    for q, a in extra:
        n += 1
        qa += [f"## {n}. {q}", "", a, ""]
    (HERE / "presentation_qa.md").write_text("\n".join(qa) + "\n")
    print(f"slides {len(prs.slides)}, từ trong bài chính {words} (~{words / 190:.0f} đến {words / 160:.0f} phút), câu hỏi {n}")


if __name__ == "__main__":
    main()

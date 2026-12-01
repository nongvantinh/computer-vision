#!/usr/bin/env python
"""Rebuild slides 6 and 7 of DefenseTalkSlides-English-ReadAloud.odp in place (XML level), keeping all other slides.
Usage: python build_odp.py SRC.odp OUT.odp"""
import re, sys, zipfile, shutil, html
src, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
files = {n: z.read(n) for n in z.namelist()}
infos = {i.filename: i for i in z.infolist()}
c = files['content.xml'].decode('utf8')
pages = re.findall(r'<draw:page .*?</draw:page>', c, re.S)
p5, p6, p7 = pages[4], pages[5], pages[6]
esc = lambda t: html.escape(t, quote=False)

# ---- templates
rr = re.search(r'<draw:custom-shape draw:name="Rounded Rectangle 4".*?</draw:custom-shape>', p6, re.S).group(0)
arrow = re.search(r'<draw:custom-shape draw:name="Right Arrow 5".*?</draw:custom-shape>', p5, re.S).group(0)
tb = re.search(r'<draw:custom-shape draw:name="TextBox 9".*?</draw:custom-shape>', p6, re.S).group(0)
GEOM = rr[rr.index('<draw:enhanced-geometry'):]

# ---- extra text styles (copies of T15 / T20 at other sizes)
auto = re.search(r'<office:automatic-styles>.*?</office:automatic-styles>', c, re.S).group(0)
def tstyle(base, name, size):
    d = re.search(r'<style:style style:name="%s" style:family="text">.*?</style:style>' % base, auto, re.S).group(0)
    d = d.replace('style:name="%s"' % base, 'style:name="%s"' % name)
    d = re.sub(r'(font-size(?:-asian|-complex)?=")\d+pt', r'\g<1>%dpt' % size, d)
    return d
new_styles = ''.join([tstyle('T15', 'TB16', 16), tstyle('T15', 'TB14', 14), tstyle('T20', 'TH16', 16), tstyle('T15', 'TB18', 18), tstyle('T20', 'TH20', 20), tstyle('T20', 'TH22', 22),
                      tstyle('T21', 'TW18', 18) if 'style:name="T21"' in auto else ''])
c = c.replace('</office:automatic-styles>', new_styles + '</office:automatic-styles>', 1)

FILL = {'amber': ('gr58', 'P26'), 'blue': ('gr59', 'P19'), 'red': ('gr60', 'P27'), 'green': ('gr61', 'P21'),
        'gray': ('gr66', 'P10'), 'chipg': ('gr69', 'P28'), 'chipw': ('gr70', 'P29'), 'accent': ('gr62', 'P20')}
cnt = [100]
def card(kind, x, y, w, h, paras, center=False, white=False):
    """paras: list of (role, text); role 'h' heading, 'b' body, 'w' white body on accent."""
    g, pt = FILL[kind]
    cnt[0] += 1
    body = ''
    for role, t in paras:
        ps = 'P22' if center else ('P1' if role == 'h' else 'P17')
        ts = {'h': 'TH20', 'b': 'TB16', 'B': 'TB18', 'H': 'TH22', 'w': 'TW18', 's': 'TB14', 'x': 'TH16'}[role]
        body += '<text:p text:style-name="%s"><text:span text:style-name="%s">%s</text:span></text:p>' % (ps, ts, esc(t))
    s = '<draw:custom-shape draw:name="Gen %d" draw:style-name="%s" draw:text-style-name="%s" draw:layer="layout" svg:width="%.3fcm" svg:height="%.3fcm" svg:x="%.3fcm" svg:y="%.3fcm">' % (cnt[0], g, pt, w, h, x, y)
    return s + body + GEOM
def arr(x, y, w=0.75, h=0.8):
    cnt[0] += 1
    a = re.sub(r'draw:name="Right Arrow 5"', 'draw:name="Gen %d"' % cnt[0], arrow)
    a = re.sub(r'svg:width="[^"]*" svg:height="[^"]*" svg:x="[^"]*" svg:y="[^"]*"', 'svg:width="%.3fcm" svg:height="%.3fcm" svg:x="%.3fcm" svg:y="%.3fcm"' % (w, h, x, y), a, 1)
    return a
def textbox(x, y, w, h, t, role='b'):
    cnt[0] += 1
    ts = {'h': 'TH20', 'b': 'TB16', 'B': 'TB18'}[role]
    s = re.sub(r'draw:name="TextBox 9"', 'draw:name="Gen %d"' % cnt[0], tb)
    s = re.sub(r'svg:width="[^"]*" svg:height="[^"]*" svg:x="[^"]*" svg:y="[^"]*"', 'svg:width="%.3fcm" svg:height="%.3fcm" svg:x="%.3fcm" svg:y="%.3fcm"' % (w, h, x, y), s, 1)
    s = re.sub(r'<text:p .*?</text:p>', '<text:p text:style-name="P1"><text:span text:style-name="%s">%s</text:span></text:p>' % (ts, esc(t)), s, 1, flags=re.S)
    return s
def chain(y, h, specs, x0, x1, gap=0.9, kinds=None):
    """specs: [(width_weight, [paras...])]; evenly distribute between x0 and x1."""
    tot = sum(w for w, _ in specs); avail = x1 - x0 - gap * (len(specs) - 1)
    x = x0; out = ''
    for i, (w, paras) in enumerate(specs):
        ww = avail * w / tot
        kind = (kinds[i] if kinds else ('chipg' if i % 2 == 0 else 'chipw'))
        out += card(kind, x, y, ww, h, paras, center=True)
        x += ww
        if i < len(specs) - 1:
            out += arr(x + (gap - 0.7) / 2, y + h / 2 - 0.4, 0.7, 0.8)
            x += gap
    return out

# ---------------- slide 6
def head_parts(p):  # keep first 3 shapes (bar, tag, title) and the tail (notes)
    a = p.index('<draw:custom-shape draw:name="Rounded Rectangle 4"') if 'Rounded Rectangle 4"' in p else None
    return a
def split_page(p, first_gen):
    a = p.index(first_gen); b = p.index('<presentation:notes')
    return p[:a], p[b:]
h6, t6 = split_page(p6, '<draw:custom-shape draw:name="Rounded Rectangle 4"')
h6 = h6.replace('Removing hidden JPEG </text:span><text:span text:style-name="T8">compression for a fairer </text:span><text:span text:style-name="T8">Dangerzone evaluation', 'JPEG 50 and Dangerzone process the image differently</text:span><text:span text:style-name="T8">')
s6 = ''
x0 = 6.0; x1 = 32.5
s6 += card('amber', 1.524, 3.7, 4.0, 2.9, [('x', 'JPEG 50')], center=True)
s6 += chain(3.7, 2.9, [(1.05, [('s', 'Original image')]), (1.5, [('s', 'JPEG compression (quality 50)')]), (1.2, [('s', 'Decoded image')]), (0.9, [('s', 'LLaVA')]), (0.95, [('s', 'Answer')])], x0, x1, gap=0.9)
s6 += card('blue', 1.524, 7.0, 4.0, 3.5, [('x', 'Dangerzone')], center=True)
s6 += chain(7.0, 3.5, [(1.05, [('s', 'Original image')]), (1.3, [('s', 'Lossless PDF embedding')]), (2.2, [('x', 'Dangerzone (CDR)'), ('s', 'Sandbox → Rasterization → Document reconstruction')]), (1.25, [('s', 'Image extraction')]), (0.9, [('s', 'LLaVA')]), (0.95, [('s', 'Answer')])], x0, x1, gap=0.8)
s6 += card('amber', 1.524, 10.9, 15.2, 3.5, [('h', 'JPEG 50'), ('b', 'Purpose: reduce file size by lossy compression'), ('b', 'Not designed for adversarial robustness')])
s6 += card('blue', 17.3, 10.9, 15.2, 3.5, [('h', 'Dangerzone'), ('b', 'Purpose: Content Disarm and Reconstruction, to reduce risk from harmful document content'), ('b', 'Not designed for adversarial robustness')])
s6 += card('green', 1.524, 14.7, 30.99, 2.5, [('h', 'Lossless PDF adapter'), ('b', 'The legacy adapter added a hidden JPEG 75 step; lossless Flate embedding removes it. "Lossless" refers to the PDF embedding only, not to Dangerzone\'s full pipeline.')])
s6 += textbox(1.524, 17.45, 30.99, 1.2, 'JPEG as a defense: [5] (only its JPEG step is used here, not all of SHIELD). Image CDR: [6].', 'b').replace('TB16', 'T12')

# ---------------- slide 7
h7, t7 = split_page(p7, '<draw:custom-shape draw:name="Rounded Rectangle 4"')
h7 = h7.replace('A defense-aware attacker optimizes </text:span><text:span text:style-name="T8">through the defense, using PGD with </text:span><text:span text:style-name="T8">BPDA', 'How PGD generates a targeted adversarial image</text:span><text:span text:style-name="T8">')
s7 = textbox(1.524, 3.0, 30.99, 1.0, 'Example: fish → target answer "Shih-Tzu"; ε = 16/255; 500 iterations', 'h')
s7 += chain(4.2, 2.8, [(1.7, [('s', 'Image + question + target "Shih-Tzu"')]), (1, [('b', 'Targeted loss')]), (1, [('b', 'Gradient')]), (1.15, [('b', 'Update pixels (1/255)')]), (1.15, [('b', 'Project within ε')]), (1, [('b', 'Repeat 500×')]), (1.25, [('s', 'Adversarial image')])], 1.524, 32.51, gap=0.8)
s7 += card('gray', 1.524, 7.4, 30.99, 3.3, [('b', '• The target answer is chosen before optimization.'), ('b', '• PGD does not turn the fish into a dog: it finds small pixel changes, within ε, that lower the loss of the target answer.'), ('b', '• A generated image does not guarantee success: success is scored after the defense.')])
s7 += card('chipg', 1.524, 11.0, 15.2, 6.1, [('h', 'Defense-unaware'), ('b', 'Optimizes against LLaVA only.'), ('b', 'JPEG or Dangerzone is not part of the optimization; the defense is applied afterwards.')])
s7 += card('blue', 17.3, 11.0, 15.2, 6.1, [('h', 'Defense-aware (BPDA)'), ('b', 'JPEG 50: real JPEG in the forward pass, approximate gradient backward.'), ('b', 'Dangerzone: a fitted surrogate guides the optimization.'), ('b', 'Final success is always scored through the real defense.')])

# fix style on the unaware card: left aligned text (chipg is centered style P28) -> use gray
s7 = s7.replace('draw:style-name="gr69" draw:text-style-name="P28"', 'draw:style-name="gr66" draw:text-style-name="P10"')

# ---------------- notes
NOTES6 = """Đó là quy trình tổng quan của hệ thống. Bây giờ em xin so sánh hai cách xử lý ảnh mà em đánh giá: JPEG năm mươi và Dangerzone.
Với JPEG, ảnh gốc được nén ở chất lượng năm mươi, rồi giải nén thành ảnh mới và đưa vào mô hình LLaVA. JPEG được tạo ra để giảm dung lượng tệp bằng cách bỏ bớt những chi tiết nhỏ.
Với Dangerzone, em nhúng ảnh vào một tệp PDF không mất dữ liệu. Dangerzone mở tệp trong môi trường cách ly, chuyển nội dung thành điểm ảnh, dựng lại tài liệu, rồi em lấy ảnh ra để đưa vào LLaVA. Dangerzone dùng kỹ thuật CDR, tức vô hiệu hóa và tái tạo nội dung, nhằm giảm rủi ro từ nội dung độc hại trong tài liệu.
Thầy lưu ý rằng cả hai đều không được thiết kế riêng để bảo đảm độ bền trước tấn công đối kháng cho mô hình thị giác-ngôn ngữ. Em chỉ kiểm tra xem chúng có tác dụng đó hay không.
Có một chi tiết quan trọng trong thí nghiệm. Bộ chuyển ảnh sang PDF ban đầu của em ngầm nén ảnh bằng JPEG bảy mươi lăm, nên em đã thay bằng cách nhúng không mất dữ liệu. Nhưng không mất dữ liệu ở đây chỉ nói về bước nhúng vào PDF. Bản thân Dangerzone vẫn chuyển ảnh thành điểm ảnh và dựng lại, nên toàn bộ quy trình của nó không phải là không mất dữ liệu.
Vậy kẻ tấn công tạo ra ảnh như thế nào để vượt qua các bước xử lý này? Đó là nội dung của slide tiếp theo."""
NOTES7 = """Bây giờ em xin giải thích cách tạo ra một ảnh đối kháng có mục tiêu. Em lấy ví dụ ảnh con cá, và kẻ tấn công muốn mô hình trả lời là Shih-Tzu, một giống chó.
Từ mục tiêu này được chọn trước khi tối ưu. Sau đó thuật toán PGD lặp lại bốn bước. Một, đưa ảnh và câu hỏi vào LLaVA rồi tính loss, tức đo xem mô hình còn cách từ Shih-Tzu bao xa. Hai, tính gradient của loss theo từng điểm ảnh. Ba, thay đổi mỗi điểm ảnh một chút, khoảng một trên hai trăm năm mươi lăm, theo hướng làm loss giảm. Bốn, cắt lại để mỗi điểm ảnh không lệch khỏi ảnh gốc quá ngân sách epsilon. Trong thí nghiệm chính, em lặp lại năm trăm lần.
Thầy lưu ý rằng PGD không biến con cá thành con chó. Nó chỉ tìm những thay đổi rất nhỏ ở điểm ảnh để tác động đến câu trả lời của mô hình. Và tạo được ảnh đối kháng cũng chưa chắc đã thành công, vì em còn phải kiểm tra câu trả lời của mô hình sau phòng thủ.
Có hai loại kẻ tấn công. Loại không biết phòng thủ chỉ tối ưu trên LLaVA, còn JPEG hay Dangerzone chỉ được áp dụng sau đó. Loại biết phòng thủ đưa phòng thủ vào vòng tối ưu bằng BPDA. Với JPEG, em dùng bước JPEG thật ở chiều xuôi và một gradient xấp xỉ ở chiều ngược. Với Dangerzone, em dùng một mô hình thay thế đã được khớp để dẫn đường cho quá trình tối ưu. Nhưng kết quả thành công cuối cùng luôn được đo qua Dangerzone thật.
Sau khi đã hiểu cách tạo ảnh, ta cần xem thí nghiệm được thiết lập như thế nào."""
def set_notes(tail, text):
    paras = [t for t in text.split('\n')]
    xml = ''
    for i, t in enumerate(paras):
        if i: xml += '<text:p text:style-name="P3"><text:span text:style-name="T5"/></text:p>'
        xml += '<text:p text:style-name="P3"><text:span text:style-name="T5">%s</text:span></text:p>' % esc(t)
    return re.sub(r'(<draw:text-box>).*?(</draw:text-box>)', lambda m: m.group(1) + xml + m.group(2), tail, 1, flags=re.S)
t6 = set_notes(t6, NOTES6); t7 = set_notes(t7, NOTES7)

c = c.replace(p6, h6 + s6 + t6).replace(p7, h7 + s7 + t7)
files['content.xml'] = c.encode('utf8')
with zipfile.ZipFile(out, 'w') as o:
    o.writestr('mimetype', files['mimetype'], zipfile.ZIP_STORED)
    for n in z.namelist():
        if n == 'mimetype': continue
        o.writestr(infos[n], files[n], zipfile.ZIP_DEFLATED)
print('written', out)

"""Chức năng "Tạo CV": danh sách mẫu, chuẩn hóa dữ liệu nhập, điền sẵn từ hồ sơ và xuất PDF.

- Ba mẫu tự thiết kế của UniJob: Chuyên nghiệp (2 cột, đầu trang màu), Đơn giản (1 cột),
  Hiện đại (cột trái màu + dòng thời gian).
- Các mục nhiều dòng (học vấn, kinh nghiệm, hoạt động, chứng chỉ) nhập theo dạng
  "Thời gian | Tên | Mô tả", mỗi dòng một mục, rồi được tách thành danh sách dict.
- Xuất PDF bằng fpdf2 (thuần Python, chạy được trên Render), font DejaVu Sans có sẵn trong
  matplotlib nên hiển thị đủ dấu tiếng Việt mà không phải kèm thêm tệp font.
"""
import os
import re

# ---------------------------------------------------------------- mẫu & màu
TEMPLATES = {
    'chuyen-nghiep': {
        'name': 'Chuyên nghiệp', 'icon': 'bi-person-badge',
        'desc': 'Đầu trang màu, hai cột rõ ràng. Hợp vị trí văn phòng, thực tập và kinh doanh.',
    },
    'don-gian': {
        'name': 'Đơn giản', 'icon': 'bi-file-earmark-text',
        'desc': 'Một cột gọn gàng, dễ đọc. Hợp người mới đi làm và việc part-time.',
    },
    'hien-dai': {
        'name': 'Hiện đại', 'icon': 'bi-layout-sidebar',
        'desc': 'Cột trái nổi bật, dòng thời gian. Hợp ngành sáng tạo và công nghệ.',
    },
}
DEFAULT_TEMPLATE = 'chuyen-nghiep'

# Màu nhấn lấy từ bảng màu UniJob
COLORS = {
    'ink': ('Xanh mực', '#1b2a4a'),
    'blue': ('Xanh dương', '#2f5fd0'),
    'green': ('Xanh lá', '#0e8a6a'),
    'red': ('Đỏ', '#d93a2f'),
}
DEFAULT_COLOR = 'ink'

# Các trường văn bản của CV (khóa trong cột JSON)
FIELDS = ('full_name', 'headline', 'email', 'phone', 'address', 'birthday', 'link',
          'summary', 'education', 'experience', 'activities', 'skills', 'certificates', 'hobbies')
ENTRY_FIELDS = ('education', 'experience', 'activities', 'certificates')
MAX_CVS = 10


def template_info(key):
    return TEMPLATES.get(key) or TEMPLATES[DEFAULT_TEMPLATE]


def color_hex(key):
    return (COLORS.get(key) or COLORS[DEFAULT_COLOR])[1]


# ---------------------------------------------------------------- xử lý dữ liệu nhập
def parse_entries(text):
    """'2022 – 2026 | ĐH Văn Lang | Ngành KTPM' -> [{'time':..., 'title':..., 'detail':...}].

    Dòng không có dấu '|' được xem là tiêu đề. Dòng bắt đầu bằng '-' hoặc '+' là ý mô tả
    thêm cho mục ngay phía trên (để ghi nhiều gạch đầu dòng cho một công việc).
    """
    items = []
    for raw in (text or '').splitlines():
        line = raw.strip()
        if not line:
            continue
        if line[0] in '-+•' and items:
            items[-1]['bullets'].append(line.lstrip('-+• ').strip())
            continue
        parts = [p.strip() for p in line.split('|')]
        if len(parts) == 1:
            item = {'time': '', 'title': parts[0], 'detail': ''}
        elif len(parts) == 2:
            item = {'time': parts[0], 'title': parts[1], 'detail': ''}
        else:
            item = {'time': parts[0], 'title': parts[1], 'detail': ' | '.join(parts[2:])}
        item['bullets'] = []
        items.append(item)
    return items


def parse_list(text):
    """Kỹ năng/sở thích: phân tách bằng dấu ';', ',' hoặc xuống dòng."""
    return [s.strip() for s in re.split(r'[;\n,]', text or '') if s.strip()]


def view_model(data):
    """Chuẩn bị dữ liệu để hiển thị (HTML) hoặc xuất PDF."""
    d = {k: (data or {}).get(k) or '' for k in FIELDS}
    for k in ENTRY_FIELDS:
        d[k + '_items'] = parse_entries(d[k])
    d['skill_items'] = parse_list(d['skills'])
    d['hobby_items'] = parse_list(d['hobbies'])
    d['contacts'] = [(icon, d[k]) for k, icon in (('phone', 'bi-telephone'), ('email', 'bi-envelope'),
                                                  ('address', 'bi-geo-alt'), ('birthday', 'bi-calendar3'),
                                                  ('link', 'bi-link-45deg')) if d[k]]
    name = d['full_name'].strip()
    d['initials'] = ''.join(w[0] for w in name.split()[-2:]).upper() if name else 'CV'
    return d


def prefill_from_user(user):
    """Điền sẵn CV từ tài khoản + hồ sơ sinh viên hiện có."""
    p = user.student_profile
    data = {k: '' for k in FIELDS}
    data.update(full_name=user.full_name or '', email=user.email or '', phone=user.phone or '')
    if p:
        data['address'] = p.city or ''
        data['summary'] = p.bio or ''
        data['skills'] = '; '.join(p.skill_list)
        if p.university:
            detail = f'Ngành {p.major}' if p.major else ''
            if p.year_of_study:
                detail = (detail + ' – ' if detail else '') + f'Sinh viên năm {p.year_of_study}'
            data['education'] = f'Hiện tại | {p.university} | {detail}'.rstrip(' |')
        if p.major:
            data['headline'] = f'Sinh viên {p.major}'
    return data


def sample_data():
    """Dữ liệu mẫu (nhân vật hư cấu) để xem thử các mẫu CV."""
    return {
        'full_name': 'Trần Minh Anh', 'headline': 'Thực tập sinh Marketing',
        'email': 'minhanh.sv@email.com', 'phone': '0901 234 567', 'address': 'TP. Hồ Chí Minh',
        'birthday': '15/08/2004', 'link': 'linkedin.com/in/minhanh',
        'summary': 'Sinh viên năm 3 ngành Marketing, chăm chỉ và ham học hỏi. Mong muốn được thực tập trong '
                   'môi trường năng động để áp dụng kiến thức về nội dung số và phân tích dữ liệu.',
        'education': '2022 – 2026 | Đại học Văn Lang | Ngành Marketing – GPA 3.4/4',
        'experience': '06/2024 – nay | Cộng tác viên nội dung – Quán cà phê Mây | Viết bài và chụp ảnh cho fanpage\n'
                      '- Tăng 35% lượt tương tác sau 3 tháng\n'
                      '- Lên lịch đăng bài hằng tuần bằng Canva và Meta Business\n'
                      '09/2023 – 05/2024 | Gia sư tiếng Anh lớp 8 | Dạy kèm 2 buổi/tuần, học sinh tăng 2 điểm',
        'activities': '2023 – nay | CLB Truyền thông khoa | Trưởng ban nội dung, tổ chức 4 sự kiện',
        'skills': 'Canva; Excel; Google Analytics; Viết nội dung; Tiếng Anh (IELTS 6.5); Làm việc nhóm',
        'certificates': '2024 | IELTS 6.5\n2023 | Google Digital Marketing',
        'hobbies': 'Chụp ảnh; Đọc sách; Chạy bộ',
    }


# ---------------------------------------------------------------- xuất PDF (fpdf2)
def _font_dir():
    import matplotlib
    return os.path.join(matplotlib.get_data_path(), 'fonts', 'ttf')


def _rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix(rgb, t):
    """Pha màu với trắng (t=0 -> giữ nguyên, t=1 -> trắng) để có nền nhạt cùng tông."""
    return tuple(round(c + (255 - c) * t) for c in rgb)


INK, MUTED, LINE = (27, 42, 74), (91, 103, 128), (223, 228, 238)


def build_pdf(data, template=DEFAULT_TEMPLATE, color=DEFAULT_COLOR):
    """Trả về nội dung PDF (bytes) của CV theo mẫu & màu đã chọn."""
    from fpdf import FPDF

    d = view_model(data)
    accent = _rgb(color_hex(color))
    template = template if template in TEMPLATES else DEFAULT_TEMPLATE

    class CVPDF(FPDF):
        sidebar = None          # (x, w, màu nền) – vẽ lại nền cột bên trên mọi trang

        def header(self):
            if self.sidebar:
                x, w, fill = self.sidebar
                self.set_fill_color(*fill)
                self.rect(x, 0, w, self.h, style='F')

    pdf = CVPDF(format='A4', unit='mm')
    fd = _font_dir()
    pdf.add_font('DejaVu', '', os.path.join(fd, 'DejaVuSans.ttf'))
    pdf.add_font('DejaVu', 'B', os.path.join(fd, 'DejaVuSans-Bold.ttf'))
    pdf.add_font('DejaVu', 'I', os.path.join(fd, 'DejaVuSans-Oblique.ttf'))
    pdf.set_title(f"CV – {d['full_name'] or 'UniJob'}")
    pdf.set_author(d['full_name'] or 'UniJob')
    pdf.set_creator('UniJob – Tạo CV')
    pdf.set_auto_page_break(True, margin=14)

    W = pdf.w

    def text(x, w, txt, size=9.5, style='', color_=INK, h=None, align='L'):
        pdf.set_font('DejaVu', style, size)
        pdf.set_text_color(*color_)
        pdf.set_x(x)
        pdf.multi_cell(w, h or size * 0.5, txt, align=align, new_x='LMARGIN', new_y='NEXT')

    def heading(x, w, title, color_=None, rule=True, light=False):
        pdf.ln(3)
        c = (255, 255, 255) if light else (color_ or accent)
        text(x, w, title.upper(), size=10.5, style='B', color_=c, h=6)
        if rule:
            y = pdf.get_y()
            pdf.set_draw_color(*(_mix(accent, .55) if light else c))
            pdf.set_line_width(0.5 if not light else 0.3)
            pdf.line(x, y, x + (w if not light else 18), y)
        pdf.ln(2)

    def entries(x, w, items, timeline=False):
        for it in items:
            y0 = pdf.get_y()
            if timeline:
                pdf.set_fill_color(*accent)
                pdf.ellipse(x - 4.2, y0 + 1.2, 2.4, 2.4, style='F')
            title = it['title']
            text(x, w, title, size=10, style='B', h=5)
            if it['time'] or it['detail']:
                sub = ' · '.join(p for p in (it['time'], it['detail']) if p)
                text(x, w, sub, size=8.8, color_=MUTED, h=4.4)
            for b in it['bullets']:
                text(x + 3, w - 3, '• ' + b, size=9, h=4.5)
            pdf.ln(1.8)

    def paragraph(x, w, txt):
        if txt:
            text(x, w, txt, size=9.5, h=4.8)

    def side_block(x, w, light):
        """Liên hệ, kỹ năng, chứng chỉ, sở thích – dùng cho cột bên."""
        fg = (255, 255, 255) if light else INK
        sub = _mix(accent, .7) if light else MUTED
        if d['contacts']:
            heading(x, w, 'Liên hệ', rule=True, light=light)
            for _, val in d['contacts']:
                text(x, w, val, size=8.8, color_=fg, h=4.6)
                pdf.ln(0.8)
        if d['skill_items']:
            heading(x, w, 'Kỹ năng', light=light)
            for s in d['skill_items']:
                text(x, w, '▪ ' + s, size=9, color_=fg, h=4.7)
        if d['certificates_items']:
            heading(x, w, 'Chứng chỉ', light=light)
            for it in d['certificates_items']:
                text(x, w, it['title'], size=9, style='B', color_=fg, h=4.6)
                if it['time'] or it['detail']:
                    text(x, w, ' · '.join(p for p in (it['time'], it['detail']) if p), size=8.3, color_=sub, h=4.2)
                pdf.ln(0.8)
        if d['hobby_items']:
            heading(x, w, 'Sở thích', light=light)
            text(x, w, ', '.join(d['hobby_items']), size=9, color_=fg, h=4.7)

    def main_block(x, w, timeline=False):
        if d['summary']:
            heading(x, w, 'Mục tiêu nghề nghiệp')
            paragraph(x, w, d['summary'])
        for key, title in (('education', 'Học vấn'), ('experience', 'Kinh nghiệm làm việc'),
                           ('activities', 'Hoạt động')):
            if d[key + '_items']:
                heading(x, w, title)
                entries(x + (4 if timeline else 0), w - (4 if timeline else 0), d[key + '_items'], timeline)

    if template == 'don-gian':
        m = 18
        pdf.set_margins(m, 16, m)
        pdf.add_page()
        text(m, W - 2 * m, d['full_name'] or 'Họ và tên', size=22, style='B', color_=accent, h=10)
        if d['headline']:
            text(m, W - 2 * m, d['headline'], size=11.5, color_=INK, h=6)
        if d['contacts']:
            text(m, W - 2 * m, '   ·   '.join(v for _, v in d['contacts']), size=8.8, color_=MUTED, h=5)
        pdf.ln(1)
        main_block(m, W - 2 * m)
        if d['skill_items']:
            heading(m, W - 2 * m, 'Kỹ năng')
            paragraph(m, W - 2 * m, '  ·  '.join(d['skill_items']))
        if d['certificates_items']:
            heading(m, W - 2 * m, 'Chứng chỉ')
            entries(m, W - 2 * m, d['certificates_items'])
        if d['hobby_items']:
            heading(m, W - 2 * m, 'Sở thích')
            paragraph(m, W - 2 * m, ', '.join(d['hobby_items']))

    elif template == 'hien-dai':
        sw = 68                                           # độ rộng cột trái
        pdf.sidebar = (0, sw, accent)
        pdf.set_margins(sw + 10, 16, 14)
        pdf.add_page()
        # Cột trái: vòng tròn chữ cái đầu + họ tên + liên hệ/kỹ năng (vẽ trên trang 1)
        pdf.set_auto_page_break(False)
        sx, sw_in = 9, sw - 18
        pdf.set_fill_color(*_mix(accent, .25))
        pdf.ellipse(sw / 2 - 14, 14, 28, 28, style='F')
        pdf.set_font('DejaVu', 'B', 16)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(sw / 2 - 14, 14)
        pdf.cell(28, 28, d['initials'], align='C')
        pdf.set_y(48)
        text(sx, sw_in, d['full_name'] or 'Họ và tên', size=15, style='B', color_=(255, 255, 255), h=7, align='C')
        if d['headline']:
            text(sx, sw_in, d['headline'], size=9.5, color_=_mix(accent, .7), h=5, align='C')
        side_block(sx, sw_in, light=True)
        pdf.set_auto_page_break(True, margin=14)
        # Cột phải: nội dung chính có dòng thời gian
        pdf.set_y(14)
        main_block(sw + 10, W - sw - 24, timeline=True)

    else:  # chuyên nghiệp
        band = 38
        pdf.set_margins(14, 14, 14)
        pdf.add_page()
        pdf.set_fill_color(*accent)
        pdf.rect(0, 0, W, band, style='F')
        pdf.set_y(11)
        text(14, W - 28, d['full_name'] or 'Họ và tên', size=22, style='B', color_=(255, 255, 255), h=10)
        if d['headline']:
            text(14, W - 28, d['headline'], size=11.5, color_=_mix(accent, .75), h=6)
        # Cột trái nền nhạt trên mọi trang, bắt đầu dưới dải màu
        lw = 64
        pdf.set_fill_color(*_mix(accent, .92))
        pdf.rect(0, band, lw, pdf.h - band, style='F')
        pdf.set_auto_page_break(False)
        pdf.set_y(band + 4)
        side_block(10, lw - 18, light=False)
        pdf.set_auto_page_break(True, margin=14)
        pdf.sidebar = (0, lw, _mix(accent, .92))       # các trang sau vẫn có cột nền nhạt
        pdf.set_left_margin(lw + 8)
        pdf.set_y(band + 4)
        main_block(lw + 8, W - lw - 22)

    return bytes(pdf.output())


def pdf_filename(data):
    """'Trần Minh Anh' -> 'CV_Tran_Minh_Anh.pdf' (bỏ dấu để tên tệp an toàn trên mọi máy)."""
    import unicodedata
    from werkzeug.utils import secure_filename
    name = ((data or {}).get('full_name') or '').replace('đ', 'd').replace('Đ', 'D')
    name = ''.join(ch for ch in unicodedata.normalize('NFD', name) if unicodedata.category(ch) != 'Mn')
    return f'CV_{secure_filename(name) or "UniJob"}.pdf'

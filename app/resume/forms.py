from flask_wtf import FlaskForm
from wtforms import RadioField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional

from ..services.cv_builder import COLORS, DEFAULT_COLOR, DEFAULT_TEMPLATE, TEMPLATES

ENTRY_HINT = 'Mỗi dòng một mục: Thời gian | Tên | Mô tả. Dòng bắt đầu bằng "-" là ý chi tiết của mục phía trên.'


class CVBuilderForm(FlaskForm):
    """Form tạo/sửa CV từ mẫu. Các mục nhiều dòng được tách thành danh sách ở services/cv_builder.py."""
    title = StringField('Tên CV (chỉ mình bạn thấy)', validators=[DataRequired(), Length(max=120)],
                        render_kw={'placeholder': 'VD: CV thực tập Marketing'})
    template = RadioField('Mẫu CV', choices=[(k, v['name']) for k, v in TEMPLATES.items()], default=DEFAULT_TEMPLATE)
    color = RadioField('Màu chủ đạo', choices=[(k, v[0]) for k, v in COLORS.items()], default=DEFAULT_COLOR)

    full_name = StringField('Họ và tên', validators=[DataRequired(), Length(max=120)])
    headline = StringField('Vị trí mong muốn', validators=[Optional(), Length(max=120)],
                           render_kw={'placeholder': 'VD: Thực tập sinh Kế toán'})
    email = StringField('Email', validators=[Optional(), Email('Email không hợp lệ.'), Length(max=120)])
    phone = StringField('Số điện thoại', validators=[Optional(), Length(max=30)])
    address = StringField('Địa chỉ', validators=[Optional(), Length(max=150)])
    birthday = StringField('Ngày sinh', validators=[Optional(), Length(max=30)], render_kw={'placeholder': 'dd/mm/yyyy'})
    link = StringField('Website / LinkedIn / GitHub', validators=[Optional(), Length(max=150)])

    summary = TextAreaField('Mục tiêu nghề nghiệp', validators=[Optional(), Length(max=1000)], render_kw={'rows': 3})
    education = TextAreaField('Học vấn', validators=[Optional(), Length(max=1500)], description=ENTRY_HINT,
                              render_kw={'rows': 3, 'placeholder': '2022 – 2026 | Đại học Văn Lang | Ngành Kỹ thuật phần mềm – GPA 3.2'})
    experience = TextAreaField('Kinh nghiệm làm việc', validators=[Optional(), Length(max=3000)], description=ENTRY_HINT,
                               render_kw={'rows': 5, 'placeholder': '06/2024 – nay | Nhân viên phục vụ – Quán cà phê Mây | Ca tối\n- Phục vụ 80+ khách mỗi ca'})
    activities = TextAreaField('Hoạt động', validators=[Optional(), Length(max=1500)], description=ENTRY_HINT,
                               render_kw={'rows': 3, 'placeholder': '2023 – nay | CLB Tình nguyện | Thành viên ban tổ chức'})
    skills = TextAreaField('Kỹ năng', validators=[Optional(), Length(max=600)], description='Phân tách bằng dấu ; hoặc xuống dòng.',
                           render_kw={'rows': 2, 'placeholder': 'Excel; Canva; Tiếng Anh giao tiếp'})
    certificates = TextAreaField('Chứng chỉ', validators=[Optional(), Length(max=800)], description='Mỗi dòng: Năm | Tên chứng chỉ',
                                 render_kw={'rows': 2, 'placeholder': '2024 | IELTS 6.5'})
    hobbies = StringField('Sở thích', validators=[Optional(), Length(max=200)], render_kw={'placeholder': 'Đọc sách; Bóng đá'})
    submit = SubmitField('Lưu CV')

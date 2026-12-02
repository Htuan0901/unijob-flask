"""Form của các công cụ tính (GET để kết quả có thể chia sẻ bằng đường dẫn, nên tắt CSRF)."""
import re

from flask_wtf import FlaskForm
from wtforms import IntegerField, RadioField, SelectField, StringField
from wtforms.validators import InputRequired, NumberRange, Optional, ValidationError

from ..services.calculators import REGION_LABELS, REGION_MIN_WAGE

REGION_CHOICES = [(k, f'{REGION_LABELS[k]} – tối thiểu {v:,} đ'.replace(',', '.')) for k, v in REGION_MIN_WAGE.items()]


class MoneyField(StringField):
    """Ô nhập tiền chấp nhận '20.000.000', '20,000,000' hoặc '20000000' -> int."""
    def process_formdata(self, valuelist):
        self.raw_text = valuelist[0] if valuelist else ''
        digits = re.sub(r'\D', '', self.raw_text)
        self.data = int(digits) if digits else None

    def _value(self):
        return f'{self.data:,}'.replace(',', '.') if isinstance(self.data, int) else (self.data or '')


def positive_money(form, field):
    if field.data is None:
        raise ValidationError('Hãy nhập số tiền.')
    if field.data > 100_000_000_000:
        raise ValidationError('Số tiền quá lớn.')


class ToolForm(FlaskForm):
    class Meta:
        csrf = False


class SalaryForm(ToolForm):
    direction = RadioField('Chiều quy đổi', choices=[('gross', 'Gross → Net'), ('net', 'Net → Gross')], default='gross')
    amount = MoneyField('Mức lương (VNĐ/tháng)', validators=[positive_money], render_kw={'placeholder': 'VD: 15.000.000', 'inputmode': 'numeric'})
    insured = MoneyField('Lương đóng bảo hiểm (bỏ trống = theo lương chính thức)', validators=[Optional()],
                         render_kw={'placeholder': 'Theo lương chính thức', 'inputmode': 'numeric'})
    dependents = IntegerField('Số người phụ thuộc', default=0, validators=[Optional(), NumberRange(0, 20)])
    region = SelectField('Vùng (nơi làm việc)', coerce=int, choices=REGION_CHOICES, default=1)


class PITForm(ToolForm):
    contract = RadioField('Loại hợp đồng', default='long', choices=[
        ('long', 'Từ 3 tháng trở lên'), ('short', 'Dưới 3 tháng / thời vụ')])
    income = MoneyField('Tổng thu nhập từ lương, tiền công (VNĐ/tháng)', validators=[positive_money],
                        render_kw={'placeholder': 'VD: 25.000.000', 'inputmode': 'numeric'})
    insurance = MoneyField('Bảo hiểm bắt buộc đã đóng (VNĐ/tháng)', validators=[Optional()],
                           render_kw={'placeholder': '0', 'inputmode': 'numeric'})
    dependents = IntegerField('Số người phụ thuộc', default=0, validators=[Optional(), NumberRange(0, 20)])
    other = MoneyField('Khoản giảm trừ khác (từ thiện, quỹ hưu trí tự nguyện…)', validators=[Optional()],
                       render_kw={'placeholder': '0', 'inputmode': 'numeric'})


class UnemploymentForm(ToolForm):
    avg_salary = MoneyField('Bình quân lương đóng BHTN 6 tháng gần nhất (VNĐ)', validators=[positive_money],
                            render_kw={'placeholder': 'VD: 9.000.000', 'inputmode': 'numeric'})
    months = IntegerField('Tổng số tháng đã đóng BHTN', validators=[InputRequired('Hãy nhập số tháng.'), NumberRange(0, 600)])
    region = SelectField('Vùng (nơi làm việc)', coerce=int, choices=REGION_CHOICES, default=1)


class LumpSumForm(ToolForm):
    avg_salary = MoneyField('Bình quân tiền lương tháng đóng BHXH (VNĐ)', validators=[positive_money],
                            render_kw={'placeholder': 'VD: 8.000.000', 'inputmode': 'numeric'})
    years_before = IntegerField('Số năm', default=0, validators=[Optional(), NumberRange(0, 50)])
    months_before = IntegerField('Số tháng', default=0, validators=[Optional(), NumberRange(0, 11)])
    years_after = IntegerField('Số năm', default=0, validators=[Optional(), NumberRange(0, 50)])
    months_after = IntegerField('Số tháng', default=0, validators=[Optional(), NumberRange(0, 11)])

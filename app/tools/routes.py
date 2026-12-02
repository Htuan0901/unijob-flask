"""Menu "Công cụ": tính lương Gross/Net, thuế TNCN, trợ cấp thất nghiệp, BHXH một lần.

Mỗi công cụ là một trang có form GET (kết quả chia sẻ được bằng đường dẫn); công thức nằm ở
services/calculators.py. Tra cứu lương và quy đổi tiền tệ (đã có ở blueprint main) cũng nằm trong menu này.
"""
from flask import render_template, request

from . import tools
from .forms import LumpSumForm, PITForm, SalaryForm, UnemploymentForm
from ..services import calculators as calc

# Danh sách công cụ hiển thị ở menu thả xuống, trang tổng hợp và cột "Công cụ khác"
TOOLS = [
    {'endpoint': 'tools.gross_net', 'icon': 'bi-wallet2', 'tone': 'blue', 'name': 'Tính lương Gross/Net',
     'desc': 'Quy đổi lương Gross sang Net và ngược lại, xem rõ từng khoản bảo hiểm, thuế.'},
    {'endpoint': 'tools.pit', 'icon': 'bi-calculator', 'tone': 'red', 'name': 'Tính thuế thu nhập cá nhân',
     'desc': 'Ước tính thuế TNCN theo biểu lũy tiến, có cả trường hợp làm thời vụ.'},
    {'endpoint': 'tools.unemployment', 'icon': 'bi-shield-check', 'tone': 'green', 'name': 'Tính trợ cấp thất nghiệp',
     'desc': 'Số tiền mỗi tháng và số tháng được hưởng bảo hiểm thất nghiệp.'},
    {'endpoint': 'tools.lump_sum', 'icon': 'bi-piggy-bank', 'tone': 'yellow', 'name': 'Tính BHXH một lần',
     'desc': 'Ước tính khoản bảo hiểm xã hội nhận được khi rút một lần.'},
    {'endpoint': 'main.salary', 'icon': 'bi-graph-up-arrow', 'tone': 'blue', 'name': 'Tra cứu lương thị trường',
     'desc': 'Mức lương P25 – trung vị – P75 theo ngành, kinh nghiệm và tỉnh/thành.'},
    {'endpoint': 'main.currency', 'icon': 'bi-currency-exchange', 'tone': 'green', 'name': 'Quy đổi tiền tệ',
     'desc': 'Đổi VNĐ sang USD, EUR, JPY… theo tỷ giá cập nhật.'},
]


@tools.app_context_processor
def inject_tools():
    return {'nav_tools': TOOLS}


def _page(template, form, **ctx):
    me = next(t for t in TOOLS if t['endpoint'] == request.endpoint)
    return render_template(f'tools/{template}.html', form=form, tools_list=TOOLS, calc=calc, me=me, **ctx)


def _submitted():
    return bool(request.args)


@tools.route('/')
def index():
    return render_template('tools/index.html', tools_list=TOOLS)


@tools.route('/luong-gross-net')
def gross_net():
    form = SalaryForm(request.args)
    result = error = None
    if _submitted() and form.validate():
        try:
            fn = calc.net_to_gross if form.direction.data == 'net' else calc.gross_to_net
            result = fn(form.amount.data, form.dependents.data or 0, form.region.data, form.insured.data)
        except calc.CalcError as e:
            error = str(e)
    return _page('gross_net', form, result=result, error=error)


@tools.route('/thue-tncn')
def pit():
    form = PITForm(request.args)
    result = error = None
    if _submitted() and form.validate():
        try:
            result = calc.pit(form.income.data, form.insurance.data or 0, form.dependents.data or 0,
                              form.other.data or 0, form.contract.data)
        except calc.CalcError as e:
            error = str(e)
    return _page('pit', form, result=result, error=error)


@tools.route('/tro-cap-that-nghiep')
def unemployment():
    form = UnemploymentForm(request.args)
    result = error = None
    if _submitted() and form.validate():
        try:
            result = calc.unemployment_benefit(form.avg_salary.data, form.months.data, form.region.data)
        except calc.CalcError as e:
            error = str(e)
    return _page('unemployment', form, result=result, error=error)


@tools.route('/bhxh-mot-lan')
def lump_sum():
    form = LumpSumForm(request.args)
    result = error = None
    if _submitted() and form.validate():
        try:
            result = calc.social_insurance_lump_sum(form.avg_salary.data, form.years_before.data or 0,
                                                    form.months_before.data or 0, form.years_after.data or 0,
                                                    form.months_after.data or 0)
        except calc.CalcError as e:
            error = str(e)
    return _page('lump_sum', form, result=result, error=error)

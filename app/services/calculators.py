"""Các công cụ tính toán lương – thuế – bảo hiểm (menu "Công cụ").

Mọi hàm là hàm thuần (không đụng CSDL) để dễ kiểm thử. Tham số pháp lý gom ở đầu tệp,
khi Nhà nước thay đổi chỉ cần sửa một chỗ. Giá trị dùng tại thời điểm làm đồ án (12/2026):

- Giảm trừ gia cảnh: bản thân 15,5 triệu, mỗi người phụ thuộc 6,2 triệu/tháng
  (Nghị quyết 110/2025/UBTVQH15, áp dụng từ kỳ tính thuế 2026).
- Biểu thuế lũy tiến 5 bậc 5% – 10% – 20% – 30% – 35% (Luật Thuế TNCN sửa đổi 2025).
- Người lao động đóng BHXH 8%, BHYT 1,5%, BHTN 1%; doanh nghiệp đóng 17,5% + 3% + 1%.
- Lương đóng BHXH, BHYT tối đa 20 lần lương cơ sở (2.340.000 đ); BHTN tối đa 20 lần lương tối thiểu vùng.
- Lương tối thiểu vùng từ 01/01/2026 (Nghị định 293/2025/NĐ-CP).
- Trợ cấp thất nghiệp 60% bình quân lương 6 tháng, tối đa 5 lần lương tối thiểu vùng, 3–12 tháng.
- BHXH một lần: 1,5 tháng lương/năm đóng trước 2014, 2 tháng lương/năm đóng từ 2014.
"""
from dataclasses import dataclass, field

PERSONAL_DEDUCTION = 15_500_000
DEPENDENT_DEDUCTION = 6_200_000
BASE_SALARY = 2_340_000                     # lương cơ sở
REGION_MIN_WAGE = {1: 5_310_000, 2: 4_730_000, 3: 4_140_000, 4: 3_700_000}
REGION_LABELS = {1: 'Vùng I', 2: 'Vùng II', 3: 'Vùng III', 4: 'Vùng IV'}

# (mức trần của bậc theo tháng, thuế suất); None = không giới hạn
TAX_BRACKETS = [(10_000_000, 0.05), (30_000_000, 0.10), (50_000_000, 0.20), (80_000_000, 0.30), (None, 0.35)]

EMPLOYEE_RATES = {'bhxh': 0.08, 'bhyt': 0.015, 'bhtn': 0.01}
EMPLOYER_RATES = {'bhxh': 0.175, 'bhyt': 0.03, 'bhtn': 0.01}
INSURANCE_LABELS = {'bhxh': 'Bảo hiểm xã hội', 'bhyt': 'Bảo hiểm y tế', 'bhtn': 'Bảo hiểm thất nghiệp'}

CASUAL_TAX_RATE = 0.10                      # hợp đồng dưới 3 tháng / không ký HĐ
CASUAL_THRESHOLD = 2_000_000                # khấu trừ khi mỗi lần trả từ 2 triệu


class CalcError(ValueError):
    pass


# ---------------------------------------------------------------- thuế TNCN
def progressive_tax(taxable):
    """Thuế theo biểu lũy tiến từng phần. Trả (tổng thuế, bảng 5 bậc với phần thu nhập và thuế mỗi bậc)."""
    taxable = max(0, int(taxable))
    rows, lower = [], 0
    for i, (upper, rate) in enumerate(TAX_BRACKETS, start=1):
        portion = max(0, (taxable if upper is None else min(taxable, upper)) - lower)
        rows.append({'level': i, 'from': lower, 'to': upper, 'rate': rate, 'amount': portion,
                     'tax': round(portion * rate)})
        lower = upper if upper is not None else lower
    return sum(r['tax'] for r in rows), rows


def family_deduction(dependents=0):
    return PERSONAL_DEDUCTION + DEPENDENT_DEDUCTION * max(0, int(dependents or 0))


def pit(income, insurance=0, dependents=0, other_deductions=0, contract='long'):
    """Thuế TNCN tháng từ tiền lương, tiền công.

    contract='long': HĐ từ 3 tháng (biểu lũy tiến sau giảm trừ);
    contract='short': HĐ dưới 3 tháng / không ký HĐ, khấu trừ 10% nếu thu nhập từ 2 triệu.
    """
    if income < 0 or insurance < 0 or other_deductions < 0:
        raise CalcError('Số tiền không được âm.')
    if contract == 'short':
        tax = round(income * CASUAL_TAX_RATE) if income >= CASUAL_THRESHOLD else 0
        return {'contract': 'short', 'income': income, 'tax': tax, 'net': income - tax, 'brackets': [],
                'taxable': income if tax else 0, 'deduction': 0, 'insurance': 0, 'other': 0}
    deduction = family_deduction(dependents)
    assessable = max(0, income - insurance)               # thu nhập chịu thuế (đã trừ bảo hiểm bắt buộc)
    taxable = max(0, assessable - deduction - other_deductions)
    tax, rows = progressive_tax(taxable)
    return {'contract': 'long', 'income': income, 'insurance': insurance, 'deduction': deduction,
            'other': other_deductions, 'taxable': taxable, 'tax': tax, 'brackets': rows,
            'net': income - insurance - tax, 'effective_rate': tax / income if income else 0}


# ---------------------------------------------------------------- Gross <-> Net
def insurance_breakdown(insured_salary, region=1, rates=EMPLOYEE_RATES):
    cap_social = 20 * BASE_SALARY
    cap_unemp = 20 * REGION_MIN_WAGE[region]
    base = {'bhxh': min(insured_salary, cap_social), 'bhyt': min(insured_salary, cap_social),
            'bhtn': min(insured_salary, cap_unemp)}
    items = {k: round(base[k] * rates[k]) for k in rates}
    return items, sum(items.values())


@dataclass
class SalaryResult:
    gross: int
    net: int
    insured_salary: int
    region: int
    dependents: int
    insurance: dict
    insurance_total: int
    employer: dict
    employer_total: int
    deduction: int
    taxable: int
    tax: int
    brackets: list = field(default_factory=list)

    @property
    def employer_cost(self):
        return self.gross + self.employer_total


def gross_to_net(gross, dependents=0, region=1, insured_salary=None):
    if gross <= 0:
        raise CalcError('Hãy nhập mức lương lớn hơn 0.')
    if region not in REGION_MIN_WAGE:
        raise CalcError('Vùng không hợp lệ.')
    insured = gross if insured_salary in (None, 0) else min(insured_salary, gross)
    ins, ins_total = insurance_breakdown(insured, region)
    emp, emp_total = insurance_breakdown(insured, region, EMPLOYER_RATES)
    deduction = family_deduction(dependents)
    taxable = max(0, gross - ins_total - deduction)
    tax, rows = progressive_tax(taxable)
    return SalaryResult(gross=gross, net=gross - ins_total - tax, insured_salary=insured, region=region,
                        dependents=dependents, insurance=ins, insurance_total=ins_total, employer=emp,
                        employer_total=emp_total, deduction=deduction, taxable=taxable, tax=tax, brackets=rows)


def net_to_gross(net, dependents=0, region=1, insured_salary=None):
    """Tìm lương Gross sao cho Net khớp (tìm nhị phân – Net tăng đơn điệu theo Gross)."""
    if net <= 0:
        raise CalcError('Hãy nhập mức lương lớn hơn 0.')
    lo, hi = net, net * 2 + 10_000_000
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if gross_to_net(mid, dependents, region, insured_salary).net < net:
            lo = mid
        else:
            hi = mid
    return gross_to_net(hi, dependents, region, insured_salary)


# ---------------------------------------------------------------- bảo hiểm thất nghiệp
def unemployment_benefit(avg_salary, months_paid, region=1):
    """Trợ cấp thất nghiệp: 60% bình quân lương 6 tháng gần nhất, tối đa 5 lần lương tối thiểu vùng.

    Đóng 12–36 tháng: hưởng 3 tháng; sau đó cứ đủ 12 tháng đóng thêm được thêm 1 tháng, tối đa 12 tháng.
    """
    if avg_salary <= 0 or months_paid < 0:
        raise CalcError('Hãy nhập tiền lương và số tháng đóng hợp lệ.')
    if region not in REGION_MIN_WAGE:
        raise CalcError('Vùng không hợp lệ.')
    cap = 5 * REGION_MIN_WAGE[region]
    raw = round(avg_salary * 0.6)
    monthly = min(raw, cap)
    if months_paid < 12:
        return {'eligible': False, 'monthly': monthly, 'months': 0, 'total': 0, 'cap': cap, 'capped': raw > cap,
                'months_paid': months_paid, 'reserved': months_paid}
    months = min(12, 3 + max(0, (months_paid - 36) // 12))
    used = 36 + (months - 3) * 12 if months > 3 else min(months_paid, 36)
    return {'eligible': True, 'monthly': monthly, 'months': months, 'total': monthly * months, 'cap': cap,
            'capped': raw > cap, 'months_paid': months_paid, 'reserved': max(0, months_paid - used)}


# ---------------------------------------------------------------- BHXH một lần
def _years(years, months):
    """Quy đổi thời gian đóng: tháng lẻ 1–6 tính nửa năm, 7–11 tính một năm."""
    total = years * 12 + months
    y, m = divmod(total, 12)
    return y + (0 if m == 0 else 0.5 if m <= 6 else 1), total


def social_insurance_lump_sum(avg_salary, years_before_2014=0, months_before_2014=0,
                              years_from_2014=0, months_from_2014=0):
    """BHXH một lần (bắt buộc): 1,5 tháng lương bình quân cho mỗi năm trước 2014, 2 tháng cho mỗi năm từ 2014.

    Tổng thời gian đóng dưới 1 năm: 22% tổng tiền lương đã đóng, tối đa 2 tháng lương bình quân.
    Tháng lẻ của giai đoạn trước 2014 được cộng sang giai đoạn từ 2014 (cách tính phổ biến).
    """
    vals = (avg_salary, years_before_2014, months_before_2014, years_from_2014, months_from_2014)
    if any(v < 0 for v in vals) or avg_salary <= 0:
        raise CalcError('Hãy nhập tiền lương và thời gian đóng hợp lệ.')
    if months_before_2014 > 11 or months_from_2014 > 11:
        raise CalcError('Số tháng lẻ tối đa là 11.')
    total_months = (years_before_2014 + years_from_2014) * 12 + months_before_2014 + months_from_2014
    if total_months == 0:
        raise CalcError('Hãy nhập thời gian đã đóng BHXH.')
    if total_months < 12:
        amount = min(round(avg_salary * total_months * 0.22), 2 * avg_salary)
        return {'short': True, 'total_months': total_months, 'amount': amount, 'rows': [],
                'avg_salary': avg_salary}
    # tháng lẻ trước 2014 chuyển sang giai đoạn sau
    before_y = years_before_2014
    after_y, _ = _years(years_from_2014, months_from_2014 + months_before_2014)
    rows = []
    if before_y:
        rows.append({'label': 'Trước năm 2014', 'years': before_y, 'factor': 1.5,
                     'amount': round(before_y * 1.5 * avg_salary)})
    if after_y:
        rows.append({'label': 'Từ năm 2014', 'years': after_y, 'factor': 2,
                     'amount': round(after_y * 2 * avg_salary)})
    return {'short': False, 'total_months': total_months, 'rows': rows,
            'amount': sum(r['amount'] for r in rows), 'avg_salary': avg_salary}

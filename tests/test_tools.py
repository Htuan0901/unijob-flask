"""Kiểm thử công cụ tính lương Gross/Net, thuế TNCN, trợ cấp thất nghiệp, BHXH một lần và Cẩm nang."""
import pytest

from app.services import calculators as calc


def test_progressive_tax_brackets():
    assert calc.progressive_tax(0)[0] == 0
    assert calc.progressive_tax(10_000_000)[0] == 500_000
    # 10tr*5% + 20tr*10% + 20tr*20% + 30tr*30% + 20tr*35%
    assert calc.progressive_tax(100_000_000)[0] == 500_000 + 2_000_000 + 4_000_000 + 9_000_000 + 7_000_000
    assert len(calc.progressive_tax(5_000_000)[1]) == 5


def test_gross_to_net_and_back():
    r = calc.gross_to_net(20_000_000)
    assert r.insurance_total == 2_100_000 and r.taxable == 2_400_000 and r.tax == 120_000
    assert r.net == 17_780_000
    big = calc.gross_to_net(60_000_000, dependents=1)
    assert big.insurance['bhxh'] == round(20 * calc.BASE_SALARY * 0.08)          # áp trần 20 lần lương cơ sở
    assert calc.net_to_gross(big.net, dependents=1).gross == 60_000_000
    assert calc.gross_to_net(10_000_000).tax == 0
    with pytest.raises(calc.CalcError):
        calc.gross_to_net(0)


def test_pit_long_and_short_contract():
    r = calc.pit(40_000_000, insurance=4_200_000)
    assert r['taxable'] == 40_000_000 - 4_200_000 - calc.PERSONAL_DEDUCTION
    assert calc.pit(3_000_000, contract='short')['tax'] == 300_000
    assert calc.pit(1_500_000, contract='short')['tax'] == 0


def test_unemployment_benefit():
    r = calc.unemployment_benefit(10_000_000, 50)
    assert r['monthly'] == 6_000_000 and r['months'] == 4 and r['reserved'] == 2
    capped = calc.unemployment_benefit(80_000_000, 200)
    assert capped['monthly'] == 5 * calc.REGION_MIN_WAGE[1] and capped['months'] == 12
    assert calc.unemployment_benefit(10_000_000, 11)['eligible'] is False


def test_social_insurance_lump_sum():
    r = calc.social_insurance_lump_sum(8_000_000, 3, 8, 5, 5)          # 8+5 = 13 tháng lẻ -> 6 năm 1 tháng
    assert r['amount'] == round(3 * 1.5 * 8_000_000) + round(6.5 * 2 * 8_000_000)
    short = calc.social_insurance_lump_sum(8_000_000, months_from_2014=7)
    assert short['short'] and short['amount'] == round(8_000_000 * 7 * 0.22)
    with pytest.raises(calc.CalcError):
        calc.social_insurance_lump_sum(8_000_000)


def test_tool_pages(client, app):
    assert 'Tính thuế thu nhập cá nhân' in client.get('/cong-cu/').get_data(as_text=True)
    html = client.get('/cong-cu/luong-gross-net?direction=gross&amount=20.000.000&region=1').get_data(as_text=True)
    assert '17.780.000' in html
    html = client.get('/cong-cu/luong-gross-net?amount=').get_data(as_text=True)
    assert 'Hãy nhập số tiền' in html
    assert '300.000' in client.get('/cong-cu/thue-tncn?contract=short&income=3000000').get_data(as_text=True)
    assert '6.000.000' in client.get('/cong-cu/tro-cap-that-nghiep?avg_salary=10000000&months=50&region=1').get_data(as_text=True)
    assert 'Ước tính BHXH một lần' in client.get('/cong-cu/bhxh-mot-lan?avg_salary=8000000&years_after=2').get_data(as_text=True)


def test_handbook_pages(client, app):
    assert 'Cẩm nang tuyển dụng' in client.get('/cam-nang/').get_data(as_text=True)
    assert client.get('/cam-nang/luong-gross-va-net-khac-nhau-the-nao').status_code == 200
    assert client.get('/cam-nang/khong-ton-tai').status_code == 404
    assert client.get('/cam-nang/?nhom=sai').status_code == 404

"""Kiểm thử chức năng Tạo CV: điền sẵn từ hồ sơ, lưu/sửa/xóa, phân quyền, xuất PDF, dùng làm CV ứng tuyển."""
import sqlalchemy as sa

from app import db
from app.models import CVDocument
from app.services import cv_builder
from tests.conftest import login, make_user

DATA = {'title': 'CV thực tập', 'template': 'hien-dai', 'color': 'green', 'full_name': 'Trần Minh Anh',
        'headline': 'Thực tập sinh Marketing', 'email': 'anh@test.vn', 'phone': '0901',
        'education': '2022 – 2026 | Đại học Văn Lang | Marketing',
        'experience': '06/2024 – nay | Cộng tác viên | Viết bài\n- Tăng 35% tương tác',
        'skills': 'Canva; Excel', 'certificates': '2024 | IELTS 6.5'}


def test_parse_entries_and_lists():
    items = cv_builder.parse_entries('2022 | ĐH Văn Lang | KTPM\n- GPA 3.2\nCLB Tin học')
    assert items[0] == {'time': '2022', 'title': 'ĐH Văn Lang', 'detail': 'KTPM', 'bullets': ['GPA 3.2']}
    assert items[1]['title'] == 'CLB Tin học' and items[1]['time'] == ''
    assert cv_builder.parse_list('Excel; Canva\nTiếng Anh,') == ['Excel', 'Canva', 'Tiếng Anh']


def test_gallery_public_and_nav_menus(client, app):
    html = client.get('/tao-cv/').get_data(as_text=True)
    assert 'Mẫu CV Chuyên nghiệp' in html and 'Mẫu CV Hiện đại' in html
    home = client.get('/').get_data(as_text=True)
    assert 'Tạo CV' in home and 'Công cụ' in home and 'Tính lương Gross/Net' in home
    assert 'Cẩm nang lương' in home
    assert client.get('/tao-cv/mau/don-gian').status_code == 200
    assert client.get('/tao-cv/mau/khong-co').status_code == 404


def test_create_requires_student(client, people):
    assert client.get('/tao-cv/moi').status_code == 302            # chưa đăng nhập -> trang đăng nhập
    login(client, 'ntd@test.vn')
    assert client.get('/tao-cv/moi').status_code == 403


def test_prefill_create_edit_and_preview(client, people):
    login(client, 'sv@test.vn')
    html = client.get('/tao-cv/moi?mau=don-gian').get_data(as_text=True)
    assert 'Quản trị khách sạn' in html and 'sv@test.vn' in html     # điền sẵn từ hồ sơ
    r = client.post('/tao-cv/moi', data=DATA, follow_redirects=True)
    assert 'Đã lưu CV' in r.get_data(as_text=True)
    cv = db.session.scalar(sa.select(CVDocument))
    assert cv.template == 'hien-dai' and cv.data['full_name'] == 'Trần Minh Anh'
    r = client.post(f'/tao-cv/{cv.id}/sua', data=dict(DATA, template='chuyen-nghiep', headline='Nhân viên bán hàng'),
                    follow_redirects=True)
    db.session.refresh(cv)
    assert cv.template == 'chuyen-nghiep' and cv.data['headline'] == 'Nhân viên bán hàng'
    preview = client.post('/tao-cv/xem-truoc', data=DATA).get_data(as_text=True)
    assert 'tpl-hien-dai' in preview and 'Tăng 35% tương tác' in preview
    view = client.get(f'/tao-cv/{cv.id}').get_data(as_text=True)
    assert 'IELTS 6.5' in view and 'window.print()' in view


def test_validation_errors(client, people):
    login(client, 'sv@test.vn')
    html = client.post('/tao-cv/moi', data=dict(DATA, full_name='', email='sai-email')).get_data(as_text=True)
    assert 'Email không hợp lệ' in html
    assert db.session.scalar(sa.select(sa.func.count(CVDocument.id))) == 0


def test_pdf_download_and_use_for_apply(client, people):
    login(client, 'sv@test.vn')
    client.post('/tao-cv/moi', data=DATA)
    cv = db.session.scalar(sa.select(CVDocument))
    r = client.get(f'/tao-cv/{cv.id}/pdf')
    assert r.status_code == 200 and r.mimetype == 'application/pdf' and r.data.startswith(b'%PDF-')
    assert 'CV_Tran_Minh_Anh.pdf' in r.headers['Content-Disposition']
    r = client.post(f'/tao-cv/{cv.id}/ung-tuyen', follow_redirects=True)
    assert 'làm CV ứng tuyển' in r.get_data(as_text=True)
    p = people['stu'].student_profile
    db.session.refresh(p)
    assert p.has_cv and p.cv_original_name == 'CV_Tran_Minh_Anh.pdf'
    r = client.get(f'/students/{people["stu"].id}/cv')
    assert r.data.startswith(b'%PDF-')
    r.close()


def test_other_student_cannot_touch_cv(client, people):
    login(client, 'sv@test.vn')
    client.post('/tao-cv/moi', data=DATA)
    cv = db.session.scalar(sa.select(CVDocument))
    client.get('/auth/logout')
    login(client, 'sv2@test.vn')
    assert client.get(f'/tao-cv/{cv.id}/sua').status_code == 403
    assert client.get(f'/tao-cv/{cv.id}/pdf').status_code == 403
    assert client.post(f'/tao-cv/{cv.id}/xoa').status_code == 403


def test_delete_cv(client, people):
    login(client, 'sv@test.vn')
    client.post('/tao-cv/moi', data=DATA)
    cv = db.session.scalar(sa.select(CVDocument))
    client.post(f'/tao-cv/{cv.id}/xoa')
    assert db.session.scalar(sa.select(sa.func.count(CVDocument.id))) == 0


def test_all_templates_build_pdf(app):
    for key in cv_builder.TEMPLATES:
        for color in cv_builder.COLORS:
            assert cv_builder.build_pdf(cv_builder.sample_data(), key, color).startswith(b'%PDF-')


def test_saved_jobs_panel(client, people):
    from tests.conftest import make_job
    login(client, 'sv@test.vn')
    html = client.get('/').get_data(as_text=True)
    assert 'id="saved-panel"' in html and 'Bạn chưa lưu việc nào' in html
    job = make_job(people['emp'], title='Phục vụ ca tối Quận 7')
    client.post(f'/jobs/{job.id}/save')
    html = client.get('/').get_data(as_text=True)
    assert 'Phục vụ ca tối Quận 7' in html and 'Bạn chưa lưu việc nào' not in html
    client.get('/auth/logout')
    login(client, 'ntd@test.vn')
    assert 'id="saved-panel"' not in client.get('/').get_data(as_text=True)   # chỉ sinh viên mới có


def test_saved_panel_lists_followed_companies(client, people):
    login(client, 'sv@test.vn')
    assert 'Chưa theo dõi công ty nào' in client.get('/').get_data(as_text=True)
    cid = people['emp'].employer_profile.id
    client.post(f'/companies/{cid}/follow', headers={'Referer': 'http://localhost/jobs'})
    html = client.get('/').get_data(as_text=True)
    assert 'Công ty đang theo dõi' in html and 'Công ty ABC' in html and 'Chưa theo dõi công ty nào' not in html
    r = client.post(f'/companies/{cid}/follow', headers={'Referer': 'http://localhost/jobs'})   # bỏ theo dõi từ bảng trượt
    assert r.status_code == 302 and r.headers['Location'].endswith('/jobs')
    assert 'Chưa theo dõi công ty nào' in client.get('/').get_data(as_text=True)

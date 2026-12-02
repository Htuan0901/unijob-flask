from app.models import JobPost, User
from app.seed import seed_all


def test_seed_demo_data(app):
    with app.test_request_context():
        msg = seed_all()
    assert 'Đã tạo' in msg
    from app import db
    assert db.session.query(JobPost).count() > 300
    assert db.session.query(User).filter_by(email='sv@unijob.vn').one().check_password('Sinhvien@123')
    assert 'bỏ qua' in seed_all()


def test_seed_extra_companies_idempotent(app):
    from app import db
    from app.models import EmployerProfile
    from app.seed_companies import COMPANIES, seed_extra_companies
    with app.test_request_context():
        seed_all()
        before = db.session.query(EmployerProfile).count()
        msg = seed_extra_companies()
        assert f'{len(COMPANIES)} công ty' in msg
        assert db.session.query(EmployerProfile).count() == before + len(COMPANIES)
        assert 'bỏ qua' in seed_extra_companies()
        assert db.session.query(EmployerProfile).count() == before + len(COMPANIES)

"""Chức năng "Tạo CV": chọn mẫu, điền thông tin (điền sẵn từ hồ sơ), xem trước trực tiếp,
in / tải PDF và dùng CV vừa tạo làm CV ứng tuyển."""
import io

import sqlalchemy as sa
from flask import abort, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user
from werkzeug.datastructures import FileStorage

from . import resume
from .forms import CVBuilderForm
from .. import db
from ..decorators import student_required
from ..models import CVDocument, StudentProfile
from ..services import cv_builder
from ..services.cv_files import CVError, save_cv


def _form_data(form):
    return {k: (getattr(form, k).data or '').strip() for k in cv_builder.FIELDS}


def _own_cv(cv_id):
    cv = db.get_or_404(CVDocument, cv_id)
    if cv.user_id != current_user.id:
        abort(403)
    return cv


def _my_cvs():
    if current_user.is_authenticated and current_user.is_student:
        return db.session.scalars(current_user.cv_documents.select()
                                  .order_by(CVDocument.updated_at.desc())).all()
    return []


@resume.app_context_processor
def inject_cv_templates():
    """Danh sách mẫu cho menu thả xuống "Tạo CV" trên thanh điều hướng."""
    return {'nav_cv_templates': cv_builder.TEMPLATES}


@resume.route('/')
def index():
    """Thư viện mẫu CV (ai cũng xem được) + danh sách CV đã tạo của sinh viên."""
    return render_template('resume/index.html', templates=cv_builder.TEMPLATES, cvs=_my_cvs(),
                           colors=cv_builder.COLORS)


@resume.route('/mau/<key>')
def sample(key):
    """Xem thử một mẫu với dữ liệu mẫu (dùng cho ảnh thu nhỏ ở thư viện mẫu)."""
    if key not in cv_builder.TEMPLATES:
        abort(404)
    color = request.args.get('mau_sac', cv_builder.DEFAULT_COLOR)
    return render_template('resume/sheet.html', d=cv_builder.view_model(cv_builder.sample_data()),
                           template=key, accent=cv_builder.color_hex(color), embed=True)


@resume.route('/moi', methods=['GET', 'POST'])
@student_required
def create():
    form = CVBuilderForm()
    if request.method == 'GET':
        data = cv_builder.prefill_from_user(current_user)
        for k, v in data.items():
            getattr(form, k).data = v
        key = request.args.get('mau')
        form.template.data = key if key in cv_builder.TEMPLATES else cv_builder.DEFAULT_TEMPLATE
        form.color.data = cv_builder.DEFAULT_COLOR
        form.title.data = f'CV {cv_builder.template_info(form.template.data)["name"]}'
    if form.validate_on_submit():
        count = db.session.scalar(sa.select(sa.func.count(CVDocument.id)).where(CVDocument.user_id == current_user.id))
        if count >= cv_builder.MAX_CVS:
            flash(f'Mỗi tài khoản lưu tối đa {cv_builder.MAX_CVS} CV. Hãy xóa bớt CV cũ.', 'warning')
            return redirect(url_for('resume.index'))
        cv = CVDocument(user=current_user, title=form.title.data.strip(), template=form.template.data,
                        color=form.color.data, data=_form_data(form))
        db.session.add(cv)
        db.session.commit()
        flash('Đã lưu CV. Bạn có thể tải PDF hoặc dùng CV này để ứng tuyển.', 'success')
        return redirect(url_for('resume.edit', cv_id=cv.id))
    return render_template('resume/editor.html', form=form, cv=None, templates=cv_builder.TEMPLATES,
                           colors=cv_builder.COLORS)


@resume.route('/<int:cv_id>/sua', methods=['GET', 'POST'])
@student_required
def edit(cv_id):
    cv = _own_cv(cv_id)
    form = CVBuilderForm()
    if request.method == 'GET':
        form.title.data, form.template.data, form.color.data = cv.title, cv.template, cv.color
        for k in cv_builder.FIELDS:
            getattr(form, k).data = (cv.data or {}).get(k, '')
    if form.validate_on_submit():
        cv.title, cv.template, cv.color = form.title.data.strip(), form.template.data, form.color.data
        cv.data = _form_data(form)
        db.session.commit()
        flash('Đã lưu thay đổi.', 'success')
        return redirect(url_for('resume.edit', cv_id=cv.id))
    return render_template('resume/editor.html', form=form, cv=cv, templates=cv_builder.TEMPLATES,
                           colors=cv_builder.COLORS)


@resume.route('/xem-truoc', methods=['POST'])
@student_required
def preview():
    """Trả về trang CV (HTML) dựng từ dữ liệu đang nhập – trình soạn thảo gọi bằng fetch để xem trước trực tiếp."""
    form = CVBuilderForm()
    form.validate()                       # chỉ cần dữ liệu đã lọc, lỗi nhập hiển thị khi bấm Lưu
    template = form.template.data if form.template.data in cv_builder.TEMPLATES else cv_builder.DEFAULT_TEMPLATE
    return render_template('resume/sheet.html', d=cv_builder.view_model(_form_data(form)), template=template,
                           accent=cv_builder.color_hex(form.color.data), embed=True)


@resume.route('/<int:cv_id>')
@student_required
def view(cv_id):
    """Trang CV khổ A4 để in hoặc 'Lưu thành PDF' bằng trình duyệt."""
    cv = _own_cv(cv_id)
    return render_template('resume/sheet.html', d=cv_builder.view_model(cv.data), template=cv.template,
                           accent=cv_builder.color_hex(cv.color), cv=cv, embed=False)


@resume.route('/<int:cv_id>/pdf')
@student_required
def download(cv_id):
    cv = _own_cv(cv_id)
    pdf = cv_builder.build_pdf(cv.data, cv.template, cv.color)
    return send_file(io.BytesIO(pdf), mimetype='application/pdf', as_attachment=True,
                     download_name=cv_builder.pdf_filename(cv.data), max_age=0)


@resume.route('/<int:cv_id>/ung-tuyen', methods=['POST'])
@student_required
def use_for_apply(cv_id):
    """Xuất PDF rồi lưu làm tệp CV đính kèm (thay CV cũ) – nhà tuyển dụng sẽ xem được khi bạn ứng tuyển."""
    cv = _own_cv(cv_id)
    pdf = cv_builder.build_pdf(cv.data, cv.template, cv.color)
    p = current_user.student_profile or StudentProfile(user=current_user)
    try:
        db.session.add(p)
        db.session.flush()
        save_cv(p, FileStorage(stream=io.BytesIO(pdf), filename=cv_builder.pdf_filename(cv.data),
                               content_type='application/pdf'))
        db.session.commit()
        flash(f'Đã đặt "{cv.title}" làm CV ứng tuyển. Nhà tuyển dụng sẽ xem được CV này khi bạn ứng tuyển.', 'success')
    except CVError as e:
        db.session.rollback()
        flash(str(e), 'danger')
    nxt = request.form.get('next') or ''
    if not nxt.startswith('/') or nxt.startswith('//'):     # chỉ cho quay về trang trong UniJob
        nxt = url_for('resume.edit', cv_id=cv.id)
    return redirect(nxt)


@resume.route('/<int:cv_id>/xoa', methods=['POST'])
@student_required
def delete(cv_id):
    cv = _own_cv(cv_id)
    db.session.delete(cv)
    db.session.commit()
    flash('Đã xóa CV.', 'info')
    return redirect(url_for('resume.index'))

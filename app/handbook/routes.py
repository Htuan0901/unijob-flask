"""Cẩm nang: bài viết theo 3 nhóm (việc làm, lương, tuyển dụng) + tin tức RSS đã có ở /news."""
from flask import abort, render_template, request

from . import handbook
from .articles import BY_SLUG, GROUPS, latest


@handbook.app_context_processor
def inject_handbook():
    """Dữ liệu cho menu thả xuống Cẩm nang: 3 cột, mỗi cột 2 bài mới nhất."""
    return {'nav_handbook': [(key, g, latest(key, 2)) for key, g in GROUPS.items()]}


@handbook.route('/')
def index():
    group = request.args.get('nhom')
    if group and group not in GROUPS:
        abort(404)
    return render_template('handbook/index.html', groups=GROUPS, group=group, articles=latest(group))


@handbook.route('/<slug>')
def article(slug):
    a = BY_SLUG.get(slug) or abort(404)
    related = [x for x in latest(a['group']) if x['slug'] != slug][:3]
    return render_template('handbook/article.html', a=a, g=GROUPS[a['group']], related=related, groups=GROUPS)

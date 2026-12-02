"""Biểu đồ thống kê bằng Matplotlib (Chương 5), render ra PNG trong bộ nhớ để trả về qua route.

Dùng backend 'Agg' (không cần màn hình) và API hướng đối tượng Figure/Axes – an toàn đa luồng hơn pyplot.
"""
import io
from datetime import timedelta

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates  # noqa: E402
import matplotlib.ticker  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
import sqlalchemy as sa  # noqa: E402

from .. import db  # noqa: E402
from ..constants import APP_STATUSES  # noqa: E402
from ..models import Application, Category, JobPost, utcnow  # noqa: E402
from . import market  # noqa: E402

# Bảng màu gốc của UniJob: ink, info, shift (vàng), signal (đỏ), xám, ok (xanh lương)
BLUE, TEAL, AMBER, RED, GREY, GREEN = '#1b2a4a', '#2f5fd0', '#ffc83d', '#d93a2f', '#c9d1e0', '#0e8a6a'
INK2, MUTED, LINE = '#3a4866', '#5b6780', '#e6eaf2'
PALETTE = ['#2f5fd0', '#0e8a6a', '#d93a2f', '#c98a00', '#7a5af5', '#1b2a4a']   # cùng tông với thẻ ngành trên web
SIZE = (7.2, 5.0)          # mọi biểu đồ cùng kích thước -> các ô trên trang cân đối


def _png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, facecolor='white')
    return buf.getvalue()


def _figure():
    fig = Figure(figsize=SIZE, layout='constrained')
    fig.get_layout_engine().set(w_pad=0.15, h_pad=0.15)
    return fig, fig.subplots()


def _style(ax, title, subtitle=None, grid='x'):
    ax.set_title(title, loc='left', fontsize=14, fontweight='bold', color=BLUE, pad=24 if subtitle else 12)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9.5, color=MUTED, va='bottom')
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(LINE)
    ax.tick_params(colors=INK2, labelsize=9.5, length=0)
    if grid:
        ax.grid(axis=grid, color=LINE, linewidth=1)
        ax.set_axisbelow(True)


def jobs_by_category():
    rows = db.session.execute(
        sa.select(Category.name, sa.func.count(JobPost.id))
        .join(JobPost, JobPost.category_id == Category.id)
        .where(JobPost.hidden.is_(False))
        .group_by(Category.name).order_by(sa.func.count(JobPost.id))).all()
    fig, ax = _figure()
    names = [r[0].split(' - ')[0] for r in rows]          # tên ngắn gọn cho dễ đọc
    values = [r[1] for r in rows]
    top = max(values, default=0)
    colors = [TEAL if v == top else '#9db4ea' for v in values]   # làm nổi ngành nhiều tin nhất
    bars = ax.barh(names, values, color=colors, height=0.68)
    ax.bar_label(bars, padding=4, fontsize=9.5, color=INK2, fontweight='bold')
    ax.set_xlim(0, top * 1.12 if top else 1)
    _style(ax, 'Số tin tuyển dụng theo ngành', f'{sum(values)} tin đang hiển thị · {len(values)} ngành')
    ax.spines['bottom'].set_visible(False)
    ax.set_xticks([])
    ax.grid(False)
    ax.tick_params(axis='y', labelsize=10)
    return _png(fig)


def applications_by_status():
    rows = dict(db.session.execute(sa.select(Application.status, sa.func.count(Application.id))
                                   .group_by(Application.status)).all())
    keys = [s for s in APP_STATUSES if rows.get(s)]
    values = [rows[s] for s in keys]
    colors = {'PENDING': TEAL, 'ACCEPTED': GREEN, 'REJECTED': RED, 'WITHDRAWN': GREY, 'COMPLETED': BLUE}
    fig, ax = _figure()
    total = sum(values)
    if values:
        wedges, _, autotexts = ax.pie(
            values, autopct=lambda p: f'{p:.0f}%' if p >= 4 else '', startangle=90, counterclock=False,
            pctdistance=0.79, colors=[colors[s] for s in keys],
            wedgeprops={'width': 0.42, 'edgecolor': 'white', 'linewidth': 3},
            textprops={'fontsize': 10.5, 'color': 'white', 'fontweight': 'bold'})
        for s, t in zip(keys, autotexts):
            if s == 'WITHDRAWN':
                t.set_color(BLUE)
        ax.legend(wedges, [f'{APP_STATUSES[s]}  ({rows[s]})' for s in keys], loc='center left',
                  bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=10.5, labelcolor=INK2, handlelength=1.1,
                  handleheight=1.1, labelspacing=0.9)
    ax.text(0, 0.07, f'{total}', ha='center', va='center', fontsize=26, fontweight='bold', color=BLUE)
    ax.text(0, -0.16, 'hồ sơ', ha='center', va='center', fontsize=11, color=MUTED)
    ax.set_aspect('equal')
    ax.set_title('Hồ sơ ứng tuyển theo trạng thái', loc='left', fontsize=14, fontweight='bold', color=BLUE, pad=12)
    return _png(fig)


def jobs_per_day(days=30):
    start = utcnow() - timedelta(days=days - 1)
    rows = db.session.execute(sa.select(sa.func.date(JobPost.created_at), sa.func.count(JobPost.id))
                              .where(JobPost.created_at >= start.replace(hour=0, minute=0, second=0))
                              .group_by(sa.func.date(JobPost.created_at))).all()
    counts = {str(d): c for d, c in rows}
    xs = [(start + timedelta(days=i)).date() for i in range(days)]
    ys = [counts.get(str(x), 0) for x in xs]
    fig, ax = _figure()
    ax.fill_between(xs, ys, color=TEAL, alpha=0.12)
    ax.plot(xs, ys, color=TEAL, marker='o', markersize=4.5, linewidth=2.4,
            markerfacecolor='white', markeredgewidth=1.8)
    if any(ys):
        i = max(range(days), key=lambda k: ys[k])
        ax.scatter([xs[i]], [ys[i]], s=90, color=RED, zorder=4)
        ax.annotate(f'Cao nhất: {ys[i]} tin', (xs[i], ys[i]), xytext=(0, 12), textcoords='offset points',
                    ha='center', fontsize=9.5, color=RED, fontweight='bold')
    ax.set_ylim(0, max(ys + [1]) * 1.25)
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=7))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d/%m'))
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, nbins=5))
    _style(ax, f'Tin mới đăng trong {days} ngày', f'Tổng {sum(ys)} tin · trung bình {sum(ys) / days:.1f} tin/ngày',
           grid='y')
    return _png(fig)


def market_salary():
    cats = sorted(market.stats().get('categories', []), key=lambda c: c['salary']['median'])
    fig, ax = _figure()
    names = [c['name'].split(' - ')[0] for c in cats]
    med = [c['salary']['median'] for c in cats]
    p25 = [c['salary']['p25'] for c in cats]
    p75 = [c['salary']['p75'] for c in cats]
    ax.hlines(names, p25, p75, color='#c7d4f3', linewidth=7, capstyle='round', label='Khoảng P25 – P75')
    ax.scatter(med, names, color=BLUE, zorder=3, s=38, edgecolor='white', linewidth=1.2, label='Trung vị')
    ax.set_xlabel('Triệu đồng / tháng', fontsize=9.5, color=MUTED)
    _style(ax, 'Lương thị trường theo ngành', 'Dữ liệu VietJobs · chấm = trung vị, thanh = P25 đến P75')
    ax.tick_params(axis='y', labelsize=10)
    ax.legend(loc='lower right', frameon=False, fontsize=9, labelcolor=INK2)
    return _png(fig)


CHARTS = {
    'jobs_by_category': jobs_by_category,
    'applications_by_status': applications_by_status,
    'jobs_per_day': jobs_per_day,
    'market_salary': market_salary,
}

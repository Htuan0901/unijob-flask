/* Tạo CV: thu nhỏ trang A4 (794px) cho vừa khung + xem trước trực tiếp khi gõ. */
(function () {
  const PAGE_W = 794, PAGE_H = 1123;

  function fit(box) {
    const frame = box.querySelector('iframe');
    if (!frame) return;
    const s = box.clientWidth / PAGE_W;
    frame.style.transform = 'scale(' + s + ')';
    const h = box.classList.contains('cv-preview')
      ? Math.max(PAGE_H, (frame.contentDocument && frame.contentDocument.body ? frame.contentDocument.body.scrollHeight : PAGE_H))
      : PAGE_H;
    frame.style.height = h + 'px';
    box.style.height = (h * s) + 'px';
  }
  function fitAll() { document.querySelectorAll('.cv-scale').forEach(fit); }
  window.addEventListener('resize', fitAll);
  document.querySelectorAll('.cv-scale iframe').forEach(f => f.addEventListener('load', () => fit(f.parentElement)));
  fitAll();

  const form = document.getElementById('cv-form');
  const frame = document.getElementById('cv-frame');
  if (!form || !frame) return;
  const status = document.getElementById('cv-status');
  let timer = null, seq = 0;

  function refresh() {
    const my = ++seq;
    status.textContent = 'Đang cập nhật…';
    fetch(form.dataset.preview, { method: 'POST', body: new FormData(form), credentials: 'same-origin' })
      .then(r => r.ok ? r.text() : Promise.reject(r.status))
      .then(html => { if (my === seq) { frame.srcdoc = html; status.textContent = 'Cập nhật ngay khi bạn gõ'; } })
      .catch(() => { status.textContent = 'Không tải được bản xem trước'; });
  }
  form.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(refresh, 350); });
  form.addEventListener('change', refresh);
  refresh();
})();

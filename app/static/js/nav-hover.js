/* Thanh điều hướng: trên máy tính (có chuột, màn hình >= 992px) rê chuột vào là mở menu thả xuống,
   rời chuột thì đóng sau 180 ms để kịp di chuột vào menu. Bấm vào mục có liên kết thì đi tới trang đó.
   Trên điện thoại / máy tính bảng vẫn bấm để mở như bình thường. */
(function () {
  const desktop = window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 992px)');
  if (!window.bootstrap) return;
  document.querySelectorAll('.brand-bar .nav-item.dropdown').forEach(function (item) {
    const toggle = item.querySelector('[data-bs-toggle="dropdown"]');
    if (!toggle) return;
    const dd = bootstrap.Dropdown.getOrCreateInstance(toggle);
    let timer = null;
    item.addEventListener('mouseenter', function () {
      if (!desktop.matches) return;
      clearTimeout(timer);
      // đóng các menu khác đang mở
      document.querySelectorAll('.brand-bar [data-bs-toggle="dropdown"].show').forEach(function (t) {
        if (t !== toggle) bootstrap.Dropdown.getOrCreateInstance(t).hide();
      });
      dd.show();
    });
    item.addEventListener('mouseleave', function () {
      if (!desktop.matches) return;
      timer = setTimeout(function () { dd.hide(); toggle.blur(); }, 180);
    });
    toggle.addEventListener('click', function (e) {
      if (!desktop.matches) return;
      const href = toggle.getAttribute('href');
      e.preventDefault();
      e.stopPropagation();
      if (href && href !== '#') window.location.href = href;   // menu đã mở sẵn khi rê chuột -> bấm là vào trang
      else dd.show();
    }, true);
  });
})();

"""Bổ sung 30 nhà tuyển dụng mẫu (tên hư cấu) cùng vài tin tuyển dụng cho mỗi công ty.

Chạy được nhiều lần: công ty nào đã có (theo email) thì bỏ qua, nên an toàn khi `flask seed`
chạy lại mỗi lần deploy trên CSDL đã có dữ liệu.
"""
import random
from datetime import timedelta

import sqlalchemy as sa

from . import db
from .models import Category, EmployerProfile, JobPost, User, utcnow

PW_EMPLOYER = 'Tuyendung@123'

# (mã email, người liên hệ, tên công ty, tỉnh/thành, địa chỉ, mô tả, lĩnh vực,
#  [(tiêu đề, ngành, loại hình, lương min, lương max, đơn vị, giờ làm, kỹ năng)])
COMPANIES = [
    ('saigonbakery', 'Lý Thanh Tâm', 'Tiệm bánh Sài Gòn Bakery', 'TP. Hồ Chí Minh', '210 Võ Văn Tần, Quận 3',
     'Chuỗi tiệm bánh mì và bánh ngọt thủ công, 4 chi nhánh nội thành.', 'Du lịch / Khách sạn / Nhà hàng',
     [('Nhân viên bán bánh ca sáng', 'HOSPITALITY', 'PART_TIME', 25000, 28000, 'HOUR', 'Ca 6h–11h', 'Bán hàng;Giao tiếp;Nhanh nhẹn'),
      ('Phụ bếp làm bánh cuối tuần', 'HOSPITALITY', 'PART_TIME', 120000, 150000, 'SHIFT', 'Thứ 7 – Chủ nhật', 'Làm bánh;Cẩn thận;Vệ sinh an toàn thực phẩm')]),
    ('greenleaf', 'Đinh Thu Trang', 'Green Leaf Coffee & Tea', 'Hà Nội', '17 Trần Đại Nghĩa, Hai Bà Trưng',
     'Quán cà phê – trà sữa gần các trường đại học khu Bách Khoa.', 'Du lịch / Khách sạn / Nhà hàng',
     [('Nhân viên pha chế trà sữa', 'HOSPITALITY', 'PART_TIME', 23000, 27000, 'HOUR', 'Xoay ca 4 tiếng', 'Pha chế;Phục vụ;Giao tiếp'),
      ('Thu ngân ca tối', 'HOSPITALITY', 'PART_TIME', 24000, 26000, 'HOUR', '18h–22h', 'Thu ngân;Trung thực;Cẩn thận')]),
    ('mekongtravel', 'Trịnh Văn Lộc', 'Mekong Travel', 'Cần Thơ', '56 Hai Bà Trưng, Ninh Kiều',
     'Công ty lữ hành tổ chức tour miền Tây và chợ nổi.', 'Du lịch / Khách sạn / Nhà hàng',
     [('Cộng tác viên hướng dẫn viên tour chợ nổi', 'HOSPITALITY', 'SEASONAL', 300000, 400000, 'DAY', 'Sáng sớm cuối tuần', 'Tiếng Anh;Thuyết trình;Giao tiếp'),
      ('Thực tập sinh điều hành tour', 'HOSPITALITY', 'INTERNSHIP', 2000000, 3000000, 'MONTH', 'T2–T6 giờ hành chính', 'Tin học văn phòng;Tiếng Anh;Cẩn thận')]),
    ('hoianhomestay', 'Phan Thị Hoa', 'Hội An Riverside Homestay', 'Đà Nẵng', '88 Lê Văn Hiến, Ngũ Hành Sơn',
     'Chuỗi homestay ven biển phục vụ khách quốc tế.', 'Du lịch / Khách sạn / Nhà hàng',
     [('Lễ tân homestay ca tối', 'HOSPITALITY', 'PART_TIME', 28000, 32000, 'HOUR', '17h–23h', 'Tiếng Anh;Lễ tân;Giao tiếp')]),
    ('codecraft', 'Trương Quốc Bảo', 'CodeCraft Studio', 'TP. Hồ Chí Minh', 'Tòa nhà Pico, Tân Bình',
     'Studio phát triển ứng dụng web và mobile cho startup.', 'Công nghệ thông tin / IT phần mềm',
     [('Thực tập sinh Frontend ReactJS', 'IT', 'INTERNSHIP', 3000000, 5000000, 'MONTH', 'Tối thiểu 3 buổi/tuần', 'ReactJS;JavaScript;HTML/CSS;Git'),
      ('Cộng tác viên viết API Python', 'IT', 'FREELANCE', 200000, 300000, 'DAY', 'Làm online, linh hoạt', 'Python;Flask;SQL;REST API')]),
    ('datanest', 'Lâm Hoài Nam', 'DataNest Analytics', 'Hà Nội', 'Keangnam Landmark, Nam Từ Liêm',
     'Công ty phân tích dữ liệu và xây dựng dashboard cho doanh nghiệp bán lẻ.', 'Công nghệ thông tin / IT phần mềm',
     [('Thực tập sinh Phân tích dữ liệu', 'IT', 'INTERNSHIP', 3500000, 5000000, 'MONTH', 'T2–T6, 4 buổi/tuần', 'Python;Pandas;SQL;Excel'),
      ('Nhân viên nhập liệu part-time', 'HR_ADMIN', 'PART_TIME', 22000, 25000, 'HOUR', 'Buổi chiều', 'Nhập liệu;Excel;Cẩn thận')]),
    ('pixelhouse', 'Võ Ngọc Diệp', 'Pixel House Design', 'TP. Hồ Chí Minh', '35 Nguyễn Đình Chiểu, Quận 1',
     'Agency thiết kế bộ nhận diện thương hiệu và ấn phẩm truyền thông.', 'Truyền thông / Nghệ thuật / Quảng cáo / Giải trí',
     [('Thực tập sinh Thiết kế đồ họa', 'DESIGN', 'INTERNSHIP', 2500000, 4000000, 'MONTH', '3–5 buổi/tuần', 'Photoshop;Illustrator;Canva;Sáng tạo'),
      ('Cộng tác viên dựng video ngắn', 'DESIGN', 'FREELANCE', 150000, 250000, 'DAY', 'Online, theo dự án', 'Chỉnh sửa video;CapCut;Premiere')]),
    ('brightmedia', 'Hồ Minh Thư', 'Bright Media Agency', 'Hà Nội', '22 Thái Hà, Đống Đa',
     'Agency quản lý fanpage và TikTok cho các thương hiệu thời trang.', 'Truyền thông / Nghệ thuật / Quảng cáo / Giải trí',
     [('Cộng tác viên viết content fanpage', 'MARKETING', 'FREELANCE', 100000, 150000, 'DAY', 'Online', 'Content Marketing;Viết bài SEO;Sáng tạo'),
      ('Thực tập sinh Marketing TikTok', 'MARKETING', 'INTERNSHIP', 2000000, 3500000, 'MONTH', '4 buổi/tuần', 'TikTok;Chỉnh sửa video;Ý tưởng')]),
    ('sunshineedu', 'Nguyễn Hải Yến', 'Trung tâm Sunshine Education', 'Đà Nẵng', '120 Nguyễn Văn Linh, Thanh Khê',
     'Trung tâm luyện thi và kỹ năng sống cho học sinh THCS – THPT.', 'Giáo dục / Đào tạo',
     [('Trợ giảng lớp Toán THCS', 'EDUCATION', 'PART_TIME', 70000, 90000, 'HOUR', 'Tối T2–T6', 'Toán;Giảng dạy;Kiên nhẫn'),
      ('Gia sư IELTS 1 kèm 1', 'LANGUAGE', 'PART_TIME', 150000, 200000, 'HOUR', 'Linh hoạt', 'IELTS;Tiếng Anh;Giảng dạy')]),
    ('kidsmart', 'Lê Bảo Ngọc', 'KidSmart Kỹ năng sống', 'TP. Hồ Chí Minh', '15 Phan Văn Trị, Gò Vấp',
     'Tổ chức lớp kỹ năng và trại hè cho trẻ 6–12 tuổi.', 'Giáo dục / Đào tạo',
     [('Cộng tác viên hoạt náo viên trại hè', 'EDUCATION', 'SEASONAL', 250000, 350000, 'DAY', 'Cuối tuần, mùa hè', 'Hoạt náo;Giao tiếp;Yêu trẻ'),
      ('Trợ giảng lớp kỹ năng cuối tuần', 'EDUCATION', 'PART_TIME', 60000, 70000, 'HOUR', 'Thứ 7 – Chủ nhật', 'Giảng dạy;Kiên nhẫn')]),
    ('nihongo', 'Tạ Minh Đức', 'Nihongo Center', 'Hà Nội', '45 Xuân Thủy, Cầu Giấy',
     'Trung tâm tiếng Nhật và tư vấn du học Nhật Bản.', 'Giáo dục / Đào tạo',
     [('Trợ giảng tiếng Nhật N4–N3', 'LANGUAGE', 'PART_TIME', 80000, 100000, 'HOUR', 'Tối T3, T5, T7', 'Tiếng Nhật;Giảng dạy'),
      ('Cộng tác viên dịch tài liệu tiếng Nhật', 'LANGUAGE', 'FREELANCE', 200000, 300000, 'DAY', 'Online', 'Tiếng Nhật;Dịch thuật;Cẩn thận')]),
    ('fastship', 'Đoàn Văn Tú', 'FastShip Giao hàng nhanh', 'TP. Hồ Chí Minh', 'KCX Tân Thuận, Quận 7',
     'Dịch vụ giao hàng nội thành cho các shop online.', 'Logistics / Vận tải / Kho bãi / Bưu chính',
     [('Shipper part-time nội thành', 'LOGISTICS', 'PART_TIME', 30000, 40000, 'HOUR', 'Tự chọn ca', 'Lái xe máy;Thông thạo đường;Trung thực'),
      ('Nhân viên phân loại hàng ca đêm', 'LOGISTICS', 'SEASONAL', 32000, 36000, 'HOUR', '22h–4h', 'Sức khỏe tốt;Cẩn thận')]),
    ('northkho', 'Mai Xuân Hùng', 'Kho vận Miền Bắc', 'Bắc Ninh', 'KCN Yên Phong, Bắc Ninh',
     'Trung tâm kho vận phục vụ sàn thương mại điện tử.', 'Logistics / Vận tải / Kho bãi / Bưu chính',
     [('Nhân viên kho thời vụ mùa sale', 'LOGISTICS', 'SEASONAL', 28000, 33000, 'HOUR', 'Ca 8 tiếng', 'Quản lý kho;Sức khỏe tốt;Nhập liệu')]),
    ('freshmart', 'Châu Thị Kim', 'FreshMart Thực phẩm sạch', 'TP. Hồ Chí Minh', '76 Lê Văn Sỹ, Phú Nhuận',
     'Chuỗi cửa hàng rau củ hữu cơ và thực phẩm sạch.', 'Bán buôn / Bán lẻ',
     [('Nhân viên bán hàng ca chiều', 'SALES', 'PART_TIME', 24000, 27000, 'HOUR', '14h–18h', 'Bán hàng;Giao tiếp;Thu ngân'),
      ('Cộng tác viên livestream bán hàng', 'SALES', 'FREELANCE', 150000, 250000, 'SHIFT', 'Tối 19h–21h', 'Livestream;Giao tiếp;Tự tin')]),
    ('bookcorner', 'Phùng Gia Hân', 'Nhà sách Book Corner', 'Huế', '9 Lê Lợi, TP. Huế',
     'Chuỗi nhà sách và văn phòng phẩm gần các trường đại học.', 'Bán buôn / Bán lẻ',
     [('Nhân viên bán sách cuối tuần', 'SALES', 'PART_TIME', 22000, 25000, 'HOUR', 'Thứ 7 – Chủ nhật', 'Bán hàng;Yêu sách;Giao tiếp')]),
    ('techzone', 'Ninh Đức Anh', 'TechZone Điện thoại – Laptop', 'Hà Nội', '135 Chùa Bộc, Đống Đa',
     'Cửa hàng bán lẻ điện thoại, laptop và phụ kiện công nghệ.', 'Bán buôn / Bán lẻ',
     [('Tư vấn bán hàng điện thoại ca tối', 'SALES', 'PART_TIME', 26000, 30000, 'HOUR', '17h–22h', 'Tư vấn khách hàng;Công nghệ;Giao tiếp'),
      ('Kỹ thuật viên cài đặt phần mềm', 'ELECTRONICS', 'PART_TIME', 28000, 32000, 'HOUR', 'Cuối tuần', 'Cài đặt phần mềm;Phần cứng;Cẩn thận')]),
    ('fitzone', 'Âu Thanh Phong', 'FitZone Gym & Yoga', 'TP. Hồ Chí Minh', '200 Cộng Hòa, Tân Bình',
     'Hệ thống phòng tập gym và yoga cho giới trẻ.', 'Y tế / Chăm sóc sức khỏe',
     [('Lễ tân phòng tập ca sáng', 'HEALTHCARE', 'PART_TIME', 24000, 27000, 'HOUR', '5h30–10h', 'Lễ tân;Giao tiếp;Năng động'),
      ('Cộng tác viên tư vấn hội viên', 'SALES', 'PART_TIME', 25000, 30000, 'HOUR', 'Ca chiều – tối', 'Tư vấn khách hàng;Giao tiếp')]),
    ('anphatpharma', 'Quách Thị Lan', 'Nhà thuốc An Phát', 'Cần Thơ', '33 Trần Hưng Đạo, Ninh Kiều',
     'Chuỗi nhà thuốc bán lẻ tại Cần Thơ và các tỉnh lân cận.', 'Y tế / Chăm sóc sức khỏe',
     [('Nhân viên bán thuốc part-time (SV Dược)', 'HEALTHCARE', 'PART_TIME', 25000, 30000, 'HOUR', 'Ca tối 17h–21h', 'Dược học;Tư vấn khách hàng;Cẩn thận')]),
    ('smiledental', 'Hà Minh Châu', 'Nha khoa Smile Care', 'Hà Nội', '68 Láng Hạ, Đống Đa',
     'Phòng khám nha khoa thẩm mỹ và chăm sóc răng miệng.', 'Y tế / Chăm sóc sức khỏe',
     [('Lễ tân – chăm sóc khách hàng phòng khám', 'HEALTHCARE', 'PART_TIME', 25000, 28000, 'HOUR', 'Chiều T2–T7', 'Chăm sóc khách hàng;Giao tiếp;Tin học văn phòng')]),
    ('vinahr', 'Kiều Thị Nga', 'VinaHR Solutions', 'TP. Hồ Chí Minh', '41 Điện Biên Phủ, Bình Thạnh',
     'Công ty dịch vụ tuyển dụng và quản lý nhân sự thuê ngoài.', 'Khác',
     [('Thực tập sinh Tuyển dụng', 'HR_ADMIN', 'INTERNSHIP', 2500000, 3500000, 'MONTH', 'T2–T6, 4 buổi/tuần', 'Tuyển dụng;Giao tiếp;Tin học văn phòng'),
      ('Cộng tác viên sàng lọc hồ sơ', 'HR_ADMIN', 'FREELANCE', 100000, 150000, 'DAY', 'Online', 'Đọc CV;Excel;Cẩn thận')]),
    ('mintaccounting', 'Cao Văn Thịnh', 'Mint Accounting', 'Hải Phòng', '12 Lạch Tray, Ngô Quyền',
     'Dịch vụ kế toán – thuế trọn gói cho doanh nghiệp nhỏ.', 'Tài chính / Ngân hàng / Bảo hiểm',
     [('Thực tập sinh Kế toán thuế', 'FINANCE', 'INTERNSHIP', 2500000, 3500000, 'MONTH', 'Giờ hành chính, 3 buổi/tuần', 'Kế toán thuế;MISA;Excel')]),
    ('safeinsure', 'Lương Bảo Trâm', 'SafeLife Bảo hiểm', 'Đà Nẵng', '50 Trần Phú, Hải Châu',
     'Đại lý bảo hiểm nhân thọ và sức khỏe.', 'Tài chính / Ngân hàng / Bảo hiểm',
     [('Cộng tác viên telesales bảo hiểm', 'FINANCE', 'PART_TIME', 22000, 25000, 'HOUR', 'Buổi chiều', 'Telesales;Giao tiếp;Kiên nhẫn'),
      ('Nhân viên hỗ trợ hồ sơ khách hàng', 'HR_ADMIN', 'PART_TIME', 23000, 26000, 'HOUR', 'Sáng T2–T6', 'Nhập liệu;Tin học văn phòng')]),
    ('greenbuild', 'Tôn Thất Huy', 'GreenBuild Xây dựng', 'Đồng Nai', '25 Phạm Văn Thuận, Biên Hòa',
     'Nhà thầu thi công nhà phố và công trình xanh.', 'Xây dựng',
     [('Thực tập sinh vẽ AutoCAD', 'CONSTRUCTION', 'INTERNSHIP', 3000000, 4500000, 'MONTH', '3–5 buổi/tuần', 'AutoCAD;Đọc bản vẽ;Cẩn thận')]),
    ('homeland', 'Dương Quang Vinh', 'HomeLand Bất động sản', 'TP. Hồ Chí Minh', '102 Nguyễn Hữu Thọ, Quận 7',
     'Sàn giao dịch căn hộ cho thuê dành cho sinh viên và người đi làm.', 'Xây dựng',
     [('Cộng tác viên dẫn khách xem phòng', 'SALES', 'PART_TIME', 150000, 200000, 'SHIFT', 'Cuối tuần', 'Giao tiếp;Lái xe máy;Tư vấn khách hàng')]),
    ('agrifarm', 'Lục Văn Sơn', 'AgriFarm Nông sản sạch', 'Lâm Đồng', '18 Phù Đổng Thiên Vương, Đà Lạt',
     'Trang trại rau và dâu tây công nghệ cao tại Đà Lạt.', 'Khác',
     [('Thời vụ thu hoạch dâu tây', 'AGRICULTURE', 'SEASONAL', 200000, 250000, 'DAY', 'Sáng 6h–11h', 'Sức khỏe tốt;Cẩn thận'),
      ('Thực tập sinh nông nghiệp công nghệ cao', 'AGRICULTURE', 'INTERNSHIP', 2500000, 3500000, 'MONTH', 'Theo lịch trang trại', 'Nông học;Ghi chép;Chăm chỉ')]),
    ('ecoclean', 'Bạch Thị Thoa', 'EcoClean Môi trường', 'Khánh Hòa', '7 Trần Phú, Nha Trang',
     'Dịch vụ vệ sinh công nghiệp và thu gom rác tái chế.', 'Khác',
     [('Tình nguyện viên kiêm CTV truyền thông môi trường', 'MARKETING', 'PART_TIME', 100000, 150000, 'SHIFT', 'Cuối tuần', 'Giao tiếp;Thiết kế Canva;Năng động')]),
    ('circuitlab', 'Mạc Đình Khôi', 'CircuitLab Điện tử', 'Bắc Ninh', 'KCN Quế Võ, Bắc Ninh',
     'Gia công lắp ráp bo mạch điện tử cho các hãng thiết bị.', 'Sản xuất',
     [('Thực tập sinh kỹ thuật điện tử', 'ELECTRONICS', 'INTERNSHIP', 3500000, 5000000, 'MONTH', 'Giờ hành chính', 'Điện tử;Hàn mạch;Đọc sơ đồ'),
      ('Công nhân lắp ráp thời vụ', 'MANUFACTURING', 'SEASONAL', 27000, 30000, 'HOUR', 'Ca 8 tiếng', 'Cẩn thận;Sức khỏe tốt')]),
    ('dongnaigarment', 'Lã Thị Hằng', 'May mặc Đồng Nai Fashion', 'Đồng Nai', 'KCN Amata, Biên Hòa',
     'Xưởng may xuất khẩu, tuyển công nhân thời vụ mùa cao điểm.', 'Sản xuất',
     [('Công nhân đóng gói thời vụ', 'MANUFACTURING', 'SEASONAL', 25000, 28000, 'HOUR', 'Ca ngày', 'Cẩn thận;Nhanh nhẹn')]),
    ('eventpro', 'Thái Hoàng Long', 'EventPro Tổ chức sự kiện', 'TP. Hồ Chí Minh', '9 Nguyễn Văn Trỗi, Phú Nhuận',
     'Tổ chức sự kiện ra mắt sản phẩm, hội chợ và lễ hội âm nhạc.', 'Truyền thông / Nghệ thuật / Quảng cáo / Giải trí',
     [('PG/PB sự kiện cuối tuần', 'MARKETING', 'SEASONAL', 300000, 450000, 'DAY', 'Thứ 7 – Chủ nhật', 'Giao tiếp;Ngoại hình ưa nhìn;Tự tin'),
      ('Cộng tác viên hậu cần sự kiện', 'OTHER', 'SEASONAL', 250000, 300000, 'DAY', 'Theo sự kiện', 'Sức khỏe tốt;Làm việc nhóm')]),
    ('globaltrans', 'Vương Khánh Linh', 'GlobalTrans Dịch thuật', 'Hà Nội', '18 Tràng Thi, Hoàn Kiếm',
     'Dịch vụ dịch thuật công chứng và phiên dịch hội nghị.', 'Khác',
     [('Cộng tác viên dịch thuật Anh – Việt', 'LANGUAGE', 'FREELANCE', 150000, 250000, 'DAY', 'Online', 'Tiếng Anh;Dịch thuật;Cẩn thận'),
      ('Phiên dịch viên hội chợ (tiếng Hàn)', 'LANGUAGE', 'SEASONAL', 500000, 700000, 'DAY', 'Theo hội chợ', 'Tiếng Hàn;Phiên dịch;Giao tiếp')]),
]


def seed_extra_companies():
    """Thêm các công ty trong COMPANIES chưa có trong CSDL, mỗi công ty kèm 1–2 tin đang tuyển."""
    if not db.session.scalar(sa.select(sa.func.count(Category.id))):
        return 'Chưa có danh mục ngành – bỏ qua bổ sung công ty.'
    cats = {c.code: c for c in db.session.scalars(sa.select(Category))}
    emails = {f'{slug}@unijob.vn' for slug, *_ in COMPANIES}
    existing = set(db.session.scalars(sa.select(User.email).where(User.email.in_(emails))))
    rnd = random.Random(2026)
    now = utcnow()
    added = n_jobs = 0
    for slug, contact, company, city, addr, desc, industry, jobs in COMPANIES:
        email = f'{slug}@unijob.vn'
        if email in existing:
            continue
        u = User(email=email, full_name=contact, role='EMPLOYER', confirmed=True,
                 phone='09' + ''.join(str(rnd.randint(0, 9)) for _ in range(8)),
                 created_at=now - timedelta(days=rnd.randint(10, 90)))
        u.set_password(PW_EMPLOYER)
        u.employer_profile = EmployerProfile(company_name=company, city=city, address=addr, description=desc,
                                             industry=industry, verified=rnd.random() < 0.8)
        db.session.add(u)
        for title, cat, jt, smin, smax, unit, hours, skills in jobs:
            j = JobPost(employer=u, category=cats.get(cat), title=title, job_type=jt, salary_min=smin,
                        salary_max=smax, salary_unit=unit, working_hours=hours, skills=skills, city=city,
                        address=addr, urgent=rnd.random() < 0.15, slots=rnd.randint(1, 4),
                        view_count=rnd.randint(10, 250),
                        description=f'{company} tuyển {title.lower()}. Công việc phù hợp sinh viên, '
                                    f'được hướng dẫn từ đầu, lịch làm linh hoạt theo lịch học.',
                        requirements='Sinh viên các trường, chăm chỉ, trung thực, có trách nhiệm.',
                        benefits='Lương trả đúng hạn\nĐược đào tạo\nMôi trường trẻ trung',
                        created_at=now - timedelta(days=rnd.randint(0, 20), hours=rnd.randint(0, 23)))
            j.deadline = (now + timedelta(days=rnd.randint(20, 45))).date()
            j.update_monthly_salary()
            db.session.add(j)
            n_jobs += 1
        added += 1
    db.session.commit()
    if not added:
        return 'Các công ty bổ sung đã có – bỏ qua.'
    return f'Đã bổ sung {added} công ty, {n_jobs} tin.'

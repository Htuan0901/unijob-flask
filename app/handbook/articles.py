"""Bài viết Cẩm nang của UniJob (nội dung tự viết, lưu trong mã nguồn vì ít thay đổi).

Mỗi bài: slug, nhóm, tiêu đề, tóm tắt, ngày, biểu tượng và các đoạn nội dung.
Đoạn bắt đầu bằng '## ' là tiêu đề nhỏ, bắt đầu bằng '- ' là gạch đầu dòng.
"""
from datetime import date

GROUPS = {
    'viec-lam': {'name': 'Cẩm nang việc làm', 'icon': 'bi-briefcase', 'tone': 'blue'},
    'luong': {'name': 'Cẩm nang lương', 'icon': 'bi-cash-coin', 'tone': 'green'},
    'tuyen-dung': {'name': 'Cẩm nang tuyển dụng', 'icon': 'bi-people', 'tone': 'red'},
}

ARTICLES = [
    {'slug': 'viet-cv-part-time-khi-chua-co-kinh-nghiem', 'group': 'viec-lam', 'date': date(2026, 11, 28),
     'icon': 'bi-file-earmark-person', 'title': 'Viết CV part-time khi chưa có kinh nghiệm: 5 mục nên có',
     'summary': 'Chưa đi làm vẫn có CV đẹp nếu biết đưa hoạt động CLB, dự án môn học và kỹ năng vào đúng chỗ.',
     'body': [
         'Nhà tuyển dụng việc part-time hiếm khi đòi kinh nghiệm dày. Họ muốn biết bạn có đáng tin, rảnh đúng ca và học việc nhanh hay không. CV một trang là đủ.',
         '## Năm mục nên có',
         '- Thông tin liên hệ và vị trí mong muốn ghi rõ ràng ở đầu trang.',
         '- Mục tiêu ngắn 2 đến 3 câu, nói bạn muốn làm gì và vào thời gian nào.',
         '- Học vấn: trường, ngành, năm học, điểm trung bình nếu tốt.',
         '- Hoạt động và dự án: CLB, tình nguyện, đồ án môn học, kèm con số nếu có.',
         '- Kỹ năng: tin học văn phòng, ngoại ngữ, giao tiếp, và lịch rảnh trong tuần.',
         '## Mẹo nhỏ',
         'Dùng động từ mạnh như "tổ chức", "phụ trách", "tăng" và ghi kết quả cụ thể. Chức năng Tạo CV của UniJob điền sẵn thông tin từ hồ sơ để bạn chỉ cần chỉnh lại.',
     ]},
    {'slug': 'can-bang-lich-hoc-va-viec-lam-them', 'group': 'viec-lam', 'date': date(2026, 11, 20),
     'icon': 'bi-calendar-week', 'title': 'Cân bằng lịch học và việc làm thêm: nên làm bao nhiêu giờ mỗi tuần?',
     'summary': 'Khoảng 15 đến 20 giờ mỗi tuần là mức nhiều sinh viên giữ được mà không ảnh hưởng kết quả học tập.',
     'body': [
         'Đi làm thêm giúp có thu nhập và kinh nghiệm, nhưng làm quá sức dễ kéo điểm số đi xuống. Hãy bắt đầu từ thời khóa biểu thay vì từ tin tuyển dụng.',
         '## Ba bước sắp lịch',
         '- Đánh dấu giờ học, giờ tự học và giờ nghỉ cố định trước.',
         '- Chọn ca tối hoặc cuối tuần, tránh ca chen giữa hai buổi học.',
         '- Để trống ít nhất một buổi mỗi tuần cho việc phát sinh và ôn thi.',
         'Trong mùa thi, hãy báo trước với chủ quán hoặc cửa hàng để giảm ca. Nhà tuyển dụng tốt thường sẵn sàng sắp xếp cho sinh viên.',
     ]},
    {'slug': 'nhan-dien-tin-tuyen-dung-lua-dao', 'group': 'viec-lam', 'date': date(2026, 11, 12),
     'icon': 'bi-shield-exclamation', 'title': 'Nhận diện tin tuyển dụng lừa đảo: thu phí, giữ giấy tờ, việc nhẹ lương cao',
     'summary': 'Không nộp tiền đặt cọc, không giao bản gốc giấy tờ và luôn kiểm tra thông tin công ty trước khi đi phỏng vấn.',
     'body': [
         'Sinh viên năm nhất là đối tượng hay bị nhắm tới vì cần việc gấp và chưa quen thị trường.',
         '## Dấu hiệu cần cảnh giác',
         '- Yêu cầu nộp phí hồ sơ, phí đồng phục hoặc tiền đặt cọc trước khi làm.',
         '- Giữ căn cước, bằng cấp bản gốc.',
         '- Mức lương cao bất thường cho việc đơn giản như "nhắn tin, like bài".',
         '- Địa chỉ phỏng vấn không rõ ràng, liên lạc chỉ qua tài khoản ẩn danh.',
         'Trên UniJob, hãy xem trang công ty và đánh giá từ các bạn sinh viên đã làm trước khi ứng tuyển.',
     ]},
    {'slug': 'luong-gross-va-net-khac-nhau-the-nao', 'group': 'luong', 'date': date(2026, 11, 26),
     'icon': 'bi-wallet2', 'title': 'Lương Gross và Net khác nhau thế nào? Cách tự tính trong 1 phút',
     'summary': 'Gross là lương trước bảo hiểm và thuế, Net là số tiền thực nhận. Biết cách quy đổi để không bị hụt khi deal lương.',
     'body': [
         'Khi nhà tuyển dụng báo lương, hãy hỏi rõ đó là Gross hay Net. Chênh lệch có thể lên đến hơn 10%.',
         '## Công thức rút gọn',
         '- Net = Gross − bảo hiểm (10,5%) − thuế thu nhập cá nhân.',
         '- Thuế chỉ phát sinh khi thu nhập sau bảo hiểm vượt mức giảm trừ gia cảnh.',
         'Với phần lớn việc làm thêm của sinh viên, lương chưa tới mức chịu thuế lũy tiến. Bạn có thể dùng công cụ Tính lương Gross/Net của UniJob để xem từng khoản.',
     ]},
    {'slug': 'thue-tncn-voi-viec-thoi-vu-cua-sinh-vien', 'group': 'luong', 'date': date(2026, 11, 18),
     'icon': 'bi-receipt', 'title': 'Làm thời vụ bị trừ 10% thuế: khi nào được hoàn lại?',
     'summary': 'Hợp đồng dưới 3 tháng bị khấu trừ 10% khi mỗi lần nhận từ 2 triệu. Cuối năm bạn có thể được hoàn nếu tổng thu nhập thấp.',
     'body': [
         'Nhiều bạn ngạc nhiên khi nhận lương thời vụ bị trừ 10%. Đây là khoản khấu trừ tạm, không phải số thuế cuối cùng.',
         '## Cách được hoàn hoặc không bị trừ',
         '- Nếu dự kiến cả năm chỉ có thu nhập này và chưa tới mức chịu thuế, làm bản cam kết mẫu 08/CK-TNCN gửi nơi trả lương.',
         '- Nếu đã bị trừ, cuối năm làm quyết toán thuế thu nhập cá nhân để được hoàn phần nộp thừa.',
         'Hãy giữ lại chứng từ khấu trừ thuế do nơi làm việc cấp để làm hồ sơ.',
     ]},
    {'slug': 'muc-luong-part-time-pho-bien-theo-nganh', 'group': 'luong', 'date': date(2026, 11, 10),
     'icon': 'bi-graph-up-arrow', 'title': 'Mức lương part-time phổ biến theo ngành năm 2026',
     'summary': 'Phục vụ, bán hàng, gia sư hay trợ giảng: mỗi ngành có khoảng lương khác nhau theo giờ và theo ca.',
     'body': [
         'Biết mức lương thị trường giúp bạn tự tin hơn khi trao đổi với nhà tuyển dụng.',
         '## Tra cứu thế nào',
         '- Mở công cụ Tra cứu lương, chọn ngành, kinh nghiệm và tỉnh thành.',
         '- Xem ba mốc P25, trung vị và P75 để biết mức thấp, phổ biến và cao.',
         'Lương theo giờ ở thành phố lớn thường cao hơn tỉnh, nhưng chi phí đi lại cũng cao hơn. Hãy tính cả thời gian di chuyển khi so sánh.',
     ]},
    {'slug': 'viet-tin-tuyen-dung-thu-hut-sinh-vien', 'group': 'tuyen-dung', 'date': date(2026, 11, 27),
     'icon': 'bi-megaphone', 'title': 'Viết tin tuyển dụng thu hút sinh viên: khung 5 phần',
     'summary': 'Tiêu đề rõ vị trí, ca làm cụ thể, lương minh bạch, quyền lợi và cách ứng tuyển là đủ để tin nổi bật.',
     'body': [
         'Sinh viên lướt tin rất nhanh. Tin càng rõ ràng thì càng nhiều hồ sơ phù hợp.',
         '## Khung 5 phần',
         '- Tiêu đề: tên vị trí kèm ca làm, ví dụ "Phục vụ ca tối Quận 7".',
         '- Mô tả công việc 3 đến 5 gạch đầu dòng.',
         '- Lương theo giờ hoặc theo ca, ghi cả thưởng và phụ cấp.',
         '- Yêu cầu tối thiểu, tránh đòi kinh nghiệm không cần thiết.',
         '- Cách ứng tuyển và thời gian phản hồi.',
     ]},
    {'slug': 'phong-van-ung-vien-sinh-vien-hieu-qua', 'group': 'tuyen-dung', 'date': date(2026, 11, 19),
     'icon': 'bi-chat-square-text', 'title': 'Phỏng vấn ứng viên sinh viên: 6 câu hỏi nên dùng',
     'summary': 'Hỏi về lịch học, cách xử lý tình huống và mục tiêu ngắn hạn để chọn đúng người cho ca làm.',
     'body': [
         'Phỏng vấn sinh viên nên ngắn gọn, tập trung vào thái độ và sự phù hợp lịch làm.',
         '## Câu hỏi gợi ý',
         '- Lịch học của bạn học kỳ này thế nào?',
         '- Bạn có thể làm ca nào cố định mỗi tuần?',
         '- Kể một lần bạn xử lý khách hàng hoặc bạn nhóm khó tính.',
         '- Bạn muốn học được gì từ công việc này?',
         '- Mùa thi bạn dự định sắp xếp công việc ra sao?',
         '- Bạn có câu hỏi gì cho chúng tôi?',
     ]},
    {'slug': 'giu-chan-nhan-vien-part-time', 'group': 'tuyen-dung', 'date': date(2026, 11, 9),
     'icon': 'bi-heart', 'title': 'Giữ chân nhân viên part-time: lịch linh hoạt quan trọng hơn bạn nghĩ',
     'summary': 'Cho phép đổi ca mùa thi, trả lương đúng hẹn và đánh giá công bằng giúp giảm nghỉ việc đột ngột.',
     'body': [
         'Tuyển lại người mới tốn thời gian đào tạo. Giữ được nhân viên part-time lâu sẽ tiết kiệm cho cả cửa hàng.',
         '## Ba điều sinh viên đánh giá cao',
         '- Đổi ca linh hoạt khi có lịch thi.',
         '- Trả lương đúng hẹn, có bảng lương rõ ràng.',
         '- Nhận xét, đánh giá sau khi hoàn thành công việc để bổ sung vào CV.',
         'Trên UniJob, đánh giá hai chiều sau mỗi công việc giúp cả nhà tuyển dụng và sinh viên xây dựng uy tín.',
     ]},
]

BY_SLUG = {a['slug']: a for a in ARTICLES}


def latest(group=None, limit=None):
    items = [a for a in ARTICLES if group is None or a['group'] == group]
    items.sort(key=lambda a: a['date'], reverse=True)
    return items[:limit] if limit else items

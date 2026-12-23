# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch hẹn | không nhập gì | mỗi lịch hẹn một dòng `k. giờ \| mã` theo thứ tự gọi (giờ tăng dần, cùng giờ thì mã nhỏ hơn trước), lịch mẫu là `1. 07:45 \| VM1002` đến `4. 10:15 \| VM1003` | lịch trống vẫn chạy bình thường, không in dòng nào |
| 2. Thêm lịch hẹn | `str` mã hẹn, `str` giờ (đọc vào dạng chữ, `check_code`/`check_time` mới kiểm tra) | `Đã thêm, đứng thứ <k> trong lịch` với k là vị trí của lịch hẹn đó trong lịch đã xếp sau khi chèn | mã sai dạng: `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`; mã trùng: `Lỗi: Mã hẹn đã có: VM1001`; giờ sai: `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00`. Bẫy 1: `VM1001` và `VM1004` cùng 08:30 thì `VM1001` đứng trước, và chèn thêm một hẹn cùng 08:30 vào giữa nhóm vẫn trả đúng vị trí |
| 3. Gọi bệnh nhân tiếp theo | không nhập gì | `Mời bệnh nhân <mã> (hẹn <giờ>)` lấy lịch sớm nhất ra khỏi danh sách | lịch trống: `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | `str` `1` hoặc `2` ở menu phụ | `Đang dùng giải pháp 1` hoặc `Đang dùng giải pháp 2`; lịch và tập mã đã dùng giữ nguyên (bẫy 3) vì `switch` dựng lịch mới từ `snapshot()` | menu phụ chọn `3` hay chữ bất kỳ: `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh hai giải pháp | không nhập gì | dòng tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` rồi ba dòng n = 100, 200, 400 | không có bẫy nhập; lịch ngẫu nhiên `tao_lich` được dựng trước khi bấm giờ nên hai giải pháp xếp đúng cùng một đầu vào |
| 6. Thoát | không nhập gì | `Tạm biệt!` rồi kết thúc | phím khác ở menu chính: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
schedule = make_schedule()          # lịch mẫu 4 hẹn, mặc định giải pháp 2
lặp vô hạn:
    in menu chính
    chon = input("Chọn chức năng (1-6): ")
    1 -> duyệt schedule.snapshot() theo thứ tự, in "hang. gio | ma"
    2 -> doc hai dòng "Mã hẹn: " và "Giờ khám (HH:MM): " rồi gọi schedule.add
         ValueError -> in "Lỗi: <thông báo>"; thành công -> in "Đã thêm, đứng thứ <k> trong lịch"
    3 -> gio, ma = schedule.pop_next()
         ValueError -> in "Lỗi: <thông báo>"; thành công -> in "Mời bệnh nhân <ma> (hẹn <gio>)"
    4 -> in menu phụ, doc một dòng "Chọn giải pháp (1-2): " rồi gọi switch(schedule, lua)
         ValueError -> in "Lỗi: <thông báo>"; thành công -> gán schedule bằng lịch mới, in "Đang dùng giải pháp <lua>"
    5 -> in tiêu đề bảng rồi in các dòng của benchmark()
    6 -> in "Tạm biệt!" rồi break
    khác -> in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

Hàm nghiệp vụ trong `lich_hen.py` không gọi `input()`/`print()`: kiểm tra dữ liệu ở `check_code`, `check_time` và `_xuly` (dùng chung cho cả hai giải pháp nên bẫy 2 chắc chắn cho cùng thông báo), `add` trả vị trí, `pop_next` trả cặp `(giờ, mã)`, `snapshot` trả bản chép nên đổi giải pháp không ảnh hưởng lịch cũ. `main.py` bắt `ValueError` quanh mỗi thao tác nên sai dữ liệu ở đâu cũng chỉ in một dòng lỗi rồi quay về menu.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Lịch luôn giữ theo thứ tự gọi: giờ tăng dần, cùng giờ thì mã nhỏ hơn trước. Lịch mẫu sau khi thêm `vm1005` lúc 07:00:

```text
lịch mẫu (4 hẹn):  07:45 VM1002   08:30 VM1001   08:30 VM1004   10:15 VM1003

thêm VM1005, 07:00 ->  vị trí 1, lịch thành 5 hẹn:

giải pháp 1 (append rồi xếp lại cả lịch)
  bước 1: nối vào cuối   [07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003] [07:00 VM1005]
  bước 2: insertion sort chạy từ đầu đến hết danh sách, 07:00 VM1005 được dời 4 ô
  kết quả: [07:00 VM1005] [07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003]
  số phép so sánh thứ tự: 7   (1 + 1 + 1 cho ba lượt của phần đã xếp, 4 cho lượt của lịch hẹn mới)

giải pháp 2 (chèn vào đúng chỗ)
  bước 1: quét từ cuối lên: 10:15 > 07:00 (dời), 08:30 > 07:00 (dời), 08:30 > 07:00 (dời), 07:45 > 07:00 (dời)
  bước 2: hết danh sách, chèn vào ô 0, không cần xếp lại phần đã có
  kết quả: [07:00 VM1005] [07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003]
  số phép so sánh thứ tự: 4
```

Hai giải pháp cho cùng một lịch, cùng một vị trí trả về; khác nhau ở số việc phải làm cho mỗi lần thêm.

Mã giả giải pháp 1 (`ScheduleV1.add`):

```text
ham add(ma, gio):
    hen = chuan_hoa_va_kiem_tra(ma, gio)          # mã hoa, giờ hợp lệ, mã chưa có
    them hen vao cuoi danh sach
    cho i = 1 den het danh sach:                  # xếp lại toàn bộ
        cur = danh_sach[i]; j = i - 1
        trong khi j >= 0 va danh_sach[j] > cur:   # so sánh tuple (giờ, mã)
            danh_sach[j+1] = danh_sach[j]; j -= 1
        danh_sach[j+1] = cur
    tra ve vi_tri_cua_hen + 1                     # tìm bằng danh_sach.index(hen)
```

Mã giả giải pháp 2 (`ScheduleV2.add`, kế thừa `_xuly`, `pop_next`, `snapshot` của lớp cha):

```text
ham add(ma, gio):
    hen = chuan_hoa_va_kiem_tra(ma, gio)
    i = so_phan_tu - 1                            # quét từ cuối lên
    trong khi i >= 0 va danh_sach[i] > hen: i -= 1
    chen hen vao vi tri i + 1                     # phần đã xếp không phải đụng tới
    tra ve i + 2
```

Phát hiện mã trùng làm bằng tập `_codes` chứ không quét danh sách, nên việc kiểm tra trùng luôn O(1) ở cả hai giải pháp (bẫy 2: cùng chuỗi thao tác kể cả lỗi cho cùng thông báo).

## 4. Số phép so sánh mỗi lần thêm

Lịch hiện có n hẹn, lịch hẹn mới rơi vào vị trí thứ p (đếm từ 1):

| Giải pháp | Số phép so sánh mỗi lần thêm | Khi n = 100 | Khi n = 400 |
|---|---|---|---|
| 1 — xếp lại cả lịch | (n − 2) lượt của phần đã xếp, mỗi lượt 1 phép + lượt của lịch hẹn mới (n − p phép) ≈ 1,5n | 7.483 phép cho 100 lần thêm, trung bình 75 phép/lần | 120.480 phép cho 400 lần thêm, trung bình 301 phép/lần; lần thêm cuối tốn 423 phép |
| 2 — chèn vào đúng chỗ | n − p + 1 phép, chỉ bằng số ô phải dời ≈ n/2 khi vị trí chèn nằm giữa lịch | 2.534 phép cho 100 lần thêm, trung bình 25 phép/lần | 40.683 phép cho 400 lần thêm, trung bình 102 phép/lần |

Tỷ lệ tổng số phép so sánh giải pháp 1 / giải pháp 2: n = 100 là 2,95; n = 200 là 2,90; n = 400 là 2,96 — tức giải pháp 1 tốn gấp ba lần về số phép so sánh, và cả hai đều tăng theo n nên tổng thời gian thêm n hẹn vẫn là bậc hai. Ngoài ra giải pháp 1 còn phải quét thêm `danh_sach.index(hen)` để biết vị trí trả về, còn giải pháp 2 tính luôn vị trí từ vòng quét nên không tốn phép quét nào.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | chậm hơn: n = 400 mất 15,5 ms cho 400 lần thêm, 5.000 lần thêm mất 2,973 s | nhanh hơn gấp 4–5 lần: n = 400 mất 3,7 ms, 5.000 lần thêm mất 0,554 s, nằm trong giới hạn 2 giây của bẫy 4 |
| Bộ nhớ | một list n cặp và một tập mã, O(n) | đúng một list n cặp và một tập mã, O(n); `insert` dời ô trong list chứ không cấp phát thêm |
| Độ dễ đọc | dễ thấy ý "thêm rồi sắp lại cho chắc", nhưng vòng xếp lại chạy cả phần đã đúng thứ tự nên khó đọc ra điều thực sự cần làm | ngắn hơn, chỉ một vòng quét từ cuối; phải đọc kỹ mới thấy vì sao chèn từ cuối lại đúng khi lịch đã xếp |
| Dễ bảo trì | sửa một chỗ là cả lịch được sắp lại, ít phụ thuộc giả định "danh sách luôn đã xếp" | phụ thuộc giả định đó; nếu sau này cần đổi thứ tự gọi (ví dụ ưu tiên cấp cứu chen lên đầu) phải sửa cả `add` và `pop_next` |
| Phù hợp bối cảnh | chỉ hợp khi lịch ngắn hoặc thêm xong mới xếp một lần (batch); bệnh viện lớn hàng nghìn lượt mỗi ngày thì thời gian thêm tăng dân theo n² | hợp với lịch hẹn đến liên tục: mỗi lần thêm chỉ đụng phần nhỏ của lịch, lịch càng dài càng thấy rõ ưu thế |

Số đo chức năng 5 (thời gian thêm n lịch hẹn ngẫu nhiên, hạt giống 7, dữ liệu dựng ngoài phần bấm giờ), chạy lại nhiều lần lấy giá trị nhanh nhất:

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 100 | 1,0 | 0,3 |
| 200 | 3,9 | 1,0 |
| 400 | 15,5 | 3,7 |

Dao động giữa các lần chạy: giải pháp 1 khoảng 1,0–2,1 ms (n = 100), 3,7–7,0 ms (n = 200), 15,3–22,1 ms (n = 400); giải pháp 2 khoảng 0,31–0,58 ms, 1,02–1,85 ms, 3,72–3,91 ms.

Phiên bản Python, máy đo: Python 3.14.10, laptop i5-13420H (12 luồng), Linux Arch 7.3.9-arch1-1 x86_64.

Khi n gấp đôi, thời gian của giải pháp 1 tăng khoảng ×3,9 rồi ×4,0 và giải pháp 2 tăng ×3,3 rồi ×3,7 — cả hai đều gần bậc hai theo tổng số lịch hẹn đã thêm, chỉ khác hệ số. Lý do giải pháp 2 nhanh hơn dù cùng bậc hai: phần việc còn lại của nó là dời ô, nằm trong lệnh `insert` viết bằng C, còn giải pháp 1 so sánh rồi gán từng ô bằng vòng lặp Python.

## 6. Lựa chọn

Chọn **giải pháp 2** làm lịch hẹn mặc định (`make_schedule()` dựng `ScheduleV2`), vì bối cảnh thật là lịch hẹn đến liên tục từ tổng đài và ứng dụng, mỗi lần thêm chỉ cần chèn vào đúng chỗ chứ không cần xếp lại phần đã đúng thứ tự; số đo cho thấy nó nhanh gấp 4–5 lần và đáp ứng bẫy 4 (5.000 lịch hẹn trong 0,554 s, giới hạn 2 s). Giải pháp 1 vẫn được giữ lại vì nó là chuẩn để so sánh: cùng giao diện, cùng kết quả trên 100 chuỗi thao tác ngẫu nhiên, và người dùng có thể đổi sang nó giữa chừng qua chức năng 4 để tự đối chiếu bằng số đo. Điểm cần chấp nhận của giải pháp 2 là nó chỉ đúng khi danh sách luôn được giữ đã xếp — giả định đó được ghi rõ trong docstring và được `kiem_tra.py` kiểm bằng so sánh lịch của hai giải pháp sau mỗi chuỗi thao tác.

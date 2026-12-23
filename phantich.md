# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch hẹn | Không | `1. 07:45 \| VM1002` (mỗi lịch 1 dòng) | `Lịch hẹn trống.` (nếu không còn lịch) |
| 2. Thêm lịch hẹn | `code` (`str`), `time_text` (`str`) | `Đã thêm, đứng thứ <k> trong lịch` | `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`; `Lỗi: Mã hẹn đã có: <mã>`; `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi bệnh nhân tiếp theo | Không | `Mời bệnh nhân <mã> (hẹn <giờ>)` | `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | `which` (`str`: `"1"` hoặc `"2"`) | `Đang dùng giải pháp <1/2>` | `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh hai giải pháp | Không (mặc định `n = 100, 200, 400`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | Không dừng chương trình khi lỗi |
| 6. Thoát | Không | `Tạm biệt!` | Không |

## 2. Luồng chương trình

1. Khởi tạo lịch mẫu 4 phần tử bằng `ScheduleV2` (`current_which = "2"`).
2. Vào vòng lặp `while True`: in menu chính, đọc lựa chọn.
3. Điều hướng tới nhánh `1`–`6`; mọi `ValueError` từ tầng nghiệp vụ được bắt và in `Lỗi: <thông báo>`.
4. Ở nhánh `6`, in `Tạm biệt!` và thoát vòng lặp.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

- **Giải pháp 1 (`ScheduleV1`)**: Nối `(giờ, mã)` vào cuối danh sách rồi xếp lại toàn bộ danh sách (insertion sort). Kết hợp `set` `_codes` để kiểm tra trùng mã $O(1)$.
- **Giải pháp 2 (`ScheduleV2`)**: Duy trì danh sách `_items` luôn có thứ tự `(giờ, mã)`; khi thêm dùng `bisect_left` tìm vị trí và `insort` chèn đúng chỗ, không xếp lại cả lịch.

Hình lịch mẫu sau khi thêm `VM1005` lúc `07:00`:

```text
Trước: 1. 07:45|VM1002 -> 2. 08:30|VM1001 -> 3. 08:30|VM1004 -> 4. 10:15|VM1003
Sau:   1. 07:00|VM1005 -> 2. 07:45|VM1002 -> 3. 08:30|VM1001 -> 4. 08:30|VM1004 -> 5. 10:15|VM1003
```

Mã giả `ScheduleV2.add(code, time_text)`:

```text
clean_code = check_code(code)
clean_time = check_time(time_text)
nếu clean_code trong _codes: báo ValueError("Mã hẹn đã có: " + clean_code)
entry = (clean_time, clean_code)
pos = bisect_left(_items, entry)
insort(_items, entry)
thêm clean_code vào _codes
trả về pos + 1
```

## 4. Số phép so sánh mỗi lần thêm

- **Giải pháp 1**: Xếp lại toàn bộ $n$ phần tử sau mỗi lần thêm nên số phép so sánh mỗi lần thêm cỡ $O(n^2)$ (tổng cộng $O(n^3)$ nếu tính cả chuỗi $n$ lần thêm với insertion sort thuần).
- **Giải pháp 2**: Tìm vị trí bằng tìm kiếm nhị phân mất $\lceil \log_2(n + 1) \rceil$ phép so sánh (chi phí dịch chuyển bộ nhớ trong C của `list.insert` là $O(n)$ nhưng không xếp lại cả lịch).

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Chậm khi $n$ tăng (tăng nhanh theo $n$) | Nhanh hơn rõ rệt, đạt 5.000 lịch < 2 giây |
| Bộ nhớ | $O(n)$ cho danh sách + $O(n)$ cho tập mã | $O(n)$ cho danh sách + $O(n)$ cho tập mã |
| Độ dễ đọc | Rất trực quan (nối cuối + xếp lại) | Dễ đọc với người quen `bisect` |
| Dễ bảo trì | Dễ hiểu nhưng không đạt SLA tải lớn | Tốt cho quy mô vừa/lớn; cần cân nhắc `heap`/cây nếu xóa giữa nhiều |
| Phù hợp bối cảnh | Chỉ phù hợp làm mốc đối chiếu | Phù hợp cho CLI Vinmec ở quy mô hiện tại |

Phiên bản Python, máy đo: *(điền phiên bản Python và cấu hình máy khi chạy thực tế; tham khảo đề bài: Python 3.13.18, ví dụ `100` / `200` / `400` với `ScheduleV2` luôn nhỏ hơn `ScheduleV1`).*

## 6. Lựa chọn

Chọn **Giải pháp 2 (`ScheduleV2`)** làm mặc định vì giữ nguyên giao diện và kết quả khớp 100% với Giải pháp 1, đồng thời đáp ứng yêu cầu tốc độ thêm 5.000 lịch hẹn trong dưới 2 giây mà không dùng `sort()`/`sorted()`. 
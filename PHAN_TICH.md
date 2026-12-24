# Phân tích: Viettel Post Manifest CLI

> Lưu ý: đề không kèm bản gốc `bang_ke.py`/`kiem_tra.py`, nên dữ liệu mẫu, tên hàm, thông báo ngoài đề (vd. "Chức năng phải từ 1 đến 5") và test là do mình tự đặt; có thể khác bản của thầy. Dữ liệu mẫu được thiết kế để ra đúng số phép so sánh 0, 4, 11 như đề nói.

## 1. Input / Output

| Chức năng | Input | Output thường | Bẫy |
|---|---|---|---|
| 1. Xem bưu cục | không | `1. Cầu Giấy: 3 bưu phẩm`... | không đổi dữ liệu |
| 2. Nhận bưu phẩm | số bưu cục, mã, giờ (hỏi đủ 3 rồi mới kiểm tra) | `Đã nhận VP1009 tại bưu cục Hà Đông` | kiểm tra theo thứ tự: bưu cục, dạng mã, mã trùng, dạng giờ, giờ sớm hơn bưu phẩm cuối (bẫy 4). Giờ bằng bưu phẩm cuối vẫn được |
| 3. Bảng kê chung | không | các dòng `<stt>. <giờ> | <mã> | <bưu cục>` rồi `Tổng <n> bưu phẩm, <c> phép so sánh` | cùng giờ: bưu cục đứng trước đi trước (bẫy 1); rỗng: `Tổng 0 bưu phẩm, 0 phép so sánh` (bẫy 2); danh sách bưu cục không đổi (bẫy 3) |
| 4. Khung giờ | giờ bắt đầu, giờ kết thúc | các bưu phẩm trong [bắt đầu, kết thúc] | không có: `Không có bưu phẩm trong khung giờ này`; ngược: `Giờ bắt đầu không được muộn hơn giờ kết thúc` |
| 5. Thoát | không | thoát | EOF cũng thoát |

Luồng: `lặp: in menu → đọc lựa chọn → match: "1" xem bưu cục | "2" nhận | "3" bảng kê | "4" khung giờ | "5" thoát | khác: báo lỗi`. Lỗi nghiệp vụ là `ValueError`, `main.py` bắt và in sau `Lỗi:`, không dừng.

## 2. `merge_all` từng bước và lưu đồ

```
result = []; total = 0
với mỗi bưu cục (theo thứ tự 1..k):
    result, c = merge_two(result, danh sách bưu cục)
    total += c
trả (result, total)
```
`merge_two(left, right)`:
```
i = 0; j = 0; merged = []; c = 0
trong khi i < len(left) và j < len(right):
    c += 1
    nếu left[i].giờ <= right[j].giờ: lấy left[i]; i += 1
    ngược lại:                      lấy right[j]; j += 1
chép phần còn dư của left rồi của right (không so sánh)
trả (merged, c)
```
Lưu đồ: `Bắt đầu → result=[] → còn bưu cục? —không→ trả kết quả; —có→ merge_two(result, bưu cục) → cộng phép so sánh → quay lại "còn bưu cục?"`.

### Chạy tay trên dữ liệu mẫu

| Sau bưu cục | Kết quả (mã) | So sánh lần này | Cộng dồn |
|---|---|---|---|
| 1 Cầu Giấy | 1001, 1003, 1005 | 0 (result rỗng nên chỉ chép) | **0** |
| 2 Hà Đông | 1001(07:10), 1002(07:10), 1003(08:20), 1004(09:00), 1005(10:15) | 4: 1001≤1002 lấy trái; 08:20>07:10 lấy 1002; 08:20≤09:00 lấy 1003; 10:15>09:00 lấy 1004, Hà Đông hết, 1005 chép nốt | **4** |
| 3 Long Biên | 1006(06:30), 1001, 1002, 1003, 1007(08:40), 1004, 1005, 1008(11:30) | 7: 07:10>06:30 lấy 1006; 07:10≤08:40 lấy 1001; 1002; 08:20≤08:40 lấy 1003; 09:00>08:40 lấy 1007; 09:00≤11:30 lấy 1004; 10:15≤11:30 lấy 1005, result hết, 1008 chép nốt | **11** |

## 3. Vì sao `<=` và thứ tự trộn bảo đảm quy định cùng giờ

- `merge_two(result, bưu cục)`: `result` là bên **trái** chứa các bưu cục **đứng trước**. Khi hai giờ bằng nhau, `<=` lấy bên trái trước, nên bưu cục đứng trước đi trước. Nếu dùng `<` thì bên phải đi trước, ngược quy định.
- Trong cùng một bưu cục, `<=` giữ nguyên thứ tự ghi (không bao giờ đảo hai phần tử cùng giờ của cùng danh sách).
- Vì trộn từ bưu cục 1 đến k, bưu cục i luôn vào `result` sau các bưu cục 1..i-1, nên ở mọi lần trộn bên trái là các bưu cục đứng trước. Ví dụ VP1001 (Cầu Giấy) và VP1002 (Hà Đông) cùng 07:10: VP1001 ra trước.
- Khác "nối rồi xếp lại" của bản thử nghiệm: mỗi lần trộn chỉ phụ thuộc vào các giờ và thứ tự bưu cục, nên kết quả giống nhau mọi lần in.

## 4. Chi phí với k bưu cục, mỗi bưu cục m bưu phẩm

Lần trộn thứ i trộn `result` (`(i-1)·m` phần tử) với `m` phần tử mới và chép ra `i·m` phần tử. Tổng số phần tử được chép: `m·(1 + 2 + ... + k) = m·k(k+1)/2`, cỡ **k²·m/2** (O(k²·m)). Với 20 bưu cục × 2.000: khoảng 420.000 lần chép; đo thực tế trộn 40.000 bưu phẩm dưới 3 giây (xem `kiem_tra.py`).

Cách trộn khác (chỉ mô tả): **trộn theo cặp** như Merge sort. Trộn bưu cục 1 với 2, 3 với 4,... rồi trộn các kết quả theo cặp, lặp đến khi còn một danh sách. Có log₂k tầng, mỗi tầng chép tổng `k·m` phần tử, nên tổng O(k·m·log k), ít hơn nhiều khi k lớn. Vẫn giữ đúng quy định cùng giờ nếu luôn đặt nhóm đứng trước ở bên trái. Cách khác: dùng heap k phần tử với khóa `(giờ, số thứ tự bưu cục)`, cũng O(k·m·log k).

## 5. Kiểm tra

`python kiem_tra.py` đạt cả 4 mục: trộn (0, 4, 11 phép so sánh) + bẫy 1-3; nhận bưu phẩm + thứ tự lỗi; 40.000 bưu phẩm + quét mã nguồn (không `sort()`/`sorted()`); chạy `main.py` với đầu vào sai.

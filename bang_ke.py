"""Viettel Post Manifest: hàm nghiệp vụ (không input(), không print())."""
import re

TIME_MIN = "06:00"
TIME_MAX = "21:00"


def make_offices():
    """Có sẵn: 3 bưu cục mẫu; mỗi bưu cục là (tên, list các (giờ nhận, mã)) đã theo giờ."""
    return [
        ("Cầu Giấy", [("07:10", "VP1001"), ("08:20", "VP1003"), ("10:15", "VP1005")]),
        ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1004")]),
        ("Long Biên", [("06:30", "VP1006"), ("08:40", "VP1007"), ("11:30", "VP1008")]),
    ]


def check_time(text):
    """Có sẵn: True nếu text dạng HH:MM, từ 06:00 đến 21:00."""
    if not isinstance(text, str) or not re.fullmatch(r"\d{2}:\d{2}", text):
        return False
    hour, minute = int(text[:2]), int(text[3:])
    if hour > 23 or minute > 59:
        return False
    return TIME_MIN <= text <= TIME_MAX


def check_code(code):
    """Mã dạng VP + 4 chữ số (không phân biệt hoa thường)."""
    return re.fullmatch(r"VP\d{4}", str(code).strip().upper()) is not None


def merge_two(left, right):
    """Trộn hai list đã theo giờ. Trả (list MỚI, số phép so sánh).
    Dùng <= : cùng giờ thì lấy phần tử của list trái (đứng trước) trước."""
    merged = []
    i = 0
    j = 0
    comparisons = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])     # phần còn dư của một bên, không cần so sánh nữa
    merged.extend(right[j:])
    return merged, comparisons


def merge_all(office_lists):
    """Trộn lần lượt từng danh sách vào kết quả. Trả (bảng kê mới, tổng phép so sánh)."""
    result = []
    total = 0
    for items in office_lists:
        result, count = merge_two(result, items)
        total += count
    return result, total


def manifest(offices):
    """Bảng kê chung từ các bưu cục: (list, số phép so sánh)."""
    return merge_all([items for _, items in offices])


def office_of(offices, code):
    """Tên bưu cục chứa mã (hoặc '')."""
    for name, items in offices:
        for _, item_code in items:
            if item_code == code:
                return name
    return ""


def code_exists(offices, code):
    return office_of(offices, code) != ""


def receive_parcel(offices, office_number, code, time_text):
    """Nhận bưu phẩm. Kiểm tra đúng thứ tự của đề; sai thì ném ValueError.
    Trả (mã chuẩn hóa, tên bưu cục)."""
    count = len(offices)
    if isinstance(office_number, bool) or not isinstance(office_number, int) \
            or not 1 <= office_number <= count:
        raise ValueError(f"Bưu cục phải từ 1 đến {count}")
    if not check_code(code):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    code = str(code).strip().upper()
    if code_exists(offices, code):
        raise ValueError(f"Mã bưu phẩm đã có: {code}")
    time_text = str(time_text).strip()
    if not check_time(time_text):
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    name, items = offices[office_number - 1]
    if items and time_text < items[-1][0]:
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({items[-1][0]})")
    items.append((time_text, code))
    return code, name


def parcels_in_window(merged, start, end):
    """Bưu phẩm trong khung giờ [start, end] (tính cả hai đầu) từ bảng kê đã xếp."""
    start = str(start).strip()
    end = str(end).strip()
    if not check_time(start) or not check_time(end):
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    if start > end:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    return [item for item in merged if start <= item[0] <= end]

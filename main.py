"""Viettel Post Manifest CLI."""
from bang_ke import (make_offices, manifest, receive_parcel, parcels_in_window,
                     office_of)


def read_line(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return None


def show_menu():
    print("===== VIETTEL POST - BẢNG KÊ BƯU PHẨM =====")
    print("1. Xem các bưu cục")
    print("2. Nhận bưu phẩm")
    print("3. Xem bảng kê chung")
    print("4. Xem bưu phẩm trong khung giờ")
    print("5. Thoát")


def print_parcels(offices, parcels):
    for index, (time_text, code) in enumerate(parcels, start=1):
        print(f"{index}. {time_text} | {code} | {office_of(offices, code)}")


def view_offices(offices):
    for index, (name, items) in enumerate(offices, start=1):
        print(f"{index}. {name}: {len(items)} bưu phẩm")


def receive(offices):
    # Hỏi đủ 3 thông tin rồi mới kiểm tra (bưu cục sai báo trước dù mã/giờ cũng sai)
    office_text = read_line("Bưu cục số: ")
    code = read_line("Mã bưu phẩm: ")
    time_text = read_line("Giờ nhận (HH:MM): ")
    try:
        office_number = int(office_text)
    except (ValueError, TypeError):
        office_number = 0
    try:
        code, name = receive_parcel(offices, office_number, code or "", time_text or "")
        print(f"Đã nhận {code} tại bưu cục {name}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def view_manifest(offices):
    merged, comparisons = manifest(offices)
    print_parcels(offices, merged)
    print(f"Tổng {len(merged)} bưu phẩm, {comparisons} phép so sánh")


def view_window(offices):
    start = read_line("Từ giờ (HH:MM): ")
    end = read_line("Đến giờ (HH:MM): ")
    merged, _ = manifest(offices)
    try:
        found = parcels_in_window(merged, start or "", end or "")
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    if found:
        print_parcels(offices, found)
    else:
        print("Không có bưu phẩm trong khung giờ này")


def main():
    offices = make_offices()
    while True:
        show_menu()
        choice = read_line("Chọn chức năng (1-5): ")
        match choice:
            case "1":
                view_offices(offices)
            case "2":
                receive(offices)
            case "3":
                view_manifest(offices)
            case "4":
                view_window(offices)
            case "5" | None:
                print("Tạm biệt!")
                break
            case _:
                print("Lỗi: Chức năng phải từ 1 đến 5")
        print()


if __name__ == "__main__":
    main()

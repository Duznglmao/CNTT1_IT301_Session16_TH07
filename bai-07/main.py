"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        chon = input("Chọn chức năng (1-6): ").strip()
        if chon == "1":
            for hang, (gio, ma) in enumerate(schedule.snapshot(), 1):
                print(f"{hang}. {gio} | {ma}")
        elif chon == "2":
            ma_vao = input("Mã hẹn: ")
            gio_vao = input("Giờ khám (HH:MM): ")
            try:
                print(f"Đã thêm, đứng thứ {schedule.add(ma_vao, gio_vao)} trong lịch")
            except ValueError as error:
                print("Lỗi:", error)
        elif chon == "3":
            try:
                gio, ma = schedule.pop_next()
                print(f"Mời bệnh nhân {ma} (hẹn {gio})")
            except ValueError as error:
                print("Lỗi:", error)
        elif chon == "4":
            print("1. Giải pháp 1 (xếp lại cả lịch)   2. Giải pháp 2 (chèn vào đúng chỗ)")
            lua = input("Chọn giải pháp (1-2): ").strip()
            try:
                schedule = switch(schedule, lua)
                print(f"Đang dùng giải pháp {lua}")
            except ValueError as error:
                print("Lỗi:", error)
        elif chon == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms1, ms2 in benchmark():
                print(f"{n} | {ms1:.1f} | {ms2:.1f}")
        elif chon == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()

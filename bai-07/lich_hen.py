"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        self._items = [tuple(x) for x in items]
        self._codes = {ma for _, ma in self._items}

    def _xuly(self, code, time_text):
        """Chuẩn hóa và kiểm tra dữ liệu, trả cặp (giờ, mã) nếu thêm được."""
        ma = check_code(code)
        gio = check_time(time_text)
        if ma in self._codes:
            raise ValueError("Mã hẹn đã có: " + ma)
        return gio, ma

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        hen = self._xuly(code, time_text)
        self._codes.add(hen[1])
        self._items.append(hen)
        for i in range(1, len(self._items)):
            cur, j = self._items[i], i - 1
            while j >= 0 and self._items[j] > cur:
                self._items[j + 1] = self._items[j]
                j -= 1
            self._items[j + 1] = cur
        return self._items.index(hen) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        hen = self._items.pop(0)
        self._codes.discard(hen[1])
        return hen

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return self._items[:]


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        hen = self._xuly(code, time_text)
        self._codes.add(hen[1])
        i = len(self._items) - 1
        while i >= 0 and self._items[i] > hen:
            i -= 1
        self._items.insert(i + 1, hen)
        return i + 2


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    if which not in ("1", "2"):
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    return (ScheduleV1 if which == "1" else ScheduleV2)(schedule.snapshot())


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def tao_lich(n):
    """Dựng n cặp (mã, giờ) ngẫu nhiên theo hạt giống 7, ngoài phần bấm giờ."""
    rng = random.Random(7)
    return [("VM%04d" % k, "%02d:%02d" % (rng.randint(7, 16), rng.randint(0, 59))) for k in range(n)]


def nap(cls, data):
    """Thêm trọn bộ lịch hẹn trong data vào một lịch trống của giải pháp cls."""
    lich = cls()
    for ma, gio in data:
        lich.add(ma, gio)
    return lich


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for n in sizes:
        data = tao_lich(n)
        ms1 = timeit.timeit(lambda: nap(ScheduleV1, data), number=1) * 1000
        ms2 = timeit.timeit(lambda: nap(ScheduleV2, data), number=1) * 1000
        rows.append((n, ms1, ms2))
    return rows

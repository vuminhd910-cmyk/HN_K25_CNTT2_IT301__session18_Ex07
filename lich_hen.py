"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import bisect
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
        # Lưu danh sách (giờ, mã) và tập mã đã dùng để kiểm tra trùng nhanh.
        self._items = []
        self._codes = set()
        for time_text, code in items:
            clean_code = check_code(code)
            clean_time = check_time(time_text)
            if clean_code in self._codes:
                raise ValueError(f"Mã hẹn đã có: {clean_code}")
            self._items.append((clean_time, clean_code))
            self._codes.add(clean_code)
        self._sort_all()

    def _sort_all(self):
        """Xếp lại toàn bộ lịch theo (giờ, mã) bằng insertion sort (không dùng sort/sorted)."""
        for i in range(1, len(self._items)):
            current = self._items[i]
            j = i - 1
            while j >= 0 and self._items[j] > current:
                self._items[j + 1] = self._items[j]
                j -= 1
            self._items[j + 1] = current

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        clean_code = check_code(code)
        clean_time = check_time(time_text)
        if clean_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")

        entry = (clean_time, clean_code)
        self._items.append(entry)
        self._codes.add(clean_code)
        self._sort_all()
        return self._items.index(entry) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        item = self._items.pop(0)
        self._codes.discard(item[1])
        return item

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn bằng tìm kiếm nhị phân (bisect); trả vị trí (đếm từ 1)."""
        clean_code = check_code(code)
        clean_time = check_time(time_text)
        if clean_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")

        entry = (clean_time, clean_code)
        pos = bisect.bisect_left(self._items, entry)
        bisect.insort(self._items, entry)
        self._codes.add(clean_code)
        return pos + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    if which == "1":
        return ScheduleV1(schedule.snapshot())
    if which == "2":
        return ScheduleV2(schedule.snapshot())
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def _measure_add(kind, n):
    """Đo thời gian (ms) thêm n lịch hẹn ngẫu nhiên với hạt giống 7."""
    rng = random.Random(7)
    records = [
        (f"VM{i:04d}", f"{rng.randint(7, 16):02d}:{rng.randint(0, 59):02d}")
        for i in range(n)
    ]
    schedule = kind()
    start = timeit.default_timer()
    for code, time_text in records:
        schedule.add(code, time_text)
    end = timeit.default_timer()
    return (end - start) * 1000.0


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for n in sizes:
        ms_v1 = _measure_add(ScheduleV1, n)
        ms_v2 = _measure_add(ScheduleV2, n)
        rows.append((n, ms_v1, ms_v2))
    return rows 
"""Dọn danh sách đơn của nhà hàng GrabFood tại chỗ."""


def is_cancelled(status):
    # Có sẵn: kiểm tra trạng thái đơn có phải đã hủy hay không.
    return str(status).strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy, giữ thứ tự; trả về số đơn đã xóa."""
    write = 0
    original_len = len(orders)

    # Duyệt một lượt: dồn các đơn hợp lệ về đầu danh sách trong O(n).
    for read in range(original_len):
        order = orders[read]
        if not is_cancelled(order[1]):
            orders[write] = order
            write += 1

    # Cắt phần thừa ở cuối danh sách để giữ đúng độ dài mới tại chỗ.
    if write < original_len:
        del orders[write:]

    return original_len - write


def keep_last(orders, k):
    """Chỉ giữ tại chỗ k đơn cuối theo đúng thứ tự; trả về số đơn đã bỏ."""
    n = len(orders)

    if k >= n:
        return 0

    if k <= 0:
        dropped = n
        del orders[:]
        return dropped

    dropped = n - k
    # Dời k đơn cuối lên đầu theo chiều tăng dần: chỉ số đọc (dropped + i) luôn > i.
    for i in range(k):
        orders[i] = orders[dropped + i]

    # Loại bỏ phần đuôi dư thừa sau k đơn đầu tiên.
    del orders[k:]
    return dropped


def cleanup_message(orders, k):
    """Thực hiện xóa đơn hủy rồi giữ k đơn mới nhất; trả về thông báo tổng kết."""
    removed_count = remove_cancelled(orders)
    dropped_count = keep_last(orders, k)
    return f"Đã xóa {removed_count} đơn hủy, bỏ {dropped_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    sample_orders = [
        ("GF1", "DONE"),
        ("GF2", "CANCELLED"),
        ("GF3", "CANCELLED"),
        ("GF4", "DONE"),
        ("GF5", "PENDING"),
        ("GF6", "CANCELLED"),
        ("GF7", "DONE"),
    ]
    ref = sample_orders

    removed = remove_cancelled(sample_orders)
    print("Xóa đơn hủy:", removed, "|", sample_orders)

    kept_removed = keep_last(sample_orders, 3)
    print("Giữ 3 đơn mới nhất:", kept_removed, "|", sample_orders)
    print("Vẫn là cùng một list:", ref is sample_orders)

    big_orders = [
        (f"GF{i}", "CANCELLED" if i % 3 == 0 else "DONE")
        for i in range(200_000)
    ]
    msg = cleanup_message(big_orders, 1000)
    print(f"{msg} | đơn đầu: {big_orders[0][0]}")
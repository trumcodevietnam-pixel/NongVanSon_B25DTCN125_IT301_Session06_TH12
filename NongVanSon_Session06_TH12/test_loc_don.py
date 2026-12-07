import time
import pytest
from loc_don import cleanup_message, is_cancelled, keep_last, remove_cancelled


def test_is_cancelled_variants():
    assert is_cancelled("CANCELLED") is True
    assert is_cancelled(" cancelled ") is True
    assert is_cancelled("Cancelled") is True
    assert is_cancelled("DONE") is False
    assert is_cancelled("PENDING") is False


def test_scenario_and_adjacent_cancelled_trap():
    orders = [
        ("GF1", "DONE"),
        ("GF2", "CANCELLED"),
        ("GF3", "CANCELLED"),
        ("GF4", "DONE"),
        ("GF5", "PENDING"),
        ("GF6", "CANCELLED"),
        ("GF7", "DONE"),
    ]
    ref = orders

    removed = remove_cancelled(orders)
    assert removed == 3
    assert orders is ref
    assert orders == [("GF1", "DONE"), ("GF4", "DONE"), ("GF5", "PENDING"), ("GF7", "DONE")]

    dropped = keep_last(orders, 3)
    assert dropped == 1
    assert orders is ref
    assert orders == [("GF4", "DONE"), ("GF5", "PENDING"), ("GF7", "DONE")]


def test_no_cancelled_and_all_cancelled_trap():
    no_cancel = [("GF1", "DONE"), ("GF2", "PENDING")]
    ref_no = no_cancel
    assert remove_cancelled(no_cancel) == 0
    assert no_cancel is ref_no
    assert no_cancel == [("GF1", "DONE"), ("GF2", "PENDING")]

    all_cancel = [("GF1", "CANCELLED"), ("GF2", " cancelled "), ("GF3", "Cancelled")]
    ref_all = all_cancel
    assert remove_cancelled(all_cancel) == 3
    assert all_cancel is ref_all
    assert all_cancel == []


def test_k_boundary_trap():
    # k >= len(orders): giữ nguyên, trả 0
    orders_ge = [("GF1", "DONE"), ("GF2", "DONE")]
    assert keep_last(orders_ge, 2) == 0
    assert keep_last(orders_ge, 5) == 0
    assert orders_ge == [("GF1", "DONE"), ("GF2", "DONE")]

    # k == 0 hoặc k < 0: list thành rỗng, trả về số phần tử đã bỏ
    orders_zero = [("GF1", "DONE"), ("GF2", "DONE"), ("GF3", "DONE")]
    assert keep_last(orders_zero, 0) == 3
    assert orders_zero == []

    orders_neg = [("GF1", "DONE"), ("GF2", "DONE")]
    assert keep_last(orders_neg, -1) == 2
    assert orders_neg == []


def test_200k_orders_performance_and_in_place():
    big_orders = [
        (f"GF{i}", "CANCELLED" if i % 3 == 0 else "DONE")
        for i in range(200_000)
    ]
    ref = big_orders

    start = time.perf_counter()
    msg = cleanup_message(big_orders, 1000)
    elapsed = time.perf_counter() - start

    assert big_orders is ref
    assert msg == "Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."
    assert big_orders[0][0] == "GF198500"
    assert len(big_orders) == 1000
    assert elapsed < 1.0
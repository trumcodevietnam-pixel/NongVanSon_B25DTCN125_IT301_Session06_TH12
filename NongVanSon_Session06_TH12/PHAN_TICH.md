# PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP — BÀI 12: DỌN DANH SÁCH ĐƠN TẠI CHỖ

## 1. Phân tích Input / Output

### `remove_cancelled(orders)`
- **Đầu vào:** `orders` — `list` các phần tử dạng `tuple` `(ma_don, trang_thai)` (mỗi phần tử là một đơn hàng; có thể rỗng `[]`).
- **Đầu ra:** `int` — số lượng đơn bị hủy đã xóa khỏi `orders`.
- **Các trường hợp / Bẫy:**
  - **Trường hợp thường:** xóa mọi đơn có `is_cancelled(status)` là `True`, giữ nguyên thứ tự các đơn còn lại, trả về số đơn đã xóa (`>= 0`).
  - **Bẫy 1 (Đơn hủy liền nhau):** xóa toàn bộ các đơn hủy đứng cạnh nhau mà không bỏ sót; trả về đúng tổng số đơn hủy.
  - **Bẫy 2a (Không có đơn hủy):** `orders` giữ nguyên thứ tự và độ dài; trả về `0`.
  - **Bẫy 2b (Toàn bộ đều hủy):** `orders` trở thành `[]`; trả về `len(orders_ban_dau)`.
  - **Bẫy 4 (Sửa tại chỗ):** biến tham chiếu ban đầu trỏ tới cùng một đối tượng `list` (`id(orders)` không đổi).
  - **Bẫy 5 (200.000 đơn):** chạy một lượt tuyến tính `O(n)`, không gọi `remove`, `pop`, `insert`, hoàn thành dưới 1 giây.

### `keep_last(orders, k)`
- **Đầu vào:** `orders` — `list` các đơn; `k` — `int` số đơn cuối cần giữ lại.
- **Đầu ra:** `int` — số lượng đơn cũ ở đầu danh sách đã bị loại bỏ.
- **Các trường hợp / Bẫy:**
  - **Trường hợp thường (`0 < k < len(orders)`):** giữ lại `k` phần tử cuối cùng theo đúng thứ tự, bỏ `len(orders) - k` phần tử đầu; trả về `len(orders) - k`.
  - **Bẫy 3a (`k >= len(orders)`):** không bỏ đơn nào, `orders` giữ nguyên; trả về `0`.
  - **Bẫy 3b (`k <= 0`):** bỏ toàn bộ đơn, `orders` trở thành `[]`; trả về `len(orders_ban_dau)`.
  - **Bẫy 4 (Sửa tại chỗ):** chỉnh sửa trực tiếp trên chính list `orders` hiện tại.
  - **Bẫy 5 (200.000 đơn):** chỉ dời tối đa `k` phần tử bằng gán chỉ số và cắt đuôi; không gọi `remove`, `pop`, `insert`.

### `cleanup_message(orders, k)`
- **Đầu vào:** `orders` — `list` các đơn; `k` — `int` số đơn cuối cần giữ sau khi lọc đơn hủy.
- **Đầu ra:** `str` theo định dạng:
  `f"Đã xóa {removed_count} đơn hủy, bỏ {dropped_count} đơn cũ, còn {len(orders)} đơn."`
- **Các trường hợp / Bẫy:** gọi tuần tự `remove_cancelled(orders)` và `keep_last(orders, k)` trên cùng list `orders`, sau đó ghép chuỗi thông báo với số đơn còn lại `len(orders)`.

---

## 2. Chạy tay bản cũ và đếm số tham chiếu dịch

Giả sử kịch bản 7 đơn ban đầu:
`orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", "CANCELLED"), ("GF4", "DONE"), ("GF5", "PENDING"), ("GF6", "CANCELLED"), ("GF7", "DONE")]`

Bản cũ duyệt `for o in orders:` và gọi `orders.remove(o)` khi gặp đơn hủy:
1. `i = 0`: `("GF1", "DONE")` -> giữ.
2. `i = 1`: `("GF2", "CANCELLED")` -> hủy! Gọi `orders.remove(...)`:
   - Tìm từ đầu mất 2 so sánh.
   - Dồn 5 phần tử sau (`GF3`, `GF4`, `GF5`, `GF6`, `GF7`) sang trái (**5 tham chiếu dịch**).
   - List còn 6 phần tử, trong đó `("GF3", "CANCELLED")` bị đẩy về chỉ số `1`.
3. Vòng `for` tăng chỉ số duyệt lên `2` -> xét `("GF4", "DONE")`, **bỏ sót `("GF3", "CANCELLED")` ở chỉ số `1`**.
4. `("GF6", "CANCELLED")` -> gọi `remove`: dồn 1 phần tử (`GF7`) sang trái (**1 tham chiếu dịch**).

**Hệ quả:**
- Bỏ sót `GF3` (đơn hủy đứng liền sau `GF2`).
- Tổng số tham chiếu dịch riêng ví dụ nhỏ này đã là `5 + 1 = 6` lần; trên `200.000` đơn có thể lên tới hàng chục tỉ phép gán/dịch chuyển vì mỗi lần `remove` lại duyệt lại từ đầu và dịch toàn bộ phần đuôi.

---

## 3. Thuật toán dọn một lượt & sửa tại chỗ (Two-pointer / Read-Write Index)

### `remove_cancelled(orders)`
- **Biến chỉ số:** `write = 0` (vị trí ghi phần tử hợp lệ tiếp theo); biến đọc duyệt `read` từ `0` đến `len(orders) - 1`.
- **Mỗi bước:**
  - Nếu `not is_cancelled(orders[read][1])`: gán `orders[write] = orders[read]` và tăng `write += 1`.
  - Nếu đơn bị hủy: bỏ qua (không ghi vào `write`), `write` giữ nguyên.
- **Xử lý phần thừa ở đuôi:** sau vòng lặp, cắt đuôi tại chỗ bằng `del orders[write:]` (hoặc `orders[write:] = []`). Số đơn đã xóa là `len(orders_truoc_cat) - write` (hoặc `n - write` trước khi cắt).

**Chạy tay trên ví dụ (trước khi cắt đuôi có `n = 7` phần tử):**
- `read = 0` (`GF1`, `DONE`): `orders[0] = GF1`, `write = 1`
- `read = 1` (`GF2`, `CANCELLED`): bỏ qua, `write = 1`
- `read = 2` (`GF3`, `CANCELLED`): bỏ qua, `write = 1`
- `read = 3` (`GF4`, `DONE`): `orders[1] = GF4`, `write = 2`
- `read = 4` (`GF5`, `PENDING`): `orders[2] = GF5`, `write = 3`
- `read = 5` (`GF6`, `CANCELLED`): bỏ qua, `write = 3`
- `read = 6` (`GF7`, `DONE`): `orders[3] = GF7`, `write = 4`

Sau vòng lặp: `write = 4`, số đơn bị xóa = `7 - 4 = 3`. Cắt `del orders[4:]` -> `orders` còn `[GF1, GF4, GF5, GF7]`.

### `keep_last(orders, k)`
- Gọi `n = len(orders)`. Nếu `k >= n`: trả về `0`. Nếu `k <= 0`: `dropped = n`, `del orders[:]`, trả về `dropped`.
- Khi `0 < k < n`: `start = n - k` là chỉ số đầu tiên của đoạn `k` đơn cuối.
  - Với `i` từ `0` đến `k - 1`: gán `orders[i] = orders[start + i]`.
  - Cắt phần thừa ở đuôi: `del orders[k:]`.
  - Trả về `start` (chính là `n - k`, số đơn cũ đã bỏ).

---

## 4. `keep_last` dời `k` đơn cuối lên đầu: có bị ghi đè đơn chưa kịp dời không?

**Không bị ghi đè**, vì chỉ xảy ra khi `0 < k < n`, tức là `start = n - k > 0`.
- Khoảng các phần tử cần giữ nằm ở `[n - k, n - 1]` (độ dài `k`).
- Khoảng đích ghi lên nằm ở `[0, k - 1]` (độ dài `k`).
- Khi `k <= n / 2` (`start >= k`), hai đoạn `[0, k - 1]` và `[n - k, n - 1]` **hoàn toàn rời nhau** nên không thể chạm tới nhau.
- Khi `k > n / 2` (`0 < start < k`), tại bước thứ `i` (`0 <= i < k`), vị trí đọc là `start + i` và vị trí ghi là `i`. Vì `start + i > i` với mọi `i >= 0`, phần tử tại chỉ số `start + i` **luôn nằm ở phía sau** vị trí ghi `i` — tức là đã được đọc xong trước khi bị ghi đè bởi các bước sau.

---

## 5. Đề xuất `orders = [o for o in orders if not is_cancelled(o[1])]`

**Không đáp ứng yêu cầu sửa tại chỗ.**
- Lệnh gán `orders = [...]` chỉ gán lại **biến tham chiếu cục bộ `orders`** bên trong hàm sang một đối tượng `list` mới tạo bởi list comprehension.
- Đối tượng `list` gốc ở bên ngoài (mà màn hình và bộ đếm doanh thu đang tham chiếu tới) **không hề thay đổi**.
- Kiểm chứng: nếu lưu `ref = orders` trước khi gọi hàm, sau khi gọi hàm `ref is orders_ngoai` vẫn đúng với list cũ, trong khi `orders` bên trong hàm đã trỏ sang list khác (`id` khác).

---

## 6. Lệnh cắt đuôi cuối cùng (`del orders[write:]` / `del orders[k:]`)

- Cắt `m` phần tử cuối của Python `list` (`del lst[idx:]`) tốn `O(m)` thao tác giải phóng tham chiếu (với `m <= n`).
- Điều này **không làm thay đổi Big-O của cả hàm** vì:
  - Trong `remove_cancelled`: vòng duyệt đã tốn `O(n)` và số phần tử bị cắt `n - write <= n` nên `O(n) + O(n - write) = O(n)`.
  - Trong `keep_last`: việc sao chép `k` phần tử tốn `O(k)` và cắt `n - k` phần tử tốn `O(n - k)`, tổng cộng vẫn là `O(n)` (hoặc `O(min(k, n - k))` / `O(n)` theo kích thước list).

---

## 7. Bảng bộ dữ liệu thử

| STT | Đầu vào (`orders`, `k`) | Bẫy phủ | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `7 đơn (GF1..GF7, GF2&GF3 hủy, GF6 hủy)`, `k = 3` | Bẫy 1, 4 | `remove_cancelled` -> `3` (`[GF1, GF4, GF5, GF7]`); `keep_last` -> `1` (`[GF4, GF5, GF7]`); cùng `list` (`is` là `True`) | Khớp (`3`, `1`, `[GF4, GF5, GF7]`, `True`) |
| 2 | `[("GF1", "DONE"), ("GF2", "PENDING")]`, `k = 2` | Bẫy 2 (không có hủy), Bẫy 3 (`k == n`) | `remove_cancelled` -> `0`; `keep_last` -> `0`; giữ nguyên `[("GF1", "DONE"), ("GF2", "PENDING")]` | Khớp (`0`, `0`, giữ nguyên) |
| 3 | `[("GF1", "CANCELLED"), ("GF2", " cancelled ")]`, `k = 2` | Bẫy 2 (toàn bộ hủy) | `remove_cancelled` -> `2`, list thành `[]`; `keep_last` -> `0`, list vẫn `[]` | Khớp (`2`, `[]`, `0`, `[]`) |
| 4 | `[("GF1", "DONE"), ("GF2", "DONE")]`, `k = 5` | Bẫy 3 (`k > n`) | `keep_last` -> `0`, list giữ nguyên `[("GF1", "DONE"), ("GF2", "DONE")]` | Khớp (`0`, giữ nguyên) |
| 5 | `[("GF1", "DONE"), ("GF2", "DONE"), ("GF3", "DONE")]`, `k = 0` (hoặc `k = -2`) | Bẫy 3 (`k <= 0`) | `keep_last` -> `3`, list thành `[]` | Khớp (`3`, `[]`) |
| 6 | `200.000 đơn (66.667 hủy, 133.333 còn lại)`, `k = 1000` | Bẫy 4, 5 (200.000 đơn, `< 1s`) | Xóa `66667` đơn hủy, bỏ `132333` đơn cũ, còn `1000` đơn, đầu là `GF198500`, chạy nhanh `< 1s` | Khớp (`Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn.`, đầu `GF198500`, `< 0.1s`) |

---

## 8. Độ phức tạp thuật toán (Big-O)

Gọi $n$ là số phần tử ban đầu của `orders` và $k$ là tham số truyền vào `keep_last`:

| Giải pháp / Hàm | Thời gian (Time) | Bộ nhớ phụ (Auxiliary Space) | Ghi chú |
| :--- | :--- | :--- | :--- |
| Bản cũ (`for` + `remove`) | $O(n^2)$ | $O(1)$ | Mỗi lần `remove` quét lại từ đầu và dịch phần đuôi |
| `remove_cancelled` (hai con trỏ tại chỗ) | $O(n)$ | $O(1)$ | Duyệt 1 lượt qua $n$ phần tử, cắt đuôi tại chỗ |
| `keep_last` (dời tại chỗ) | $O(n)$ (hoặc $O(k)$ phần tử dời + $O(n-k)$ cắt đuôi) | $O(1)$ | Không cấp phát list mới có kích thước phụ thuộc $n$ |
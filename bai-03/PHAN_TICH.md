# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tạo đơn** | `phone_text` (`str`: 10 chữ số, bắt đầu bằng `0`, bỏ khoảng trắng), `items_text` (`str`: các mục `MÃ xSỐ LƯỢNG` cách nhau bởi `,`) | Cấp mã `DTxxxx`, lưu vào `orders` và `by_phone`, in `Đã tạo đơn <MÃ>.` | **Bẫy 1 (thuốc lặp khác hoa/thường)**: `Lỗi: Thuốc lặp trong đơn: <MÃ>`.<br>**Bẫy 2 (dòng thuốc sai dạng: thiếu `x`, SL 0 hoặc >10, mã <2 hoặc >8 ký tự, ký tự lạ, mục rỗng)**: `Lỗi: Dòng thuốc sai dạng: <phần sai>`.<br>**Số điện thoại sai**: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`.<br>**Bẫy 3**: đơn lỗi **không** tăng `book["next"]`, đơn sau vẫn giữ số liền kề. |
| **2.1. Tra danh sách đơn của khách** | `phone_text` (`str`), `sub_choice = "1"` (`str`) | `Các đơn: <DTxxxx>, ...` (theo đúng thứ tự tạo; tra trực tiếp qua `by_phone` không duyệt toàn bộ đơn) | **Số điện thoại sai**: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`.<br>**Bẫy 4 (chưa có đơn hoặc đã hủy hết đơn)**: `Lỗi: Khách <số> chưa có đơn`. |
| **2.2. Thuốc mua nhiều nhất của khách** | `phone_text` (`str`), `sub_choice = "2"` (`str`) | `Mua nhiều nhất: <MÃ> (<tổng>)` (cộng dồn qua mọi đơn của khách; bằng nhau lấy thuốc xuất hiện trước) | Giống mục 2.1 (`Số điện thoại sai` hoặc `Khách <số> chưa có đơn`). |
| **2 (Menu phụ sai)** | `sub_choice` khác `"1"`, `"2"` (`str`) | — | `Lựa chọn không hợp lệ.` |
| **3. Hủy đơn** | `order_text` (`str`, chuẩn hóa `strip().upper()`) | Xóa đơn khỏi `orders` và `by_phone` (xóa khóa khách nếu không còn đơn), in `Đã hủy đơn của khách <số>.` | **Bẫy 4 (không có đơn hoặc hủy lại đơn đã hủy)**: `Lỗi: Không có đơn <MÃ>`. |
| **4. Thoát** | `choice = "4"` (`str`) | `Đang lưu <n> đơn. Tạm biệt!` và kết thúc chương trình | — |
| **Menu chính sai** | `choice` ngoài `"1"`..`"4"` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (quay lại menu chính, không dừng chương trình). |

## 2. Luồng chương trình

```text
Khởi tạo:
    book ← make_book()    // 3 đơn mẫu DT0001..DT0003 của 2 khách, next = 4

Lặp vô hạn (while True):
    1. Gọi show_menu() để in menu chính 1..4.
    2. Đọc choice ← input("Chọn chức năng (1-4): ").strip()
       (Nếu gặp EOF thì thoát vòng lặp).
    3. Trong khối try:
        - Nếu choice == "1":
            Đọc phone_text, items_text
            order_id ← add_order(book, phone_text, items_text)
                // kiểm tra phone → kiểm tra parse_items (dùng set bắt trùng)
                // chỉ sau khi hợp lệ mới lấy DTxxxx từ book["next"] và ghi vào orders, by_phone
            In "Đã tạo đơn <order_id>."

        - Nếu choice == "2":
            Đọc phone_text
            In "1. Danh sách đơn  2. Thuốc mua nhiều nhất"
            Đọc sub_choice ← input("Chọn: ").strip()
            + Nếu sub_choice == "1":
                order_ids ← orders_of(book, phone_text)
                In "Các đơn: " + nối order_ids bằng ", "
            + Nếu sub_choice == "2":
                (med_code, total_qty) ← top_medicine(book, phone_text)
                In "Mua nhiều nhất: <med_code> (<total_qty>)"
            + Ngược lại:
                In "Lựa chọn không hợp lệ."

        - Nếu choice == "3":
            Đọc order_text
            phone ← cancel_order(book, order_text)
            In "Đã hủy đơn của khách <phone>."

        - Nếu choice == "4":
            In "Đang lưu <len(book['orders'])> đơn. Tạm biệt!"
            Thoát vòng lặp (break)

        - Ngược lại:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."

    4. Khối except ValueError as error:
        In "Lỗi: <error>" và tiếp tục vòng lặp.
```

## 3. Hai dict sau từng thao tác

Khởi đầu từ `make_book()` (3 đơn mẫu `DT0001..DT0003`, `next = 4`) và đi qua các thao tác mẫu (cả màn hình mẫu và kịch bản tạo/hủy tiếp theo):

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| **Ban đầu (`make_book()`)** | `DT0001: ("0912345678", [("PARA",2), ("VITC",1)])`<br>`DT0002: ("0987654321", [("AMOX",1)])`<br>`DT0003: ("0912345678", [("VITC",3)])`<br>*(next = 4)* | `"0912345678": ["DT0001", "DT0003"]`<br>`"0987654321": ["DT0002"]` |
| **1. Tra đơn `0912345678`** (`Các đơn: DT0001, DT0003`) | *(không đổi)* | *(không đổi)* |
| **2. Tra thuốc mua nhiều nhất `0912345678`** (`VITC (4)`) | *(không đổi)* | *(không đổi)* |
| **3. Tạo đơn lỗi lặp** (`0987654321`, `PARA x1, VITC x2, para x3`) | *(không đổi, `next` vẫn là `4`)* | *(không đổi)* |
| **4. Tạo đơn lỗi dạng** (`0987654321`, `AMOX 2`) | *(không đổi, `next` vẫn là `4`)* | *(không đổi)* |
| **5. Tạo đơn hợp lệ** (`0987 654 321`, `AMOX x2`) → `DT0004` | Thêm `DT0004: ("0987654321", [("AMOX",2)])`<br>*(next = 5)* | `"0912345678": ["DT0001", "DT0003"]`<br>`"0987654321": ["DT0002", "DT0004"]` |
| **6. Hủy đơn `dt0001`** | Xóa `DT0001`; còn `DT0002`, `DT0003`, `DT0004` | `"0912345678": ["DT0003"]`<br>`"0987654321": ["DT0002", "DT0004"]` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

**Vì sao phải tạo mã đơn (`DTxxxx` và tăng `book["next"]`) SAU khi kiểm tra xong dữ liệu?**
- Nếu cấp mã đơn và tăng `book["next"]` trước khi kiểm tra số điện thoại hoặc dòng thuốc, mỗi đơn nhập lỗi (thuốc lặp, sai dạng, sai SĐT) sẽ bị ném `ValueError` giữa chừng nhưng `book["next"]` đã bị tăng mất rồi.
- Hệ quả là chuỗi mã đơn bị **nhảy số / khuyết mã** (ví dụ `DT0003` rồi nhảy sang `DT0006` dù `DT0004`, `DT0005` không tồn tại), gây sai lệch kiểm toán hóa đơn thuốc. Kiểm tra toàn bộ đầu vào trước đảm bảo tính nguyên tử: hoặc mọi thứ hợp lệ và ghi trọn vẹn, hoặc từ chối mà sổ không thay đổi gì.

**So sánh Big-O tra đơn theo khách (`orders_of`) với duyệt list toàn bộ đơn:**
Gọi $N$ là tổng số đơn của cả chuỗi nhà thuốc (ví dụ $N = 30{,}000$), $M$ là số đơn trung bình của một khách ($M \ll N$, ví dụ $M = 10$):

| Cách làm | Thời gian 1 lần tra | Thời gian `Q` lần tra (`Q = 3.000`, `N = 30.000`) |
|---|---|---|
| **Bản cũ (duyệt list toàn bộ đơn)** | **$O(N)$** (phải quét qua toàn bộ $N$ đơn để lọc theo SĐT) | **$O(Q \cdot N)$** ($\approx 9 \times 10^7$ phép kiểm tra, rất chậm) |
| **Dùng dict `by_phone` (bảng băm)** | Tra khóa `by_phone.get(phone)` tốn **$O(1)$ trung bình**; sao chép list kết quả tốn **$O(M)$** | **$O(Q \cdot M) = O(N)$** ($\approx 30{,}000$ thao tác — nhanh hơn hàng nghìn lần, chạy cả 30.000 đơn + 3.000 lần tra chỉ mất vài chục mili-giây) |

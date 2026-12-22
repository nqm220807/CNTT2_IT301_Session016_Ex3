"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _parse_phone(phone_text):
    """Chuẩn hóa số điện thoại (bỏ mọi khoảng trắng) và kiểm tra đúng 10 chữ số bắt đầu bằng 0."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not (phone.isascii() and phone.isdigit()):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    items = []
    # Dùng set để phát hiện thuốc lặp trong cùng đơn trong O(1) trung bình
    seen_codes = set()
    for raw_part in text.split(","):
        part = raw_part.strip()
        tokens = part.split()
        if len(tokens) != 2:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        med_code = tokens[0].upper()
        qty_token = tokens[1]
        if (
            not 2 <= len(med_code) <= 8
            or not (med_code.isascii() and med_code.isalnum())
            or len(qty_token) < 2
            or qty_token[0] not in ("x", "X")
        ):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        qty_str = qty_token[1:]
        if not (qty_str.isascii() and qty_str.isdigit()):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        qty = int(qty_str)
        if not 1 <= qty <= 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        if med_code in seen_codes:
            raise ValueError(f"Thuốc lặp trong đơn: {med_code}")
        seen_codes.add(med_code)
        items.append((med_code, qty))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Kiểm tra toàn bộ dữ liệu trước khi cấp mã đơn để đơn lỗi không làm nhảy book["next"]
    phone = _parse_phone(phone_text)
    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = (phone, items)
    # Gom đơn theo số điện thoại bằng setdefault trong O(1) trung bình
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _parse_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return order_ids[:]


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    order_ids = orders_of(book, phone_text)
    # dict giữ thứ tự xuất hiện đầu tiên của từng mã thuốc
    totals = {}
    for order_id in order_ids:
        _, items = book["orders"][order_id]
        for med_code, qty in items:
            totals[med_code] = totals.get(med_code, 0) + qty

    best_code = None
    best_qty = 0
    for med_code, total_qty in totals.items():
        # Dùng > (không >=) để khi bằng nhau vẫn giữ thuốc xuất hiện trước
        if total_qty > best_qty:
            best_code = med_code
            best_qty = total_qty
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")
    phone, _ = book["orders"].pop(order_id)
    customer_orders = book["by_phone"][phone]
    customer_orders.remove(order_id)
    # Xóa khóa rỗng để tra cứu khách sau khi hủy hết đơn báo chưa có đơn
    if not customer_orders:
        del book["by_phone"][phone]
    return phone

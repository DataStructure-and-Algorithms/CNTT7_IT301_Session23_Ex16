"""Đọc phiếu nhập kho trên KiotViet và bảng test cho các dòng phải báo lỗi."""
import sys

MESSAGES = [
    "dòng phải có 3 cột",
    "mã hàng không hợp lệ",
    "số lượng phải là số nguyên",
    "số lượng phải lớn hơn 0",
    "đơn giá phải là số nguyên",
]

ERROR_CASES = [
    # Sai số cột: thiếu đơn giá.
    ("SP01;5", MESSAGES[0]),
    # Sai số cột: thừa cột.
    ("SP01;5;20;x", MESSAGES[0]),
    # Sai mã: thiếu chữ số, hai cột sau hợp lệ.
    ("SP1;5;20", MESSAGES[1]),
    # Sai mã: tiền tố không phải SP, các cột sau hợp lệ.
    ("AB01;5;20", MESSAGES[1]),
    # Sai số lượng: chữ cái, mã và đơn giá hợp lệ.
    ("SP02;ba;10", MESSAGES[2]),
    # Sai số lượng: dấu âm, mã và đơn giá hợp lệ.
    ("SP03;-3;10", MESSAGES[2]),
    # Sai số lượng bằng 0; đơn giá hợp lệ.
    ("SP04;0;15", MESSAGES[3]),
    # Số 0 có thêm số 0 đầu vẫn bằng 0.
    ("SP05;00;15", MESSAGES[3]),
    # Sai đơn giá: chữ cái, mã và số lượng hợp lệ.
    ("SP06;3;x", MESSAGES[4]),
    # Sai đơn giá: có dấu chấm.
    ("SP07;2;20.5", MESSAGES[4]),
]


def parse_line(line):
    """Đọc dòng "mã;số lượng;đơn giá" thành (mã, số lượng, đơn giá); dòng sai thì báo ValueError với lời báo trong MESSAGES."""
    columns = line.split(";")
    if len(columns) != 3:
        raise ValueError(MESSAGES[0])

    code, quantity_text, price_text = (column.strip() for column in columns)
    code = code.upper()
    if not (
        len(code) == 4
        and code.startswith("SP")
        and code[2:].isascii()
        and code[2:].isdigit()
    ):
        raise ValueError(MESSAGES[1])

    if not (quantity_text.isascii() and quantity_text.isdigit()):
        raise ValueError(MESSAGES[2])
    quantity = int(quantity_text)
    if quantity == 0:
        raise ValueError(MESSAGES[3])

    if not (price_text.isascii() and price_text.isdigit()):
        raise ValueError(MESSAGES[4])
    price = int(price_text)
    return code, quantity, price


def read_receipt(lines):
    """Đọc cả phiếu: trả (list dòng hợp lệ đã đọc, list "dòng k: <lời báo lỗi>"); một dòng sai không làm dừng các dòng sau."""
    items = []
    errors = []
    for line_number, line in enumerate(lines, start=1):
        try:
            items.append(parse_line(line))
        except ValueError as error:
            errors.append(f"dòng {line_number}: {error}")
    return items, errors


def check_error_table(cases):
    """List số thứ tự (từ 1) các dòng (line, text) KHÔNG đạt: parse_line không báo ValueError, hoặc lời báo khác text."""
    failures = []
    for index, (line, expected_message) in enumerate(cases, start=1):
        try:
            parse_line(line)
        except ValueError as error:
            if str(error) != expected_message:
                failures.append(index)
        else:
            failures.append(index)
    return failures


def coverage(cases):
    """Từ điển lời báo lỗi → số dòng của bảng chờ lời báo đó, đủ cả năm lời báo của MESSAGES."""
    counts = {message: 0 for message in MESSAGES}
    for _, expected_message in cases:
        if expected_message in counts:
            counts[expected_message] += 1
    return counts


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    receipt = ["SP01;5;20", " sp07 ; 12 ; 0", "SP02;0;15", "SP3;4;10", "SP04;ba;10", "SP05;2", "SP06;3;x"]
    items, errors = read_receipt(receipt)
    print(items)
    for error in errors:
        print(error)
    print("Bảng lỗi của bạn:", len(ERROR_CASES), "dòng, không đạt:", check_error_table(ERROR_CASES))
    print(sorted(coverage(ERROR_CASES).values()))

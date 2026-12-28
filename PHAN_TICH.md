# Phân tích bài 16: đọc phiếu nhập kho

## Input và output

| Hàm | Input | Output / hành vi |
| --- | --- | --- |
| `parse_line` | Một chuỗi `mã;số lượng;đơn giá` | Trả tuple `(mã_viết_hoa, số_lượng_int, đơn_giá_int)`; dữ liệu sai gây đúng `ValueError` đầu tiên theo thứ tự quy định. |
| `read_receipt` | Danh sách các dòng phiếu | Trả `(items, errors)`, giữ các dòng hợp lệ và ghi lỗi theo số dòng 1-based; tiếp tục sau dòng sai. |
| `check_error_table` | Bảng `(dòng, lời báo mong đợi)` | Trả số thứ tự các dòng mà không lỗi hoặc lời báo không khớp chính xác. |
| `coverage` | Bảng lỗi | Trả từ điển đủ năm chuỗi trong `MESSAGES`, đếm số dòng khai báo cho mỗi chuỗi; chuỗi lạ không thuộc độ phủ. |

Trong trường hợp thường, `" sp07 ; 12 ; 0"` thành `("SP07", 12, 0)`. Với bẫy nhiều lỗi `AB1;x;y`, mã sai được báo trước lượng và giá. Số lượng `-3`, `2.5`, rỗng hoặc chữ không hợp lệ; `000` chuyển thành 0 và bị báo số lượng phải lớn hơn 0. Chuỗi rỗng có một cột nên lỗi số cột; giá rỗng nhưng đủ ba cột thì lỗi đơn giá. `read_receipt` không dừng ở một dòng sai. `check_error_table` phải bắt cả lời báo sai và dòng hợp lệ bị khai báo nhầm là lỗi.

## Thuật toán `parse_line`

1. B1: Tách chuỗi theo `;`; nếu không có đúng ba cột, báo `MESSAGES[0]`.
2. B2: Bỏ khoảng trắng hai đầu từng cột, đổi mã sang chữ hoa; mã phải là `SP` và hai chữ số ASCII, nếu không báo `MESSAGES[1]`.
3. B3: Số lượng phải gồm chữ số ASCII; nếu không báo `MESSAGES[2]`.
4. B4: Chuyển số lượng sang `int`; nếu bằng 0 báo `MESSAGES[3]`.
5. B5: Đơn giá phải gồm chữ số ASCII; nếu không báo `MESSAGES[4]`.
6. B6: Chuyển đơn giá sang `int` và trả tuple.

Lưu đồ: `Bắt đầu → đúng 3 cột? → mã hợp lệ? → lượng là chữ số? → lượng > 0? → giá là chữ số? → chuyển số và trả tuple`. Mỗi nhánh sai dừng tại `ValueError` tương ứng. Các điểm kiểm tra phải theo đúng thứ tự trên.

## Thiết kế `ERROR_CASES`

| Dòng | Kiểu sai | Lời báo chờ đợi | Vì sao các kiểm tra trước không báo |
| --- | --- | --- | --- |
| `SP01;5` | Thiếu cột giá | `MESSAGES[0]` | Đây là kiểm tra đầu tiên. |
| `SP01;5;20;x` | Thừa cột | `MESSAGES[0]` | Đây là kiểm tra đầu tiên. |
| `SP1;5;20` | Mã thiếu chữ số | `MESSAGES[1]` | Đủ ba cột nên qua B1. |
| `AB01;5;20` | Mã sai tiền tố | `MESSAGES[1]` | Đủ ba cột nên qua B1. |
| `SP02;ba;10` | Lượng có chữ | `MESSAGES[2]` | Ba cột và mã hợp lệ. |
| `SP03;-3;10` | Lượng có dấu âm | `MESSAGES[2]` | Ba cột và mã hợp lệ. |
| `SP04;0;15` | Lượng bằng 0 | `MESSAGES[3]` | Ba cột, mã đúng, lượng là chữ số. |
| `SP05;00;15` | Lượng biểu diễn 0 có số 0 đầu | `MESSAGES[3]` | Ba cột, mã đúng, lượng là chữ số; `int("00") == 0`. |
| `SP06;3;x` | Giá có chữ | `MESSAGES[4]` | Ba cột, mã hợp lệ, lượng dương. |
| `SP07;2;20.5` | Giá có dấu chấm | `MESSAGES[4]` | Ba cột, mã hợp lệ, lượng dương. |

Ba dòng đại diện cho thứ tự kiểm tra có thể viết bằng pytest như sau:

```python
import pytest
from dong_nhap_kho import MESSAGES, parse_line

@pytest.mark.parametrize("line, expected", [
    ("AB1;x;y", MESSAGES[1]),
    ("SP01;x;y", MESSAGES[2]),
    ("SP01;0;y", MESSAGES[3]),
])
def test_thu_tu_kiem_tra(line, expected):
    with pytest.raises(ValueError, match=expected):
        parse_line(line)
```

Không dùng `pytest.raises(Exception)` vì đó là kiểu quá rộng: lỗi lập trình như `NameError` cũng có thể làm test qua. `ValueError` xác nhận đúng loại lỗi dữ liệu, còn `match` xác nhận đúng lời báo nghiệp vụ.

Một lỗi thứ tự thường gặp là kiểm tra lượng trước mã. Dòng `AB1;x;y` trong bảng bắt được lỗi này: kết quả bắt buộc là lỗi mã (`MESSAGES[1]`), nhưng bản sai sẽ báo số lượng (`MESSAGES[2]`).

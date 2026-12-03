# Phân tích và thiết kế: tách chuỗi tìm kiếm Điện Máy Xanh

## 1. Input / Output

| Chức năng                   | Dữ liệu nhập (kiểu)                             | Kết quả in ra khi hợp lệ                                                               | Thông báo trong các bẫy                                                                                                                                                                                                 |
| ----------------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Tách chuỗi tìm kiếm    | Chọn `"1"`, chuỗi cần tách (chuỗi)           | `Có <n> cách tách. Gợi ý: <các từ khóa cách nhau dấu cách>`                   | `Không tách được: có đoạn chưa có trong từ điển.` khi `n = 0` hoặc không có cách tách; `Lỗi: Chuỗi chỉ được gồm chữ cái a-z không dấu` khi chuỗi rỗng hoặc có ký tự ngoài `a-z` |
| 2. Thêm từ khóa            | Chọn `"2"`, từ khóa mới (chuỗi)              | `Đã thêm <từ>. Từ điển có <số từ> từ.`                                        | `Lỗi: Từ khóa phải gồm 2 đến 20 chữ cái a-z`; `Lỗi: Từ khóa <từ> đã có`                                                                                                                                 |
| 3. Xem từ điển             | Chọn `"3"` (không nhập thêm)                  | Các từ khóa đã sắp xếp tăng dần, cách nhau bởi `", "`                         | —                                                                                                                                                                                                                          |
| 4. Đo bản cũ và bản mới | Chọn `"4"` (không nhập thêm)                  | Dòng tiêu đề `số lần lặp \| bản cũ (ms) \| bản mới (ms)` và các dòng số đo | —                                                                                                                                                                                                                          |
| 5. Thoát                     | Chọn `"5"`                                       | `Đã lưu từ điển. Tạm biệt!` rồi kết thúc chương trình                      | —                                                                                                                                                                                                                          |
| Lựa chọn ngoài 1–5        | Chuỗi bất kỳ (đã bỏ khoảng trắng hai đầu) | —                                                                                         | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`                                                                                                                                                          |

## 2. Phân tích count_slow

Cây lời gọi count_slow("sacduphong", ...):

```
count_slow("sacduphong")
├─ "sacduphong" → count_slow("") = 1                     ({sacduphong})
└─ "sac" → count_slow("duphong")
   ├─ "duphong" → count_slow("") = 1                     ({sac, duphong})
   └─ "du" → count_slow("phong")
      └─ "phong" → count_slow("") = 1                    ({sac, du, phong})
⇒ 3 cách
```

`count_slow` thử mọi từ khóa là tiền tố của chuỗi rồi đệ quy trên phần còn lại. Với chuỗi `"sacduphong"` lặp `k` lần, mỗi khối có 3 cách tách nên số cách là `3^k`; tuy nhiên các đoạn như `"phong"`, `"duphong"` bị tính lại ở nhiều nhánh. Gọi `C(k)` là số lời gọi, có `C(0) = 1` và `C(k) = 3·C(k−1) + 3`, suy ra `C(k) = (5·3^k − 3) / 2`. Thời gian vì thế tăng theo cấp số nhân.

| Số lần lặp k | Số lời gọi bản cũ |
| --------------- | ---------------------- |
| 1               | 6                      |
| 2               | 21                     |
| k               | (5·3^k − 3) / 2      |

## 3. Thiết kế count_fast, best_split và số đo

Phiên bản Python, máy đo: Python 3.12.10 trên Windows 10.

| Số lần lặp | Bản cũ (ms) | Bản mới (ms) |
| ------------- | ------------- | -------------- |
| 6             | 5.26          | 0.24           |
| 8             | 43.88         | 0.28           |
| 10            | 403.56        | 0.61           |

## Nghiên cứu mở rộng

lru_cache: cache_info, maxsize, hashable:

- **`cache_info()`** trả về `CacheInfo(hits, misses, maxsize, currsize)`: `hits` là số lần lấy được kết quả đã nhớ, `misses` là số lần phải tính mới, `maxsize` là giới hạn bộ nhớ đệm, `currsize` là số mục đang được giữ.
- **`maxsize`**: `None` là không giới hạn (bộ đệm lớn dần theo số trạng thái); một số nguyên dương dùng chiến lược LRU, khi đầy sẽ loại mục ít được dùng gần nhất; `maxsize=0` tắt hẳn bộ đệm.
- **`hashable`**: mọi đối số của hàm được cache phải hashable. Nếu truyền `keywords` dạng `list` sẽ báo `TypeError: unhashable type: 'list'`; phải đổi sang `tuple` (hoặc để từ điển nằm ngoài qua closure).

Kết quả nghien_cuu.py:

- Không dùng cache: `k = 1, 2, 3, 4` có số lời gọi lần lượt `6, 21, 66, 201`, khớp công thức `(5·3^k − 3) / 2`.
- Dùng `@lru_cache(maxsize=None)`: với `k = 2`, `CacheInfo(hits=4, misses=7, maxsize=None, currsize=7)`; với `k = 10`, `CacheInfo(hits=20, misses=31, maxsize=None, currsize=31)`; với `k = 30`, `CacheInfo(hits=60, misses=91, maxsize=None, currsize=91)`. Tổng quát `misses = 3k + 1`, `hits = 2k`, nên số lời gọi giảm từ `(5·3^k − 3) / 2` xuống còn `5k + 1`.
- Ảnh hưởng của `maxsize` khi gọi 4 chuỗi `"sacduphong"`, `"duphong"`, `"phong"`, `"khongday"`: `None` cho `CacheInfo(hits=6, misses=6, currsize=6)`; `maxsize=2` cho `CacheInfo(hits=7, misses=9, currsize=2)` vì một số mục bị đẩy ra và phải tính lại; `maxsize=0` cho `CacheInfo(hits=0, misses=16, currsize=0)`, tức không có bộ đệm.
- Tham số không hashable: gọi `lru_cache` với `keywords` là `list` báo `TypeError: unhashable type: 'list'`.
- Nhận xét: `lru_cache` giúp bản đệ quy nhanh hơn nhiều nhưng vẫn đệ quy sâu theo độ dài chuỗi, phải đổi từ điển sang `tuple` và phụ thuộc `maxsize`; `count_fast` điền bảng từ dưới lên nên không đệ quy, không cần đối số hashable và thời gian ổn định.

Nguồn đã đọc:

- Python 3.12 Documentation — `functools.lru_cache`: https://docs.python.org/3/library/functools.html#functools.lru_cache
- Python 3.12 Documentation — Glossary, "hashable": https://docs.python.org/3/glossary.html#term-hashable
- Real Python — "Caching in Python Using the LRU Cache Strategy": https://realpython.com/lru-cache-python/

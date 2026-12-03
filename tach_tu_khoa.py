"""Nghiệp vụ tách chuỗi tìm kiếm viết liền không dấu thành từ khóa, cho ô tìm kiếm của Điện Máy Xanh.

Khách hay gõ liền không dấu, ví dụ "tainghebluetooth". Hệ thống tách chuỗi thành dãy từ khóa có trong từ điển
(từ khóa là chuỗi chữ cái thường a-z). Một "cách tách" là một dãy từ khóa ghép lại đúng bằng chuỗi.
"""
import timeit

SAMPLE_KEYWORDS = ["tai", "nghe", "tainghe", "blue", "tooth", "bluetooth", "sac", "du", "phong", "duphong",
                   "sacduphong", "khong", "day", "khongday", "loa", "may", "tinh", "maytinh"]


def make_keywords():
    """Có sẵn. Trả về bản sao từ điển mẫu."""
    return SAMPLE_KEYWORDS[:]


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng, đổi chữ thường; chuỗi rỗng hoặc có ký tự ngoài a-z báo ValueError."""
    text = "".join(text.split()).lower()
    if not text or not all("a" <= ch <= "z" for ch in text):
        raise ValueError("Chuỗi chỉ được gồm chữ cái a-z không dấu")
    return text


def count_slow(text, keywords):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Số cách tách text thành dãy từ khóa trong keywords."""
    if text == "":
        return 1
    total = 0
    for word in keywords:
        if text.startswith(word):
            total += count_slow(text[len(word):], keywords)
    return total


def count_fast(text, keywords):
    """Cùng kết quả với bản đệ quy; chuỗi 300 ký tự trong 1 giây. Không làm đổi keywords."""
    s = normalize(text)
    n = len(s)
    # dp[i] = số cách tách đoạn s[i:] thành dãy từ khóa
    dp = [0] * (n + 1)
    dp[n] = 1  # chuỗi rỗng ở cuối có đúng 1 cách tách

    for i in range(n - 1, -1, -1):
        ways = 0
        for word in keywords:
            # Bỏ qua từ rỗng và từ không khớp ngay tại vị trí i
            if word and s.startswith(word, i):
                ways += dp[i + len(word)]
        dp[i] = ways

    return dp[0]


def best_split(text, keywords):
    """Cách tách ít từ khóa nhất (list từ khóa); nhiều cách cùng số từ thì lấy cách nhỏ nhất khi so sánh hai list
    (so từng từ theo thứ tự chữ cái); không tách được trả None. Chuỗi 300 ký tự trong 1 giây."""
    s = normalize(text)
    n = len(s)
    # best[i] = cách tách ít từ nhất cho s[i:], hoặc None nếu không tách được
    best = [None] * (n + 1)
    best[n] = []

    for i in range(n - 1, -1, -1):
        for word in keywords:
            if not word or not s.startswith(word, i):
                continue
            nxt = i + len(word)
            if best[nxt] is None:
                continue
            candidate = [word] + best[nxt]
            if best[i] is None:
                best[i] = candidate
            elif len(candidate) < len(best[i]):
                best[i] = candidate
            elif len(candidate) == len(best[i]) and candidate < best[i]:
                best[i] = candidate

    return best[0]


def add_keyword(keywords, text):
    """Thêm từ khóa (chữ thường a-z, 2 đến 20 ký tự, chưa có) vào cuối từ điển, trả về từ khóa. Lỗi (từ điển giữ nguyên):
    "Từ khóa phải gồm 2 đến 20 chữ cái a-z", "Từ khóa <từ> đã có"."""
    word = text.strip().lower()
    if not (2 <= len(word) <= 20) or not all("a" <= ch <= "z" for ch in word):
        raise ValueError("Từ khóa phải gồm 2 đến 20 chữ cái a-z")
    if word in keywords:
        raise ValueError(f"Từ khóa {word} đã có")
    keywords.append(word)
    return word


def benchmark(repeats, number=1):
    """Với từng k trong repeats, chuỗi là "sacduphong" lặp k lần, từ điển mẫu: đo bằng timeit một lần count_slow và count_fast (ms).
    Trả về list bộ (k, ms bản cũ, ms bản mới)."""
    keywords = make_keywords()
    rows = []
    for k in repeats:
        text = "sacduphong" * k
        old_ms = timeit.timeit(lambda: count_slow(text, keywords), number=number) * 1000
        new_ms = timeit.timeit(lambda: count_fast(text, keywords), number=number) * 1000
        rows.append((k, old_ms, new_ms))
    return rows


def load_keywords(path):
    """Đọc từ điển từ tệp (mỗi dòng một từ); tệp chưa có hoặc rỗng thì trả về từ điển mẫu."""
    try:
        with open(path, encoding="utf-8") as file:
            words = [line.strip().lower() for line in file if line.strip()]
    except FileNotFoundError:
        return make_keywords()
    return words if words else make_keywords()


def save_keywords(path, keywords):
    """Ghi từ điển ra tệp, mỗi dòng một từ khóa."""
    with open(path, "w", encoding="utf-8") as file:
        for word in keywords:
            file.write(word + "\n")

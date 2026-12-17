# AGENTS.md — repo hi-content-review

Repo dựng trang review content Hyper Inkers (GitHub Pages) để gửi KH duyệt. Người dùng là team content, không phải dev.
Trả lời người dùng bằng tiếng Việt, câu ngắn, nói thao tác và kết quả họ thấy.

## Việc thường gặp: "đưa bài này lên trang review"

1. Đọc `PROMPT-AI.md`. Đó là luật định dạng content.md, theo đúng luật đó.
2. Chuyển bài người dùng đưa (file .md tải từ Google Doc, hoặc chữ dán vào) thành `<slug>/content.md`.
   - **Không đổi chữ của bài.** Chỉ đổi định dạng.
   - Slug: chữ thường, gạch ngang, theo URL bài nếu có. Hỏi người dùng nếu không rõ.
   - Ảnh chưa có ID hay link hyperinkers.com: để `<!-- ẢNH: … -->`, rồi báo người dùng.
3. Dựng thử: `python3 tools/build.py <slug>`. Gặp `⛔ dòng N: …` thì sửa content.md, chạy lại tới khi ra `✓`.
4. Cho người dùng xem: mở `<slug>/index.html` trong trình duyệt (cần server tĩnh vì đường dẫn `../assets/`): `python3 -m http.server 8000` rồi mở `http://localhost:8000/<slug>/`.
5. Người dùng đồng ý thì commit `<slug>/content.md` + `<slug>/index.html` + `<slug>/media.json` + `index.html`, rồi push.
   GitHub Action cũng tự dựng lại khi push.
6. Báo link: `https://longdz1204.github.io/hi-content-review/<slug>/` (Pages cập nhật sau ~1–2 phút).

## Sửa bài đã có (KH góp ý)

Sửa đúng câu được yêu cầu trong `<slug>/content.md`, không động chỗ khác. Dựng lại, kiểm `✓`, rồi push.

## Không được

- Sửa tay `*/index.html`: máy sinh, lần dựng sau ghi đè.
- Sửa `assets/`, `_template/`, `tools/`, `.github/`: thuộc người giữ repo (B.Long). Thấy sai style thì báo, không tự sửa.
- Viết lại, thêm hay bớt nội dung bài, đổi số liệu.
- Bỏ `noindex`, thêm mã tracking.
- Chạy `tools/sync_from_live.py` khi người dùng không yêu cầu (lệnh này đổi style mọi bài).

## Tham khảo

- Cú pháp + ví dụ: `PROMPT-AI.md`, bài mẫu `tattoo-pain-chart/content.md`.
- Hướng dẫn cho người: `HUONG-DAN.md`. Kỹ thuật: `README.md`.

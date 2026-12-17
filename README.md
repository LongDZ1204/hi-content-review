# hi-content-review

Trang review content Hyper Inkers gửi KH duyệt (GitHub Pages).
Link gốc: https://longdz1204.github.io/hi-content-review/

Repo này chỉ chứa bản review. Demo giao diện site nằm ở repo `demo-hyper-home`.

## Thêm 1 bài

1. Tạo thư mục `<slug>/` (kebab-case, trùng slug bài trên site).
2. Chép `index.html` của bài + thư mục `assets/` vào đó. Mọi đường dẫn phải tương đối, vì mỗi bài tự đứng được.
3. Trong `<head>` của bài phải có:
   - `<meta name="robots" content="noindex, nofollow">`
   - `<link rel="canonical">` trỏ về URL bài trên hyperinkers.com (nếu bài đã live).
   - Không có mã tracking (GA, GTM, Clarity).
4. Thêm 1 dòng `<li>` vào `index.html` ở gốc, bài mới nhất để trên cùng.
5. Commit + push. Pages cập nhật sau ~1 phút.

Gửi KH link bài: `https://longdz1204.github.io/hi-content-review/<slug>/`

## Hướng dẫn cho team content (tự dựng bài mới)

Cách nhanh nhất là lấy bài có sẵn làm khuôn, vì nó đã có đủ style, font, icon của web.

1. Nhận lời mời repo (email GitHub), rồi clone:
   ```bash
   git clone https://github.com/LongDZ1204/hi-content-review.git
   ```
2. Chép thư mục `tattoo-pain-chart/` thành `<slug-bai-moi>/`.
3. Trong `<slug-bai-moi>/index.html`, chỉ sửa 3 chỗ:
   - **`<head>`**: `<title>`, `<meta name="description">`, `<link rel="canonical">` (URL bài trên hyperinkers.com). **Giữ nguyên** dòng `<meta name="robots" content="noindex, nofollow">`.
   - **Đầu bài**: breadcrumb (`<nav aria-label="Breadcrumb">`), H1 (`<h1 id="article-title">`), ngày "Updated".
   - **Thân bài**: mọi thứ nằm giữa `<div class="article-content">` và `<footer class="post-footer">`. Thay bằng nội dung bài mới.
4. Thân bài dùng đúng các khối của web. Chép mẫu từ bài pain chart rồi đổi chữ:
   - H2 phải có `id` (ví dụ `<h2 id="How_Long_Does_It_Last">`). Mục lục bên phải tự sinh từ các H2 này.
   - Hộp tip: `<aside class="hi-note hi-note--tip">` · hộp cảnh báo: `<aside class="hi-note hi-note--caution">`.
   - Dòng đọc thêm: `<p class="hi-readmore"><b>Read more:</b> <a href="...">...</a></p>`.
   - Toggle / FAQ: `<details class="hi-toggle">`.
   - Ảnh: dùng link ảnh đã upload trên hyperinkers.com (`https://hyperinkers.com/wp-content/uploads/...`).
5. Bài không có bản đồ đau thì xoá 2 dòng nạp `hi-pain-map.css` và `hi-pain-map.js`.
6. Mở `index.html` của bài bằng trình duyệt để xem trước. Không sửa file trong `assets/`: đó là style của web.
7. Thêm 1 dòng `<li>` vào `index.html` ở gốc repo, rồi commit + push:
   ```bash
   git add -A && git commit -m "review: <slug-bai-moi>" && git push
   ```
8. Chờ ~1 phút rồi gửi KH link `https://longdz1204.github.io/hi-content-review/<slug-bai-moi>/`. Lần đầu mở trang, bấm Ctrl+Shift+R để bỏ cache.

**Không được:** gắn mã tracking, bỏ dòng noindex, sửa file trong `assets/`, sửa bài của người khác khi chưa hỏi.

## Bài đã có

| Slug | Bài live | Ngày bản review |
|---|---|---|
| `tattoo-pain-chart` | https://hyperinkers.com/blog/tattoo/first-time/pain-chart | 17/12/2026 |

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

## Bài đã có

| Slug | Bài live | Ngày bản review |
|---|---|---|
| `tattoo-pain-chart` | https://hyperinkers.com/blog/tattoo/first-time/pain-chart | 17/12/2026 |

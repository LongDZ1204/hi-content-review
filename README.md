# hi-content-review

Trang review content Hyper Inkers gửi KH duyệt (GitHub Pages).
Mục lục: https://longdz1204.github.io/hi-content-review/

> **Team content: đọc [HUONG-DAN.md](HUONG-DAN.md)** — làm bằng AI + trang web GitHub, không cần code. Prompt cho AI: [PROMPT-AI.md](PROMPT-AI.md).

Mỗi bài là 1 thư mục `<slug>/`. Bạn chỉ viết **`<slug>/content.md`**. Trang `index.html` do máy dựng, đúng style web thật.
Demo giao diện site nằm ở repo khác (`demo-hyper-home`), không đặt bài review ở đó.

## Đưa 1 bài lên (team content)

1. Nhận lời mời repo (email GitHub), rồi clone 1 lần:
   ```bash
   git clone https://github.com/LongDZ1204/hi-content-review.git
   ```
2. Tạo thư mục `<slug>/`. Slug viết thường, gạch ngang, trùng slug bài trên site. Ví dụ `tattoo-aftercare`.
3. Chép `tattoo-pain-chart/content.md` vào thư mục mới làm mẫu. Sửa khối thông tin, rồi dán thân bài (cú pháp ở mục dưới).
4. Push:
   ```bash
   git add -A && git commit -m "review: <slug>" && git push
   ```
5. GitHub tự dựng trang trong ~1 phút (tab **Actions** của repo, dấu ✓ xanh). Sau đó thêm ~1 phút để Pages cập nhật.
6. Gửi KH link `https://longdz1204.github.io/hi-content-review/<slug>/`. Bài tự hiện trong trang mục lục.

**Dấu ✗ đỏ ở tab Actions** = content.md sai cú pháp. Mở job, xem bước **Build**: máy ghi rõ dòng nào sai và sai gì. Sửa rồi push lại.

Muốn xem trước trên máy (cần Python 3): `python3 tools/build.py <slug>`, rồi mở `<slug>/index.html` bằng trình duyệt.

## Cú pháp content.md

### Khối thông tin (đầu file, giữa 2 dòng `---`)

```
---
title: Tiêu đề SEO (thẻ title)
description: Meta description
h1: Tiêu đề H1 hiện trên trang
updated: 2026-12-17
canonical: https://hyperinkers.com/blog/... (bỏ trống nếu bài chưa live)
breadcrumb: Tattoo | https://hyperinkers.com/blog/tattoo > First Tattoo | https://hyperinkers.com/blog/tattoo/first-time
crumb: Tên ngắn ở cuối breadcrumb (bỏ trống = dùng H1)
written_by: Hyper Inkers Team
reviewed_by: Minh
hero: ID ảnh hoặc link ảnh trên hyperinkers.com (ảnh đầu bài)
type: Blog
---
```

Bắt buộc: `title`, `description`, `h1`, `updated` (dạng YYYY-MM-DD). Breadcrumb tự có Home > Blog ở đầu.

### Thân bài: viết như bản sẽ đăng WordPress

| Viết | Ra |
|---|---|
| `## Tiêu đề` · `### …` · `#### …` | H2/H3/H4. Mục lục tự sinh từ H2/H3 |
| `**chữ đậm**` · `*nghiêng*` · `[chữ](link)` | đậm · nghiêng · link (in đậm như web) |
| `- mục` · `1. mục` | list chấm · list số |
| bảng Markdown `\| A \| B \|` | bảng của web, tự thành thẻ trên mobile |
| `![alt](ID hoặc link ảnh)` + dòng sau `*chú thích*` | ảnh có caption |
| `[gallery ids="123,456,789" columns="3"]` + dòng sau `*chú thích*` | gallery trượt |
| `[hi_note type="tip\|note\|caution" title="Artist Tip:"]…[/hi_note]` | hộp tip / note / cảnh báo |
| `[hi_toggle title="…" meta="9/10" heading="h3\|h4"]…[/hi_toggle]` | mục gập (FAQ dùng `heading="h3"`, không meta) |
| `[hi_list style="check\|cross\|steps"]<ul>…</ul>[/hi_list]` | list icon tick / x / số tròn |
| `[hi_video url="link YouTube" poster="ID ảnh" label="tên video"]` | video bấm mới phát |
| `[hi_pain_map]` | bản đồ đau (chỉ bài pain chart) |
| `<p class="hi-readmore"><b>Read more:</b> <a href="…">…</a></p>` | dòng Read more |
| `<!-- ghi chú -->` | bị gỡ, không hiện trên trang |

Ảnh phải có sẵn trong thư viện media của hyperinkers.com: dùng ID ảnh, hoặc link `https://hyperinkers.com/wp-content/uploads/...`.
Máy tự lấy alt, kích thước, các cỡ ảnh, rồi lưu vào `<slug>/media.json`.

Chưa hỗ trợ: `[hi_team]` (cần hồ sơ nghệ sĩ trên web). Gặp mã lạ, máy dừng và báo dòng.

## Không được

- Sửa tay `<slug>/index.html`: lần dựng sau sẽ ghi đè.
- Sửa file trong `assets/`, `_template/`, `tools/`. Báo B.Long nếu thấy sai style.
- Sửa bài của người khác khi chưa hỏi.

## Dành cho người giữ repo

| Việc | Lệnh |
|---|---|
| Web đổi theme (CSS/JS mới) → kéo style mới + dựng lại mọi bài | `python3 tools/sync_from_live.py && python3 tools/build.py --all` |
| Dựng lại tất cả | `python3 tools/build.py --all` |

- `sync_from_live.py` tải 1 bài live (mặc định pain chart), chép CSS/JS/font/icon về `assets/` với tên cố định, gỡ tracking + form gửi thật + schema, rồi sinh `_template/page.html`. Lý do chép JS về: link JS trên web có hash, đổi mỗi lần theme cập nhật.
- HTML từng khối trong `build.py` chép theo code theme (`inc/post-shortcodes.php`, `blog.php`, `content-tables.php`). Kiểm 17/12/2026: bài pain chart dựng từ content.md khớp live 100% phần `<main>` (2.691 thẻ + đoạn chữ, bỏ qua srcset và `?ver=`).
- Mọi trang có `noindex, nofollow`, không tracking, form bị chặn gửi.

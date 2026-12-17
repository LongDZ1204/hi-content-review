# Hướng dẫn đưa bài lên trang review (cho team content)

Bạn **không cần biết code**, không cần cài gì. Chỉ cần: Google Doc của bài, ChatGPT hoặc Claude, và trình duyệt.

Kết quả: 1 link dạng `https://longdz1204.github.io/hi-content-review/ten-bai/` trông giống hệt bài trên hyperinkers.com, để gửi KH duyệt.

Ví dụ đã làm: https://longdz1204.github.io/hi-content-review/tattoo-pain-chart/

---

## Lần đầu: nhận quyền (1 lần)

1. Mở email GitHub mời vào repo **hi-content-review** → bấm **View invitation** → **Accept invitation**.
2. Thấy trang repo có nút xanh **Code** là xong.

---

## Đưa 1 bài mới lên (~10 phút)

### Bước 1. Tải bài từ Google Doc

Trong Google Doc của bài: **File → Download → Markdown (.md)**. Máy tải về 1 file `.md`.

### Bước 2. Nhờ AI định dạng

1. Mở [PROMPT-AI.md](PROMPT-AI.md) trong repo này. Copy hết đoạn từ `BẮT ĐẦU PROMPT` tới `HẾT PROMPT`.
2. Mở ChatGPT hoặc Claude, chat mới. Dán prompt, đính kèm file `.md` vừa tải, rồi gửi.
3. AI trả về:
   - 1 khung code bắt đầu bằng `---`. Đó là nội dung file, gọi là **content.md**.
   - Mục **CẦN HỎI**: chỗ AI chưa chắc, ảnh còn thiếu.
   - 1 **tên thư mục** gợi ý, ví dụ `tattoo-aftercare`.
4. Đọc mục CẦN HỎI. Trả lời AI nếu cần (ví dụ: "ảnh 2 có ID 14567"). AI sẽ gửi lại bản đã sửa.

> **Ảnh:** máy chỉ hiện được ảnh **đã upload lên thư viện Media của hyperinkers.com**. Cần ID ảnh (số trong link khi mở ảnh ở wp-admin, ví dụ `post.php?post=14567` → ID `14567`) hoặc link ảnh `https://hyperinkers.com/wp-content/uploads/...`.
> Ảnh chưa upload: AI để 1 dòng ghi chú, trang review sẽ thiếu ảnh đó nhưng vẫn dựng được.

### Bước 3. Đưa file lên GitHub

1. Vào https://github.com/LongDZ1204/hi-content-review
2. Bấm nút **Add file** (phía trên danh sách file) → **Create new file**.
3. Ô tên file: gõ `tên-thư-mục/content.md`, ví dụ `tattoo-aftercare/content.md`. Gõ dấu `/` là GitHub tự tạo thư mục.
4. Ô nội dung lớn bên dưới: dán toàn bộ content.md AI vừa trả (bấm nút copy ở góc khung code của AI).
5. Bấm nút xanh **Commit changes...** (góc phải) → bấm **Commit changes** lần nữa trong hộp thoại.

### Bước 4. Chờ máy dựng trang (~1–2 phút)

1. Bấm tab **Actions** (thanh trên cùng của repo).
2. Dòng trên cùng có chấm **vàng** = đang dựng. Đợi nó thành:
   - **✓ xanh** → xong. Sang Bước 5.
   - **✗ đỏ** → bài có lỗi định dạng. Xem mục "Gặp lỗi đỏ" bên dưới.

### Bước 5. Lấy link gửi KH

Link = `https://longdz1204.github.io/hi-content-review/` + tên thư mục + `/`
Ví dụ: `https://longdz1204.github.io/hi-content-review/tattoo-aftercare/`

- Đợi thêm ~1 phút sau dấu ✓. Mở link, bấm **Ctrl+Shift+R** (Mac: **Cmd+Shift+R**) để thấy bản mới nhất.
- Bài cũng tự hiện ở trang mục lục: https://longdz1204.github.io/hi-content-review/

---

## Gặp lỗi đỏ ✗

1. Ở tab **Actions**, bấm vào dòng có ✗ → bấm ô **build** → bấm mở bước **Build**.
2. Tìm dòng bắt đầu bằng **⛔**, ví dụ: `⛔ tattoo-aftercare: dòng 48: [hi_note] không có [/hi_note] đóng`.
3. Copy dòng đó, dán vào **đúng cuộc chat AI lúc nãy**. AI sẽ trả lại content.md đã sửa.
4. Sửa file trên GitHub (mục dưới), dán bản mới, Commit. Máy tự dựng lại.

---

## Sửa bài đã đưa lên (KH góp ý, sửa câu chữ)

1. Trên GitHub, bấm vào thư mục bài → bấm file **content.md**.
2. Bấm biểu tượng **bút chì** (góc phải, "Edit this file").
3. Sửa trực tiếp chữ, hoặc xoá hết rồi dán bản mới từ AI.
4. Bấm **Commit changes...** → **Commit changes**. Đợi ✓ ở tab Actions như Bước 4. Link giữ nguyên.

**Chỉ sửa `content.md`.** File `index.html` bên cạnh do máy tạo, sửa tay sẽ bị ghi đè.

---

## Dùng Claude Code / Codex (nếu bạn quen)

Mở repo bằng Claude Code hoặc Codex, rồi nói: *"Đưa bài này lên trang review"* và đính kèm file `.md` từ Google Doc.
AI đọc file `AGENTS.md` trong repo nên tự biết cách làm, tự kiểm lỗi rồi mới push.

---

## Được và không được

| Được | Không được |
|---|---|
| Tạo thư mục bài mới, sửa `content.md` của bài mình | Sửa `index.html`, file trong `assets/`, `_template/`, `tools/` |
| Gửi link review cho KH | Sửa bài của người khác khi chưa hỏi |
| Hỏi lại AI khi gặp lỗi | Nhờ AI "viết lại cho hay hơn": AI chỉ được đổi định dạng, không đổi chữ |

Kẹt quá 15 phút → nhắn B.Long kèm link bài và dòng lỗi ⛔.

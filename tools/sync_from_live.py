#!/usr/bin/env python3
"""Kéo style mới nhất của hyperinkers.com về repo review, rồi sinh khuôn trang.

    python3 tools/sync_from_live.py [URL bài blog live]

Mặc định lấy bài tattoo pain chart (bài có đủ mọi khối: toggle, note, list, bảng, gallery, video, pain map).
Chạy lại khi theme trên web đổi (CSS/JS mới), rồi chạy `python3 tools/build.py --all` để dựng lại mọi bài.

Việc làm:
1. Tải HTML bài live.
2. Tải CSS trang (ccss), CSS pain map, font, sprite icon, hình pain map, JS của theme về assets/ (tên cố định).
   Lý do chép về: JS trên web có tên hash (LiteSpeed), đổi mỗi lần theme cập nhật → link cũ chết, bản review hỏng.
3. Gỡ tracking (GA4, Ads, Clarity), form gửi thật (CF7), schema, link wp-json.
4. Thay phần riêng của bài bằng ô {{...}} → _template/page.html. Phần dùng chung (header, footer, sidebar) giữ nguyên.

Mỗi chỗ thay phải khớp đúng 1 lần, không thì DỪNG (web đổi cấu trúc → sửa script, không đoán).
"""
import json, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
TPL = ROOT / '_template'
DEFAULT = 'https://hyperinkers.com/blog/tattoo/first-time/pain-chart'
THEME = 'https://hyperinkers.com/wp-content/themes/hyperinkers/assets/'
UA = {'User-Agent': 'Mozilla/5.0 (review-sync)'}
# JS theme giữ lại (id script trên web → tên file). Tracking + form gửi thật thì gỡ.
KEEP_JS = ['chrome', 'components', 'ds', 'wp', 'page-blog-detail', 'booking-form', 'promo-modal', 'pain-map']
DROP_SCRIPT_IDS = ['hi-track-cfg', 'hi-gtag-cfg', 'hi-gtag-load', 'hi-clarity', 'hi-core-tracking-js',
                   'hi-core-forms-js-before', 'hi-core-forms-js']


def get(url, binary=False):
    # curl thay urllib: Python trên macOS hay thiếu chứng chỉ SSL; runner GitHub có sẵn curl
    r = subprocess.run(['curl', '-sfL', '--max-time', '60', '-A', UA['User-Agent'], url], capture_output=True)
    if r.returncode != 0:
        sys.exit(f'⛔ tải lỗi ({r.returncode}): {url}')
    return r.stdout if binary else r.stdout.decode('utf-8')


def save(rel, data):
    p = ASSETS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode('utf-8'))
    return rel


def sub1(pat, rep, s, label, flags=re.S):
    out, n = re.subn(pat, rep, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f'⛔ [{label}] không khớp đúng 1 lần ({n}). Web đổi cấu trúc? Pattern: {pat[:90]}')
    return out


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    h = get(f'{url}?a={int(time.time())}')   # ?a= bỏ cache, không dùng utm (hỏng cache web)
    files = []

    # --- 2a. CSS trang + font trong CSS
    for sid, name in [('hi-ccss-css', 'hi-ccss.css'), ('hi-full-css', 'hi-full.css'), ('hi-pain-map-css-css', 'hi-pain-map.css')]:
        m = re.search(r'<link\b[^>]*\bid=["\']' + sid + r'["\'][^>]*>', h)
        if not m:
            sys.exit(f'⛔ thiếu CSS {sid}')
        href = re.search(r'href=["\']([^"\']+)["\']', m.group(0)).group(1)
        css = get(href)
        for f in sorted(set(re.findall(r'url\("?\.\./(fonts/[^")?#]+)', css))):
            files.append(save(f, get(THEME + f, True)))
        files.append(save('css/' + name, css))
        h = h.replace(m.group(0), f'<link rel="stylesheet" id="{sid}" href="{{{{ROOT}}}}assets/css/{name}?v={{{{V}}}}" media="all">')
    # preload font: trỏ file local
    h = h.replace(THEME + 'fonts/', '{{ROOT}}assets/fonts/')

    # --- 2b. sprite icon + hình pain map
    icons = sorted(set(re.findall(re.escape(THEME) + r'_foundation/hi-icons\.svg\?ver=[0-9.]+', h)))
    if not icons:
        sys.exit('⛔ không thấy sprite hi-icons.svg')
    files.append(save('_foundation/hi-icons.svg', get(icons[0], True)))
    h = re.sub(re.escape(THEME) + r'_foundation/hi-icons\.svg\?ver=[0-9.]+', '{{ROOT}}assets/_foundation/hi-icons.svg?v={{V}}', h)
    files.append(save('svg/pain-map-body.svg', get(THEME + 'svg/pain-map-body.svg', True)))

    # --- 2c. JS theme
    for name in KEEP_JS:
        m = re.search(r'<script\b[^>]*\bid="hi-' + name + r'-js-js"[^>]*\bsrc="([^"]+)"[^>]*></script>', h)
        if not m:
            sys.exit(f'⛔ thiếu JS hi-{name}')
        files.append(save(f'js/site/hi-{name}.js', get(m.group(1), True)))
        h = h.replace(m.group(0), f'<script defer id="hi-{name}-js-js" src="{{{{ROOT}}}}assets/js/site/hi-{name}.js?v={{{{V}}}}"></script>')

    # --- 3. gỡ tracking, form, schema, link máy
    for sid in DROP_SCRIPT_IDS:
        h = re.sub(r'<script\b[^>]*\bid="' + sid + r'"[^>]*>.*?</script>\s*', '', h, flags=re.S)
    left = re.findall(r'googletagmanager|clarity\.ms|gtag\(|contact-form-7', h)
    if left:
        sys.exit(f'⛔ còn tracking/form: {sorted(set(left))}')
    h = re.sub(r'<script type="application/ld\+json".*?</script>\s*', '', h, flags=re.S)
    h = re.sub(r'<script type="speculationrules">.*?</script>\s*', '', h, flags=re.S)
    h = re.sub(r'<link rel=["\'](?:alternate|shortlink|EditURI|https://api\.w\.org/)["\'][^>]*>\s*', '', h)
    h = re.sub(r'<meta name="robots"[^>]*>', '', h)
    h = sub1(r'(<meta charset=[^>]*>)', r'\1\n<meta name="robots" content="noindex, nofollow">', h, 'robots')

    # --- 4. ô riêng của bài
    h = sub1(r'<title>.*?</title>', '<title>{{TITLE}}</title>', h, 'title')
    h = sub1(r'<meta name="description" content="[^"]*"\s*/?>', '<meta name="description" content="{{DESCRIPTION}}">', h, 'description')
    h = sub1(r'<link rel="canonical" href="[^"]*"\s*/?>', '{{CANONICAL_TAG}}', h, 'canonical')
    h = sub1(r'<meta property="og:title" content="[^"]*"\s*/?>', '<meta property="og:title" content="{{TITLE}}">', h, 'og:title')
    h = sub1(r'<meta property="og:description" content="[^"]*"\s*/?>', '<meta property="og:description" content="{{DESCRIPTION}}">', h, 'og:desc')
    h = sub1(r'<meta property="og:url" content="[^"]*"\s*/?>', '<meta property="og:url" content="{{CANONICAL}}">', h, 'og:url')
    h = re.sub(r'<meta property="(?:og:image(?::\w+)?|article:[\w:]+)" content="[^"]*"\s*/?>\s*', '', h)
    h = re.sub(r'<meta name="twitter:(?:label|data)\d" content="[^"]*"\s*/?>\s*', '', h)
    # pain map: <head> (preload, CSS giữ chỗ, class html) + CSS + JS chỉ in khi bài có [hi_pain_map]
    pm = []
    for pat in [r'<link rel="preload" href="[^"]*pain-map-body\.svg[^"]*"[^>]*>\s*', r'<style id="hi-pmap-pre">.*?</style>\s*',
                r'<script[^>]*id="hi-pmap-pre-js"[^>]*>.*?</script>\s*', r'<link rel="stylesheet" id="hi-pain-map-css-css"[^>]*>\s*']:
        m = re.search(pat, h, re.S)
        if not m:
            sys.exit(f'⛔ thiếu khối pain map head: {pat[:50]}')
        pm.append(m.group(0).strip())
        h = h.replace(m.group(0), '', 1)
    h = sub1(r'</head>', '{{PMAP_HEAD}}\n</head>', h, 'head')
    m = re.search(r'<script defer id="hi-pain-map-js-js"[^>]*></script>', h)
    pm_js = m.group(0)
    h = h.replace(pm_js, '{{PMAP_JS}}')
    pm_head = '\n'.join(pm).replace(THEME + 'svg/pain-map-body.svg', '{{ROOT}}assets/svg/pain-map-body.svg')
    pm_head = re.sub(r'(pain-map-body\.svg)\?ver=\d+', r'\1?v={{V}}', pm_head)

    h = sub1(r'<nav class="crumb" aria-label="Breadcrumb">.*?</nav>', '{{BREADCRUMB}}', h, 'breadcrumb')
    h = sub1(r'<h1 id="article-title" class="article-title">.*?</h1>', '<h1 id="article-title" class="article-title">{{H1}}</h1>', h, 'h1')
    h = sub1(r'<p class="article-meta">.*?</p>', '{{META}}', h, 'meta')
    h = sub1(r'<figure class="detail-hero-media">.*?</figure>', '{{HERO}}', h, 'hero')
    # thân bài: lấy khung mục lục mobile (theme chèn trước H2 đầu) làm mẫu rồi thay cả thân
    m = re.search(r'<div class="article-content">(.*?)</div><footer class="post-footer">', h, re.S)
    if not m:
        sys.exit('⛔ không thấy article-content')
    tm = re.search(r'<details class="toc">.*?</details>', m.group(1), re.S)
    if not tm:
        sys.exit('⛔ không thấy mục lục mobile')
    toc_mobile = tm.group(0)
    h = h.replace(m.group(0), '<div class="article-content">{{CONTENT}}</div><footer class="post-footer">', 1)
    h = sub1(r'<nav class="toc-side" aria-label="[^"]*">.*?</nav>', '{{TOC_SIDE}}', h, 'toc-side')
    # nút share: URL + tiêu đề bài (đã mã hoá) → ô
    mm = re.search(r'sharer\.php\?u=([^"&]+)', h)
    enc_url = mm.group(1)
    mt = re.search(r'twitter\.com/intent/tweet\?url=[^"&]+&#038;text=([^"&]+)', h)
    enc_title = mt.group(1)
    h = h.replace(enc_url, '{{ENC_URL}}').replace(enc_title, '{{ENC_TITLE}}')
    h = re.sub(r'(pinterest\.com/pin/create/button/\?url=\{\{ENC_URL\}\}&#038;media=)[^"&]+', r'\1{{ENC_IMG}}', h)
    h = re.sub(r'postid-\d+', 'postid-0', h)

    leftover = re.findall(r'https://hyperinkers\.com/wp-content/(?:litespeed|themes/hyperinkers/assets/(?:css|ccss|js))[^"\')\s]*', h)
    if leftover:
        sys.exit(f'⛔ còn CSS/JS trỏ web: {leftover[:3]}')

    TPL.mkdir(exist_ok=True)
    (TPL / 'page.html').write_text(h, encoding='utf-8')
    parts = {
        'source': url,
        'synced': time.strftime('%Y-%m-%d %H:%M'),
        'pmap_head': pm_head,
        'pmap_js': pm_js,
        'toc_mobile': toc_mobile.replace(THEME + '_foundation/hi-icons.svg', '{{ROOT}}assets/_foundation/hi-icons.svg'),
    }
    parts['toc_mobile'] = re.sub(r'hi-icons\.svg\?ver=[0-9.]+', 'hi-icons.svg?v={{V}}', parts['toc_mobile'])
    (TPL / 'parts.json').write_text(json.dumps(parts, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'OK khuôn {TPL / "page.html"} ({len(h)} ký tự) · {len(set(files))} file assets · nguồn {url}')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Dựng trang review từ Markdown, đúng HTML theme hyperinkers.com sinh ra.

    python3 tools/build.py <slug>      # dựng 1 bài: <slug>/content.md → <slug>/index.html
    python3 tools/build.py --all       # dựng mọi bài có content.md + trang mục lục

content.md = khối thông tin (giữa 2 dòng ---) + thân bài Markdown, viết như bản sẽ đăng WordPress:
shortcode [hi_note] [hi_toggle] [hi_list] [hi_video] [hi_pain_map] [hi_size_finder] [hi_reviews ids=…] [gallery ids=… hi_layout=…], HTML có class (Read more).
Xem README.md mục "Cú pháp content.md".

HTML của từng khối chép theo code theme (inc/post-shortcodes.php, blog.php, content-tables.php).
Ảnh theo ID lấy từ REST công khai của web (không cần đăng nhập), lưu cache ở <slug>/media.json.
Dòng nào không nhận ra thì DỪNG và báo số dòng, không đoán.
"""
import html as H
import hashlib, json, pathlib, re, subprocess, sys, time, unicodedata, zlib
from urllib.parse import quote, urlparse, parse_qs

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / '_template'
SITE = 'https://hyperinkers.com'
PAGES = 'https://longdz1204.github.io/hi-content-review/'


class Stop(Exception):
    pass


def stop(msg):
    raise Stop(msg)


# ---------------------------------------------------------------- tiện ích HTML (giống hi_tag / esc_html của theme)
def esc(s):
    return H.escape(str(s), quote=True).replace('&#x27;', '&#039;')


def tag(name, attrs, inner):
    a = ''.join(f' {k}="{esc(v)}"' for k, v in attrs.items() if v is not None)
    return f'<{name}{a}>{inner}</{name}>'


def icon_use(name, cls, ctx):
    return f'<svg class="{cls}" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-{name}"></use></svg>'


# ---------------------------------------------------------------- ảnh qua REST công khai
class Media:
    def __init__(self, slug_dir):
        self.path = slug_dir / 'media.json'
        self.data = json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {}
        self.dirty = False

    def _fetch(self, url):
        r = subprocess.run(['curl', '-sfL', '--max-time', '30', url], capture_output=True)
        if r.returncode != 0:
            return None
        try:
            return json.loads(r.stdout)
        except ValueError:
            return None

    def _keep(self, d):
        md = d.get('media_details') or {}
        sizes = {k: [v['source_url'], v['width'], v['height']] for k, v in (md.get('sizes') or {}).items()}
        return {'id': d['id'], 'url': d['source_url'], 'alt': d.get('alt_text') or '',
                'w': md.get('width'), 'h': md.get('height'), 'sizes': sizes}

    def by_id(self, mid):
        k = str(mid)
        if k not in self.data:
            d = self._fetch(f'{SITE}/wp-json/wp/v2/media/{mid}?_fields=id,source_url,alt_text,media_details')
            if not d or 'id' not in d:
                stop(f'không lấy được ảnh ID {mid} từ {SITE} (ID sai, hoặc ảnh chưa upload lên thư viện)')
            self.data[k] = self._keep(d)
            self.dirty = True
        return self.data[k]

    def by_url(self, url):
        """Ảnh của web theo link: tìm trong thư viện để có ID, kích thước. Ảnh ngoài web: chỉ có link."""
        for v in self.data.values():
            if v['url'] == url or any(s[0] == url for s in v['sizes'].values()):
                return v
        if not url.startswith(SITE + '/wp-content/uploads/'):
            return {'id': None, 'url': url, 'alt': '', 'w': None, 'h': None, 'sizes': {}}
        stem = re.sub(r'(-\d+x\d+)?\.\w+$', '', url.rsplit('/', 1)[-1])
        found = self._fetch(f'{SITE}/wp-json/wp/v2/media?search={quote(stem)}&per_page=20&_fields=id,source_url,alt_text,media_details') or []
        for d in found:
            m = self._keep(d)
            if m['url'] == url or any(s[0] == url for s in m['sizes'].values()):
                self.data[str(m['id'])] = m
                self.dirty = True
                return m
        stop(f'ảnh không có trong thư viện web: {url}')

    def get(self, ref):
        ref = ref.strip()
        return self.by_id(int(ref)) if ref.isdigit() else self.by_url(ref)

    def save(self):
        if self.dirty:
            self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), encoding='utf-8')


def srcset(m, main_w, main_h):
    """Các cỡ cùng tỉ lệ với ảnh đang in (như wp_calculate_image_srcset), ≤ 2048px."""
    if not m['sizes'] or not main_w or not main_h:
        return ''
    seen, out = set(), []
    for url, w, h in [[m['url'], m['w'], m['h']]] + list(m['sizes'].values()):
        if not w or not h or w > 2048 or url in seen:
            continue
        if abs(w / h - main_w / main_h) <= 0.01 * (main_w / main_h) + 0.02:
            seen.add(url)
            out.append(f'{url} {w}w')
    return ', '.join(out) if len(out) > 1 else ''


# ---------------------------------------------------------------- chữ trong dòng
def inline(t):
    """Như scripts/md_to_wp.py của dự án: link Markdown in đậm (quy ước bài HI), **x** → <b>."""
    t = re.sub(r'\[\*\*([^\[\]]+?)\*\*\]\(([^()\s]+)\)', r'<a href="\2"><strong>\1</strong></a>', t)
    t = re.sub(r'\[([^\[\]]+)\]\(([^()\s]+)\)', r'<a href="\2"><strong>\1</strong></a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])', r'<em>\1</em>', t)
    return t


def texturize(s):
    """Dấu nháy cong, dấu ba chấm như wptexturize của WordPress — chỉ trong chữ, không đụng thẻ, thuộc tính."""
    parts = re.split(r'(<[^>]+>)', s)
    skip = 0
    for i, p in enumerate(parts):
        if p.startswith('<'):
            low = p.lower()
            if re.match(r'<(script|style|pre|code)\b', low):
                skip += 1
            elif re.match(r'</(script|style|pre|code)>', low):
                skip = max(0, skip - 1)
            continue
        if skip or not p:
            continue
        x = p
        x = x.replace('...', '&#8230;')
        x = re.sub(r"(?<=\w)'(?=\w)", '&#8217;', x)                   # it's, don't
        x = re.sub(r"(?<=\d)'(?=s\b)", '&#8217;', x)                  # 90's
        x = re.sub(r"(^|[\s(\[{\"-])'(?=\S)", r'\1&#8216;', x)        # 'mở
        x = x.replace("'", '&#8217;')                                  # còn lại: đóng / sở hữu
        x = re.sub(r'(^|[\s(\[{-])"(?=\S)', r'\1&#8220;', x)
        x = x.replace('"', '&#8221;')
        x = re.sub(r'(?<=\d)x(?=\d)', '&#215;', x)
        x = x.replace(' -- ', ' &#8212; ').replace('--', '&#8211;')
        parts[i] = x
    return ''.join(parts)


# ---------------------------------------------------------------- bảng (content-tables.php)
def table_html(rows):
    rows = [r for r in rows if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
    cells = lambda r: [c.strip() for c in r.strip().strip('|').split('|')]
    head = cells(rows[0])
    body = [cells(r) for r in rows[1:]]
    n = len(head)
    for k, r in enumerate(body):
        if len(r) != n:
            stop(f'bảng: hàng {k + 2} có {len(r)} ô, hàng tiêu đề có {n} ô')
    text = lambda h: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', h))).strip()
    labels = [text(inline(c)) for c in head]
    cols = [[text(inline(r[k])) for r in body] for k in range(n)]
    rank = n >= 3 and all(re.fullmatch(r'\d{1,3}\.?', c) for c in cols[0])
    title = 1 if rank else 0
    stack = [max((len(c) for c in col), default=0) > 40 for col in cols]
    out = ['<div class="table-scroll" tabindex="0"><table style="width: 100%;" data-cards="' + ('rank' if rank else 'list') + '" role="table">',
           '<thead role="rowgroup"><tr role="row">' + ''.join(f'<th scope="col" role="columnheader">{inline(c)}</th>' for c in head) + '</tr></thead><tbody role="rowgroup">']
    for r in body:
        tds = []
        for i, c in enumerate(r):
            lab = '' if i in (0, title) or not labels[i] else f' data-label="{esc(labels[i])}"' + (' data-stack' if stack[i] else '')
            tds.append(f'<td role="cell"{lab}>{inline(c)}</td>')
        out.append('<tr role="row">' + ''.join(tds) + '</tr>')
    out.append('</tbody>\n</table></div>')
    return '\n'.join(out)


# ---------------------------------------------------------------- shortcode (post-shortcodes.php)
ATTR = re.compile(r'(\w+)\s*=\s*"([^"]*)"')


def atts(s):
    return {k.lower(): v for k, v in ATTR.findall(s)}


def sc_note(a, body, ctx):
    t = a.get('type', 'note').strip().lower()
    t = t if t in ('note', 'caution', 'tip') else 'note'
    conf = {'note': ('Note:', 'info'), 'caution': ('Caution:', 'alert'), 'tip': ('Tip:', 'clipboard-check')}
    title = a.get('title', '').strip() or conf[t][0]
    if not body:
        return ''
    ico = f'<svg class="hi-note-ico hi-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-{conf[t][1]}"></use></svg>'
    return tag('aside', {'class': f'hi-note hi-note--{t}', 'aria-label': title.rstrip(' :')},
               ico + tag('div', {'class': 'hi-note-body'}, tag('p', {'class': 'hi-note-title'}, esc(title)) + body))


def sc_toggle(a, body, ctx):
    title, meta = a.get('title', '').strip(), a.get('meta', '').strip()
    level = a.get('heading', '').strip().lower()
    is_open = a.get('open', '').strip().lower() in ('1', 'true', 'yes', 'open')
    if not title:
        return body
    tone = a.get('tone', '').strip().lower()
    if tone not in ('low', 'mod', 'high', 'sev'):
        m = re.match(r'^(low|moderate|high|severe)\s+pain$', meta, re.I)
        tone = {'low': 'low', 'moderate': 'mod', 'high': 'high', 'severe': 'sev'}[m.group(1).lower()] if m else ''
    label = tag('span', {'class': 'hi-toggle-title'}, esc(title))
    if meta:
        label += tag('span', {'class': 'hi-toggle-meta' + (f' hi-toggle-meta--{tone}' if tone else '')}, esc(meta))
    label = tag(level if level in ('h3', 'h4') else 'span', {'class': 'hi-toggle-h'}, label)
    return tag('details', {'class': 'hi-toggle', 'open': 'open' if is_open else None},
               tag('summary', {}, '<span class="hi-toggle-ico" aria-hidden="true"></span>' + label)
               + tag('div', {'class': 'hi-toggle-body'}, body))


def sc_list(a, body, ctx):
    style = a.get('style', 'check').strip().lower()
    style = style if style in ('check', 'cross', 'steps', 'checklist') else 'check'
    if style == 'checklist':
        ctx['checklist'] = True

    def add(m):
        attrs = m.group(2)
        c = re.search(r'\sclass=(["\'])(.*?)\1', attrs)
        if c:
            attrs = attrs.replace(c.group(0), f' class={c.group(1)}{(c.group(2) + " hi-list hi-list--" + style).strip()}{c.group(1)}')
        else:
            attrs += f' class="hi-list hi-list--{style}"'
        return f'<{m.group(1)}{attrs}>'
    return re.sub(r'<(ul|ol)\b([^>]*)>', add, body, count=1)


def youtube(url):
    p = urlparse(url.strip())
    if p.scheme not in ('http', 'https'):
        return None
    host = re.sub(r'^(www|m|music)\.', '', (p.hostname or '').lower())
    vid, short = '', False
    if host == 'youtu.be':
        vid = p.path.strip('/')
    elif host in ('youtube.com', 'youtube-nocookie.com'):
        m = re.match(r'^/(shorts|embed|live)/([^/?]+)', p.path)
        if m:
            vid, short = m.group(2), m.group(1) == 'shorts'
        elif p.path.rstrip('/') == '/watch':
            vid = (parse_qs(p.query).get('v') or [''])[0]
    return {'id': vid, 'short': short} if re.fullmatch(r'[A-Za-z0-9_-]{11}', vid) else None


def sc_video(a, ctx):
    v = youtube(a.get('url', ''))
    if not v:
        stop(f'[hi_video] url không phải link YouTube hợp lệ: {a.get("url", "")}')
    p = a.get('poster', '').strip()
    pm = ctx['media'].get(p) if p else None
    poster = pm['url'] if pm else ''
    label = re.sub(r'<[^>]+>', '', a.get('label', '')).strip() or 'video'
    img = tag('img', {'class': 'aw-video__poster', 'src': poster, 'alt': '', 'loading': 'lazy', 'decoding': 'async',
                      'width': pm['w'], 'height': pm['h']}, '')[:-6] if poster else ''
    return tag('div', {'class': 'aw-video' + (' aw-video--short' if v['short'] else ''), 'data-hi-yt': v['id']},
               tag('button', {'type': 'button', 'class': 'aw-video__play', 'aria-label': f'Play video: {label}'},
                   img + '<span class="aw-video__icon" aria-hidden="true"><svg viewBox="0 0 24 24" focusable="false"><path d="M8 5v14l11-7z"/></svg></span>'))


def sc_pain_map(ctx):
    if ctx.get('pmap'):
        return ''
    ctx['pmap'] = True
    return f'<div class="pmap-slot" data-pain-map data-svg="{ctx["root"]}assets/svg/pain-map-body.svg?v={ctx["v"]}"></div>'


def sc_gallery(a, ctx):
    ids = [x for x in re.split(r'[\s,]+', a.get('ids', '')) if x]
    if not ids:
        stop('[gallery] thiếu ids="…"')
    cols = int(a.get('columns', '3') or 3)
    # hi_layout như theme (inc/post-media.php): grid | mosaic | slider; mosaic = ảnh đầu ô lớn, sizes theo cột 768px
    layout = (a.get('hi_layout') or 'grid').lower()
    layout = layout if layout in ('grid', 'mosaic', 'slider') else 'grid'
    ctx['gallery'] = ctx.get('gallery', 0) + 1
    figs = []
    for k, i in enumerate(ids):
        if layout == 'mosaic':
            dsz = round(768 * 1.6 / 2.6) if k == 0 else round(768 / 2.6)
        else:
            dsz = round(768 / (min(4, cols) if layout == 'slider' else cols))
        m = ctx['media'].get(i)
        big = m['sizes'].get('large') or [m['url'], m['w'], m['h']]
        ss = srcset(m, big[1], big[2])
        img = (f'<img width="{big[1]}" height="{big[2]}" src="{big[0]}" class="attachment-large size-large" alt="{esc(m["alt"])}"'
               + (f' srcset="{ss}"' if ss else '') + f' loading="lazy" decoding="async" sizes="(max-width: 640px) 84vw, {dsz}px" />')
        figs.append(f'<figure class="gallery-item"><a class="gallery-icon" href="{m["url"]}" data-lb="">{img}</a></figure>')
    nav = (f'<div class="rv-foot hi-gallery-foot"><div class="rv-nav">'
           f'<button class="rv-navbtn prev" type="button" aria-label="Previous photo"><svg class="hi-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-chevron-left"></use></svg></button>'
           f'<button class="rv-navbtn next" type="button" aria-label="Next photo"><svg class="hi-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-chevron-right"></use></svg></button>'
           '</div><div class="rv-track" aria-hidden="true"><span class="rv-prog-thumb"></span></div></div>')
    return (f'<div id="gallery-{ctx["gallery"]}" class="gallery galleryid-0 gallery-columns-{cols} gallery-size-thumbnail hi-gallery hi-gallery--{layout} hi-gallery--scroll rv-slider-wrap" style="--cols:{cols};--per:{min(4, cols)}">'
            f'<div class="hi-gallery-track rv-slider" tabindex="0" role="group" aria-label="Photo gallery">{"".join(figs)}</div>{nav}</div>')


# [hi_size_finder]: chép theo theme inc/post-shortcodes.php hi_sc_size_finder() + hi_size_finder_data() (theme 0.3.192, 17/12/2026).
# Theme chưa lên live nên CSS/JS/ảnh chép tay vào assets/ (css/hi-size-finder.css, js/hi-size-finder.js, img/size-finder/);
# sync_from_live.py không đụng các file này. Sửa số ở theme thì sửa cả SZF_DATA.
SZF_DATA = {
    'bands': [{'max': 2, 'name': 'Micro'}, {'max': 4, 'name': 'Small'}, {'max': 6, 'name': 'Medium'},
              {'max': 10, 'name': 'Large'}, {'max': 0, 'name': 'Extra large'}],
    'spots': [{'key': 'wrist', 'label': 'Wrist', 'min': 1, 'max': 3},
              {'key': 'forearm', 'label': 'Forearm', 'min': 3, 'max': 7, 'panel': [8, 12]},
              {'key': 'upper-arm', 'label': 'Upper arm', 'min': 4, 'max': 6},
              {'key': 'chest', 'label': 'Chest', 'min': 6, 'max': 10, 'panel': [12, 15]},
              {'key': 'ribs', 'label': 'Ribs', 'noun': 'Rib', 'min': 4, 'max': 8},
              {'key': 'back', 'label': 'Back', 'min': 8, 'max': 12},
              {'key': 'thigh', 'label': 'Thigh', 'min': 6, 'max': 12},
              {'key': 'calf', 'label': 'Calf', 'min': 4, 'max': 8}],
    'chips': [1, 2, 3, 4, 5, 6, 8, 10, 12],
    'start': {'spot': 'forearm', 'size': 4},
}
SZF_HEAD = ('<link rel="stylesheet" id="hi-size-finder-css" href="{{ROOT}}assets/css/hi-size-finder.css?v={{V}}">\n'
            '<script id="hi-szf-pre-js">document.documentElement.classList.add(\'hi-szf-js\');setTimeout(function(){var s=document.querySelector(\'.szf\');'
            'if(s&&!s.classList.contains(\'is-ready\'))document.documentElement.classList.remove(\'hi-szf-js\');},8000);</script>')
# CSS theme local chưa live (toggle H3, [hi_reviews]): nạp sau hi-full.css ở mọi trang; gỡ khối trong file khi live đã có.
PENDING_CSS = '\n<link rel="stylesheet" id="hi-pending-css" href="{{ROOT}}assets/css/hi-pending.css?v={{V}}">'
SZF_JS = '<script defer id="hi-size-finder-js-js" src="{{ROOT}}assets/js/hi-size-finder.js?v={{V}}"></script>'


def sc_size_finder(ctx):
    if ctx.get('szf'):
        return ''  # theme chỉ in 1 lần mỗi trang
    ctx['szf'] = True
    d = dict(SZF_DATA, img={f: f'{ctx["root"]}assets/img/size-finder/{f}.webp?v={ctx["v"]}'
                            for f in ('arm', 'leg', 'leg-back', 'torso-front', 'torso-back')})
    st = d['start']
    spots = ''.join(f'<button type="button" class="szf-chip" data-spot="{s["key"]}" aria-pressed="{"true" if s["key"] == st["spot"] else "false"}">{esc(s["label"])}</button>' for s in d['spots'])
    chips = ''.join(f'<button type="button" class="szf-chip" data-in="{n}" aria-pressed="{"true" if n == st["size"] else "false"}">{n}&Prime;</button>' for n in d['chips'])
    return (f'<div class="szf" data-size-finder="{esc(json.dumps(d, separators=(",", ":")))}">'
            '<p class="szf-title">See the size on your body</p>'
            '<div class="szf-controls">'
            '<p class="szf-step"><span class="szf-num">1</span>Pick a spot</p>'
            f'<div class="szf-chips szf-spots" role="group" aria-label="Pick a spot">{spots}</div>'
            '<p class="szf-step"><span class="szf-num">2</span>Pick a size <span class="szf-sub">(longest edge)</span></p>'
            f'<div class="szf-chips szf-sizes" role="group" aria-label="Pick a size in inches">{chips}</div>'
            '<details class="szf-exact"><summary>Know the exact width and height?</summary>'
            '<div class="szf-wh">'
            '<label class="szf-field"><span>Width</span><input type="number" class="szf-w" inputmode="decimal" min="0.25" max="30" step="0.25"></label>'
            '<span class="szf-x" aria-hidden="true">&times;</span>'
            '<label class="szf-field"><span>Height</span><input type="number" class="szf-h" inputmode="decimal" min="0.25" max="30" step="0.25"></label>'
            '<div class="szf-unit" role="group" aria-label="Units"><button type="button" data-unit="in" aria-pressed="true">in</button><button type="button" data-unit="cm" aria-pressed="false">cm</button></div>'
            '</div></details>'
            '</div>'
            '<div class="szf-stage">'
            '<figure class="szf-fig"><div class="szf-svg"></div></figure>'
            '<div class="szf-card" aria-live="polite"></div>'
            '</div>'
            '<div class="szf-actions"><button type="button" class="szf-print">Print at actual size</button><p class="szf-print-note"></p></div>'
            '<p class="szf-note">Body outlines are average adult proportions. Measure your own spot before you book.</p>'
            '</div>')


# [hi_reviews ids="slug,…"]: chép theo theme inc/post-shortcodes.php hi_sc_reviews() + inc/blocks.php hi_review_card() (17/12/2026, chưa live).
# Trên WP mỗi mục là 1 hi_testimonial; bản review đọc <slug>/reviews.json (khoá = slug, trường như ACF hi_review_*). Mục thiếu thì DỪNG.
RV_SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><symbol id="ic-google" viewBox="0 0 48 48"><path fill="#FFC107" d="M43.611 20.083H42V20H24v8h11.303c-1.649 4.657-6.08 8-11.303 8-6.627 0-12-5.373-12-12s5.373-12 12-12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 12.955 4 4 12.955 4 24s8.955 20 20 20 20-8.955 20-20c0-1.341-.138-2.65-.389-3.917z"/><path fill="#FF3D00" d="M6.306 14.691l6.571 4.819C14.655 15.108 18.961 12 24 12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 16.318 4 9.656 8.337 6.306 14.691z"/><path fill="#4CAF50" d="M24 44c5.166 0 9.86-1.977 13.409-5.192l-6.19-5.238A11.91 11.91 0 0 1 24 36c-5.202 0-9.619-3.317-11.283-7.946l-6.522 5.025C9.505 39.556 16.227 44 24 44z"/><path fill="#1976D2" d="M43.611 20.083H42V20H24v8h11.303a12.04 12.04 0 0 1-4.087 5.571l.003-.002 6.19 5.238C36.971 39.205 44 34 44 24c0-1.341-.138-2.65-.389-3.917z"/></symbol><symbol id="ic-fb" viewBox="0 0 24 24"><path fill="#1877F2" d="M24 12c0-6.627-5.373-12-12-12S0 5.373 0 12c0 5.99 4.388 10.954 10.125 11.854V15.47H7.078V12h3.047V9.356c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874V12h3.328l-.532 3.469h-2.796v8.385C19.612 22.954 24 17.99 24 12z"/></symbol><symbol id="ic-cal" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/></symbol></svg>'
RV_COLORS = ('#6E5A43', '#5E4552', '#4A4F66', '#6E4A4A', '#3E5A57', '#455A60', '#4E5E45')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def sc_reviews(a, ctx, slug_dir):
    keys = [x for x in re.split(r'[\s,]+', a.get('ids', '')) if x]
    if not keys:
        stop('[hi_reviews] thiếu ids="…"')
    f = slug_dir / 'reviews.json'
    data = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    cards = ''
    for k in dict.fromkeys(keys):
        r = data.get(k)
        if not r or not r.get('author') or not r.get('body'):
            stop(f'[hi_reviews] không có "{k}" (đủ author + body) trong {slug_dir.name}/reviews.json')
        ctx['rv'] = ctx.get('rv', 0) + 1
        nid, fb, url = f'hi-rv-{ctx["rv"]}', r.get('source') == 'facebook', r.get('url', '')
        y, mo, d = (int(x) for x in r['date'].split('-')) if r.get('date') else (0, 0, 0)
        date = f'<time class="rv-date" datetime="{r["date"]}">{d} {MONTHS[mo - 1]} {y}</time>' if y else ''
        n = max(1, min(5, int(r.get('rating') or 5)))
        stars = '★' * (5 if fb else n) + '☆' * (0 if fb else 5 - n)
        lab = 'Recommends Hyper Inkers' if fb else f'{n} out of 5'
        ini = ''.join(w[0].upper() for w in r['author'].split()[:2])
        col = RV_COLORS[zlib.crc32(r['author'].encode()) % len(RV_COLORS)]
        top = (f'<span class="rv-av" style="background:{col}">{esc(ini)}</span><span class="rv-who"><span class="rv-name" id="{nid}">{esc(r["author"])}</span>'
               f'<span class="rv-meta"><span class="rv-stars" role="img" aria-label="{lab}">{stars}</span>{date}</span></span>')
        if url:
            top += (f'<a class="rv-srclink" href="{esc(url)}" target="_blank" rel="noopener nofollow" aria-label="View {esc(r["author"])} review on {"Facebook" if fb else "Google"}">'
                    f'<svg aria-hidden="true"><use href="#{"ic-fb" if fb else "ic-google"}"></use></svg></a>')
        body = esc(re.sub(r'[ \t]*\n\s*', ' ', r['body'].strip()))
        cite = f' cite="{esc(url)}"' if url else ''
        text = (f'<figure class="rv-fig"><figcaption class="rv-top">{top}</figcaption><div class="rv-body-scroll" tabindex="0" role="group" aria-labelledby="{nid}">'
                f'<blockquote class="rv-quote"{cite}><p class="rv-body">{body}</p></blockquote></div></figure>')
        if r.get('photo'):
            m = ctx['media'].get(str(r['photo']))
            big = m['sizes'].get('large') or [m['url'], m['w'], m['h']]
            img = f'<img decoding="async" src="{big[0]}" alt="{esc(m["alt"])}" loading="lazy" width="{big[1]}" height="{big[2]}">'
            cards += (f'<li class="rv-card rv-card--photo"><div class="rv-pc-text">{text}</div>'
                      f'<figure class="rv-pc-media"><a class="rv-pc-link" href="{m["url"]}" data-lb>{img}</a></figure></li>')
        else:
            cards += f'<li class="rv-card">{text}</li>'
    nav = (f'<div class="rv-foot hi-rvb-foot"><div class="rv-nav">'
           f'<button class="rv-navbtn prev" type="button" aria-label="Previous review"><svg class="hi-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-chevron-left"></use></svg></button>'
           f'<button class="rv-navbtn next" type="button" aria-label="Next review"><svg class="hi-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="{ctx["icons"]}#hi-icon-chevron-right"></use></svg></button>'
           '</div><div class="rv-track" aria-hidden="true"><span class="rv-prog-thumb"></span></div></div>')
    sprite = '' if ctx.get('rv_sprite') else RV_SPRITE
    ctx['rv_sprite'] = True
    return f'{sprite}<div class="hi-rvb rv-slider-wrap"><ul class="rv-slider" aria-label="Client reviews">{cards}</ul>{nav}</div>'


def image_html(alt, ref, cap, ctx):
    m = ctx['media'].get(ref)
    alt = alt or m['alt']
    # quy ước bài HI (md_to_wp.py): khung 800px; giữ tỉ lệ thật của ảnh
    w = min(m['w'], 800) if m['w'] else None
    wh = f' width="{w}" height="{round(m["h"] * w / m["w"])}"' if w else ''
    ss = srcset(m, m['w'], m['h'])
    cls = f'wp-image-{m["id"]} size-full' if m['id'] else 'size-full'
    img = (f'<img loading="lazy" decoding="async" class="{cls}{"" if cap else " aligncenter"}" src="{m["url"]}" alt="{esc(alt)}"{wh}'
           + (f' srcset="{ss}" sizes="(max-width: {m["w"]}px) 100vw, {m["w"]}px"' if ss else '') + f' data-lb data-lb-src="{m["url"]}" />')
    if not cap:
        return f'<p>{img}</p>'
    aid = m['id'] or f'x{int(hashlib.md5(m["url"].encode()).hexdigest(), 16) % 10**6}'  # tất định (hash() đổi theo phiên → bot commit thừa)
    return (f'<figure id="attachment_{aid}" aria-describedby="caption-attachment-{aid}" style="width: 800px" class="wp-caption aligncenter">'
            f'{img}<figcaption id="caption-attachment-{aid}" class="wp-caption-text">{cap}</figcaption></figure>')


# ---------------------------------------------------------------- khối Markdown
BLOCK_SC = ('hi_toggle', 'hi_note', 'hi_list')
SINGLE_SC = re.compile(r'^\[(hi_pain_map|hi_size_finder|hi_reviews|hi_video|gallery|hi_team)\b([^\]]*)\]\s*$')
OPEN_SC = re.compile(r'^\[(hi_toggle|hi_note|hi_list)\b([^\]]*)\]')


def find_close(lines, i, name, rest):
    """Tìm [/name] khớp (tính lồng cùng tên). Trả (thân, dòng sau khối)."""
    depth, buf, cur, k = 1, [], rest, i
    while True:
        pos = 0
        while True:
            mo = re.search(r'\[(/?)' + name + r'\b[^\]]*\]', cur[pos:])
            if not mo:
                break
            depth += -1 if mo.group(1) else 1
            if depth == 0:
                buf.append(cur[:pos + mo.start()])
                tail = cur[pos + mo.end():].strip()
                if tail:
                    stop(f'dòng {lines[k][0]}: có chữ sau [/{name}] cùng dòng — xuống dòng mới')
                return '\n'.join(buf), k + 1
            pos += mo.end()
        buf.append(cur)
        k += 1
        if k >= len(lines):
            stop(f'dòng {lines[i][0]}: [{name}] không có [/{name}] đóng')
        cur = lines[k][1]


def blocks(lines, ctx):
    """lines = [(số dòng gốc, chữ)]. Trả HTML."""
    out, i = [], 0
    while i < len(lines):
        no, l = lines[i]
        t = l.strip()
        if not t or t == '---':
            i += 1
            continue
        m = OPEN_SC.match(t)
        if m:
            name, a = m.group(1), atts(m.group(2))
            inner, i = find_close(lines, i, name, t[m.end():])
            sub = [(no + k, x) for k, x in enumerate(inner.split('\n'))]
            body = blocks(sub, ctx)
            out.append({'hi_toggle': sc_toggle, 'hi_note': sc_note, 'hi_list': sc_list}[name](a, body, ctx))
            continue
        m = SINGLE_SC.match(t)
        if m:
            name, a = m.group(1), atts(m.group(2))
            if name == 'hi_team':
                stop(f'dòng {no}: [hi_team] cần dữ liệu hồ sơ nghệ sĩ trên web, bản review chưa hỗ trợ — bỏ dòng này hoặc hỏi B.Long')
            if name == 'hi_pain_map':
                out.append(sc_pain_map(ctx))
            elif name == 'hi_size_finder':
                out.append(sc_size_finder(ctx))
            elif name == 'hi_reviews':
                out.append(sc_reviews(a, ctx, ctx['dir']))
            elif name == 'hi_video':
                out.append(sc_video(a, ctx))
            else:
                out.append(sc_gallery(a, ctx))
                nx = lines[i + 1][1].strip() if i + 1 < len(lines) else ''
                if re.fullmatch(r'\*[^*]+\*', nx):
                    out.append(f'<p class="hi-gallery-caption"><em>{inline(nx[1:-1])}</em></p>')
                    i += 1
            i += 1
            continue
        if t.startswith('['):
            stop(f'dòng {no}: mã lạ, chưa hỗ trợ: {t[:80]}')
        if t.startswith('|'):
            rows = []
            while i < len(lines) and lines[i][1].strip().startswith('|'):
                rows.append(lines[i][1])
                i += 1
            out.append(table_html(rows))
            continue
        if re.match(r'^[-*] ', t) or re.match(r'^\d+\. ', t):
            ordered = bool(re.match(r'^\d+\. ', t))
            items = []
            while i < len(lines):
                x = lines[i][1].strip()
                mm = re.match(r'^\d+\. (.*)', x) if ordered else re.match(r'^[-*] (.*)', x)
                if not mm:
                    break
                items.append(f'<li>{inline(mm.group(1))}</li>')
                i += 1
            tg = 'ol' if ordered else 'ul'
            out.append(f'<{tg}>\n' + '\n'.join(items) + f'\n</{tg}>')
            continue
        m = re.match(r'^(#{1,4}) (.*)', t)
        if m:
            lv = len(m.group(1))
            if lv == 1:
                stop(f'dòng {no}: H1 đặt ở khối thông tin (h1: …), không viết trong thân bài')
            out.append(f'<h{lv}><strong>{inline(m.group(2).strip())}</strong></h{lv}>')
            i += 1
            continue
        m = re.match(r'^!\[(.*?)\]\((.+?)\)$', t)
        if m:
            cap = ''
            nx = lines[i + 1][1].strip() if i + 1 < len(lines) else ''
            if re.fullmatch(r'\*[^*].*[^*]\*', nx):
                cap = inline(nx[1:-1])
                i += 1
            out.append(image_html(m.group(1), m.group(2), cap, ctx))
            i += 1
            continue
        if t.startswith('> '):
            out.append(f'<blockquote><p>{inline(t[2:])}</p></blockquote>')
            i += 1
            continue
        if t.startswith('<'):
            raw = []
            while i < len(lines) and lines[i][1].strip() and not OPEN_SC.match(lines[i][1].strip()) and not SINGLE_SC.match(lines[i][1].strip()):
                raw.append(lines[i][1])
                i += 1
            out.append('\n'.join(raw))
            continue
        para = []
        while i < len(lines):
            x = lines[i][1].strip()
            if not x or re.match(r'^(\[|#{1,4} |[-*] |\d+\. |\||!\[|> |<)', x):
                break
            para.append(inline(x))
            i += 1
        out.append('<p>' + '<br />\n'.join(para) + '</p>')
    return '\n'.join(out)


# ---------------------------------------------------------------- id heading + mục lục (blog.php)
def heading_id(inner):
    s = H.unescape(inner)
    s = re.sub(r'<br\s*/?>', ' ', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s).strip()
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    s = s.replace('\r', ' ').replace('\n', ' ').replace('&', ' ').replace(' ', ' ').replace('­', '')
    s = re.sub(r'[\x00-\x1F\x7F]', '', s)
    for ch in "*'();@&=+$,/?#[]%{}|\\^~`.!’":
        s = s.replace(ch, '')
    s = s.replace(':', '_')
    s = re.sub(r'\s+', '_', s)
    s = re.sub(r'-+', '-', s)
    s = re.sub(r'_+', '_', s).rstrip('-_')
    return re.sub(r"[^0-9a-zA-Z_.!~*'();,/?:@&=+$#-]", lambda m: ''.join(f'%{b:02X}' for b in m.group(0).encode('utf-8')), s)


def anchors(content):
    seen, items = set(), []

    def rep(m):
        lv, attrs, inner = m.group(1), m.group(2) or '', m.group(3)
        hit = re.search(r'\sid=(["\'])([^"\']+)\1', attrs) or re.search(r'\sid=(["\'])([^"\']+)\1', inner)
        if hit:
            hid, new = hit.group(2), False
        else:
            base = heading_id(inner)
            hid, n = base, 2
            while hid in seen:
                hid = f'{base}-{n}'
                n += 1
            new = True
        seen.add(hid)
        # Live 17/12: heading trong toggle (FAQ h3) có id nhưng KHÔNG vào mục lục cột bên (code theme local thì có — lệch, đã báo)
        if int(lv) <= 3 and 'hi-toggle-h' not in attrs:
            text = H.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
            items.append((int(lv), hid, re.sub(r'^\d+(?:\.\d+)*\.?\s+', '', text)))
        return f'<h{lv} id="{esc(hid)}"{attrs}>{inner}</h{lv}>' if new else m.group(0)
    out = re.sub(r'<h([2-6])(\s[^>]*)?>(.*?)</h\1>', rep, content, flags=re.S | re.I)
    return out, items


def toc_list(items, ctx):
    tree = []
    for it in items:
        if it[0] == 3 and tree:
            tree[-1]['kids'].append(it)
        else:
            tree.append({'it': it, 'kids': []})
    lis = ''
    for node in tree:
        it = node['it']
        if not node['kids']:
            lis += tag('li', {'class': 'toc-list-item'}, f'<a class="toc-entry" href="#{esc(it[1])}">'
                       + icon_use('chevron-right', 'hi-icon hi-icon--16 toc-entry-chevron', ctx) + f'<span>{esc(it[2])}</span></a>')
            continue
        sub = ''.join(f'<li><a href="#{esc(k[1])}">{esc(k[2])}</a></li>' for k in node['kids'])
        lis += tag('li', {'class': 'toc-list-item toc-list-item--group'},
                   '<div class="toc-entry"><span class="toc-section-toggle" aria-hidden="true">'
                   + icon_use('chevron-down', 'hi-icon hi-icon--16', ctx) + f'</span><a href="#{esc(it[1])}">{esc(it[2])}</a></div>'
                   + f'<ol class="toc-sublist">{sub}</ol>')
    return f'<ol class="toc-list">{lis}</ol>'


def toc_side(items, ctx):
    if len(items) < 2:
        return ''
    return ('<nav class="toc-side" aria-label="Table of contents"><p class="toc-panel-title" aria-hidden="true">Table of contents</p>'
            f'<div class="toc-side-scroll" id="toc-side-list">{toc_list(items, ctx)}</div>'
            '<button class="toc-side-toggle" type="button" aria-expanded="false" aria-controls="toc-side-list" '
            'data-label-show="Show all table of contents" data-label-hide="Hide all table of contents">Show all table of contents</button></nav>')


# ---------------------------------------------------------------- khối thông tin + đầu bài
REQUIRED = ['title', 'description', 'h1', 'updated']


def front(text):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.S)
    if not m:
        stop('content.md phải mở bằng khối thông tin giữa 2 dòng --- (xem README)')
    meta = {}
    for no, line in enumerate(m.group(1).split('\n'), 2):
        if not line.strip() or line.strip().startswith('#'):
            continue
        mm = re.match(r'^([a-z0-9_]+):\s*(.*)$', line.strip())
        if not mm:
            stop(f'khối thông tin dòng {no}: viết dạng "khoá: giá trị" ({line[:60]})')
        meta[mm.group(1)] = mm.group(2).strip().strip('"')
    miss = [k for k in REQUIRED if not meta.get(k)]
    if miss:
        stop(f'khối thông tin thiếu: {", ".join(miss)}')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', meta['updated']):
        stop('updated phải dạng YYYY-MM-DD')
    body_start = text[:m.end()].count('\n')
    return meta, text[m.end():], body_start


def breadcrumb(meta):
    lis = [f'<li><a href="{SITE}/">Home</a></li>', f'<li><a href="{SITE}/blog">Blog</a></li>']
    for part in [p for p in meta.get('breadcrumb', '').split('>') if p.strip()]:
        if '|' not in part:
            stop(f'breadcrumb: mỗi mục dạng "Tên | link", cách nhau bằng > ({part.strip()})')
        name, url = [x.strip() for x in part.split('|', 1)]
        lis.append(f'<li><a href="{esc(url)}">{esc(name)}</a></li>')
    lis.append(f'<li aria-current="page">{esc(meta.get("crumb") or meta["h1"])}</li>')
    return '<nav class="crumb" aria-label="Breadcrumb"><ol>' + ''.join(lis) + '</ol></nav>'


TICK = ('<svg class="verified-tick" viewBox="0 0 24 24" aria-hidden="true"><path fill="#1D9BF0" d="M23 12l-2.44-2.79.34-3.69-3.61-.82-1.89-3.2L12 2.96 8.6 1.5 6.71 4.69 3.1 5.5l.34 3.7L1 12l2.44 2.79-.34 3.7 3.61.82L8.6 22.5l3.4-1.47 3.4 1.46 1.89-3.19 3.61-.82-.34-3.69L23 12z"/>'
        '<path fill="#fff" d="M10.09 16.72l-3.8-3.81 1.48-1.48 2.32 2.33 5.85-5.87 1.48 1.48-7.33 7.35z"/></svg>')


def article_meta(meta):
    d = time.strptime(meta['updated'], '%Y-%m-%d')
    human = time.strftime('%B ', d) + str(d.tm_mday) + time.strftime(', %Y', d)
    div = '<span class="meta-divider" aria-hidden="true"></span>'
    out = f'<span>Written by <b>{esc(meta.get("written_by") or "Hyper Inkers Team")}</b></span>'
    if meta.get('reviewed_by'):
        out += div + f'<span class="reviewed">Reviewed by <b>{esc(meta["reviewed_by"])}</b>{TICK}</span>'
    out += div + f'<span class="updated">Updated <b><time datetime="{meta["updated"]}">{human}</time></b></span>'
    return f'<p class="article-meta">{out}</p>'


def hero(meta, ctx):
    if not meta.get('hero'):
        return '', ''
    m = ctx['media'].get(meta['hero'])
    alt = meta.get('hero_alt') or m['alt']
    ss = srcset(m, m['w'], m['h'])
    ratio = f'{m["w"] / m["h"]:.4f}'.rstrip('0').rstrip('.') if m['w'] else '1.3333'
    img = (f'<img style="--hr:{ratio}" src="{m["url"]}" alt="{esc(alt)}"' + (f' width="{m["w"]}" height="{m["h"]}"' if m['w'] else '')
           + ' class="hero-image" loading="eager" sizes="(min-width: 1295px) 440px, (min-width: 1041px) 34vw, 1px"'
           + (f' srcset="{ss}"' if ss else '') + '>')
    return f'<figure class="detail-hero-media">{img}</figure>', m['url']


# ---------------------------------------------------------------- dựng 1 bài
BLOCK_FORMS = ('<script id="review-no-submit">document.addEventListener("submit",function(e){e.preventDefault();e.stopImmediatePropagation();'
               'alert("Review page: forms are disabled.");},true);</script>')


def build(slug):
    d = ROOT / slug
    src = d / 'content.md'
    if not src.exists():
        stop(f'không có {slug}/content.md')
    text = src.read_text(encoding='utf-8').replace('\r\n', '\n')
    meta, body, offset = front(text)
    # gỡ ghi chú nội bộ <!-- … --> (cả dòng / trong dòng), giữ xuống dòng
    body = re.sub(r'^[ \t]*<!--.*?-->[ \t]*\n', lambda m: '\n' * m.group(0).count('\n'), body, flags=re.S | re.M)
    body = re.sub(r'[ \t]*<!--.*?-->', '', body, flags=re.S)
    if '<!--' in body or '-->' in body:
        stop('còn ghi chú <!-- chưa đóng')
    parts = json.loads((TPL / 'parts.json').read_text(encoding='utf-8'))
    # chống cache theo NỘI DUNG khuôn + assets (không theo giờ sửa file: máy GitHub khác máy local → commit thừa)
    hsh = hashlib.sha1((TPL / 'page.html').read_bytes())
    for f in sorted((ROOT / 'assets').rglob('*')):
        if f.is_file():
            hsh.update(f.read_bytes())
    v = hsh.hexdigest()[:10]
    ctx = {'dir': d, 'root': '../', 'v': v, 'icons': f'../assets/_foundation/hi-icons.svg?v={v}', 'media': Media(d)}
    lines = [(offset + k + 1, x) for k, x in enumerate(body.split('\n'))]
    try:
        content = blocks(lines, ctx)
    finally:
        ctx['media'].save()
    content = texturize(content)
    content, items = anchors(content)
    if len(items) >= 2:
        pos = content.lower().find('<h2')
        if pos >= 0:
            mob = parts['toc_mobile'].replace('{{ROOT}}', '../').replace('{{V}}', v)
            content = content[:pos] + mob + '\n' + content[pos:]
    hero_html, hero_url = hero(meta, ctx)
    ctx['media'].save()
    canonical = meta.get('canonical', '').strip()
    share_url = canonical or f'{PAGES}{slug}/'
    page = (TPL / 'page.html').read_text(encoding='utf-8')
    fill = {
        'TITLE': esc(meta['title']), 'DESCRIPTION': esc(meta['description']),
        'CANONICAL_TAG': f'<link rel="canonical" href="{esc(canonical)}" />' if canonical else '',
        'CANONICAL': esc(share_url), 'BREADCRUMB': breadcrumb(meta), 'H1': esc(meta['h1']),
        'META': article_meta(meta), 'HERO': hero_html, 'CONTENT': content, 'TOC_SIDE': toc_side(items, ctx),
        'ENC_URL': quote(share_url, safe=''), 'ENC_TITLE': quote(meta['h1'], safe=''), 'ENC_IMG': quote(hero_url, safe=''),
        'PMAP_HEAD': (parts['pmap_head'] if ctx.get('pmap') else '') + (SZF_HEAD if ctx.get('szf') else ''),
        'PMAP_JS': (parts['pmap_js'] if ctx.get('pmap') else '') + (SZF_JS if ctx.get('szf') else '') + PENDING_CSS,
    }
    for k, val in fill.items():
        page = page.replace('{{' + k + '}}', val)
    page = page.replace('{{ROOT}}', '../').replace('{{V}}', v)
    page = page.replace('</body>', BLOCK_FORMS + '\n</body>', 1)
    left = re.findall(r'\{\{[A-Z_]+\}\}', page)
    if left:
        stop(f'khuôn còn ô chưa điền: {sorted(set(left))}')
    if 'noindex' not in page:
        stop('thiếu noindex')
    (d / 'index.html').write_text(page, encoding='utf-8')
    return meta, len(items)


# ---------------------------------------------------------------- trang mục lục
def build_index(entries):
    entries.sort(key=lambda e: e[1]['updated'], reverse=True)
    li = []
    for slug, meta in entries:
        d = time.strptime(meta['updated'], '%Y-%m-%d')
        human = time.strftime('%b ', d) + str(d.tm_mday) + time.strftime(', %Y', d)
        li.append(f'    <li><a class="item" href="{slug}/">\n      <span class="title">{esc(meta["h1"])}</span>\n'
                  f'      <span class="meta">{human}<span class="badge">{esc(meta.get("type") or "Blog")}</span></span>\n    </a></li>')
    p = ROOT / 'index.html'
    s = p.read_text(encoding='utf-8')
    s2, n = re.subn(r'(<ul>\n).*?(\n  </ul>)', lambda m: m.group(1) + '\n'.join(li) + m.group(2), s, count=1, flags=re.S)
    if n != 1:
        stop('index.html gốc: không thấy khối <ul> mục lục')
    p.write_text(s2, encoding='utf-8')


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    slugs = sorted(x.parent.name for x in ROOT.glob('*/content.md')) if args == ['--all'] else [a.strip('/') for a in args]
    ok, failed = [], []
    for s in slugs:
        try:
            meta, n = build(s)
            ok.append((s, meta))
            print(f'✓ {s}/index.html · {n} mục lục')
        except Stop as e:
            failed.append(s)
            print(f'⛔ {s}: {e}')
    allm = []
    for x in sorted(ROOT.glob('*/content.md')):
        try:
            allm.append((x.parent.name, front(x.read_text(encoding='utf-8').replace('\r\n', '\n'))[0]))
        except Stop:
            pass
    if failed:
        sys.exit(1)   # lỗi thì không đụng trang mục lục
    build_index(allm)


if __name__ == '__main__':
    main()

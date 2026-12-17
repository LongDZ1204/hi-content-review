/* Pain map bài tattoo pain chart: theme chép từ round-03/06-assets/mockup/ (pain-map-anchors.js + pain-map.js, 16/12/2026),
   nạp qua hi_enqueue_pain_map() khi bài có [hi_pain_map]. Bản theme khác mockup 2 chỗ (B.Long 16/12 "Sửa cả 2"):
   (1) hình SVG tải bằng fetch theo data-svg thay cho <template> in sẵn; (2) gỡ class html.hi-pmap-js khi hỏng
   (class do hi_pain_map_head() gắn trong <head> để ẩn bảng + giữ chỗ trước khi map dựng xong, chống CLS).
   Sửa phần dữ liệu (nhóm, từ đồng nghĩa, chấm, điểm neo) ở mockup rồi chép lại, giữ 2 chỗ trên. */
/* Điểm neo vùng bấm trên pain-map-body.svg (viewBox 40 172 440 432; trục mặt trước x=134.5, mặt sau x=378.5).
   [vùng, mặt f|b, x, y]. Bấm trong silhouette → vùng có điểm neo gần nhất CÙNG mặt. Đặt tay 16/12/2026 trên lưới
   (_build/_anchors.html). Vùng không có tên trong bảng (đùi trước, sau đùi) đi theo vùng tên gần nhất (brief §3). Riêng má mông = điểm neo null
   (bấm không ra thẻ): vùng gần nhất là Butt Crease 7/10, mà thẻ live nói má mông đau ít hơn nếp (lesson-check-ui-svg ghi chú 1). */
window.HI_PAIN_ANCHORS = (function () {
  var F = [
    ['Head', 134.5, 200], ['Face', 134.5, 224], ['Lips', 134.5, 235], ['Ears', 116, 229, 1], ['Neck', 134.5, 251],
    ['Shoulder and Outer Bicep', 89, 280, 1], ['Shoulder and Outer Bicep', 85, 305, 1],
    ['Chest', 116, 290, 1], ['Sternum', 134.5, 302], ['Armpit', 102, 316, 1], ['Ribs', 106, 344, 1],
    ['Inner Bicep', 93, 327, 1], ['Stomach', 134.5, 348], ['Hips', 96, 386, 1], ['Groin', 134.5, 397],
    ['Elbow', 78, 330, 1], ['Forearm', 74, 356, 1], ['Wrist', 67, 380, 1], ['Palms', 60, 402, 1],
    ['Outer Thigh', 98, 422, 1], ['Inner Thigh', 124, 426, 1], ['Knee', 110, 484, 1], ['Shin', 110, 515, 1],
    ['Ankle', 112, 548, 1], ['Feet and Toes', 110, 568, 1]
  ];
  var B = [
    ['Head', 378.5, 205], ['Ears', 360, 229, 1], ['Neck', 378.5, 251],
    ['Shoulder and Outer Bicep', 333, 280, 1], ['Shoulder and Outer Bicep', 329, 305, 1],
    ['Back', 356, 300, 1], ['Back', 353, 345, 1], ['Spine', 378.5, 290], ['Spine', 378.5, 340],
    ['Hips', 347, 382, 1], [null, 362, 384, 1], ['Butt Crease', 361, 398, 1],
    ['Elbow', 322, 330, 1], ['Forearm', 318, 356, 1], ['Wrist', 311, 380, 1], ['Hands, Knuckles, and Fingers', 304, 402, 1],
    ['Outer Thigh', 346, 430, 1], ['Inner Thigh', 370, 430, 1], ['Knee', 354, 484, 1], ['Calves', 354, 516, 1],
    ['Ankle', 356, 548, 1], ['Bottom of the Foot', 356, 568, 1]
  ];
  var out = [];
  function add(list, side, axis) {
    list.forEach(function (p) {
      out.push({ area: p[0], side: side, x: p[1], y: p[2] });
      if (p[3]) out.push({ area: p[0], side: side, x: 2 * axis - p[1], y: p[2] });
    });
  }
  add(F, 'f', 134.5);
  add(B, 'b', 378.5);
  return out;
})();

/**
 * Pain map (centerpiece S2, bài tattoo pain chart). Port từ demo (tasks/onpage-design/mockup/2026-12-15_blog-tattoo-pain-chart/).
 * Chốt: SPEC §3.3 §8 §10 (B.Long 15–16/12: Front/Back, chấm, ô tìm, style; bấm vùng ra thẻ cạnh map + bấm trên thân,
 * B.Long 16/12 "Demo + bấm trên thân"). Bảng gập sau nút "View all 30 areas as a table": B.Long 16/12 "Gập sau 1 nút"
 * (thay bảng 10 dòng + Show all; round-03/04-draft/log.md).
 * Nguồn tên, điểm, nhãn, lý do của thẻ = <table> 30 dòng đi sau [data-pain-map]. Tắt JS: chỉ còn bảng (SPEC §3.3).
 * Hình: pain-map-body.svg (theme: tải theo data-svg của slot), 1 hình, nút Front/Back đổi viewBox.
 * Khi lên site: file này + pain-map.css + pain-map-anchors.js thành asset theme, chỉ nạp ở bài có [data-pain-map].
 */
(function () {
  'use strict';
  var slot = document.querySelector('[data-pain-map]');
  if (!slot) return;
  var wrap = slot.nextElementSibling;
  while (wrap && !wrap.querySelector('table')) wrap = wrap.nextElementSibling;
  var table = wrap && wrap.querySelector('table');
  var src = slot.getAttribute('data-svg'), html = document.documentElement;
  /* Hỏng ở bất kỳ bước nào (tải hình lỗi, dựng lỗi): trả câu dẫn + bảng về sau slot, gỡ khung, gỡ class html.hi-pmap-js
     để CSS trong <head> thôi ẩn bảng. Tắt JS thì class không có từ đầu (script <head> không chạy). */
  function fail() {
    var r = slot.querySelector('.pmap'), tb = r && r.querySelector('.pmap-tablebox');
    if (tb) while (tb.lastChild) slot.parentNode.insertBefore(tb.lastChild, slot.nextSibling);
    if (r) slot.removeChild(r);
    html.classList.remove('hi-pmap-js');
  }
  if (!table || !src || !window.fetch) { fail(); return; }

  var GROUPS = [
    ['Head & Neck', ['Head', 'Face', 'Ears', 'Lips', 'Neck']],
    ['Arms & Hands', ['Armpit', 'Shoulder and Outer Bicep', 'Inner Bicep', 'Elbow', 'Forearm', 'Wrist', 'Hands, Knuckles, and Fingers', 'Palms']],
    ['Torso', ['Chest', 'Sternum', 'Ribs', 'Stomach', 'Hips', 'Groin']],
    ['Back', ['Back', 'Spine', 'Butt Crease']],
    ['Legs & Feet', ['Inner Thigh', 'Outer Thigh', 'Knee', 'Shin', 'Calves', 'Ankle', 'Feet and Toes', 'Bottom of the Foot']]
  ];
  /* Từ đồng nghĩa: cột 1 = SYN của demo (onpage-design/.../build.py, SPEC §8 dòng "Ô tìm", B.Long chốt 15/12);
     cột 2 = từ người tìm gõ có trong 02-research/query-ledger.md §3.3 + §3.5b (nguồn outline.md §1c luật 6 trỏ tới),
     chưa có ở demo. Bỏ "butt cheek": má mông đau ít hơn nếp, ra thẻ Butt Crease 7/10 là sai. Không bỏ từ nào của demo. */
  var SYN = {
    'Armpit': ['underarm, arm', ''],
    'Ribs': ['rib cage, side, rib, underboob', ''],
    'Groin': ['', ''],
    'Inner Thigh': ['thigh, leg', ''],
    'Chest': ['collarbone, pec', 'clavicle'],
    'Sternum': ['underboob, breastbone', ''],
    'Palms': ['palm, hand, inside of hand', ''],
    'Bottom of the Foot': ['sole, bottom of foot, foot sole', ''],
    'Spine': ['backbone, back', ''],
    'Neck': ['throat, nape', 'back of neck'],
    'Elbow': ['elbow ditch, arm', 'inner elbow'],
    'Knee': ['kneecap, back of knee, knee ditch, leg', ''],
    'Ankle': ['leg, foot', ''],
    'Shin': ['leg, shinbone', ''],
    'Head': ['scalp, skull, head', ''],
    'Face': ['cheek, forehead, head', ''],
    'Ears': ['ear, behind ear', ''],
    'Lips': ['lip, mouth', ''],
    'Butt Crease': ['glute, butt, buttock', 'buttocks'],
    'Hips': ['hip', ''],
    'Hands, Knuckles, and Fingers': ['hand, fingers, finger, knuckles, back of hand', ''],
    'Feet and Toes': ['foot, feet, toes, top of foot', ''],
    'Wrist': ['inner wrist, arm, hand', ''],
    'Inner Bicep': ['inner arm, bicep, arm', ''],
    'Stomach': ['belly, abdomen, tummy, abs', ''],
    'Calves': ['calf, leg, back of leg', ''],
    'Outer Thigh': ['thigh, side thigh, leg', ''],
    'Shoulder and Outer Bicep': ['shoulder, bicep, upper arm, deltoid, arm', 'outer arm'],
    'Forearm': ['arm, lower arm', 'inner forearm'],
    'Back': ['upper back, lower back, shoulder blade', 'tramp stamp']
  };
  /* 30 chấm của demo (toạ độ 1000x750 của SVG; chấm giữa thân nằm trên trục: trước x 134.5, sau x 378.5). */
  var PINS = [
    ['Face', 'f', 134.5, 200], ['Ears', 'f', 117, 212], ['Lips', 'f', 134.5, 224], ['Neck', 'f', 134.5, 247],
    ['Shoulder and Outer Bicep', 'f', 88, 272], ['Chest', 'f', 158, 285], ['Sternum', 'f', 134.5, 302],
    ['Armpit', 'f', 167, 312], ['Inner Bicep', 'f', 95, 318], ['Ribs', 'f', 167, 336.5], ['Stomach', 'f', 134.5, 345],
    ['Forearm', 'f', 83, 350], ['Hips', 'f', 103, 386], ['Groin', 'f', 134.5, 394],
    ['Wrist', 'f', 192, 376], ['Palms', 'f', 205, 399],
    ['Outer Thigh', 'f', 103, 436], ['Inner Thigh', 'f', 142, 440.5], ['Knee', 'f', 116.5, 484],
    ['Shin', 'f', 153.5, 507], ['Ankle', 'f', 116.5, 546], ['Feet and Toes', 'f', 153.5, 568],
    ['Head', 'b', 378.5, 206], ['Back', 'b', 402, 300], ['Spine', 'b', 378.5, 332], ['Elbow', 'b', 333, 335],
    ['Hands, Knuckles, and Fingers', 'b', 450, 398], ['Butt Crease', 'b', 378.5, 400],
    ['Calves', 'b', 359.5, 505], ['Bottom of the Foot', 'b', 359.5, 568]
  ];
  var VIEW = { f: { x0: 37 }, b: { x0: 281 } }, Y0 = 170, W = 195, H = 420;
  var ANCH = window.HI_PAIN_ANCHORS || [];
  var band = function (n) { return n <= 3 ? 'low' : n <= 6 ? 'mod' : n <= 9 ? 'high' : 'sev'; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var sheetMQ = window.matchMedia('(max-width: 899px)');

  /* Dựng khi đã có hình (svgText = nội dung pain-map-body.svg). */
  function build(svgText) {
    /* 1. Đọc bảng: chữ của thẻ = chữ của dòng bảng. */
    var Z = {}, order = [], groupOf = {}, sideOf = {};
    GROUPS.forEach(function (g) { g[1].forEach(function (n) { groupOf[n] = g[0]; }); });
    PINS.forEach(function (p) { sideOf[p[0]] = p[1]; });
    Array.prototype.forEach.call(table.tBodies[0].rows, function (tr) {
      var c = tr.cells, name = c[0].textContent.trim(), score = parseInt(c[1].textContent, 10), b = band(score);
      Z[name] = { name: name, score: score, band: b, cat: c[2].textContent.trim(), why: c[3].textContent.trim(), tr: tr,
        syn: (SYN[name] || ['', '']).join(', ').toLowerCase().split(/,\s*/).filter(Boolean) };
      order.push(name);
      tr.setAttribute('data-area', name);
      tr.className = 'pmap-' + b;
      c[1].innerHTML = '<span class="pmap-dot"></span>' + score;
      c[2].innerHTML = '<span class="pmap-cat">' + esc(Z[name].cat) + '</span>';
    });
    /* Toggle S3 của từng vùng (tiêu đề "Armpit (10/10)") cho link "See why". */
    var TOG = {};
    Array.prototype.forEach.call(document.querySelectorAll('details.hi-toggle .hi-toggle-title'), function (t) {
      var n = t.textContent.replace(/\s*\(.*$/, '').trim();
      if (Z[n]) TOG[n] = t.closest('details');
    });

    /* 2. Dựng khung. Bảng (và câu dẫn bảng) dời vào khung, dưới thang điểm. */
    var root = document.createElement('div');
    root.className = 'pmap';
    root.innerHTML =
      '<div class="pmap-tools">' +
        '<label class="pmap-search"><span class="pmap-sr">Find your spot</span>' +
        '<input type="search" placeholder="Find your spot, like ribs or forearm" autocomplete="off"></label>' +
        '<div class="pmap-chips" role="group" aria-label="Filter by body group">' +
          GROUPS.map(function (g) { return '<button type="button" class="pmap-chip" aria-pressed="false" data-group="' + esc(g[0]) + '">' + esc(g[0]) + '</button>'; }).join('') +
        '</div>' +
        '<p class="pmap-nomatch" hidden>No match. Try a nearby spot, like ribs or forearm.</p>' +
      '</div>' +
      '<div class="pmap-stage">' +
        '<div class="pmap-fig" role="group" aria-label="Tattoo pain map showing pain levels from 1 to 10 by body location, front and back">' +
          '<div class="pmap-side" role="group" aria-label="Body side"><button type="button" data-side="f">Front</button><button type="button" data-side="b">Back</button></div>' +
          '<div class="pmap-box">' + svgText + '<span class="pmap-tap" hidden></span></div>' +
        '</div>' +
        '<div class="pmap-card" aria-live="polite"></div>' +
      '</div>' +
      '<div class="pmap-scale" role="img" aria-label="Pain scale: 1 to 3 low, 4 to 6 moderate, 7 to 9 high, 10 severe"><div class="pmap-scale-bar">' +
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (n) { return '<span class="pmap-' + band(n) + '">' + n + '</span>'; }).join('') +
        '</div><div class="pmap-scale-lab"><span style="flex:3">Low</span><span style="flex:3">Moderate</span><span style="flex:3">High</span><span style="flex:1">Severe</span></div></div>' +
      /* Bảng gập sau 1 nút (B.Long 16/12 "Gập sau 1 nút"): bảng vẫn nằm trong HTML; đang lọc thì hiện các dòng khớp. */
      '<button type="button" class="pmap-more" aria-expanded="false" aria-controls="pmap-tablebox">View all 30 areas as a table</button>' +
      '<div class="pmap-tablebox" id="pmap-tablebox"></div>';
    slot.appendChild(root);
    var tbox = root.querySelector('.pmap-tablebox');
    for (var n = slot.nextElementSibling, nx; n; n = nx) { nx = n === wrap ? null : n.nextElementSibling; tbox.appendChild(n); }
    table.removeAttribute('data-cards'); /* bỏ luật thẻ mobile của theme; tắt JS thì thẻ theme vẫn chạy */
    table.classList.add('pmap-table');

    var box = root.querySelector('.pmap-box'), svg = box.querySelector('svg'), card = root.querySelector('.pmap-card'),
        input = root.querySelector('input'), nomatch = root.querySelector('.pmap-nomatch'), more = root.querySelector('.pmap-more'),
        chips = [].slice.call(root.querySelectorAll('.pmap-chip')), seg = root.querySelector('.pmap-side'), tap = root.querySelector('.pmap-tap');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    svg.removeAttribute('width'); svg.removeAttribute('height');

    /* Chấm: nút thật, Tab/Enter được (SPEC §3.3). */
    var pct = function (x, y, s) { return { l: ((x - VIEW[s].x0) / W * 100).toFixed(2) + '%', t: ((y - Y0) / H * 100).toFixed(2) + '%' }; };
    PINS.forEach(function (p) {
      var z = Z[p[0]];
      if (!z) { if (window.console) console.warn('pain map: chấm "' + p[0] + '" không khớp dòng bảng nào'); return; } /* SPEC §9 */
      var b = document.createElement('button'), at = pct(p[2], p[3], p[1]);
      b.type = 'button';
      b.className = 'pmap-pin pmap-' + z.band;
      b.style.left = at.l; b.style.top = at.t;
      b.setAttribute('data-area', z.name);
      b.setAttribute('data-side', p[1]);
      b.setAttribute('aria-label', z.name + ', ' + z.score + ' out of 10, ' + z.cat.toLowerCase());
      b.textContent = z.score;
      box.appendChild(b);
    });

    var side = 'f';
    function setSide(s) {
      side = s;
      root.setAttribute('data-side', s);
      svg.setAttribute('viewBox', VIEW[s].x0 + ' ' + Y0 + ' ' + W + ' ' + H);
      [].forEach.call(seg.children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-side') === s)); });
      tap.hidden = true;
    }

    /* 3. Chọn vùng. opt.keep = giữ mặt đang xem (bấm trên thân); opt.at = điểm neo để vẽ vòng đánh dấu. */
    function head(sheet) { card.classList.toggle('is-sheet', sheet); return sheet ? '<button type="button" class="pmap-close" aria-label="Close">×</button>' : ''; }
    function select(name, opt) {
      var z = Z[name]; if (!z) return;
      opt = opt || {};
      if (!opt.keep && sideOf[name] && sideOf[name] !== side) setSide(sideOf[name]);
      if (opt.at) { var at = pct(opt.at.x, opt.at.y, side); tap.style.left = at.l; tap.style.top = at.t; tap.hidden = false; }
      else tap.hidden = true;
      [].forEach.call(root.querySelectorAll('[data-area]'), function (el) { el.classList.toggle('is-on', el.getAttribute('data-area') === name); });
      mode = 'zone';
      card.innerHTML = head(sheetMQ.matches) + '<p class="pmap-card-name">' + esc(z.name) + '</p>' +
        '<p class="pmap-card-score"><span class="pmap-badge pmap-' + z.band + '">' + z.score + '/10</span> ' + esc(z.cat) + '</p>' +
        '<p class="pmap-card-why">' + esc(z.why) + '</p>' +
        (TOG[name] ? '<a class="pmap-card-link" href="#' + TOG[name].querySelector('.hi-toggle-h').id + '">See why ' + esc(z.name.toLowerCase()) + ' hurt' + (/s$/.test(z.name) ? '' : 's') + '</a>' : '');
    }
    var mode = 'empty';
    function resetCard() {
      mode = 'empty';
      card.classList.remove('is-sheet');
      card.innerHTML = '<p class="pmap-card-empty">Tap a body area to see its pain level.</p>' +
        '<div class="pmap-picks"><p class="pmap-picks-lab">Or start with one of these:</p>' + list(['Ribs', 'Chest', 'Forearm']) + '</div>';
    }
    function clear() { /* gõ ra 0 vùng: không để thẻ cũ đứng cạnh dòng "No match" */
      tap.hidden = true;
      [].forEach.call(root.querySelectorAll('.is-on'), function (el) { el.classList.remove('is-on'); });
      resetCard();
    }
    function list(names) {
      return '<ul class="pmap-matches">' + names.map(function (n) {
        var z = Z[n];
        return z ? '<li><button type="button" class="pmap-match" data-area="' + esc(n) + '"><span class="pmap-badge pmap-' + z.band + '">' + z.score + '</span>' + esc(n) + '</button></li>' : '';
      }).join('') + '</ul>';
    }
    function jump(d) {
      card.classList.remove('is-sheet');
      d.open = true;
      d.scrollIntoView({ behavior: 'smooth', block: 'start' });
      d.classList.add('pmap-flash');
      setTimeout(function () { d.classList.remove('pmap-flash'); }, 1600);
    }

    /* 4. Tìm + chip (lọc bảng, mờ chấm). Tầng tìm: trùng hẳn tên/từ đồng nghĩa → trọn từ → đầu từ đang gõ dở. */
    var group = '';
    /* Cách khớp chép nguyên demo.js (filter): tên chứa chữ gõ, hoặc 1 từ đồng nghĩa chứa chữ gõ, hoặc câu gõ chứa nguyên 1 từ
       đồng nghĩa ("my rib cage"). Từ chung "arm", "leg", "foot", "hand", "head", "back" ra danh sách (SPEC §8 "Ô tìm"). */
    function hit(n, q) {
      var z = Z[n];
      return z.name.toLowerCase().indexOf(q) > -1 || z.syn.some(function (s) {
        return s.indexOf(q) > -1 || (q.length > s.length && new RegExp('(^|\\s)' + s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(\\s|$)').test(q));
      });
    }
    function filter() {
      var raw = input.value.trim(), q = raw.toLowerCase();
      var keep = order.filter(function (n) { return (!q || hit(n, q)) && (!group || groupOf[n] === group); });
      var on = !!(q || group);
      root.classList.toggle('is-filtering', on);
      order.forEach(function (n) {
        var out = on && keep.indexOf(n) < 0;
        Z[n].tr.classList.toggle('is-out', out);
        [].forEach.call(box.querySelectorAll('.pmap-pin'), function (p) { if (p.getAttribute('data-area') === n) p.classList.toggle('is-dim', out); });
      });
      nomatch.hidden = !on || keep.length > 0;
      var sides = {};
      if (on) keep.forEach(function (n) { if (sideOf[n]) sides[sideOf[n]] = 1; });
      if (Object.keys(sides).length === 1) setSide(Object.keys(sides)[0]);
      if (q && keep.length === 1) select(keep[0]);
      else if (q && keep.length > 1) {
        mode = 'list';
        var lead = function (n) { return n.toLowerCase().indexOf(q) > -1 ? 0 : 1; };
        keep = keep.slice().sort(function (a, b) { return lead(a) - lead(b) || Z[b].score - Z[a].score; });
        card.innerHTML = head(sheetMQ.matches) + '<p class="pmap-card-name">' + keep.length + ' spots match "' + esc(raw) + '"</p>' + list(keep);
      } else if ((q && !keep.length) || (!q && mode === 'list')) clear();
    }
    input.addEventListener('input', filter);
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        var g = c.getAttribute('data-group');
        group = group === g ? '' : g;
        chips.forEach(function (x) { x.setAttribute('aria-pressed', String(x.getAttribute('data-group') === group)); });
        filter();
      });
    });
    more.addEventListener('click', function () {
      var open = root.classList.toggle('is-all');
      more.setAttribute('aria-expanded', String(open));
      more.textContent = open ? 'Hide the table' : 'View all 30 areas as a table';
    });

    /* 5. Bấm trên thân (B.Long 16/12): điểm bấm trên silhouette mặt đang xem → điểm neo gần nhất CÙNG mặt
       (81 điểm neo, pain-map-anchors.js, đã đo khớp màu vùng). Mặt sau chỉ có 8 chấm, nên lấy vùng theo điểm neo
       chứ không theo chấm gần nhất: bấm gáy ra Neck, không ra Head. Không đổi mặt. Điểm neo null (má mông) = không ra thẻ.
       Bấm trượt mép (ngón tay) → điểm neo gần nhất trong ~12px. */
    svg.addEventListener('click', function (e) {
      var m = svg.getScreenCTM(); if (!m) return;
      var pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
      var q = pt.matrixTransform(m.inverse());
      var onSil = !!(e.target.closest && e.target.closest('.pmap-sil'));
      var best = onSil ? Infinity : (window.matchMedia('(pointer: coarse)').matches ? 12 : 4) / m.a + 10, a = null;
      ANCH.forEach(function (p) {
        if (p.side !== side) return;
        var d = Math.sqrt((p.x - q.x) * (p.x - q.x) + (p.y - q.y) * (p.y - q.y));
        if (d < best) { best = d; a = p; }
      });
      if (a && a.area && Z[a.area]) select(a.area, { keep: true, at: a });
    });

    root.addEventListener('click', function (e) {
      var sb = e.target.closest('.pmap-side button');
      if (sb) { setSide(sb.getAttribute('data-side')); return; }
      if (e.target.closest('.pmap-close')) { clear(); return; }
      var l = e.target.closest('.pmap-card-link');
      if (l) { e.preventDefault(); var t = document.getElementById(l.getAttribute('href').slice(1)); if (t) jump(t.closest('details')); return; }
      var t2 = e.target.closest('.pmap-pin, .pmap-match, tbody tr');
      if (t2) select(t2.getAttribute('data-area'));
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && card.classList.contains('is-sheet')) clear(); });

    setSide('f');
    resetCard();
  }

  fetch(src, { credentials: 'same-origin' })
    .then(function (r) { if (!r.ok) throw new Error('pain map svg ' + r.status); return r.text(); })
    .then(function (t) {
      var k = t.indexOf('<svg');
      if (k < 0) throw new Error('pain map svg rỗng');
      build(t.slice(k).trim()); /* dựng lỗi cũng rơi xuống catch */
    })
    .catch(function (e) { fail(); if (window.console) console.warn(e); });
})();

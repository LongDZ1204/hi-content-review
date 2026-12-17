/**
 * Thử size trên cơ thể cho [hi_size_finder] (inc/post-shortcodes.php; B.Long 17/12/2026 "vẽ lên cơ thể").
 * Bộ số đọc từ data-size-finder (hi_size_finder_data(): thang F-D34, khoảng size theo vị trí = bảng M3).
 * Người đọc chọn vị trí → chọn size (cạnh dài nhất) hoặc gõ rộng × cao → hình vị trí đó (tay, chân, thân) hiện với
 * khung hình xăm vẽ đúng tỉ lệ; thẻ: size + bậc, câu vừa / nhỏ / to theo bảng M3. Nút in tờ đúng kích thước thật.
 * Hình là ảnh minh hoạ (assets/img/size-finder/), khung vẽ theo pixel mỗi inch đo trên từng ảnh; trang không in số đo cơ thể.
 * Lỗi bất kỳ: gỡ html.hi-szf-js, khung ẩn, bảng chart vẫn đủ.
 */
(function () {
	'use strict';
	var CM = 2.54, MIN = 0.25, MAX = 30, NS = 'http://www.w3.org/2000/svg';
	var PAGE = [7.25, 8.5]; /* vùng in an toàn của Letter và A4 sau lề 0.5 in, chừa chỗ chữ + thước 1 in */
	var LINE = '#11110F', INK = '#A85300';

	/* Hình cơ thể: ảnh nền trong suốt cắt từ bộ minh hoạ Gemini 17/12 (assets/img/size-finder/, cắt bằng
	   scripts/size-finder-img/cut.py của folder hyper-inkers). Toạ độ = pixel của ảnh cắt; ppi = pixel mỗi inch,
	   đo theo số đo người lớn trung bình (tay: vai → đầu ngón 31.4 in; chân: gối → gót 19.5 in; thân: đỉnh đầu → cằm 9 in).
	   leg-back = chân nhìn từ sau (hình 5, ảnh Gemini thứ 2): calf nằm ở bắp chân sau, không phải ống đồng (B.Long 17/12). */
	var FIG = {
		'arm': { w: 260, h: 847, ppi: 26.5 },
		'leg': { w: 186, h: 858, ppi: 21 },
		'leg-back': { w: 180, h: 858, ppi: 21.7 },
		'torso-front': { w: 453, h: 758, ppi: 23.9 },
		'torso-back': { w: 454, h: 758, ppi: 23.9 }
	};
	/* fig · tâm khung (px) · vùng nhìn (x, y, rộng, cao px) · bề ngang tối đa (inch) khi bấm chip: hình đi dọc tay/chân ·
	   fade = mép vùng nhìn mờ dần (t/b/l/r, tỉ lệ cạnh) ở chỗ vùng nhìn cắt ngang chi hoặc chỗ ảnh gốc bị cắt phẳng,
	   để chi "đi tiếp" ra ngoài khung thay vì đứt cụt (B.Long 17/12 "không bị cắt"). Ngoài vùng nhìn ảnh bị ẩn hẳn. */
	/* Nhóm vị trí: câu "Big for this spot" gợi ý vị trí cùng nhóm trước (cổ tay 8 in → forearm dạng full panel, không nhảy sang lưng). */
	var GROUP = { 'wrist': 'arm', 'forearm': 'arm', 'upper-arm': 'arm', 'chest': 'torso', 'ribs': 'torso', 'back': 'torso', 'thigh': 'leg', 'calf': 'leg' };
	var SPOT = {
		'wrist': { fig: 'arm', c: [139, 620], crop: [0, 445, 260, 402], w: 2.1, fade: { t: 0.16 } },
		'forearm': { fig: 'arm', c: [111, 495], crop: [0, 320, 260, 527], w: 2.9, fade: { t: 0.12 } },
		'upper-arm': { fig: 'arm', c: [85, 225], crop: [0, 0, 260, 430], w: 3, fade: { t: 0.05, b: 0.14, l: 0.12 } },
		'chest': { fig: 'torso-front', c: [154, 392], mid: 226, crop: [0, 0, 453, 758], w: 99, fade: { b: 0.1 } },
		/* ribs: dọc sườn bên trái hình (người mẫu bên phải), khung đi dọc thân nên bề ngang tối đa 2.5 in (giữ khung trong viền thân) (bảng M3: ribs, sides 4–8 in). */
		'ribs': { fig: 'torso-front', c: [136, 530], crop: [0, 230, 453, 528], w: 2.5, fade: { t: 0.1, b: 0.1 } },
		'back': { fig: 'torso-back', c: [227, 482], crop: [0, 0, 454, 758], w: 99, fade: { b: 0.1 } },
		'thigh': { fig: 'leg', c: [86, 255], crop: [0, 0, 186, 505], w: 5, fade: { t: 0.1, b: 0.12 } },
		'calf': { fig: 'leg-back', c: [88, 522], crop: [0, 340, 180, 518], w: 3.8, fade: { t: 0.14 } }
	};

	function fmt(n) {
		var r = Math.round(n * 10) / 10;
		return (r % 1 === 0 ? r.toFixed(0) : r.toFixed(1));
	}
	function el(tag, cls, text) {
		var e = document.createElement(tag);
		if (cls) { e.className = cls; }
		if (text != null) { e.textContent = text; }
		return e;
	}
	function sv(tag, attrs, text) {
		var e = document.createElementNS(NS, tag);
		Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
		if (text != null) { e.textContent = text; }
		return e;
	}
	function setup(root) {
		var d = JSON.parse(root.getAttribute('data-size-finder'));
		var st = { spot: d.start.spot, n: d.start.size, custom: null, unit: 'in' };
		var spotBtns = root.querySelectorAll('[data-spot]'), sizeBtns = root.querySelectorAll('[data-in]');
		var units = root.querySelectorAll('.szf-unit button'), inW = root.querySelector('.szf-w'), inH = root.querySelector('.szf-h');
		var box = root.querySelector('.szf-svg'), card = root.querySelector('.szf-card');
		var pBtn = root.querySelector('.szf-print'), pNote = root.querySelector('.szf-print-note');
		var spots = {};
		d.spots.forEach(function (s) { spots[s.key] = s; });

		function band(l) {
			for (var i = 0; i < d.bands.length; i++) {
				if (!d.bands[i].max || l < d.bands[i].max) { return d.bands[i].name; }
			}
			return d.bands[d.bands.length - 1].name;
		}
		function dims() {
			return st.custom ? st.custom : [Math.min(st.n, SPOT[st.spot].w), st.n];
		}
		function len(w, h) {
			return st.unit === 'cm' ? fmt(w * CM) + ' × ' + fmt(h * CM) + ' cm' : fmt(w) + ' × ' + fmt(h) + ' in';
		}

		function draw(w, h) {
			var sp = SPOT[st.spot], fg = FIG[sp.fig], cr = sp.crop, k = fg.ppi;
			var pw = w * k, ph = h * k, cx = (sp.mid && w > 6) ? sp.mid : sp.c[0], cy = sp.c[1];
			var x0 = cx - pw / 2, y0 = cy - ph / 2;
			/* Khung to hơn vùng nhìn: nới vùng nhìn để vẫn thấy cả khung tràn ra ngoài cơ thể. */
			var m = k * 0.6, u = Math.max(cr[2], cr[3]) / 100, fs = u * 4.4;
			var nx = Math.min(cr[0], x0 - m), ny = Math.min(cr[1], y0 - m);
			var nx2 = Math.max(cr[0] + cr[2], x0 + pw + m), ny2 = Math.max(cr[1] + cr[3], y0 + ph + fs * 2.6);
			var vw = nx2 - nx, vh = ny2 - ny;
			u = Math.max(vw, vh) / 100;
			fs = u * 4.4;
			var s = sv('svg', { viewBox: [nx, ny, vw, vh].map(function (v) { return v.toFixed(1); }).join(' '), role: 'img', 'aria-label': 'A ' + len(w, h) + ' tattoo drawn to scale on the ' + spots[st.spot].label.toLowerCase() });
			s.appendChild(fadeDefs(sp));
			var gv = sv('g', { mask: 'url(#szf-mv)' }), gh = sv('g', { mask: 'url(#szf-mh)' });
			gh.appendChild(sv('image', { href: d.img[sp.fig], x: 0, y: 0, width: fg.w, height: fg.h }));
			gv.appendChild(gh);
			s.appendChild(gv);
			s.appendChild(sv('rect', { x: x0, y: y0, width: pw, height: ph, rx: Math.min(pw, ph) * 0.08, fill: 'rgba(168,83,0,.22)', stroke: INK, 'stroke-width': u * 0.7, 'stroke-dasharray': (u * 2.2) + ' ' + (u * 1.3) }));
			var ly = y0 + ph + fs * 1.55, lab = len(w, h), tw = lab.length * fs * 0.56;
			s.appendChild(sv('rect', { x: cx - tw / 2 - fs * 0.45, y: ly - fs * 1.05, width: tw + fs * 0.9, height: fs * 1.45, rx: fs * 0.72, fill: LINE }));
			s.appendChild(sv('text', { x: cx, y: ly, 'text-anchor': 'middle', 'font-size': fs, 'font-weight': 700, fill: '#fff' }, lab));
			box.textContent = '';
			box.appendChild(s);
		}

		/* 2 mask: dọc (t/b) và ngang (l/r), mỗi cái 1 rect phủ đúng vùng nhìn tô gradient; ngoài rect = ẩn. */
		function fadeDefs(sp) {
			var f = sp.fade || {}, cr = sp.crop, defs = sv('defs', {});
			[['mv', 't', 'b', '0', '1'], ['mh', 'l', 'r', '1', '0']].forEach(function (a) {
				var g = sv('linearGradient', { id: 'szf-g' + a[0], x1: '0', y1: '0', x2: a[4] === '1' ? '0' : '1', y2: a[4] });
				var p = f[a[1]] || 0, q = f[a[2]] || 0;
				[[0, p ? 0 : 1], [p, 1], [1 - q, 1], [1, q ? 0 : 1]].forEach(function (st2) {
					g.appendChild(sv('stop', { offset: st2[0], 'stop-color': '#fff', 'stop-opacity': st2[1] }));
				});
				defs.appendChild(g);
				var m = sv('mask', { id: 'szf-' + a[0], maskUnits: 'userSpaceOnUse', x: cr[0], y: cr[1], width: cr[2], height: cr[3] });
				m.appendChild(sv('rect', { x: cr[0], y: cr[1], width: cr[2], height: cr[3], fill: 'url(#szf-g' + a[0] + ')' }));
				defs.appendChild(m);
			});
			return defs;
		}

		function verdict(l) {
			var sp = spots[st.spot], name = sp.label.toLowerCase();
			var range = (sp.noun || sp.label) + ' pieces run ' + sp.min + ' to ' + sp.max + ' inches.';
			if (l >= sp.min && l <= sp.max) { return ['Fits well.', range]; }
			if (sp.panel && l >= sp.panel[0] && l <= sp.panel[1]) { return ['Full panel size.', 'This covers most of the ' + name + ' (' + sp.panel[0] + ' to ' + sp.panel[1] + ' in).']; }
			if (l < sp.min) { return ['Small for this spot.', range + ' A piece this size reads as an accent here.']; }
			/* Vị trí khác chứa được size này (khoảng thường hoặc full panel); cùng nhóm với vị trí đang chọn xếp trước. */
			var alt = d.spots.filter(function (x) {
				return x.key !== sp.key && ((l >= x.min && l <= x.max) || (x.panel && l >= x.panel[0] && l <= x.panel[1]));
			}).sort(function (a, b) {
				return (GROUP[b.key] === GROUP[sp.key]) - (GROUP[a.key] === GROUP[sp.key]);
			}).slice(0, 2).map(function (x) {
				return x.label.toLowerCase() + (l >= x.min && l <= x.max ? '' : ' as a full panel');
			});
			return ['Big for this spot.', range + (alt.length ? ' Try the ' + alt.join(' or the ') + '.' : ' Plan it as a sleeve or a larger piece with your artist.')];
		}

		/* Mobile: chip 1 hàng lướt ngang (CSS). Kéo chip đang bật vào giữa hàng bằng scrollLeft của hàng,
		   không scrollIntoView (sẽ cuộn cả trang lúc tải). Hàng vừa khít thì không làm gì. */
		function showOn(row) {
			var on = row.querySelector('[aria-pressed="true"]'), over = row.scrollWidth > row.clientWidth + 1;
			row.classList.toggle('is-over', over);
			if (!on || !over) { return; }
			var x = on.offsetLeft - row.offsetLeft - (row.clientWidth - on.offsetWidth) / 2;
			row.scrollLeft = Math.max(0, Math.min(x, row.scrollWidth - row.clientWidth));
		}
		function render() {
			var wh = dims(), w = wh[0], h = wh[1], l = Math.max(w, h), v = verdict(l);
			card.textContent = '';
			var p = el('p', 'szf-size', st.unit === 'cm' ? fmt(l * CM) + ' cm' : fmt(l) + ' in');
			p.appendChild(el('span', 'szf-alt', st.unit === 'cm' ? ' (' + fmt(l) + ' in)' : ' (' + fmt(l * CM) + ' cm)'));
			card.appendChild(p);
			card.appendChild(el('p', 'szf-band', band(l)));
			p = el('p', 'szf-verdict');
			p.appendChild(el('b', '', v[0] + ' '));
			p.appendChild(document.createTextNode(v[1]));
			card.appendChild(p);
			card.appendChild(el('p', 'szf-hint', 'Your artist confirms the final size with a stencil on your skin.'));
			draw(w, h);
			spotBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-spot') === st.spot)); });
			sizeBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(!st.custom && +b.getAttribute('data-in') === st.n)); });
			[].forEach.call(root.querySelectorAll('.szf-chips'), showOn);
			var fits = (w <= PAGE[0] && h <= PAGE[1]) || (h <= PAGE[0] && w <= PAGE[1]);
			pBtn.disabled = !fits;
			pNote.textContent = fits ? 'Print at 100% (Actual size), cut it out, and tape it on the spot for a day.' : 'Too big for one sheet. Mark it on your skin with a tape measure instead.';
		}

		function readCustom() {
			var k = st.unit === 'cm' ? CM : 1;
			var w = parseFloat(String(inW.value).replace(',', '.')) / k, h = parseFloat(String(inH.value).replace(',', '.')) / k;
			if (isFinite(w) && isFinite(h) && w > 0 && h > 0) {
				st.custom = [Math.min(MAX, Math.max(MIN, w)), Math.min(MAX, Math.max(MIN, h))];
				render();
			}
		}
		function setUnit(u) {
			var k = (u === 'cm' ? CM : 1) / (st.unit === 'cm' ? CM : 1);
			[inW, inH].forEach(function (i) {
				var v = parseFloat(String(i.value).replace(',', '.'));
				if (isFinite(v)) { i.value = fmt(v * k); }
				i.step = u === 'cm' ? '0.5' : '0.25';
				i.min = u === 'cm' ? '0.5' : '0.25';
				i.max = u === 'cm' ? '76' : '30';
			});
			st.unit = u;
			units.forEach(function (x) { x.setAttribute('aria-pressed', String(x.getAttribute('data-unit') === u)); });
			render();
		}

		window.addEventListener('resize', function () { [].forEach.call(root.querySelectorAll('.szf-chips'), showOn); });
		spotBtns.forEach(function (b) { b.addEventListener('click', function () { st.spot = b.getAttribute('data-spot'); render(); }); });
		sizeBtns.forEach(function (b) {
			b.addEventListener('click', function () {
				st.n = +b.getAttribute('data-in');
				st.custom = null;
				inW.value = inH.value = '';
				render();
			});
		});
		units.forEach(function (u) { u.addEventListener('click', function () { setUnit(u.getAttribute('data-unit')); }); });
		inW.addEventListener('input', readCustom);
		inH.addEventListener('input', readCustom);

		pBtn.addEventListener('click', function () {
			var wh = dims(), w = wh[0], h = wh[1], pw = w, ph = h;
			if (pw > PAGE[0]) { pw = h; ph = w; } /* xoay khi chỉ vừa theo chiều dọc */
			var sh = el('div', 'szf-sheet');
			sh.appendChild(el('h1', '', 'Tattoo size test: ' + fmt(w) + ' × ' + fmt(h) + ' in (' + fmt(w * CM) + ' × ' + fmt(h * CM) + ' cm)'));
			sh.appendChild(el('p', '', 'Print at 100% or "Actual size", not "Fit to page". Check the 1-inch line below with a ruler first.'));
			var bx = el('div', 'szf-box', fmt(w) + ' × ' + fmt(h) + ' in');
			bx.style.width = pw + 'in';
			bx.style.height = ph + 'in';
			sh.appendChild(bx);
			var ck = el('div', 'szf-check');
			ck.appendChild(el('div', 'szf-inch', '1 inch (2.54 cm)'));
			sh.appendChild(ck);
			sh.appendChild(el('p', '', 'Cut on the dashed line, tape it on the spot, and look at it in a mirror for a day. Bring it to your consultation.'));
			document.body.appendChild(sh);
			document.documentElement.classList.add('szf-printing');
			var done = function () {
				document.documentElement.classList.remove('szf-printing');
				if (sh.parentNode) { sh.parentNode.removeChild(sh); }
				window.removeEventListener('afterprint', done);
			};
			window.addEventListener('afterprint', done);
			window.print();
		});

		render();
		root.classList.add('is-ready');
	}

	function init() {
		var root = document.querySelector('.szf[data-size-finder]');
		if (!root) { return; }
		try {
			setup(root);
		} catch (e) {
			document.documentElement.classList.remove('hi-szf-js');
		}
	}
	if (document.readyState === 'loading') {
		document.addEventListener('DOMContentLoaded', init);
	} else {
		init();
	}
}());

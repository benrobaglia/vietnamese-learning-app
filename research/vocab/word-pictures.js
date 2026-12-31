/* Pictures for the vocabulary words, by word id. Load after pictures.js, whose drawings are reused here.
   WORDPIX.of(id)       { svg, ground } or null when the word has no picture
   WORDPIX.clash(a, b)  true when two pictures are too close in meaning to stand side by side as quiz answers
   No picture contains the Vietnamese word, so none gives an answer away. Words that a drawing would only confuse
   (to want, busy, also, older sister ...) are left out on purpose. */
window.WORDPIX = window.PIX && (() => {
  const { place, person, family, ride, food, thing, sky } = PIX.sets, { clock, count } = PIX.make;
  const K = '#0F2420', J = '#0A7C5C', G = '#6DBF9F', Y = '#FFC53D', O = '#E0692F', W = '#FFFFFF', B = '#3F86B0', N = '#A9BDB6', M = '#8A5A3B', S = '#F0C19A', H = '#2B211D', P = '#BFE0EE', R = '#D1342B', A = '#8FA39C', D = '#7DBFDE';
  const green = '#D3ECE1', sun = '#FBE6B5', blue = '#D5E7F2', warm = '#FBE3AE', lilac = '#E7E3F1', air = '#CFE7F2';
  const r = (x, y, w, h, f, q = 0, more = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${more}/>`;
  const c = (x, y, q, f, more = '') => `<circle cx="${x}" cy="${y}" r="${q}" fill="${f}" ${more}/>`;
  const e = (x, y, a, b, f, more = '') => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${more}/>`;
  const p = (d, f, more = '') => `<path d="${d}" fill="${f}" ${more}/>`;
  const l = (d, s = K, w = 2.5) => `<path d="${d}" fill="none" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const t = (x, y, size, s, f = K) => `<text x="${x}" y="${y}" font-size="${size}" font-weight="800" text-anchor="middle" fill="${f}" font-family="inherit">${s}</text>`;
  const g = (x, y, k, inner) => `<g transform="translate(${x} ${y}) scale(${k})">${inner}</g>`;
  const turn = (a, x, y, inner) => `<g transform="rotate(${a} ${x} ${y})">${inner}</g>`;
  const edge = `stroke="${N}" stroke-width="1.6"`, floor = r(6, 84, 88, 4, K, 1);
  const wheel = (x, y, q) => c(x, y, q, K) + c(x, y, q * 0.42, N);
  const body = f => r(43, 54, 14, 16, S, 5) + p('M16 100c0-24 13-32 34-32s34 8 34 32z', f);
  const head = (mouth, eyes = c(43.5, 42, 2, K) + c(56.5, 42, 2, K)) => c(50, 42, 18, S) + eyes + mouth;
  const shortHair = p('M31 43c-3-19 7-27 19-27s22 8 19 27c-2-7-4-10-7-12-9 2-19 1-24-2-3 3-5 7-7 14z', H);
  const smile = l('M44 51q6 5 12 0', K, 2);
  const cloud = (x, y, k, f) => g(x, y, k, c(28, 40, 16, f) + c(48, 30, 20, f) + c(68, 40, 15, f) + r(14, 38, 68, 18, f, 9));
  const note = (x, y, f) => r(x, y, 56, 30, f, 3) + r(x + 4, y + 4, 48, 22, 'none', 2, `stroke="${W}" stroke-width="1.6"`) + c(x + 28, y + 15, 7.5, W) + t(x + 28, y + 19.6, 12, '₫', f);
  const coin = (x, y, q = 10) => c(x, y, q, Y) + c(x, y, q - 3, 'none', 'stroke="#D99A15" stroke-width="1.8"');
  const drop = (x, y, f = B) => l(`M${x} ${y}l-3 9`, f, 4);
  const front = (x, y, f) => r(x + 3, y + 22, 6, 7, K, 2) + r(x + 21, y + 22, 6, 7, K, 2) + p(`M${x + 6} ${y}h18l4 12H${x + 2}z`, f) + p(`M${x + 8} ${y + 3}h14l2.5 8h-19z`, P) + r(x, y + 11, 30, 14, f, 4) + c(x + 5.5, y + 17, 2.4, W) + c(x + 24.5, y + 17, 2.4, W) + r(x + 11, y + 17, 8, 3, K, 1);
  const sign = (inner, f = B) => r(47, 70, 6, 26, A) + c(50, 44, 36, f) + c(50, 44, 32, 'none', `stroke="${W}" stroke-width="2.4"`) + inner;
  const board = d => r(24, 60, 5, 32, M) + r(71, 60, 5, 32, M) + r(8, 22, 84, 44, J, 7) + l(d, W, 8);
  const paint = inner => inner + c(50, 50, 35, 'none', edge);
  const gauge = (f, top) => r(28, 10, 20, 66, W, 10, edge) + c(38, 77, 15, W, edge) + c(38, 77, 10.5, f) + r(34.5, top, 7, 77 - top, f, 3.5) + l('M53 22h6M53 34h6M53 46h6M53 58h6', A, 2.6);
  const rays = (x, y, a, b, f, w) => [...Array(8).keys()].map(i => `<path d="M${x} ${y - a}v${a - b}" stroke="${f}" stroke-width="${w}" stroke-linecap="round" transform="rotate(${i * 45} ${x} ${y})"/>`).join('');
  const flake = (x, y, q, f) => [0, 60, 120].map(a => turn(a, x, y, l(`M${x} ${y - q}v${2 * q}M${x - q * 0.3} ${y - q * 0.85}l${q * 0.3} ${q * 0.3} ${q * 0.3}-${q * 0.3}M${x - q * 0.3} ${y + q * 0.85}l${q * 0.3}-${q * 0.3} ${q * 0.3} ${q * 0.3}`, f, 3))).join('');
  const bedside = r(8, 30, 7, 56, M, 2) + r(86, 48, 6, 38, M, 2) + r(12, 62, 76, 14, W, 2, edge) + r(12, 74, 76, 6, M);
  const books = p('M50 74q-16-9-36-6v25q20-3 36 6 16-9 36-6V68q-20-3-36 6z', W, edge) + l('M50 74v24M22 76q10 0 20 4M22 83q10 0 20 4M78 76q-10 0-20 4M78 83q-10 0-20 4', N, 2);

  const X = {
    /* people */
    'ong-grandfather': [sun, body('#51645F') + p('M42 68l8 13 8-13z', W) + head(l('M46 57q4 3 8 0', K, 2)) + p('M32 46c-4-8-2-16 3-20 2 6 1 12 0 20zM68 46c4-8 2-16-3-20-2 6-1 12 0 20z', '#B9B9B9') + p('M36 26q14-9 28 0-14-3-28 0z', '#B9B9B9') + p('M40 52q5-5 10-2 5-3 10 2-5 4-10 1-5 3-10-1z', '#B9B9B9') + l('M39 36q4-2 8 0M53 36q4-2 8 0', '#B9B9B9', 2.6)],
    'ba-grandmother': [sun, person.older], 'gia-dinh-family': [sun, family.both], 'ba-dad': [sun, family.dad], 'ma-mom': [sun, family.mum], 'con-child': [sun, person.child],
    'sinh-vien-university-student': [sun, person.young + p('M50 5l36 13-36 13-36-13z', K) + p('M34 25v8q16 7 32 0v-8l-16 6z', K) + l('M50 18l28 5v14', Y, 2.6) + c(78, 39, 3, Y)],
    'giao-vien-teacher': [sun, r(4, 8, 92, 56, M, 3) + r(8, 12, 84, 48, J) + t(64, 34, 17, 'A B C', W) + l('M46 46h38', W, 2.6) + g(-4, 32, 0.68, person.mum) + l('M50 78l16-24', M, 3.4) + c(50, 79, 4.4, S)],
    'bac-si-doctor': [sun, body(W) + p('M41 68h18l-9 16z', B) + head(smile) + shortHair + l('M38 69q-3 17 8 19M62 69q3 12-2 17', K, 2.6) + c(60, 88, 4.4, N) + c(60, 88, 2, K) + c(47, 88.5, 2, K) + r(68, 82, 10, 3.4, R, 1) + r(71.3, 78.7, 3.4, 10, R, 1)],
    'ky-su-engineer': [sun, body(O) + p('M30 72l5 28h8l-6-31zM70 72l-5 28h-8l6-31z', Y) + head(smile) + p('M29 35q0-23 21-23t21 23z', Y) + r(24, 32, 52, 6, Y, 3) + p('M45 12h10v14H45z', '#D99A15') + turn(35, 84, 70, r(81, 58, 6, 30, A, 2) + c(84, 56, 8, A) + r(81.5, 46, 5, 10, sun))],
    /* numbers and money */
    ...Object.fromEntries(['mot-one', 'hai-two', 'ba-three', 'bon-four', 'nam-five', 'sau-six', 'bay-seven', 'tam-eight', 'chin-nine', 'muoi-ten'].map((id, i) => [id, [lilac, count(i + 1)]])),
    'tram-hundred': [lilac, t(50, 64, 40, '100')], 'ngan-thousand': [lilac, t(50, 61, 32, '1000')],
    'tien-money': [green, turn(-9, 40, 40, note(10, 22, G)) + note(26, 42, J) + coin(24, 78) + coin(42, 82) + coin(33, 66)],
    'tien-mat-cash': [green, [-26, 0, 26].map((a, i) => turn(a, 50, 96, r(34, 14, 32, 58, [G, J, '#2F9B78'][i], 3) + r(38, 18, 24, 50, 'none', 2, `stroke="${W}" stroke-width="1.6"`) + c(50, 43, 8, W) + t(50, 47.6, 12, '₫', J))).join('') + p('M28 100V82q0-12 12-12h22q12 0 12 12v18z', S) + l('M41 72v12M51 72v12M61 72v12', '#D9A57C', 2.2)],
    /* time */
    'gio-hour': [green, clock(180)], 'ruoi-half-past': [green, clock(510) + p('M50 12a38 38 0 0 1 0 76z', Y, 'opacity="0.5"')],
    'sang-morning': [air, sky.morning], 'trua-noon': [air, sky.noon], 'chieu-afternoon': [air, sky.afternoon], 'toi-evening': [air, sky.evening],
    'sinh-nhat-birthday': [sun, e(50, 84, 42, 6, W, edge) + r(16, 54, 68, 28, O, 6) + p('M16 60q0-8 8-8h52q8 0 8 8v4q-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0-4 7-8.5 0z', W) + r(28, 34, 44, 20, Y, 5) + [38, 50, 62].map(x => r(x - 2, 20, 4, 15, B, 1) + p(`M${x} 9q5 5 0 10-5-5 0-10z`, R)).join('')],
    /* food */
    'an-eat': [warm, body(Y) + head(e(50, 53, 5, 4, '#8A2F1B')) + shortHair + l('M55 55l30-14M57 59l31-9', M, 3.2) + p('M32 72q3-13 18-13t18 13z', W, edge) + p('M28 71h44q0 20-15 24H43q-15-4-15-24z', J)],
    'uong-drink': [warm, body(B) + head(e(51, 53, 3, 2.4, '#8A2F1B')) + shortHair + p('M60 62h26l-3 34H63z', '#E6F1F6', edge) + p('M61 72h24l-2 23H63z', O) + l('M74 80V60L53 53', R, 3)],
    'ca-phe-coffee': [warm, food.coffee], 'sua-milk': [warm, food.milk], 'da-ice': [warm, food.ice], 'tra-tea': [warm, food.tea], 'com-cooked-rice': [warm, food.rice], 'ca-fish': [warm, food.fish], 'cay-spicy': [warm, food.chilli],
    'pho-noodle-soup': [warm, l('M58 44L86 10M64 46l30-31', M, 3.4) + p('M6 48h88q0 24-26 37H32Q6 72 6 48z', W, edge) + r(34, 83, 32, 6, W, 2, edge) + l('M14 62q8 14 20 19M86 62q-8 14-20 19', B, 3) + e(50, 48, 44, 12, W, edge) + e(50, 48, 39, 9.5, '#D9A15C') + ['M18 49q5-6 10 0t10 0 10 0', 'M22 54q5-6 10 0t10 0 10 0', 'M26 44q5-5 10 0t10 0'].map(d => l(d, '#FFF7E6', 2.8)).join('') + e(66, 45, 10, 4, '#9A4B36') + e(72, 51, 9, 3.6, '#B26049') + e(56, 53, 5, 2.4, J) + e(44, 42, 4, 2, J) + e(60, 41, 3, 1.6, R)],
    'banh-mi-bread': [warm, turn(-18, 50, 50, r(6, 52, 88, 17, '#C97F32', 8.5) + p('M8 56q0-8 5-8 5-7 11 0 6-7 11 0 6-7 11 0 6-7 11 0 6-7 11 0 6-7 11 0 7-6 11 0 5 0 5 8z', J) + l('M18 50h14M40 50h12M62 50h16', O, 4) + r(6, 27, 88, 21, '#E3A452', 10.5) + l('M22 32l8 8M40 31l8 9M58 31l8 9M76 32l6 7', '#F6D9A8', 4))],
    'ga-chicken': [warm, p('M72 54q22-4 20-32-10 2-13 9-8 0-14 14z', J) + e(54, 58, 27, 20, W, edge) + p('M18 38L34 68l22-22-15-18z', W) + c(30, 36, 13, W) + c(25, 23, 4.6, R) + c(32, 20, 5.2, R) + c(39, 24, 4.6, R) + p('M18 33l-11 5 11 5z', Y) + e(21, 47, 3.4, 5.4, R) + c(27, 35, 2.2, K) + p('M46 54q16-8 28 4-9 16-24 9-6-4-4-13z', '#D9E3DF') + l('M47 77v11M41 88h11M62 77v11M56 88h11', O, 3.4)],
    'trung-egg': [warm, e(34, 46, 19, 25, '#EFCFA8') + e(28, 37, 5, 8, '#F8E5CE') + p('M44 70q0-18 18-17 8 1 14 1 18 0 17 17t-18 16q-6 5-14 1-17 0-17-18z', W, edge) + c(69, 69, 10, Y) + e(66, 66, 3, 2.2, '#FFE39B')],
    'tinh-tien-the-bill': [warm, p('M22 8h48v78l-6-5-6 5-6-5-6 5-6-5-6 5-6-5-6 5z', W, edge) + l('M30 20h32M30 30h18M58 30h4M30 39h18M58 39h4M30 48h18M58 48h4', N, 3) + l('M30 58h32', K, 2) + t(46, 72, 10, '90.000 ₫') + coin(78, 74, 13) + t(78, 79, 13, '₫', '#8A5A00')],
    /* getting around */
    'xe-may-motorbike': [blue, wheel(24, 74, 13) + wheel(78, 74, 13) + l('M71 38l7 36', K, 4.5) + p('M12 52q0-6 6-6h32q4 18 12 18h4L60 30h10l11 32q-2 8-12 8H40a16 16 0 0 0-31-4q-1-8 3-14z', O) + r(13, 39, 38, 8, K, 4) + l('M64 31l-11-5', K, 4.5) + c(71, 36, 4.6, Y) + l('M66 70a13 13 0 0 1 24-3', O, 4) + r(3, 88, 94, 3, K, 1)],
    'xe-dap-bicycle': [blue, [24, 76].map(x => c(x, 66, 18, 'none', `stroke="${K}" stroke-width="4"`) + c(x, 66, 2.6, K)).join('') + l('M24 66l16-28h26L50 66zM36 32l14 34M64 30l12 36', O, 4.4) + l('M29 31h14', K, 5.5) + l('M64 30l-3-8h11', K, 4) + c(50, 66, 5, K) + l('M50 66l5 10M51 77h8', K, 3) + r(3, 87, 94, 3, K, 1)],
    'xe-buyt-bus': [blue, ride.bus], 'xe-lua-train': [blue, ride.train], 'ga-train-station': [green, place.station],
    've-ticket': [blue, turn(-14, 50, 50, r(8, 28, 84, 44, Y, 5) + c(8, 50, 7, blue) + c(92, 50, 7, blue) + l('M66 33v3M66 42v3M66 51v3M66 60v3', '#B98512', 3) + g(18, 33, 0.36, ride.train) + l('M74 42h8M74 50h8M74 58h8', K, 3))],
    'san-bay-airport': [blue, r(14, 42, 9, 42, A) + p('M5 26h27l-5 17H10z', B) + p('M9 30h19l-2 8H11z', P) + r(16, 16, 5, 10, K) + r(36, 62, 58, 22, W) + r(33, 58, 64, 5, J, 1) + [41, 53, 65, 77].map(x => r(x, 68, 9, 9, P, 1)).join('') + floor + g(34, 0, 0.6, ride.plane)],
    'duong-road': [air, c(74, 24, 9, Y) + p('M0 48q26-18 52-6t48-6v64H0z', G) + p('M8 100L46 42h8l38 58z', A) + l('M50 96V84M50 74v-9M50 58v-6M50 47v-2', W, 4) + r(16, 48, 3, 10, M) + c(17.5, 44, 8, J) + r(82, 46, 3, 10, M) + c(83.5, 42, 8, J)],
    'di-thang-go-straight': [blue, sign(l('M50 66V25M35 39l15-15 15 15', W, 8))], 'queo-turn': [blue, sign(l('M38 66V50q0-12 12-12h15M55 24l14 14-14 14', W, 8))],
    'ben-trai-left': [blue, board('M76 44H26M40 30L25 44l15 14')], 'ben-phai-right': [blue, board('M24 44h50M60 30l15 14-15 14')],
    'ket-xe-traffic-jam': ['#B4C2BD', l('M50 4v92', W, 2.6) + front(12, 4, B) + front(58, 8, Y) + front(12, 36, O) + front(58, 40, J) + front(12, 68, Y) + front(58, 71, R)],
    'dung-lai-stop': [blue, r(47, 80, 6, 18, A) + p('M35 6h30l21 21v30L65 78H35L14 57V27z', R) + p('M36.5 10h27L82 28.500v27L63.5 74h-27L18 55.500v-27z', 'none', `stroke="${W}" stroke-width="2.6"`) + r(37, 28, 6, 24, W, 3) + r(44.5, 21, 6, 30, W, 3) + r(52, 22, 6, 30, W, 3) + r(59.5, 28, 6, 24, W, 3) + p('M37 44h28.500v7q0 15-14 15-9 0-13-8l-9-13q4-5 7.5 0z', W)],
    /* clothes, colours, sizes */
    'ao-shirt': [lilac, p('M34 14q16 11 32 0l27 15-10 20-12-6v45H29V43l-12 6L7 29z', B) + p('M34 14q16 11 32 0l4 2q-20 17-40 0z', '#2F6E94') + r(56, 40, 10, 11, '#2F6E94', 1.5)],
    'quan-trousers': [lilac, p('M27 10h46l7 80H57l-7-46-7 46H20z', '#3B5B7A') + r(27, 10, 46, 8, M, 1) + r(46, 10, 8, 8, Y, 1) + l('M50 18v26M31 24q1 8 8 8M69 24q-1 8-8 8', '#A9C2D8', 2)],
    'giay-shoes': [lilac, g(27, 2, 0.8, p('M4 72V34h17q3 11 15 15l28 9q12 4 12 14z', '#B9502A') + r(1, 71, 77, 10, W, 4, edge)) + p('M6 78V44h16q3 11 15 14l27 8q11 4 11 12z', O) + r(3, 77, 74, 10, W, 4, edge) + r(6, 44, 16, 6, Y, 2) + l('M29.5 56l-4 7M37.5 61l-4 7M46.5 63.5l-4 7', W, 3)],
    'non-hat': [lilac, l('M24 68q8 30 26 30t26-30', O, 3.4) + p('M50 10q4 0 6 4l40 48q1 5-6 7-40 12-80 0-7-2-6-7l40-48q2-4 6-4z', '#EBCB8B') + l('M36 34q14 5 28 0M25 47q25 8 50 0M14 60q36 11 72 0', '#C79B52', 2.6)],
    'do-red': [lilac, paint(c(50, 50, 34, R))], 'den-black': [lilac, paint(c(50, 50, 34, '#161616'))], 'trang-white': [lilac, paint(c(50, 50, 34, W))],
    'xanh-blue-or': [lilac, paint(p('M50 16a34 34 0 0 0 0 68z', '#2F7FD1') + p('M50 16a34 34 0 0 1 0 68z', '#2FA84F'))],
    'lon-big': [lilac, r(8, 26, 54, 60, O, 7) + r(74, 68, 18, 18, 'none', 3, `stroke="${A}" stroke-width="2.6" stroke-dasharray="4 3"`) + l('M35 5v13M28 12l7 7 7-7', K, 3.6)],
    'nho-small': [lilac, r(8, 26, 54, 60, 'none', 7, `stroke="${A}" stroke-width="2.6" stroke-dasharray="5 4"`) + r(74, 68, 18, 18, O, 3) + l('M83 44v15M76 53l7 7 7-7', K, 3.6)],
    /* places */
    'khach-san-hotel': [green, place.hotel], 'benh-vien-hospital': [green, place.hospital], 'truong-school': [green, place.school],
    'nha-house': [green, r(68, 16, 9, 20, M) + r(20, 44, 60, 40, W) + p('M8 48L50 12l42 36z', O) + r(28, 54, 15, 14, P, 1.5) + l('M35.5 54v14M28 61h15', W, 2) + r(54, 56, 16, 28, J, 1.5) + c(66, 71, 1.6, Y) + floor],
    'cong-ty-company': [green, r(16, 12, 40, 72, B, 2) + r(56, 36, 28, 48, '#5B7C93', 2) + [0, 1, 2, 3].map(y => [0, 1, 2].map(x => r(21 + 11 * x, 19 + 13 * y, 7, 8, y === 1 && x === 1 ? Y : P, 1)).join('')).join('') + [0, 1, 2].map(y => [0, 1].map(x => r(62 + 10 * x, 43 + 12 * y, 6, 7, x === y ? Y : P, 1)).join('')).join('') + r(29, 72, 14, 12, K, 1) + r(34, 4, 3, 9, K) + floor],
    'van-phong-office': [green, r(12, 10, 24, 20, P, 1.5, edge) + l('M24 10v20', W, 2.4) + r(6, 62, 88, 6, M, 1.5) + r(12, 68, 6, 22, M) + r(66, 68, 22, 22, '#A8764F') + l('M74 79h6', K, 2.6) + r(34, 28, 40, 27, K, 3) + r(37, 31, 34, 21, B, 1) + l('M42 38h16M42 44h22', W, 2.4) + r(50, 55, 8, 5, K) + r(44, 59, 20, 3, K, 1) + r(82, 50, 9, 12, O, 2) + l('M84 50l-2-11M88 50l3-10', J, 3) + r(14, 58, 15, 4, W, 1, edge)],
    'nha-ve-sinh-toilet': [blue, r(20, 16, 26, 38, W, 3, edge) + r(17, 12, 32, 7, W, 3, edge) + r(39, 23, 6, 3, A, 1.5) + p('M26 56h54q0 20-20 26l2 10H34l1-13q-9-8-9-23z', W, edge) + r(23, 50, 60, 7, A, 3.5) + c(78, 24, 9, W, edge) + c(78, 24, 3, A) + p('M69 24h-2v18h9V32q-6 0-7-8z', W, edge)],
    'bep-kitchen': [green, l('M38 16q-4-5 0-9M50 16q-4-5 0-9M62 16q-4-5 0-9', W, 3.4) + r(32, 28, 36, 20, O, 3) + r(29, 23, 42, 6, '#B9502A', 3) + c(50, 21, 2.6, K) + l('M32 36h-7M68 36h7', K, 4) + r(12, 48, 76, 38, '#DCE6EA', 3, edge) + r(12, 48, 76, 7, A, 2) + [24, 37, 63, 76].map(x => c(x, 60, 2.8, K)).join('') + r(24, 66, 52, 16, K, 2) + r(28, 69, 44, 10, '#F0A81E', 1)],
    'bien-sea': [air, c(74, 24, 11, Y) + r(0, 46, 100, 54, B) + p('M34 46h34l-7 11H41z', M) + p('M50 43V14L30 41z', W) + p('M54 43V20l14 21z', O) + l('M6 66q7-7 14 0t14 0 14 0M52 72q7-7 14 0t14 0 14 0M12 86q7-7 14 0t14 0 14 0', W, 3.4)],
    'nui-mountain': [air, c(20, 22, 8, Y) + p('M44 88L72 26l32 62z', '#7F9C90') + p('M72 26l9 17-6 5-4-5-6 5-1-6z', W) + p('M-6 88L34 14l40 74z', '#4F7466') + p('M34 14l12 22-7 7-6-7-7 7-3-8z', W) + p('M0 88q30-12 100-4v16H0z', J)],
    /* things in the house */
    'giuong-bed': [lilac, bedside + r(16, 50, 24, 13, W, 6, edge) + p('M42 74V58q0-6 6-6h34q6 0 6 6v16z', B) + l('M42 62h46', D, 3)],
    'chia-khoa-key': [lilac, turn(-38, 50, 50, c(26, 50, 19, Y) + c(24, 50, 8, lilac) + r(42, 45, 50, 10, Y, 3) + r(70, 52, 7, 13, Y, 1.5) + r(82, 52, 7, 16, Y, 1.5))],
    'cua-door': [lilac, r(24, 8, 52, 78, M, 2) + r(30, 14, 40, 72, '#C08552') + r(35, 20, 30, 24, '#A8703F', 2) + r(35, 52, 30, 26, '#A8703F', 2) + c(64, 48.5, 3.4, Y) + floor],
    'cua-so-window': [lilac, r(16, 12, 68, 66, M, 3) + r(22, 18, 56, 54, air) + c(62, 32, 7, Y) + p('M22 62q18-12 34-4t22-4v18H22z', G) + l('M50 18v54M22 45h56', M, 4.5) + p('M10 8h22q0 34-16 60H10zM90 8H68q0 34 16 60h6z', O) + r(6, 5, 88, 5, K, 2) + r(12, 78, 76, 6, M, 1.5)],
    'nuoc-nong-hot-water': [blue, r(8, 20, 9, 32, '#7F958D', 2) + p('M17 28h38q17 0 17 17v9H58v-7q0-5-5-5H17z', A) + r(30, 12, 24, 7, R, 3.5) + r(39, 18, 6, 11, '#7F958D') + r(60, 55, 10, 26, D) + e(65, 84, 24, 6, D) + l('M32 78q-5-7 0-13t0-13M46 74q-5-7 0-13t0-11M86 74q-5-7 0-13t0-13', R, 3.6)],
    'may-lanh-air-conditioner': [lilac, r(8, 14, 84, 32, W, 7, edge) + r(16, 35, 68, 5, A, 2.5) + c(82, 23, 2.6, J) + l('M16 24h20', N, 2.6) + l('M26 54q-7 8 0 16t0 16M74 54q-7 8 0 16t0 16', B, 4) + flake(50, 70, 14, B)],
    'tu-lanh-fridge': [lilac, r(26, 6, 48, 80, '#DCEAF1', 5, edge) + l('M26 34h48', A, 3) + r(32, 16, 4, 12, A, 2) + r(32, 42, 4, 20, A, 2) + r(54, 14, 10, 10, Y, 1) + r(48, 46, 14, 11, O, 1) + r(31, 86, 8, 4, K) + r(61, 86, 8, 4, K)],
    'ban-table': [lilac, r(8, 44, 84, 9, M, 2) + r(15, 53, 8, 36, M) + r(77, 53, 8, 36, M) + r(23, 53, 54, 6, '#6F4529') + p('M44 26h14l-3 18h-8z', B) + l('M51 26V12M51 22l-9-7M51 22l9-6', J, 2.6) + c(51, 10, 4.6, O) + c(41, 13, 4, R) + c(61, 14, 4, Y)],
    'dien-thoai-phone': [lilac, r(28, 5, 44, 90, K, 8) + r(32, 13, 36, 70, P, 2) + [[36, J], [47, O], [58, Y]].map(([x, f]) => r(x, 19, 8, 8, f, 2) + r(x, 31, 8, 8, f === J ? B : f === O ? R : G, 2)).join('') + c(50, 89, 2.6, N) + r(44, 8, 12, 2, N, 1)],
    'tin-tuc-news': [lilac, thing.newspaper],
    'hu-broken': [lilac, r(10, 20, 80, 52, K, 5) + r(15, 25, 70, 42, A, 1) + l('M48 25l-6 14 13 7-9 21M42 39l-20-6M42 39l-18 14M55 46l22-12M55 46l18 14', W, 2.6) + r(44, 72, 12, 8, K) + r(30, 79, 40, 5, K, 2) + p('M84 2l-9 13h7l-4 12 13-16h-7z', Y)],
    'on-noisy': [lilac, p('M14 40h16l28-22v62L30 58H14z', O) + r(10, 38, 8, 22, '#B9502A', 3) + p('M24 58h12l5 24H30z', '#B9502A') + l('M66 38q7 11 0 22M74 28q14 21 0 42M83 19q21 30 0 60', K, 4)],
    /* actions */
    'ngu-sleep': [lilac, bedside + r(15, 49, 28, 14, W, 7, edge) + c(34, 45, 13, S) + p('M21 46q-2-15 12-16 12 0 13 9-9 3-15 0-6 1-10 7z', H) + l('M31 46q2.5 2 5 0M40 46q2 2 4 0M36 52q2 1 4 0', K, 1.8) + p('M42 76V62q8-10 24-10 22 0 22 12v12z', B) + t(60, 40, 15, 'z', B) + t(71, 29, 20, 'z', B) + t(85, 17, 25, 'z', B)],
    'hoc-study': [sun, body(B) + head(l('M46 52q4 2 8 0', K, 2), l('M40.5 43q3 2.5 6 0M53.5 43q3 2.5 6 0', K, 2)) + shortHair + books],
    'thi-take-an': [sun, r(14, 8, 56, 80, W, 3, edge) + l('M22 18h30', K, 3.4) + [30, 46, 62].map((y, i) => r(21, y, 10, 10, 'none', 2, `stroke="${K}" stroke-width="2"`) + l(`M37 ${y + 5}h${[24, 18, 22][i]}`, N, 3)).join('') + l('M23 35l3 3 6-8M23 51l3 3 6-8', J, 3.4) + turn(38, 74, 58, r(69, 30, 10, 42, Y) + r(69, 24, 10, 7, R, 2) + p('M69 72h10l-5 13z', '#F6D9A8') + p('M72.2 80h3.600L74 85z', K))],
    'du-lich-travel': [blue, l('M38 30V16q0-5 5-5h14q5 0 5 5v14', K, 4.5) + r(16, 28, 68, 54, O, 8) + r(28, 28, 7, 54, '#B9502A') + r(65, 28, 7, 54, '#B9502A') + c(50, 48, 9, Y) + p('M42 64h16l-2 8H44z', W) + g(39, 37, 0.22, ride.plane) + c(28, 86, 5, K) + c(72, 86, 5, K)],
    'boi-swim': [air, c(80, 18, 9, Y) + p('M28 62q16-20 40-10l-8 14z', S) + l('M36 54Q44 28 66 36l10 14', S, 8) + c(26, 50, 12, S) + p('M14 48q0-13 12-13t12 13q-12-5-24 0z', R) + r(16, 47, 13, 6, K, 3) + r(0, 60, 100, 40, B) + l('M4 62q8-8 16 0t16 0 16 0 16 0 16 0 14 0', W, 4) + l('M14 78q7-6 14 0t14 0M56 86q7-6 14 0t14 0', D, 3.4)],
    'nhan-tin-text': [lilac, r(8, 14, 38, 76, K, 7) + r(12, 21, 30, 58, P, 2) + p('M38 14h48q8 0 8 8v18q0 8-8 8H60L48 58V48H38q-6 0-6-8V22q0-8 6-8z', J) + [50, 63, 76].map(x => c(x, 31, 4, W)).join('') + r(17, 62, 20, 10, W, 4)],
    /* weather */
    'nang-sunny': [air, rays(50, 48, 42, 32, Y, 6) + c(50, 48, 24, Y) + cloud(44, 56, 0.56, W)],
    'mua-rain': [air, cloud(3, 4, 0.98, '#8DA6B4') + [22, 40, 58, 76].map((x, i) => drop(x, 66 + (i % 2) * 6) + drop(x - 6, 82 + (i % 2) * 5)).join('')],
    'gio-wind': [air, l('M8 36h50q13 0 13-11T59 15q-9 0-10 8M8 52h70q13 0 13 11T79 75q-9 0-10-8M8 68h36q11 0 11 9t-10 9q-7 0-8-6', B, 6) + p('M78 26q12-6 16 4-10 6-16-4z', J) + p('M14 18q8-8 14 0-6 8-14 0z', G)],
    'bao-storm': ['#A9BAC8', cloud(2, 0, 1, '#4B6070') + p('M54 48L36 72h13l-7 22 24-30H52l9-16z', Y) + [18, 30, 74, 86].map((x, i) => drop(x, 62 + (i % 2) * 8, '#2F6E94')).join('')],
    'nong-hot': [warm, gauge(R, 20) + rays(76, 34, 20, 14.5, O, 4) + c(76, 34, 10.5, O)],
    'lanh-cold': [air, gauge(B, 56) + flake(78, 34, 17, B)]
  };

  /* pairs that show nearly the same thing, or where one picture could pass for the other word */
  const near = [['ga-train-station', 'xe-lua-train'], ['queo-turn', 'ben-trai-left'], ['queo-turn', 'ben-phai-right'], ['queo-turn', 'di-thang-go-straight'], ['duong-road', 'di-thang-go-straight'], ['duong-road', 'ket-xe-traffic-jam'],
    ['tien-money', 'tien-mat-cash', 'tinh-tien-the-bill'], ['sinh-vien-university-student', 'hoc-study', 'thi-take-an', 'giao-vien-teacher', 'truong-school'], ['cong-ty-company', 'van-phong-office', 'khach-san-hotel'], ['ngu-sleep', 'giuong-bed'],
    ['da-ice', 'lanh-cold', 'may-lanh-air-conditioner'], ['nang-sunny', 'nong-hot', 'trua-noon'], ['nang-sunny', 'sang-morning', 'chieu-afternoon'], ['mua-rain', 'bao-storm', 'gio-wind'], ['an-eat', 'com-cooked-rice'], ['an-eat', 'pho-noodle-soup'],
    ['uong-drink', 'sua-milk'], ['uong-drink', 'tra-tea'], ['uong-drink', 'ca-phe-coffee'], ['uong-drink', 'da-ice'], ['nong-hot', 'nuoc-nong-hot-water', 'bep-kitchen'], ['lanh-cold', 'tu-lanh-fridge'], ['ve-ticket', 'xe-lua-train'], ['xe-buyt-bus', 'ket-xe-traffic-jam'], ['dien-thoai-phone', 'nhan-tin-text'], ['gio-hour', 'ruoi-half-past'], ['bien-sea', 'boi-swim'], ['do-red', 'cay-spicy'],
    ['con-child', 'gia-dinh-family', 'ba-dad'], ['con-child', 'ma-mom'], ['san-bay-airport', 'du-lich-travel'], ['nha-house', 'cua-door'], ['hu-broken', 'dien-thoai-phone']];
  const pairs = new Set(near.flatMap(s => s.flatMap(a => s.filter(b => b !== a).map(b => a + ' ' + b))));
  const of = id => Object.hasOwn(X, id) ? { ground: X[id][0], svg: `<svg aria-hidden="true" viewBox="0 0 100 100">${X[id][1]}</svg>` } : null;
  return { of, clash: (a, b) => pairs.has(a + ' ' + b), ids: Object.keys(X), near };
})();

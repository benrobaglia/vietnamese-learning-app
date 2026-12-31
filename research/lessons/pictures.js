/* Pictures for the lesson player.
   PIX.meet(en)              the picture for a new phrase, or null
   PIX.options(q, options)   one picture per answer, or null when any answer has none, or two would look alike
   Pictures are found from the English text already in lessons.json, so the lesson data does not change.
   Every drawing is 100 x 100 and sits on its own light ground, so it looks the same in light and dark mode. */
window.PIX = (() => {
  const K = '#0F2420', J = '#0A7C5C', G = '#6DBF9F', Y = '#FFC53D', O = '#E0692F', W = '#FFFFFF', B = '#3F86B0', N = '#A9BDB6', M = '#8A5A3B', S = '#F0C19A', H = '#2B211D', P = '#BFE0EE';
  const GROUND = { place: '#D3ECE1', person: '#FBE6B5', ride: '#D5E7F2', food: '#FBE3AE', thing: '#E7E3F1', clock: '#D3ECE1', cal: '#FBE6B5', tag: '#D5E7F2', count: '#E7E3F1', street: '#D3ECE1', family: '#FBE6B5', sky: '#CFE7F2' };
  const r = (x, y, w, h, f, q = 0, more = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${more}/>`;
  const c = (x, y, q, f, more = '') => `<circle cx="${x}" cy="${y}" r="${q}" fill="${f}" ${more}/>`;
  const e = (x, y, a, b, f, more = '') => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${more}/>`;
  const p = (d, f, more = '') => `<path d="${d}" fill="${f}" ${more}/>`;
  const l = (d, s = K, w = 2.5) => `<path d="${d}" fill="none" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const t = (x, y, size, s, f = K) => `<text x="${x}" y="${y}" font-size="${size}" font-weight="800" text-anchor="middle" fill="${f}" font-family="inherit">${s}</text>`;
  const g = (x, y, k, inner) => `<g transform="translate(${x} ${y}) scale(${k})">${inner}</g>`;
  const edge = `stroke="${N}" stroke-width="1.6"`;
  const wheel = (x, y, q = 9) => c(x, y, q, K) + c(x, y, q * 0.42, N);
  const steam = x => l(`M${x} 30q-5-6 0-11t0-11`, W, 3);

  /* ---- places ---- */
  const place = {
    station: r(14, 38, 72, 40, W) + p('M6 39L50 12l44 27z', J) + c(50, 28, 7.5, W) + l('M50 24v4l3 2', K, 1.8) + r(20, 48, 12, 14, P, 2) + r(68, 48, 12, 14, P, 2)
      + r(35, 44, 30, 34, O, 7) + r(40, 50, 20, 11, P, 2) + c(41.5, 70, 2.6, Y) + c(58.5, 70, 2.6, Y) + r(8, 78, 84, 4, K, 1) + l('M38 82l-9 13M62 82l9 13M33 88h34', K, 2.6),
    busstop: r(4, 26, 74, 6, J, 2) + r(9, 30, 4, 50, J) + r(16, 42, 60, 30, B, 6) + r(21, 47, 12, 10, W, 2) + r(36, 47, 12, 10, W, 2) + r(51, 47, 20, 10, W, 2) + r(16, 61, 60, 3, Y)
      + wheel(30, 73, 7) + wheel(63, 73, 7) + r(86, 30, 3.6, 50, K) + r(79, 14, 18, 18, Y, 4) + r(83, 19, 10, 7, K, 1.5) + c(85.5, 27.5, 1.6, K) + c(90.5, 27.5, 1.6, K) + r(4, 80, 92, 4, K, 1),
    school: r(8, 46, 84, 36, W) + r(35, 34, 30, 48, Y) + p('M30 35l20-15 20 15z', O) + l('M50 20V5', K, 2) + p('M50 5h15l-4 4.5 4 4.5H50z', J) + c(50, 45, 5.5, W) + l('M50 42v3l2 1', K, 1.4)
      + [13, 24, 68, 79].map(x => r(x, 53, 8, 10, P, 1)).join('') + [13, 24, 68, 79].map(x => r(x, 68, 8, 8, P, 1)).join('') + p('M43 82V65a7 7 0 0 1 14 0v17z', M) + r(4, 82, 92, 4, K, 1),
    bank: p('M8 38L50 13l42 25z', J) + c(50, 29, 6, Y) + r(12, 38, 76, 6, G) + [17, 36, 55, 74].map(x => r(x, 46, 9, 28, W)).join('') + r(12, 74, 76, 5, G) + r(7, 79, 86, 6, J),
    hospital: r(20, 14, 60, 68, W, 3) + r(44, 20, 12, 30, J, 1.5) + r(35, 29, 30, 12, J, 1.5) + [26, 64].map(x => r(x, 56, 10, 9, P, 1) + r(x, 69, 10, 9, P, 1)).join('') + r(42, 60, 16, 22, B, 1.5) + l('M50 60v22', W, 1.6) + r(10, 82, 80, 4, K, 1),
    hotel: r(24, 12, 52, 70, B, 3) + r(29, 17, 42, 22, W, 3) + l('M34 35V22M34 31h32v4M66 31v-2a4 4 0 0 0-4-4H45v6', K, 2.6) + c(40, 26.5, 2.6, K) + [31, 45.5, 60].map(x => r(x, 45, 9, 8, Y, 1) + (x === 45.5 ? '' : r(x, 58, 9, 8, Y, 1))).join('')
      + r(38, 60, 24, 4, O, 1) + r(42, 64, 16, 18, K, 1) + r(14, 82, 72, 4, K, 1),
    postoffice: r(14, 44, 60, 38, W) + r(10, 38, 68, 8, O, 1.5) + r(26, 12, 36, 24, Y, 2.5) + l('M28 15l16 12 16-12', K, 2.4) + r(21, 53, 18, 13, P, 1.5) + r(48, 54, 16, 28, M, 1.5) + p('M80 82V58a6.5 6.5 0 0 1 13 0v24z', O) + r(82.5, 60, 8, 2.6, K, 1) + r(6, 82, 90, 4, K, 1),
    restaurant: r(14, 40, 72, 42, W) + [0, 1, 2, 3, 4, 5].map(i => { const f = i % 2 ? W : O; return r(11 + 13 * i, 22, 13, 18, f) + c(17.5 + 13 * i, 40, 6.5, f); }).join('')
      + r(20, 50, 38, 26, P, 2) + p('M27 62h24a12 11 0 0 1-24 0z', J) + l('M32 61l17-9M36 61l18-7', M, 2.2) + r(65, 52, 15, 30, M, 1.5) + c(68.5, 68, 1.4, Y) + r(6, 82, 88, 4, K, 1)
  };

  /* ---- people ---- */
  const face = (smile = 'M44 51q6 5 12 0') => c(50, 42, 18, S) + c(43.5, 42, 2, K) + c(56.5, 42, 2, K) + l(smile, K, 2);
  const body = f => r(43, 54, 14, 16, S, 5) + p('M16 100c0-24 13-32 34-32s34 8 34 32z', f);
  const person = {
    man: body(J) + p('M41 67l9 11 9-11 3 2-12 16-12-16z', W) + face() + p('M31 43c-3-19 7-27 19-27s22 8 19 27c-2-7-4-10-7-12-9 2-19 1-24-2-3 3-5 7-7 14z', H),
    older: c(50, 14, 8.5, '#8F8F8F') + c(50, 38, 22, '#8F8F8F') + body(O) + face('M43 51q7 6 14 0') + p('M32 40c1-14 9-19 18-19s17 5 18 19c-6-3-13-7-18-13-5 6-12 10-18 13z', '#A9A9A9')
      + '<g fill="none" stroke="#0F2420" stroke-width="1.8"><circle cx="43.5" cy="42" r="5.6"/><circle cx="56.5" cy="42" r="5.6"/><path d="M49 42h2"/></g>' + [38, 42, 46, 50, 54, 58, 62].map((x, i) => c(x, 71 + [0, 2.5, 4.2, 5, 4.2, 2.5, 0][i], 2, W)).join(''),
    young: p('M27 78c-2-20-2-34 1-44 4-12 12-17 22-17s18 5 22 17c3 10 3 24 1 44z', H) + body(B) + p('M43 68h14l-7 8z', W) + face() + p('M31 42c0-15 8-22 19-22s19 7 19 22c-5-3-9-8-11-13-6 6-16 11-27 13z', H),
    mum: c(50, 15, 7.5, H) + c(50, 38, 21.5, H) + body(O) + face('M43 51q7 6 14 0') + p('M31 42c1-15 9-21 19-21s18 6 19 21c-7-3-14-8-19-14-5 6-12 11-19 14z', H),
    child: body(Y) + face('M43 51q7 6 14 0') + p('M31 42c-2-17 7-24 19-24s21 7 19 24c-3-6-5-8-8-9-9 1-17 0-22-3-3 3-6 6-8 12z', H)
  };
  const family = {
    dad: g(-2, 8, 0.92, person.man) + g(54, 53, 0.47, person.child), mum: g(-2, 8, 0.92, person.mum) + g(54, 53, 0.47, person.child),
    both: g(-7, 22, 0.66, person.man) + g(41, 22, 0.66, person.mum) + g(30, 60, 0.4, person.child)
  };

  /* ---- getting around ---- */
  const car = f => p('M6 68V60q1-10 13-12l11-14q3-4 8-4h22q6 0 10 5l9 13q15 1 15 13v7z', f) + p('M27 48l8-11q2-2 5-2h7v13zM52 35h8q4 0 6 3l7 10H52z', P) + wheel(27, 69) + wheel(73, 69) + r(88, 55, 6, 5, W, 2) + r(4, 78, 92, 3, K, 1);
  const ride = {
    taxi: r(38, 18, 24, 11, K, 3) + t(50, 26.8, 8, 'TAXI', Y) + car(Y), car: car(O),
    coach: r(18, 18, 18, 11, M, 2) + r(39, 14, 20, 15, Y, 2) + r(62, 20, 14, 9, O, 2) + r(5, 29, 90, 43, J, 7) + [11, 27, 43, 59].map(x => r(x, 36, 13, 13, P, 2)).join('') + r(76, 36, 15, 20, P, 2) + r(5, 58, 90, 4, Y) + wheel(25, 73) + wheel(74, 73) + r(3, 83, 94, 3, K, 1),
    bus: r(7, 20, 86, 54, B, 7) + r(14, 24, 42, 8, K, 2) + r(17, 26.5, 20, 3, Y, 1) + [13, 29].map(x => r(x, 37, 13, 14, P, 2)).join('') + r(46, 37, 20, 34, P, 2) + l('M56 37v34', B, 2) + r(71, 37, 17, 16, P, 2) + r(7, 58, 37, 4, W) + wheel(26, 75) + wheel(76, 75) + r(3, 85, 94, 3, K, 1),
    train: p('M4 30h50q28 0 40 28 2 5 2 12H4z', J) + r(4, 56, 91, 5, Y) + [10, 25, 40].map(x => r(x, 37, 11, 12, P, 2)).join('') + p('M57 37q15 2 23 14H57z', P) + [15, 30, 52, 67, 82].map(x => c(x, 74, 5, K)).join('') + r(2, 80, 96, 3, K, 1) + l('M12 84v4M30 84v4M48 84v4M66 84v4M84 84v4', K, 3),
    plane: p('M12 50L5 26h11l17 24z', O) + p('M40 48l-8-20h9l22 20z', G) + p('M5 53q0-7 12-7h54q18 0 25 10-5 8-24 8H20Q5 64 5 53z', W, edge) + p('M80 49q8 2 12 6H79z', B) + [30, 39, 48, 57, 66].map(x => c(x, 53, 2.4, B)).join('') + p('M44 59L26 84h12l28-25z', J),
    pedicab: wheel(20, 74, 13) + wheel(72, 74, 13) + l('M20 74l16-18 18 12h20', K, 3.5) + p('M50 68V40h8v16h26v7q0 5-5 5z', O) + p('M48 42q0-22 22-22 12 0 18 8l-3 4q-7-5-14-4-13 1-14 14z', J) + l('M30 55h12', K, 4)
      + l('M36 50l9 12-4 13', B, 6) + l('M35 32l1 18', Y, 10) + l('M37 33l13 9', S, 4) + c(36, 21, 6.5, S) + p('M24 18L36 7l12 11z', M) + r(3, 88, 94, 3, K, 1),
    walk: l('M46 56l13 14 2 17h6', K, 7) + l('M45 56l-5 17-14 12 4 4', B, 7) + l('M49 33l-3 22', J, 15) + l('M50 34l14 10 9-3', S, 5) + l('M46 34L35 46l3 11', S, 5) + c(54, 17, 9, S) + p('M44 17c0-9 6-12 12-11 5 1 8 4 7 7-6 0-10 0-12 3-1 3-3 5-6 5z', H) + r(10, 91, 80, 3, K, 1)
  };

  /* ---- eating and drinking ---- */
  const plate = e(50, 60, 44, 22, W, edge) + e(50, 59, 33, 15, '#EEF4F1');
  const glass = 'M31 16h38l-6 68H37z';
  const food = {
    coffee: steam(34) + steam(48) + e(43, 81, 34, 6, N) + p('M16 42h54v14a22 22 0 0 1-22 22H38a22 22 0 0 1-22-22z', W, edge) + l('M71 47h4a8 8 0 0 1 0 16h-7', W, 6) + e(43, 43, 27, 6, '#4A2C1A') + g(76, 72, 1, e(0, 0, 8, 5.5, '#5B3620', 'transform="rotate(-30)"') + l('M-5 3Q0-2 5-3', '#2E190D', 1.6)) + g(88, 82, 1, e(0, 0, 8, 5.5, '#5B3620', 'transform="rotate(20)"') + l('M-5-2Q0 2 5 2', '#2E190D', 1.6)),
    tea: l('M20 44q-14 2-12 16t16 12', J, 5) + p('M58 58q12-2 14-20l8 2q-2 26-22 30z', J) + e(41, 58, 25, 21, J) + e(41, 38, 13, 3.6, G) + c(41, 32, 4, Y) + l('M26 56q3-9 11-11', G, 3) + p('M64 72h28q0 16-14 16T64 72z', W, edge) + e(78, 72.5, 13, 3, '#C98A2B') + l('M78 65q-4-4 0-8', W, 2.6),
    milk: p(glass, '#E6F1F6', edge) + p('M33 34h34l-4.4 48H37.4z', W) + e(50, 34, 17, 3.4, '#F7F7F2') + p('M70 84V52l5-9v-9h12v9l5 9v32z', W, edge) + r(74, 31, 14, 6, B, 2) + p('M73 60q6-6 9 0t7 2v14q-7 3-10-1t-6 1z', K),
    water: p(glass, '#E6F1F6', edge) + p('M32.6 30h34.8l-4.6 52H37.2z', '#7DBFDE') + e(50, 30, 17.4, 3.6, '#A9D8EC') + l('M42 42l2 28', W, 3) + p('M80 30q8 11 8 16a8 8 0 0 1-16 0q0-5 8-16z', '#7DBFDE'),
    beer: p('M20 86V46q0-7 5-11V10h12v25q5 4 5 11v40z', '#5C3A17') + r(24, 7, 14, 6, Y, 2) + r(20, 52, 22, 20, Y) + t(31, 65.5, 9, 'BIA') + l('M78 50h6a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5h-6', P, 5) + r(52, 40, 27, 46, '#F0A81E', 3) + c(56, 39, 7, W) + c(66, 36, 8, W) + c(76, 39, 7, W) + r(52, 39, 27, 7, W) + l('M60 56v20M70 56v20', Y, 3),
    ice: [[14, 46, -8], [50, 48, 10], [33, 18, 6]].map(([x, y, a]) => `<g transform="rotate(${a} ${x + 17} ${y + 17})">${r(x, y, 34, 34, '#A5D6EA', 7, 'stroke="#5FA9C9" stroke-width="2"') + r(x + 6, y + 6, 22, 22, '#CBE9F4', 5) + l(`M${x + 11} ${y + 18}v-7h7`, W, 3)}</g>`).join(''),
    rice: l('M62 40l28-26M68 43l27-21', M, 3.4) + p('M20 52q2-24 30-24t30 24z', W, edge) + [[36, 42], [46, 35], [58, 38], [64, 46], [48, 45]].map(([x, y]) => l(`M${x} ${y}l4 1`, N, 1.8)).join('') + p('M14 51h72q0 20-20 30H34Q14 71 14 51z', J) + r(35, 80, 30, 6, J, 2) + l('M22 60q3 8 10 13', G, 3),
    soup: steam(36) + steam(52) + l('M70 48l20-26', N, 5) + p('M6 48h88q0 24-26 36H32Q6 72 6 48z', O) + r(33, 82, 34, 6, O, 2) + e(50, 48, 44, 9, '#B9501F') + e(50, 48, 39, 7, '#F3D27A') + [[34, 47], [47, 51], [60, 46]].map(([x, y]) => e(x, y, 6, 2.6, J)).join('') + e(72, 50, 5, 2.4, O) + e(24, 49, 4, 2, W),
    meat: plate + p('M24 56q2-16 24-17 30-1 29 15-1 12-19 13-10 1-18 1-17 0-16-12z', '#B5452C') + p('M29 56q3-12 20-12 23 0 23 10', 'none', 'stroke="#F6D9C6" stroke-width="3.4" stroke-linecap="round"') + c(42, 56, 5.5, W) + c(42, 56, 2.4, '#F0C19A') + l('M54 54l10-1M52 60l13-1', '#8A2F1B', 2.4) + e(78, 66, 6, 3, J) + e(24, 68, 6, 3, J),
    fish: plate + p('M70 57l17-12q-3 12 0 24z', '#2F6E94') + p('M13 58q16-19 36-19 15 0 25 18-10 18-26 18-20 0-35-17z', B) + l('M31 48q6 9 0 20', W, 2.4) + c(23, 55, 2.8, W) + c(23, 55, 1.4, K) + ['M42 50q4 4 0 8', 'M52 48q4 5 0 9', 'M47 60q4 4 0 8', 'M58 57q4 4 0 8'].map(d => l(d, P, 2)).join('') + p('M40 40q8-9 18-7l-3 8z', '#2F6E94'),
    fishsauce: p('M16 86V44q0-6 6-10V16h12v18q6 4 6 10v42z', '#A8571C') + r(20, 10, 16, 8, O, 2) + r(16, 50, 24, 22, W) + p('M19 61q6-7 12 0l5-4v8l-5-4q-6 7-12 0z', B) + p('M50 60h44q0 22-22 22T50 60z', W, edge) + e(72, 60, 22, 6, W, edge) + e(72, 60.5, 18, 4.2, '#B7651F') + e(66, 60, 3.4, 1.7, '#D1342B') + e(78, 61, 3.4, 1.7, '#D1342B'),
    salt: `<g transform="rotate(38 46 40)">${p('M32 26h28l5 44H27z', W, edge) + p('M32 26a14 12 0 0 1 28 0z', N) + c(41, 20, 1.6, K) + c(46, 18, 1.6, K) + c(51, 20, 1.6, K) + r(31, 40, 30, 16, B, 2)}</g>` + [[72, 34], [78, 44], [70, 48], [80, 56], [73, 60], [82, 68], [76, 74]].map(([x, y]) => r(x, y, 3, 3, W, 0.6, edge)).join('') + p('M58 88q18-18 36 0z', W, edge),
    sugar: p('M14 54h60q0 30-30 30T14 54z', B) + e(44, 54, 30, 8, '#2F6E94') + [[24, 38, -8], [42, 32, 9], [55, 42, -14]].map(([x, y, a]) => `<g transform="rotate(${a} ${x + 8} ${y + 8})">${r(x, y, 16, 16, W, 2.5, edge)}</g>`).join('') + r(76, 70, 15, 15, W, 2.5, edge) + r(26, 82, 36, 5, B, 2),
    chilli: p('M66 24q12 10 4 28-10 24-52 32 26-16 32-36 4-18 16-24z', '#D1342B') + l('M62 34q4 14-10 28', '#F07A6A', 3.4) + p('M58 27q8-10 18 2-8 5-18-2z', J) + l('M68 24q0-9 10-13', J, 4.6)
  };

  /* ---- things to buy ---- */
  const thing = {
    watch: r(37, 4, 26, 92, M, 7) + c(50, 50, 28, Y) + c(50, 50, 22, W) + l('M50 50V36M50 50l10 6', K, 3.4) + r(77, 46, 6, 8, Y, 2) + [0, 90, 180, 270].map(a => `<path d="M50 31v4" stroke="${K}" stroke-width="2.2" transform="rotate(${a} 50 50)"/>`).join(''),
    pen: `<g transform="rotate(42 50 46)">${r(43, 4, 14, 58, B, 4) + r(43, 4, 14, 20, K, 4) + r(55, 8, 4, 20, Y, 2) + p('M43 62h14l-5 15h-4z', N) + p('M48 77h4l-2 6z', K)}</g>` + l('M26 88q10-9 18 0t18 0 18-2', K, 3),
    book: p('M22 20q0-8 8-8h50v68H30q-8 0-8 8z', J) + p('M30 80h50v10H30a5 5 0 0 1 0-10z', W, edge) + r(36, 26, 34, 22, Y, 2) + t(53, 42, 14, 'A–Z') + l('M28 14v66', G, 2.4),
    raincoat: p('M34 26Q36 8 50 8t16 18l18 12-7 24-9-4v28H32V58l-9 4-7-24z', Y) + p('M39 28q1-13 11-13t11 13q-11 9-22 0z', '#D99A15') + l('M50 34v50', '#D99A15', 2.6) + [46, 58, 70].map(y => c(54.5, y, 2, K)).join('') + [[10, 14], [22, 6], [84, 12], [92, 26], [8, 72], [90, 74]].map(([x, y]) => l(`M${x} ${y}l-2 7`, B, 3)).join(''),
    newspaper: p('M26 22h62v58a6 6 0 0 1-6 6H26z', N) + r(12, 14, 66, 72, W, 2, edge) + r(18, 20, 54, 10, K, 1) + r(18, 36, 26, 22, G) + p('M18 58l9-11 7 7 4-4 6 8z', J) + l('M50 38h21M50 45h21M50 52h21M50 58h14M18 66h53M18 72h53M18 78h36', N, 2.4)
  };

  /* ---- drawn from what the sentence says ---- */
  const spin = (a, y2, w) => `<path d="M50 50V${50 - y2}" stroke="${K}" stroke-width="${w}" stroke-linecap="round" transform="rotate(${a} 50 50)"/>`;
  const clock = m => c(50, 50, 44, J) + c(50, 50, 38, W) + [...Array(12).keys()].map(i => `<path d="M50 ${i % 3 ? 15.5 : 14.5}v${i % 3 ? 3.5 : 6}" stroke="${i % 3 ? N : K}" stroke-width="${i % 3 ? 2 : 3}" transform="rotate(${i * 30} 50 50)"/>`).join('') + spin(m / 2, 19, 6) + spin(m % 60 * 6, 29, 3.6) + c(50, 50, 4, O);
  const cal = n => r(14, 14, 72, 74, W, 8, edge) + p('M14 34V22a8 8 0 0 1 8-8h56a8 8 0 0 1 8 8v12z', O) + r(30, 7, 6, 15, K, 3) + r(64, 7, 6, 15, K, 3) + t(50, 74, 36, n);
  const tag = n => p('M5 50l17-25h66a7 7 0 0 1 7 7v36a7 7 0 0 1-7 7H22z', Y) + c(21, 50, 4.6, W) + l('M21 50Q6 38 10 18', K, 2) + t(60, 50 + [0, 11, 10, 9, 7][String(n).length], [0, 32, 29, 26, 21][String(n).length], n);
  const count = n => t(50, 44, 40, n) + [...Array(10).keys()].map(i => c(18 + 16 * (i % 5), 63 + 17 * (i > 4), 6, i < n ? J : W, i < n ? '' : edge)).join('');
  const tree = (x, y) => r(x - 2, y, 4, 12, M) + c(x, y - 5, 10, G);
  const street = (what, side) => side === 'end'
    ? p('M30 100l14-44h12l14 44z', '#8FA39C') + l('M50 96v-8M50 80v-6M50 67v-4', W, 2.6) + g(22, 2, 0.56, place[what]) + tree(12, 70) + tree(88, 70)
    : p('M34 100L44 18h12l10 82z', '#8FA39C') + l('M50 96V84M50 74V64M50 55v-7M50 40v-5M50 28v-3', W, 2.6) + g(side === 'left' ? -3 : 55, 28, 0.48, place[what]) + tree(side === 'left' ? 82 : 18, 44) + tree(side === 'left' ? 86 : 14, 78) + l(side === 'left' ? 'M50 92q0-12-14-12m5-6l-6 6 6 6' : 'M50 92q0-12 14-12m-5-6l6 6-6 6', O, 4);
  const hill = p('M0 82q24-14 52-6t48-4v28H0z', J);
  const sky = {
    morning: c(24, 62, 26, '#FBE6B5') + c(24, 62, 15, Y) + hill, noon: c(50, 26, 26, '#FBE6B5') + c(50, 26, 15, Y) + l('M50 3v-2M73 26h3M24 26h3M66 10l2-2M34 10l-2-2M66 42l2 2M34 42l-2 2', Y, 3.4) + hill,
    afternoon: c(78, 48, 26, '#F9CFA6') + c(78, 48, 15, O) + hill, evening: r(0, 0, 100, 100, '#1D3A57') + p('M62 14a22 22 0 1 0 20 32 18 18 0 0 1-20-32z', Y) + [[18, 18], [32, 40], [14, 54], [84, 16], [46, 14]].map(([x, y]) => c(x, y, 1.8, W)).join('') + p('M0 82q24-14 52-6t48-4v28H0z', '#0B4B3A')
  };

  /* ---- reading the English ---- */
  const ONES = 'zero one two three four five six seven eight nine ten eleven twelve'.split(' '), TENS = { twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
  function number(s) {
    if (/^\d+$/.test(s)) return +s;
    let sum = 0, part = 0;
    for (const w of s.toLowerCase().split(/[ -]/)) {
      if (w === 'and') continue; const i = ONES.indexOf(w);
      if (i > 0) part += i; else if (TENS[w]) part += TENS[w]; else if (w === 'hundred' && part) part *= 100; else if (w === 'thousand' && part) { sum += part * 1000; part = 0; } else return null;
    }
    return sum + part || null;
  }
  const PLACES = { 'railroad station': 'station', station: 'station', 'bus station': 'busstop', school: 'school', bank: 'bank', hospital: 'hospital', hotel: 'hotel', 'post office': 'postoffice', restaurant: 'restaurant' };
  const WHERE = Object.keys(PLACES).join('|');
  const pic = (group, svg, label, key) => ({ group, label: String(label), key: group + ':' + key, ground: GROUND[group], svg: `<svg aria-hidden="true" viewBox="0 0 100 100">${svg}</svg>` });
  const several = (id, n) => n === 1 ? food[id] : n === 2 ? g(0, 0, 0.56, food[id]) + g(44, 42, 0.56, food[id]) : g(25, -2, 0.5, food[id]) + g(0, 48, 0.5, food[id]) + g(50, 48, 0.5, food[id]);
  const WHO = { 'a man': ['man', 'a man'], 'an older or married woman': ['older', 'an older woman'], 'a young woman': ['young', 'a young woman'] };
  const RIDES = { taxi: 'taxi', car: 'car', pedicab: 'pedicab', train: 'train', plane: 'plane', airplane: 'plane', bus: 'bus', 'bus between towns': 'coach' };

  function time(s) {
    let m;
    if ((m = /^(?:About |At |(?:Oh! )?It's )?(\d{1,2}):(\d\d)(?: already)?[.!]?$/.exec(s))) return m[1] % 12 * 60 + +m[2];
    if ((m = /^(?:It's )?([a-z]+|\d+) o'clock\.?$/.exec(s))) { const h = number(m[1]); return h && h < 13 ? h % 12 * 60 : null; }
    if ((m = /^It's (a quarter|\d+) to (\d{1,2}):00\.$/.exec(s))) return (m[2] % 12 * 60 - (m[1] === 'a quarter' ? 15 : +m[1]) + 720) % 720;
    return null;
  }
  /* sentences where the picture shows the part that matters, for new phrases and for answers alike */
  function read(s) {
    let m; const at = time(s);
    if (at !== null) return { ...pic('clock', clock(at), `${Math.floor(at / 60) || 12}:${String(at % 60).padStart(2, '0')}`, at), at };
    if ((m = new RegExp(`^(?:That's |I'm going to |Well, how about going to )?the (?:\\(or a\\) |Majestic |Thanh-The )?(${WHERE})[.?]?$`, 'i').exec(s))) return pic('place', place[PLACES[m[1].toLowerCase()]], m[1].toLowerCase(), PLACES[m[1].toLowerCase()]);
    if ((m = new RegExp(`^The (${WHERE}) is (?:on the (left|right)|at the (end) of this street)\\.$`).exec(s))) { const side = m[2] || m[3]; return pic('street', street(PLACES[m[1]], side), side === 'end' ? m[1] : `${m[1]}, ${side}`, PLACES[m[1]] + side); }
    if ((m = /^(?:Hello \(to )?(a man|an older or married woman|a young woman)(?:\)\.)?$/.exec(s))) return pic('person', person[WHO[m[1]][0]], WHO[m[1]][1], WHO[m[1]][0]);
    if ((m = /^I'm going with (Dad|Mom|my folks|my father|my mother|my parents)\.$/.exec(s))) { const k = /Dad|father/.test(m[1]) ? 'dad' : /Mom|mother/.test(m[1]) ? 'mum' : 'both'; return pic('family', family[k], m[1].replace(/^my /, ''), k); }
    if ((m = /^(?:By |He's going by |Can you go to [\w-]+ by )?(taxi|car|pedicab|train|airplane|plane|bus between towns|bus)(?: \(in town\))?[.?]?$/.exec(s))) return pic('ride', ride[RIDES[m[1]]], m[1], RIDES[m[1]]);
    if (/^(On foot|Well, let's walk there\.)$/.test(s)) return pic('ride', ride.walk, 'on foot', 'walk');
    if ((m = /^(?:Bring me |I'm (?:ordering|drinking|having \(lit\. eating\)) |May I have )?(?:(a|two|three) (?:small |large )?(?:cup|glass|dish|dishes|bowl|bowls|bottles) of )?(fish sauce|coffee|tea|milk|water|beer|rice|soup|meat|fish|ice|salt|sugar)[.?]?$/i.exec(s))) {
      const n = { two: 2, three: 3 }[(m[1] || '').toLowerCase()] || 1, id = m[2].toLowerCase().replace(' ', ''); return pic('food', several(id, n), (n > 1 ? n + ' × ' : '') + m[2].toLowerCase(), id + n); }
    if ((m = /^I want to buy a (dictionary|watch|pen|rain coat)\.$/.exec(s))) { const id = { dictionary: 'book', 'rain coat': 'raincoat' }[m[1]] || m[1]; return pic('thing', thing[id], m[1], id); }
    if ((m = /^(?:(?:The|On the|Today is the|Tomorrow is the) )(\d{1,2}(?=st|nd|rd|th)|first)(?:st|nd|rd|th)?(?:, right\?|\.)?$/.exec(s))) { const n = m[1] === 'first' ? 1 : +m[1]; return n && n < 32 ? pic('cal', cal(n), 'the ' + s.match(/first|\d+\w+/)[0], n) : null; }
    if ((m = /^(?:(?:This|That) (?:one|pen|newspaper)(?:'s| is| costs) )(.+?)(?: piasters)?(?:, doesn't it\?|\.)$/.exec(s) || /^(.+) piasters\.$/.exec(s))) { const n = number(m[1]); return n && n < 10000 ? pic('tag', tag(n), n, n) : null; }
    if (ONES.indexOf(s) > 0 && ONES.indexOf(s) < 11) return pic('count', count(ONES.indexOf(s)), s, s);
    return null;
  }
  /* for a new phrase the English stands beside the picture, so a looser match is fine */
  function meet(s) {
    let m;
    if ((m = /^(?:Hello|Thank you|How are you\?|Fine, thank you|And you\?|Where are you going\?) \(to (a man|an older or married woman|a young woman)\)\.?$/.exec(s))) return pic('person', person[WHO[m[1]][0]], m[1], m[1]);
    if ((m = new RegExp(`^(?:And )?I'm going to the (${WHERE})(?:, too)?\\.(?: \\(polite\\))?$`).exec(s))) return read(`the ${m[1]}`);
    if ((m = /^You want to buy one (book|newspaper), don't you\?$/.exec(s))) return pic('thing', thing[m[1]], m[1], m[1]);
    if ((m = /^(morning|noon|afternoon|evening)(?:time)?(?: \(i\.e\.|$)/.exec(s))) return pic('sky', sky[m[1]], m[1], m[1]);
    if (/taking a taxi\?$/.test(s)) return read('taxi');
    if (/^That meat has red pepper/.test(s)) return pic('food', food.chilli, 'red pepper', 'chilli');
    return read(s);
  }
  function options(question, list) {
    const price = /price|total|cost|for both/i.test(question || '');
    const all = list.map(s => price && /^\d{1,4}$/.test(s) ? pic('tag', tag(+s), s, s) : read(s));
    if (all.some(x => !x || x.group !== all[0].group) || new Set(all.map(x => x.key)).size < list.length) return null;
    /* clock faces: every answer must be easy to read off, so whole five minutes and at least ten minutes apart */
    if (all[0].group === 'clock' && all.some((a, i) => a.at % 5 || all.some((b, j) => { const d = Math.abs(a.at - b.at); return j > i && Math.min(d, 720 - d) < 10; }))) return null;
    return all;
  }
  return { meet, options, sets: { place, person, family, ride, food, thing, sky }, make: { clock, cal, tag, count, street, several }, GROUND };
})();

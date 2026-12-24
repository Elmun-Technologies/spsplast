/**
 * Fasad konstruktori ("Fasadni o'zingiz tering") detallari. O'lchamlar mm da, bosma katalogdan.
 * `gw`/`gh` — 3D modelning x (eni) va z (bo'yi) o'qlari bo'yicha haqiqiy o'lchami; model shu o'lchamga keltiriladi.
 * `d` — chuqurlik. `size: null` — o'lchami hali tasdiqlanmagan ("so'rov bo'yicha"), modelda taxminiy.
 */
export type Cat = 'wall' | 'decor' | 'pilaster' | 'capital' | 'cornice' | 'trim' | 'lintel' | 'plinth' | 'wincap';
export type L3 = { uz: string; ru: string; en: string };
export type Piece = { id: string; cat: Cat; name: L3; size: string | null; gw: number; gh: number; d: number; fit?: number };

const n = (uz: string, ru: string, en: string): L3 => ({ uz, ru, en });
const P = (id: string, cat: Cat, name: L3, size: string | null, gw: number, gh: number, d: number, x: Partial<Piece> = {}): Piece => ({ id, cat, name, size, gw, gh, d, ...x });

export const PIECES: Piece[] = [
  P('tp-003', 'wall', n('Bilayn', 'Билайн', 'Beeline'), '300×600', 600, 300, 30),
  P('tp-001', 'wall', n('G‘isht', 'Кирпич', 'Brick'), '300×600', 600, 300, 30),
  P('tp-002', 'wall', n('Silliq', 'Гладкий', 'Smooth'), '300×600', 600, 300, 30),
  P('tp-004', 'wall', n('Kuba', 'Куба', 'Cuba'), '300×600', 600, 300, 30),
  P('tp-008', 'wall', n('3D', '3D', '3D'), '250×500', 500, 250, 35),
  P('tp-012', 'wall', n('Labirint', 'Лабиринт', 'Labyrinth'), '250×500', 500, 250, 35),
  P('tp-007', 'wall', n('G‘isht', 'Кирпич', 'Brick'), '250×500', 500, 250, 35),
  P('tp-009', 'wall', n('Brilliant', 'Бриллиант', 'Brilliant'), '250×500', 500, 250, 35),
  P('tp-006', 'wall', n('Dumaloq', 'Круглая', 'Rounded'), '250×500', 500, 250, 35),
  P('tp-005', 'wall', n('Qiya chetli', 'Прямая', 'Bevelled'), '250×500', 500, 250, 35),
  P('tp-010', 'wall', n('Bilayn, g‘ovak', 'Билайн, травертин', 'Beeline, travertine'), '250×500', 500, 250, 35),
  P('tp-011', 'wall', n('Silliq', 'Прямая', 'Smooth'), '200×400', 400, 200, 30),
  P('govak-ramkali', 'wall', n('G‘ovak tosh, ramkali', 'Пористый камень, рамка', 'Porous stone, framed'), null, 500, 250, 35),
  P('govak-tarqoq', 'wall', n('Tarqoq g‘ovakli tosh', 'Камень с порами', 'Scattered-pore stone'), null, 500, 250, 35),
  P('donador-tokchali', 'wall', n('Donador, yon tokchali', 'Фактурный, с полкой', 'Textured, side ledge'), '250×500', 500, 250, 35),
  P('bp-001', 'wall', n('Bilayn 40×120', 'Билайн 40×120', 'Beeline 40×120'), '400×1200', 1200, 400, 40),
  P('bp-002', 'wall', n('Bilayn 40×120, pog‘onali', 'Билайн 40×120, ступень', 'Beeline 40×120, stepped'), '400×1200', 1200, 400, 40),
  P('bp-003', 'wall', n('Bilayn, yoyli karnizli', 'Билайн с карнизом', 'Beeline with cornice'), '400×1200', 1200, 400, 41),
  P('bp-004', 'wall', n('Bilayn, donador', 'Билайн, фактурный', 'Beeline, textured'), '400×1200', 1200, 400, 40),
  P('bp-005', 'wall', n('Bilayn 30×120', 'Билайн 30×120', 'Beeline 30×120'), '300×1200', 300, 1200, 40),

  ...([1, 2, 8, 3, 4, 5, 6, 7] as const).map((k) => P(`fsd-00${k}`, 'decor', n(`Dekor 40×120`, `Декор 40×120`, `Decor 40×120`), '400×1200', 1200, 400, 45)),
  P('fsd-009', 'decor', n('Dekor, romb', 'Декор, ромб', 'Decor, diamond'), '500×1000', 1000, 500, 45),
  P('fsd-010', 'decor', n('Dekor, qirrali', 'Декор, грани', 'Decor, faceted'), '500×1000', 1000, 500, 56),
  P('fsd-011', 'decor', n('Dekor, to‘qima', 'Декор, плетёный', 'Decor, woven'), '500×1000', 1000, 500, 45),
  P('fsd-012', 'decor', n('Dekor, egri qirrali', 'Декор, лепестки', 'Decor, petals'), '400×800', 800, 400, 45),
  P('fsd-013', 'decor', n('Dekor, to‘lqin', 'Декор, волна', 'Decor, wave'), '400×800', 800, 400, 45),
  P('fsd-014', 'decor', n('Dekor, siniq chiziq', 'Декор, зигзаг', 'Decor, zigzag'), '400×800', 800, 400, 45),
  P('fsd-015', 'decor', n('Dekor, piramida', 'Декор, пирамида', 'Decor, pyramid'), '500×500', 500, 500, 60),
  P('fsd-016', 'decor', n('Olti qatorli g‘isht', 'Кирпич, 6 рядов', 'Six-row brick'), '500×500', 500, 500, 45),

  P('pl-012', 'pilaster', n('Ariqchali pilyastra', 'Рифлёная пилястра', 'Fluted pilaster'), '400×1200', 400, 1200, 40),
  P('pl-013', 'pilaster', n('Ariqchali pilyastra', 'Рифлёная пилястра', 'Fluted pilaster'), '500×1200', 500, 1200, 40),
  P('pl-011', 'pilaster', n('Ariqchali pilyastra', 'Рифлёная пилястра', 'Fluted pilaster'), '300×1200', 300, 1200, 60),
  P('pl-015', 'pilaster', n('Ramkali pilyastra', 'Пилястра с рамкой', 'Framed pilaster'), '500×1200', 500, 1200, 40),
  P('pl-010', 'pilaster', n('Ramkali pilyastra', 'Пилястра с рамкой', 'Framed pilaster'), '250×1200', 250, 1200, 60),
  P('pl-003', 'pilaster', n('Pilyastra 40×120', 'Пилястра 40×120', 'Pilaster 40×120'), '400×1200', 400, 1200, 40),
  P('pl-004', 'pilaster', n('Ariqchali panel', 'Рифлёная панель', 'Fluted panel'), '400×1200', 400, 1200, 40),
  P('pl-002', 'pilaster', n('Pilyastra, chetli', 'Пилястра с кантом', 'Edged pilaster'), '400×1200', 400, 1200, 40),
  P('pl-014', 'pilaster', n('Juft pog‘onali', 'Двойная ступень', 'Double step'), '400×1200', 400, 1200, 40),
  P('pl-005', 'pilaster', n('Juft pog‘onali', 'Двойная ступень', 'Double step'), '300×1200', 300, 1200, 60),
  P('pl-008', 'pilaster', n('Pilyastra 30×120', 'Пилястра 30×120', 'Pilaster 30×120'), '300×1200', 300, 1200, 60),
  P('pl-016', 'pilaster', n('Pilyastra, valikli', 'Пилястра с валиком', 'Beaded pilaster'), '300×1200', 300, 1200, 60),
  P('pl-007', 'pilaster', n('Pilyastra 20×120', 'Пилястра 20×120', 'Pilaster 20×120'), '200×1200', 200, 1200, 60),

  P('kpl-002', 'capital', n('Kapitel / baza', 'Капитель / база', 'Capital / base'), '125×250', 250, 125, 65, { fit: 200 }),
  P('kpl-003', 'capital', n('Kapitel / baza', 'Капитель / база', 'Capital / base'), '125×300', 300, 125, 65, { fit: 250 }),
  P('kpl-004', 'capital', n('Kapitel / baza', 'Капитель / база', 'Capital / base'), '125×350', 350, 125, 65, { fit: 300 }),
  P('kpl-008', 'capital', n('Yoyli kapitel', 'Капитель с выкружкой', 'Coved capital'), '125×350', 350, 125, 85, { fit: 300 }),
  P('kpl-005', 'capital', n('Kapitel / baza, baland', 'Капитель / база, высокая', 'Capital / base, deep'), '125×450', 450, 125, 85, { fit: 400 }),
  P('kpl-006', 'capital', n('Kapitel / baza, baland', 'Капитель / база, высокая', 'Capital / base, deep'), '125×550', 550, 125, 85, { fit: 500 }),
  P('kpl-001', 'wincap', n('Kapitel / baza', 'Капитель / база', 'Capital / base'), '125×200', 200, 125, 65, { fit: 150 }),
  P('kpl-007', 'wincap', n('Yonlari qaytma kapitel', 'Капитель с возвратом', 'Returned capital'), '125×200', 200, 125, 65, { fit: 150 }),

  P('krn-004_35', 'cornice', n('Karniz 35×120', 'Карниз 35×120', 'Cornice 35×120'), '350×1200', 1200, 350, 105),
  P('krn-005', 'cornice', n('Karniz, chuqur yoyli', 'Карниз, глубокая выкружка', 'Cornice, deep cove'), '350×1200', 1200, 350, 125),
  P('krn-007', 'cornice', n('Karniz, keng yoyli', 'Карниз, широкая выкружка', 'Cornice, wide cove'), '350×1200', 1200, 350, 115),
  P('krn-006', 'cornice', n('Karniz 50×120', 'Карниз 50×120', 'Cornice 50×120'), '500×1200', 1200, 500, 135),
  P('krn-011', 'cornice', n('Ravoqli naqshli karniz', 'Карниз с арками', 'Arcaded cornice'), '450×1200', 1200, 450, 115),
  P('krn-008', 'cornice', n('Karniz 30×120', 'Карниз 30×120', 'Cornice 30×120'), '300×1200', 1200, 300, 85),
  P('krn-009', 'cornice', n('Karniz 25×120', 'Карниз 25×120', 'Cornice 25×120'), '250×1200', 1200, 250, 75),
  P('krn-010', 'cornice', n('Karniz 20×120', 'Карниз 20×120', 'Cornice 20×120'), '200×1200', 1200, 200, 70),

  P('pl-009', 'trim', n('Nalichnik 18×120', 'Наличник 18×120', 'Window trim 18×120'), '180×1200', 180, 1200, 80),
  P('nl-001', 'trim', n('Tyaga 15×120', 'Тяга 15×120', 'Moulding 15×120'), '150×1200', 1200, 150, 60),
  P('nl-003', 'trim', n('Ikki ariqchali tyaga', 'Тяга, две канавки', 'Two-groove moulding'), '150×1200', 1200, 150, 60),
  P('nl-002', 'trim', n('Tyaga, pog‘onali', 'Тяга, ступень', 'Stepped moulding'), '150×1200', 1200, 150, 50),
  P('pl-006', 'trim', n('Pilyastra 10×120', 'Пилястра 10×120', 'Pilaster 10×120'), '100×1200', 100, 1200, 60),

  P('krn-004_18', 'lintel', n('Karniz 18×120', 'Карниз 18×120', 'Cornice 18×120'), '180×1200', 1200, 180, 65),
  P('krn-001', 'lintel', n('Karniz 18×120', 'Карниз 18×120', 'Cornice 18×120'), '180×1200', 1200, 180, 70),
  P('krn-002', 'lintel', n('Karniz, pog‘onali', 'Карниз, ступени', 'Stepped cornice'), '180×1200', 1200, 180, 55),
  P('krn-003', 'lintel', n('Karniz, bo‘rtma qirrali', 'Карниз с валиком', 'Beaded cornice'), '180×1200', 1200, 180, 60),
  P('krn-012', 'lintel', n('Karniz, yoyli', 'Карниз, выкружка', 'Coved cornice'), '180×1200', 1200, 180, 65),
  P('tishli-karniz', 'lintel', n('Tishli karniz', 'Карниз с зубцами', 'Dentil cornice'), null, 1200, 180, 65),

  P('sl-002', 'plinth', n('Sokol 75×40', 'Цоколь 75×40', 'Plinth 75×40'), '750×400', 400, 750, 40),
  P('sl-001', 'plinth', n('Sokol 75×50', 'Цоколь 75×50', 'Plinth 75×50'), '750×500', 500, 750, 40),
  P('sl-003', 'plinth', n('Sokol 60×40', 'Цоколь 60×40', 'Plinth 60×40'), '600×400', 400, 600, 40),
  P('sl-004', 'plinth', n('Sokol 80×60', 'Цоколь 80×60', 'Plinth 80×60'), '800×600', 800, 600, 42),
  P('sokol-bir', 'plinth', n('Sokol, bir bo‘limli', 'Цоколь, одна филёнка', 'Plinth, one panel'), null, 400, 750, 40),
  P('sokol-ikki', 'plinth', n('Sokol, ikki bo‘limli', 'Цоколь, две филёнки', 'Plinth, two panels'), null, 400, 750, 40),
];

export const BY_ID: Record<string, Piece> = Object.fromEntries(PIECES.map((p) => [p.id, p]));

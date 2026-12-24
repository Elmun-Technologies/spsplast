import type { Locale } from '@/lib/i18n';
import type { Cat, L3 } from './pieces.ts';

/** Konstruktor bo'limlari: bitta tab bir nechta detal turini boshqarishi mumkin (masalan, deraza: yon + tepa/ost). */
export const TABS: { key: string; cats: Cat[]; name: L3 }[] = [
  { key: 'wall', cats: ['wall'], name: { uz: 'Devor', ru: 'Стена', en: 'Wall' } },
  { key: 'decor', cats: ['decor'], name: { uz: 'Dekor', ru: 'Декор', en: 'Decor' } },
  { key: 'pilaster', cats: ['pilaster'], name: { uz: 'Pilyastra', ru: 'Пилястра', en: 'Pilaster' } },
  { key: 'capital', cats: ['capital', 'wincap'], name: { uz: 'Kapitel', ru: 'Капитель', en: 'Capital' } },
  { key: 'cornice', cats: ['cornice'], name: { uz: 'Karniz', ru: 'Карниз', en: 'Cornice' } },
  { key: 'window', cats: ['trim', 'lintel'], name: { uz: 'Deraza', ru: 'Окно', en: 'Window' } },
  { key: 'plinth', cats: ['plinth'], name: { uz: 'Sokol', ru: 'Цоколь', en: 'Plinth' } },
];

export const COLORS: { hex: string; name: L3 }[] = [
  { hex: '#dccfb8', name: { uz: 'Travertin', ru: 'Травертин', en: 'Travertine' } },
  { hex: '#eeebe4', name: { uz: 'Marmar', ru: 'Мрамор', en: 'Marble' } },
  { hex: '#a6a5a1', name: { uz: 'Kulrang', ru: 'Серый', en: 'Grey' } },
  { hex: '#54585f', name: { uz: 'Grafit', ru: 'Графит', en: 'Graphite' } },
];

type T = {
  title: string; seoTitle: string; desc: string; lead: string; loading: string; nogl: string; fail: string; parts: string; tray: string; color: string;
  fillPart: string; fillAll: string; clear: string; view: string; photo: string; hint: string; done: string; ask: string; depth: string; count: string;
  usedTitle: string; usedEmpty: string; pcs: string; request: string; more: string; band: string; open: string; aria: string; close: string; pick: string;
  wall: string; steps: string; glue: string; glueText: string; foam: string; foamText: string; panel: string; panelText: string;
};

export const TEXT: Record<Locale, T> = {
  uz: {
    title: 'Fasadni o‘zingiz tering',
    seoTitle: 'Fasad konstruktori: devorni 3D da o‘zingiz tering',
    desc: 'SPS qoliplaridan quyilgan termopanel, dekor, pilyastra, karniz va sokolni 3D uy devoriga Lego kabi tering, rangini tanlang va zayafka qoldiring.',
    lead: 'Uyingiz devorini, keyin mahsulotni tanlang va bo‘sh joylarga birma-bir tering. O‘lchamlar katalogdagidek.',
    loading: 'Uy yuklanmoqda…',
    nogl: 'Brauzeringiz 3D ni qo‘llamaydi. Boshqa brauzerda ochib ko‘ring.',
    fail: 'Model yuklanmadi. Internetni tekshirib, sahifani yangilang.',
    parts: 'Fasad qismlari', tray: 'Mahsulotlar', color: 'Rang',
    fillPart: 'Shu qismni terish', fillAll: 'Hammasini terish', clear: 'Tozalash', view: 'Boshlang‘ich ko‘rinish', photo: 'Rasmini olish',
    hint: 'Sariq joyni bossangiz, detal o‘rnatiladi. Yana bossangiz, olinadi. Mahsulotni devorga sudrab ham qo‘yish mumkin.',
    done: 'terildi', ask: 'o‘lchami so‘rov bo‘yicha', depth: 'chuqurligi', count: 'Terildi: {n} / {t}',
    usedTitle: 'Fasadingizdagi mahsulotlar', usedEmpty: 'Hali hech narsa terilmagan.', pcs: 'dona',
    request: 'Zayafka qoldirish', more: 'Mahsulot sahifasi', band: 'Uy devoriga termopanel, dekor, pilyastra va karnizlarni Lego kabi o‘zingiz terib ko‘ring.',
    open: 'Fasadda terib ko‘ring', aria: '3D uy fasadi. Detallarni pastdagi tugmalar bilan ham terish mumkin.', close: 'Yopish', pick: 'tanlash',
    wall: 'Uy devori nimadan', steps: 'O‘rnatish tartibi', glue: 'Yelim qatlami', glueText: 'Devorga yupqa qatlam, uning ustidan shpatel bilan yelim surtiladi.', foam: 'Penokley', foamText: 'OSB ustiga ko‘pik yelim surtiladi.', panel: 'Panel va bezaklar', panelText: 'Pastdan boshlab, qator surilib yopishtiriladi.',
  },
  ru: {
    title: 'Соберите фасад сами',
    seoTitle: 'Конструктор фасада: соберите стену в 3D',
    desc: 'Соберите 3D-фасад дома как Lego: термопанели, декор, пилястры, карнизы и цоколь из форм SPS. Выберите цвет и оставьте заявку.',
    lead: 'Выберите стену своего дома и изделие, затем ставьте его на свободные места стены по одному. Размеры — как в каталоге.',
    loading: 'Загружаем дом…',
    nogl: 'Ваш браузер не поддерживает 3D. Откройте страницу в другом браузере.',
    fail: 'Модель не загрузилась. Проверьте интернет и обновите страницу.',
    parts: 'Части фасада', tray: 'Изделия', color: 'Цвет',
    fillPart: 'Собрать эту часть', fillAll: 'Собрать всё', clear: 'Очистить', view: 'Начальный вид', photo: 'Сохранить фото',
    hint: 'Нажмите на жёлтое место, чтобы поставить деталь. Нажмите ещё раз, чтобы убрать. Изделие можно и перетащить на стену.',
    done: 'готово', ask: 'размер по запросу', depth: 'глубина', count: 'Собрано: {n} / {t}',
    usedTitle: 'Изделия вашего фасада', usedEmpty: 'Пока ничего не собрано.', pcs: 'шт.',
    request: 'Оставить заявку', more: 'Страница изделия', band: 'Поставьте термопанели, декор, пилястры и карнизы на стену дома сами, как Lego.',
    open: 'Собрать на фасаде', aria: '3D-фасад дома. Детали можно ставить и кнопками ниже.', close: 'Закрыть', pick: 'выбрать',
    wall: 'Из чего стена дома', steps: 'Порядок монтажа', glue: 'Слой клея', glueText: 'На стену наносят тонкий слой, поверх него клей шпателем.', foam: 'Клей-пена', foamText: 'На OSB наносят клей-пену.', panel: 'Панели и декор', panelText: 'Клеят снизу вверх, со смещением рядов.',
  },
  en: {
    title: 'Build your own facade',
    seoTitle: 'Facade builder: assemble a wall in 3D',
    desc: 'Assemble a 3D house facade like Lego: thermal panels, decor, pilasters, cornices and plinth cast in SPS molds. Pick a colour and send a request.',
    lead: 'Choose your house wall and a product, then place it on the empty spots of the wall one by one. Sizes match the catalog.',
    loading: 'Loading the house…',
    nogl: 'Your browser does not support 3D. Please open the page in another browser.',
    fail: 'The model did not load. Check your connection and reload the page.',
    parts: 'Facade parts', tray: 'Products', color: 'Colour',
    fillPart: 'Build this part', fillAll: 'Build everything', clear: 'Clear', view: 'Reset view', photo: 'Save a picture',
    hint: 'Tap a yellow spot to place a piece. Tap it again to remove it. You can also drag a product onto the wall.',
    done: 'done', ask: 'size on request', depth: 'depth', count: 'Placed: {n} / {t}',
    usedTitle: 'Products in your facade', usedEmpty: 'Nothing placed yet.', pcs: 'pcs',
    request: 'Send a request', more: 'Product page', band: 'Place thermal panels, decor, pilasters and cornices on a house wall yourself, like Lego.',
    open: 'Try it on a facade', aria: '3D house facade. Pieces can also be placed with the buttons below.', close: 'Close', pick: 'select',
    wall: 'What the house wall is made of', steps: 'Installation order', glue: 'Adhesive layer', glueText: 'A thin coat goes on the wall, then adhesive is spread over it with a trowel.', foam: 'Foam adhesive', foamText: 'Foam adhesive is applied to the OSB.', panel: 'Panels and decor', panelText: 'Bonded from the bottom up, each row offset.',
  },
};

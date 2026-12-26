# 2-katalog: UZ -> (RU, EN)
E={}
def add(s):
    for l in s.strip('\n').split('\n'):
        if not l.strip() or l.startswith('#'): continue
        p=[x.strip() for x in l.split(' ~ ')]; assert len(p)==3,l; E[p[0]]=(p[1],p[2])
add('''
Fasad qoliplari ~ Формы|для фасада ~ Facade|molds
KOMPANIYA HAQIDA ~ О КОМПАНИИ ~ ABOUT US
Zavod Toshkentda ~ Завод в Ташкенте ~ Factory in Tashkent
Stone Profy Servise (SPS) fasad dekori, trotuar plitkasi, yevropanjara va kichik meʼmoriy shakllar uchun plastik qoliplarni Toshkentdagi oʻz zavodida polipropilen (PP) va ABS plastikdan ishlab chiqaradi. ~ Stone Profy Servise (SPS) производит пластиковые формы для фасадного декора, тротуарной плитки, еврозаборов и малых архитектурных форм на своём заводе в Ташкенте из полипропилена (PP) и ABS-пластика. ~ Stone Profy Servise (SPS) makes plastic molds for facade decor, paving stones, concrete fences and garden architecture at its own factory in Tashkent from polypropylene (PP) and ABS plastic.
TAJRIBA ~ ОПЫТ ~ EXPERIENCE
OYIGA ~ В МЕСЯЦ ~ PER MONTH
OBYEKT ~ ОБЪЕКТОВ ~ PROJECTS
EKSPORT DAVLATI ~ СТРАН ЭКСПОРТА ~ EXPORT COUNTRIES
yil ~ лет ~ years
mm ~ мм ~ mm
m² ~ м² ~ m²
Zavoddan ~ С завода ~ From the factory
Vositachilarsiz: ishlab chiqarish, ombor va joʻnatish bir joyda. ~ Без посредников: производство, склад и отгрузка в одном месте. ~ No middlemen: production, warehouse and dispatch in one place.
Loyiha boʻyicha ~ Под ваш проект ~ For your project
Namunangiz yoki chizmangiz asosida qolip tayyorlaymiz. ~ Изготовим форму по вашему образцу или чертежу. ~ We make a mold from your sample or drawing.
Eksport ~ Экспорт ~ Export
Oʻzbekiston, MDH davlatlari va Afgʻonistonga yetkazib beramiz. ~ Доставляем по Узбекистану, в страны СНГ и Афганистан. ~ We deliver across Uzbekistan, the CIS and Afghanistan.
ISHLAB CHIQARISH · TOSHKENT ~ ПРОИЗВОДСТВО · ТАШКЕНТ ~ PRODUCTION · TASHKENT
DEVORLAR ~ СТЕНЫ ~ WALLS
Qanday devorga oʻrnatiladi ~ На какие стены монтируется ~ Which walls are suitable
Qolipda quyilgan panel va bezaklar quyidagi devorlarga oʻrnatiladi. ~ Панели и декор, отлитые в формах, монтируются на следующие стены. ~ Panels and decor cast in the molds can be fixed to these walls.
Samon devor ~ Саманная стена ~ Adobe wall
Loy devorning oʻziga oʻrnatiladi: yangi qurilishda ham, eski uyni yangilashda ham. ~ Монтируется прямо на глиняную стену: и в новостройке, и при обновлении старого дома. ~ Fixed straight to a clay wall, in a new build or when renewing an old house.
Gʻisht devor ~ Кирпичная стена ~ Brick wall
Toʻgʻridan-toʻgʻri gʻishtga, qurilish bosqichidayoq oʻrnatsa boʻladi. ~ Можно крепить прямо на кирпич уже на этапе строительства. ~ Can be fixed straight to brick, even during construction.
Shtukaturkali devor ~ Оштукатуренная стена ~ Plastered wall
Suvalgan tekis devorga toʻgʻridan-toʻgʻri oʻrnatiladi. ~ Монтируется прямо на ровную оштукатуренную стену. ~ Fixed straight to an even plastered wall.
Penoblok, gazoblok ~ Пеноблок, газоблок ~ Foam block, aerated concrete
Tayyor asosga toʻgʻridan-toʻgʻri oʻrnatiladi. ~ Монтируется прямо на готовое основание. ~ Fixed straight to a prepared base.
Shlakoblok ~ Шлакоблок ~ Cinder block
Tayyor asosga oson oʻrnatiladi. ~ Легко монтируется на готовое основание. ~ Easily fixed to a prepared base.
OSB panel ~ OSB-панель ~ OSB board
Koʻpik yelim (penokley) bilan yopishtiriladi. ~ Крепится на пеноклей. ~ Fixed with foam adhesive.
MONTAJ ~ МОНТАЖ ~ INSTALLATION
Orqasida nima bor va qanday oʻrnatiladi ~ Что внутри и как монтируется ~ What is behind it and how it is fixed
Devordan tashqariga qarab: devor, yelim, penoplast asos, yuz qatlami. ~ От стены наружу: стена, клей, основа из пенопласта, лицевой слой. ~ From the wall outwards: wall, adhesive, EPS foam base, face layer.
Devor ~ Стена ~ Wall
Yelim ~ Клей ~ Adhesive
Metall ilgak (agraf) ~ Крюк|(аграф) ~ Metal|hook
Penoplast asos ~ Пенопласт ~ EPS foam base
Termopanel ~ Термопанель ~ Thermal panel
Yuz qatlami ~ Лицевой слой ~ Face layer
Marmar kroshkadan: naqshi aniq, mustahkam. Namga va issiq-sovuqqa chidamli. ~ Из мраморной крошки: чёткий рисунок, прочность. Устойчив к влаге, жаре и холоду. ~ Marble chips: crisp pattern, strong. Resistant to moisture, heat and cold.
Orqadagi asos ~ Основа ~ Base
Yengil va issiqlikni saqlaydigan penoplast. Termopanellarda bazalt asos ham boʻladi. ~ Лёгкий теплоизоляционный пенопласт. У термопанелей бывает и базальтовая основа. ~ Light insulating EPS foam. Thermal panels are also available with a basalt base.
Oʻrnatish tartibi ~ Порядок монтажа ~ Installation steps
Devorni tayyorlash ~ Подготовка ~ Preparation
Devor tozalanadi va tekislanadi. ~ Стена очищается и выравнивается. ~ Clean and level the wall.
Joylashtirish ~ Раскладка ~ Layout
Elementlar pastdan yuqoriga teriladi: sokol, panellar, belbogʻlar, karnizlar. ~ Элементы укладываются снизу вверх: цоколь, панели, пояса, карнизы. ~ Work from bottom to top: plinth, panels, bands, cornices.
Mahkamlash ~ Крепление ~ Fixing
Elementlar yelimga oʻrnatiladi. Karniz va yirik elementlar metall ilgaklar bilan ham mahkamlanadi. ~ Элементы крепятся на клей. Карнизы и крупные элементы фиксируются ещё и аграфами. ~ Elements are glued. Cornices and large elements are also secured with metal hooks.
Choklar ~ Швы ~ Joints
Elementlar orasidagi choklar toʻldirilib, silliqlanadi. Fasad yaxlit koʻrinadi. ~ Швы между элементами заполняются и затираются. Фасад выглядит цельным. ~ Joints are filled and smoothed. The facade looks seamless.
Pardoz ~ Отделка ~ Finishing
Fasad tabiiy rangida qoladi yoki fasad boʻyogʻi bilan boʻyaladi. ~ Фасад остаётся в натуральном цвете или окрашивается фасадной краской. ~ The facade keeps its natural colour or is painted with facade paint.
Karniz: penoplast asos, yuz qatlami va metall ilgaklar ~ Карниз: пенопласт, лицевой слой и аграфы ~ Cornice: EPS base, face layer and metal hooks
YOʻRIQNOMA ~ КАК ПОЛЬЗОВАТЬСЯ ~ GUIDE
Katalogdan foydalanish ~ Как пользоваться каталогом ~ How to use this catalog
Buyurtma berish ~ Как заказать ~ How to order
Qolipning nomi, oʻlchami va bet raqamini ayting. Masalan: Karniz 35×120, 46-bet. ~ Назовите форму, её размер и номер страницы. Например: Карниз 35×120, стр. 46. ~ Tell us the mold name, size and page number. For example: Cornice 35×120, page 46.
Fasadda ~ На фасаде ~ On the facade
Chapda qolip, oʻngda bezakning fasaddagi koʻrinishi berilgan. Ayrim sahifalarda «3D maket» belgisi bor. Bu tasvirlarda bezakning nisbatlari va oʻrnatilgan joyi taxminiy. ~ Слева форма, справа вид изделия на фасаде. На некоторых страницах есть пометка «3D-макет»: пропорции и место установки там показаны примерно. ~ The mold is on the left, the element on a facade is on the right. Pages marked “3D model” show approximate proportions and placement.
Mahsulot va qolip ~ Изделие и форма ~ Product and mold
Kichik rasmda tayyor bezakni koʻrish mumkin. Qolipdagi boʻrtma tayyor buyumda botiq iz qoldiradi. ~ На малом фото показано готовое изделие. Выступ в форме даёт на изделии углубление. ~ The small picture shows the finished element. A raised part of the mold leaves a recess in the product.
Qolip rasmi ~ Фото формы ~ Mold picture
Karniz, pilyastra va sokol qoliplari asosan orqa tomondan, naqshli panellar ichki tomondan koʻrsatilgan: shakl shunda aniq koʻrinadi. Beton ichki tomoniga quyiladi. «3D» belgisi rasm qolip oʻlchami va yon kesimi boʻyicha chizilganini bildiradi. ~ Формы карнизов, пилястр и цоколей показаны в основном сзади, панели с рисунком — изнутри: так лучше видна форма. Бетон заливается внутрь. Пометка «3D»: изображение построено по размерам и профилю формы. ~ Cornice, pilaster and plinth molds are mostly shown from the back, patterned panels from the inside: the shape is clearer that way. Concrete is poured inside. “3D” means the image was built from the mold size and profile.
Boʻlimlar ~ Разделы ~ Sections
Bilayn ~ Билайн ~ Beeline
Fasad dekori ~ Фасадный декор ~ Facade decor
Karniz ~ Карниз ~ Cornice
Tyaga ~ Тяга ~ Moulding
Pilyastra va nalichnik ~ Пилястра и наличник ~ Pilaster and trim
Kapitel va baza ~ Капитель и база ~ Capital and base
Sokol ~ Цоколь ~ Plinth
Devor gʻishti ~ Стеновой кирпич ~ Wall brick
Oʻlchamlar ~ Размеры ~ Dimensions
L ~ L ~ L
B ~ B ~ B
H ~ H ~ H
T ~ T ~ T
D ~ D ~ D
Uzunlik ~ Длина ~ Length
En ~ Ширина ~ Width
Balandlik ~ Высота ~ Height
Mahsulot qalinligi ~ Толщина изделия ~ Product thickness
Qolip chuqurligi ~ Глубина формы ~ Mold depth
Oʻlchamlar millimetrda berilgan. Rasm yoki sxemadan oʻlcham olmang. «Soʻrov boʻyicha» yozilgan qoliplarning oʻlchamini menejer aytadi. ~ Размеры в миллиметрах. Не снимайте размеры с фото и схем. Если указано «по запросу», размер назовёт менеджер. ~ Dimensions are in millimetres. Do not scale from pictures. Where it says “on request”, a manager will confirm the size.
QR kod ~ QR-код ~ QR code
Telefon kamerasi bilan oching: mahsulot 3D uy devorida chiqadi, fasadni oʻzingiz terib koʻrasiz. ~ Откройте камерой телефона: изделие появится на 3D-доме, фасад можно собрать самому. ~ Open it with your phone camera: the element appears on a 3D house and you can build the facade.
# bo'limlar
Fasadni bir montajda ham bezaydi, ham isitadi. Penoplast yoki bazalt asos ustida bezakli yuz qatlami: gʻisht, tosh, silliq va geometrik naqshlar. ~ Отделка и утепление за один монтаж. Декоративный лицевой слой на пенопласте или базальте: кирпич, камень, гладкие и геометрические рисунки. ~ Finishing and insulation in one installation. A decorative face layer on EPS foam or basalt: brick, stone, smooth and geometric patterns.
Uzunligi 1200 mm yirik panellar. Katta yuzani tez yopadi, gorizontal chiziqlari fasadga sokin koʻrinish beradi. ~ Крупные панели длиной 1200 мм. Быстро закрывают большие плоскости, горизонтальные линии дают спокойный фасад. ~ Large panels 1200 mm long. They cover big surfaces quickly, and the horizontal lines give a calm facade.
Ajratib koʻrsatiladigan joylar uchun boʻrtma naqshlar: romb, toʻlqin, doira, piramida. Nur va soya fasadni jonlantiradi. ~ Рельеф для акцентных зон: ромб, волна, круги, пирамиды. Свет и тень оживляют фасад. ~ Relief for accent areas: diamond, wave, circles, pyramids. Light and shadow bring the facade to life.
Fasadni yakunlaydi va qavatlarga ajratadi. Balandligi 180 mm dan 500 mm gacha: yengil belbogʻdan tom ostidagi yirik karnizgacha. ~ Завершает фасад и делит его по этажам. Высота от 180 до 500 мм: от лёгкого пояса до крупного подкровельного карниза. ~ It finishes the facade and divides it by floors. Height from 180 to 500 mm: from a light band to a large eaves cornice.
Kengligi 150 mm ingichka profillar. Deraza va eshik atrofini hoshiyalaydi, fasad yuzalarini ajratadi. ~ Узкие профили шириной 150 мм. Обрамляют окна и двери, разделяют плоскости фасада. ~ Narrow profiles 150 mm wide. They frame windows and doors and divide the facade.
Kengligi 100 mm dan 500 mm gacha tik bezaklar. Burchaklarni, deraza oraliqlarini va kirish qismini ajratib koʻrsatadi. ~ Вертикальный декор шириной от 100 до 500 мм. Подчёркивает углы, простенки и входную группу. ~ Vertical decor 100 to 500 mm wide. It emphasises corners, piers between windows and entrances.
Pilyastraning tepasi va pastini yakunlaydi. Pilyastra shu bilan klassik ustun koʻrinishiga keladi. ~ Завершает пилястру сверху и снизу. С ней пилястра становится похожа на классическую колонну. ~ It finishes a pilaster at the top and bottom, giving it the look of a classic column.
Fasadning pastki qismi uchun ramkali panellar. Bino sokolini himoya qiladi va bezaydi. ~ Рамочные панели для нижней части фасада. Защищают и украшают цоколь здания. ~ Framed panels for the lower part of the facade. They protect and decorate the plinth.
Bir necha gʻisht birga quyiladi: devor tez teriladi, chok bir xil chiqadi. ~ Несколько кирпичей отливаются вместе: стена собирается быстро, швы ровные. ~ Several bricks are cast together: the wall goes up fast and the joints are even.
# jadval
OʻLCHAM, MM ~ РАЗМЕР, ММ ~ SIZE, MM
OʻLCHAM ~ РАЗМЕР ~ SIZE
D, MM ~ D, ММ ~ D, MM
CHUQURLIK, D ~ ГЛУБИНА, D ~ DEPTH, D
1 M² GA ~ НА 1 М² ~ PER 1 M²
TERIB KOʻRING ~ СОБРАТЬ В 3D ~ TRY IN 3D
BATAFSIL ~ ПОДРОБНЕЕ ~ DETAILS
MAHSULOT ASOSI ~ ОСНОВА ИЗДЕЛИЯ ~ PRODUCT BASE
Penoplast ~ Пенопласт ~ EPS foam
Bazalt ~ Базальт ~ Basalt
QOLIP MATERIALI ~ МАТЕРИАЛ ФОРМЫ ~ MOLD MATERIAL
Polipropilen ~ Полипропилен ~ Polypropylene
ABS ~ ABS ~ ABS
OLD KOʻRINISH, MM ~ ВИД СПЕРЕДИ, ММ ~ FRONT VIEW, MM
OLD KOʻRINISH ~ ВИД СПЕРЕДИ ~ FRONT VIEW
OLD VA YON KOʻRINISH, MM ~ ВИД СПЕРЕДИ И СБОКУ, ММ ~ FRONT AND SIDE VIEW, MM
YON KESIM, MM ~ СЕЧЕНИЕ, ММ ~ SECTION, MM
YON KESIM ~ СЕЧЕНИЕ ~ SECTION
FASADDA ~ НА ФАСАДЕ ~ ON THE FACADE
MAHSULOT ~ ИЗДЕЛИЕ ~ PRODUCT
3D MAKET ~ 3D-МАКЕТ ~ 3D MODEL
Soʻrov boʻyicha ~ По запросу ~ On request
Qolip ~ Форма ~ Mold
3D ~ 3D ~ 3D
Yuqori qismi ~ Верхняя часть ~ Top part
Tana qismi ~ Средняя часть ~ Shaft part
GʻISHTLAR ~ КИРПИЧЕЙ ~ BRICKS
4 ta ~ 4 шт ~ 4 pcs
12 ta ~ 12 шт ~ 12 pcs
4 gʻishtli qolip ~ Форма на 4 кирпича ~ 4-brick mold
12 gʻishtli qolip ~ Форма на 12 кирпичей ~ 12-brick mold
TERMOPANEL QOLIPI ~ ФОРМА ТЕРМОПАНЕЛИ ~ THERMAL PANEL MOLD
KARNIZ QOLIPI ~ ФОРМА КАРНИЗА ~ CORNICE MOLD
SOKOL QOLIPI ~ ФОРМА ЦОКОЛЯ ~ PLINTH MOLD
# nomlar va tavsiflar
BILAYN ~ БИЛАЙН ~ BEELINE
Silliq yuzaning ikki tutash cheti boʻylab tokcha oʻtgan. Panellar terilganda L shaklidagi hoshiya hosil boʻladi. ~ По двум смежным краям гладкой поверхности идёт полка. При раскладке панелей получается L-образная кромка. ~ A ledge runs along two adjacent edges of the smooth face. Laid together, the panels form an L-shaped border.
Yetti boʻlimli, qiya yuzali gʻisht relyefi. Oʻrta qator yon qatorlarga nisbatan surilgan. ~ Рельеф кирпича из семи частей с наклонными гранями. Средний ряд смещён относительно крайних. ~ Brick relief of seven parts with sloping faces. The middle row is offset from the outer rows.
KUBA ~ КУБА ~ CUBA
Tekis markaz toʻrt tomondan keng ramka bilan oʻralgan. ~ Гладкий центр в широкой рамке с четырёх сторон. ~ A flat centre surrounded by a wide frame on all four sides.
LABIRINT ~ ЛАБИРИНТ ~ LABYRINTH
Turli oʻlchamdagi toʻgʻri toʻrtburchak boʻlimlar; yuzasida tabiiy tosh izlari. ~ Прямоугольники разного размера; фактура натурального камня. ~ Rectangles of different sizes with a natural stone texture.
GʻISHT ~ КИРПИЧ ~ BRICK
Yetti boʻlimli gʻisht terimi: yon qatorlarda ikkitadan, oʻrta qatorda uchta boʻlim. ~ Кладка из семи частей: по две в крайних рядах, три в среднем. ~ Brickwork of seven parts: two in each outer row, three in the middle row.
BRILLIANT ~ БРИЛЛИАНТ ~ BRILLIANT
Butun yuzasi mayda donador fakturali panel. ~ Панель с мелкозернистой фактурой по всей поверхности. ~ A panel with a fine-grained texture all over.
SILLIQ ~ ГЛАДКИЙ ~ SMOOTH
Tekis yuzali panel. Ikki uzun cheti boʻylab ingichka pogʻona oʻtgan. ~ Гладкая панель. По двум длинным краям идёт тонкая ступень. ~ A flat panel with a thin step along both long edges.
DUMALOQ ~ КРУГЛАЯ ~ ROUND
Tekis yuzali panel, toʻrt cheti yumaloq qirra bilan tugaydi. ~ Гладкая панель, все четыре края скруглены. ~ A flat panel with all four edges rounded.
SILLIQ, INGICHKA HOSHIYALI ~ ГЛАДКИЙ, С ТОНКОЙ КАЙМОЙ ~ SMOOTH, THIN BORDER
Tekis yuzani ingichka hoshiya oʻrab turadi. ~ Гладкую поверхность обрамляет тонкая кайма. ~ A thin border runs around the flat face.
QIYA CHETLI PANEL ~ ПАНЕЛЬ С ФАСКОЙ ~ BEVELLED PANEL
Toʻrt tomondagi qiya qirralar tekis markazga tutashadi. Panellar orasida ingichka chok qoladi. ~ Наклонные грани с четырёх сторон сходятся к гладкому центру. Между панелями остаётся тонкий шов. ~ Sloping edges on four sides meet a flat centre. A thin joint remains between panels.
GʻOVAK TOSH, RAMKALI ~ ПОРИСТЫЙ КАМЕНЬ В РАМКЕ ~ POROUS STONE, FRAMED
Gʻovak tosh yuzasini toʻrt tomondan pogʻonali ramka oʻrab turadi. ~ Пористую каменную поверхность обрамляет ступенчатая рамка. ~ A stepped frame surrounds the porous stone face.
DONADOR PANEL, YON TOKCHALI ~ ЗЕРНИСТАЯ ПАНЕЛЬ С ПОЛКОЙ ~ GRAINED PANEL WITH LEDGE
Donador yuzaning bir uzun cheti boʻylab keng silliq tokcha oʻtgan. ~ По одному длинному краю зернистой поверхности идёт широкая гладкая полка. ~ A wide smooth ledge runs along one long edge of the grained face.
TARQOQ GʻOVAKLI TOSH ~ КАМЕНЬ С РЕДКИМИ ПОРАМИ ~ STONE, SCATTERED PORES
Tekis yuzada har xil kattalikdagi mayda gʻovaklar bor. Ular bir tekis takrorlanmaydi. ~ На гладкой поверхности мелкие поры разного размера. Они расположены неравномерно. ~ Small pores of different sizes on a flat face. They are irregularly spaced.
BILAYN 40×120 ~ БИЛАЙН 40×120 ~ BEELINE 40×120
Keng tekis yuzali panel. Bir uzun cheti boʻylab pogʻona oʻtgan. ~ Панель с широкой гладкой поверхностью. По одному длинному краю идёт ступень. ~ A panel with a wide flat face and a step along one long edge.
Tekis yuzali panel. Bir uzun cheti boʻylab yumaloq valik va pogʻona oʻtgan. ~ Гладкая панель. По одному длинному краю идут валик и ступень. ~ A flat panel with a rounded bead and a step along one long edge.
BILAYN, YOYLI KARNIZLI ~ БИЛАЙН С ДУГОВЫМ КАРНИЗОМ ~ BEELINE, CURVED CORNICE
Tekis panelning yuqori qismida pogʻonalar va keng yumaloq yoy oʻtgan. ~ В верхней части гладкой панели идут ступени и широкая дуга. ~ Steps and a wide rounded curve run along the top of a flat panel.
BILAYN, DONADOR ~ БИЛАЙН ЗЕРНИСТЫЙ ~ BEELINE, GRAINED
Donador yuzali panel. Yuqori cheti boʻylab silliq profil oʻtgan. ~ Панель с зернистой поверхностью. По верхнему краю идёт гладкий профиль. ~ A grained panel with a smooth profile along the top edge.
DEKOR 40×120 ~ ДЕКОР 40×120 ~ DECOR 40×120
Bir-biriga tutash yoylar naqshi; yoylar orasida toʻrt uchli shakllar hosil boʻladi. ~ Рисунок из смыкающихся дуг; между ними образуются четырёхконечные фигуры. ~ A pattern of joined arcs with four-pointed shapes between them.
Kvadrat toʻrda toʻrt yaproqli gullar naqshi. ~ Четырёхлепестковые цветы на квадратной сетке. ~ Four-petal flowers on a square grid.
Siljigan qatorlarda joylashgan mayda qirrali kataklar. ~ Мелкие гранёные ячейки, ряды смещены. ~ Small faceted cells in offset rows.
OLTI QATORLI GʻISHT ~ КИРПИЧ В ШЕСТЬ РЯДОВ ~ SIX-ROW BRICK
Naqsh olti qatorga boʻlingan. Har qatorda ikki yoki uchta qiya yuzali boʻlak bor. ~ Рисунок из шести рядов. В каждом ряду две или три части с наклонной гранью. ~ A pattern of six rows, each with two or three sloping blocks.
Har xil kattalikdagi dumaloq toshchalar butun yuzani qoplagan. ~ Круглая галька разного размера покрывает всю поверхность. ~ Round pebbles of different sizes cover the whole face.
Uchburchaklarga boʻlingan yirik bargli gullar naqshi. ~ Крупные цветы с лепестками, вписанные в треугольники. ~ Large-petal flowers set in triangles.
Mayda uchburchak piramidalar qatorma-qator joylashgan. ~ Мелкие треугольные пирамиды расположены рядами. ~ Small triangular pyramids arranged in rows.
Navbatma-navbat boʻrtgan choʻziq kataklar toʻqima koʻrinishini beradi. ~ Чередующиеся выпуклые вытянутые ячейки создают вид плетения. ~ Alternating raised oblong cells look like a weave.
Qirrali romblar uch qatorda joylashgan. ~ Гранёные ромбы в три ряда. ~ Faceted diamonds in three rows.
DEKOR 50×100, ROMB ~ ДЕКОР 50×100, РОМБ ~ DECOR 50×100, DIAMOND
Qiya tasmalar yirik romb kataklarni hosil qiladi. ~ Наклонные полосы образуют крупные ромбы. ~ Diagonal bands form large diamonds.
DEKOR 50×100, QIRRALI ~ ДЕКОР 50×100, ГРАНИ ~ DECOR 50×100, FACETED
Turli burchakdagi yirik uchburchak qirralar kuchli soya beradi. ~ Крупные треугольные грани под разными углами дают глубокую тень. ~ Large triangular facets at different angles cast deep shadows.
DEKOR 50×100, TOʻQIMA ~ ДЕКОР 50×100, ПЛЕТЕНИЕ ~ DECOR 50×100, WEAVE
Qiya tasmalar bir-birining ustidan oʻtib, toʻqima naqsh hosil qiladi. ~ Наклонные полосы переплетаются и образуют плетёный рисунок. ~ Diagonal bands cross over each other in a woven pattern.
DEKOR 40×80, EGRI QIRRALI ~ ДЕКОР 40×80, ИЗОГНУТЫЕ ГРАНИ ~ DECOR 40×80, CURVED FACETS
Oʻn ikki boʻlimning har birida egri qirrali boʻrtma bor. ~ В каждой из двенадцати частей выступ с изогнутой гранью. ~ Each of the twelve parts has a raised shape with a curved edge.
DEKOR 40×80, TOʻLQIN ~ ДЕКОР 40×80, ВОЛНА ~ DECOR 40×80, WAVE
Gorizontal toʻlqinlar bir-biriga nisbatan surilgan. ~ Горизонтальные волны смещены относительно друг друга. ~ Horizontal waves offset from each other.
DEKOR 40×80, SINIQ CHIZIQ ~ ДЕКОР 40×80, ЗИГЗАГ ~ DECOR 40×80, ZIGZAG
Siniq chiziqli kataklar qatorma-qator takrorlanadi. ~ Ячейки с ломаной линией повторяются рядами. ~ Zigzag cells repeat row by row.
DEKOR 50×50, PIRAMIDA ~ ДЕКОР 50×50, ПИРАМИДА ~ DECOR 50×50, PYRAMID
Qirralari bitta nuqtada tutashadigan yirik piramida. ~ Крупная пирамида, грани сходятся в одной точке. ~ A large pyramid whose facets meet at one point.
KARNIZ 18×120 ~ КАРНИЗ 18×120 ~ CORNICE 18×120
Botiq yoy, keng tekis maydon va pastki mayda pogʻonalar. Deraza tepasiga oʻrnatiladi. ~ Вогнутая дуга, широкая гладкая полоса и мелкие ступени снизу. Устанавливается над окном. ~ A concave curve, a wide flat band and small steps at the bottom. Installed above a window.
Ikki qavariq yoy orasida keng botiq oʻzak bor. Deraza ostiga oʻrnatiladi. ~ Между двумя выпуклыми дугами широкая вогнутая часть. Устанавливается под окном. ~ A wide concave core between two convex curves. Installed below a window.
KARNIZ, 3 XIL OʻLCHAM ~ КАРНИЗ, 3 РАЗМЕРА ~ CORNICE, 3 SIZES
Keng tekis yuza ikki tomondan mayda pogʻonalar bilan chegaralangan. Qavatlar orasiga oʻrnatiladi. Shakli bir xil, 3 xil oʻlchamda. ~ Широкая гладкая полоса с мелкими ступенями с двух сторон. Устанавливается между этажами. Одна форма, 3 размера. ~ A wide flat band with small steps on both sides. Installed between floors. One shape, 3 sizes.
KARNIZ 35×120 ~ КАРНИЗ 35×120 ~ CORNICE 35×120
Pogʻonali peshtoq va qavariq yoydan keyin keng tekis maydon keladi, pastda ingichka valik va pogʻonalar bor. ~ После ступенчатого верха и выпуклой дуги идёт широкая гладкая полоса, снизу тонкий валик и ступени. ~ A stepped top and a convex curve lead to a wide flat band, with a thin bead and steps at the bottom.
BURCHAK KARNIZI ~ УГЛОВОЙ КАРНИЗ ~ CORNER CORNICE
Profili 35120 karniz bilan bir xil. Uchi qiya kesilgan: ikki karniz fasad burchagida tutashadi. ~ Профиль как у карниза 35×120. Торец срезан под углом: два карниза сходятся на углу фасада. ~ Same profile as cornice 35×120. The end is mitred so two cornices meet at the corner of the facade.
Profili 35×120 karniz bilan bir xil. Uchi qiya kesilgan: ikki karniz fasad burchagida tutashadi. ~ Профиль как у карниза 35×120. Торец срезан под углом: два карниза сходятся на углу фасада. ~ Same profile as cornice 35×120. The end is mitred so two cornices meet at the corner of the facade.
KARNIZ 50×120 ~ КАРНИЗ 50×120 ~ CORNICE 50×120
Keng tekis maydonning tepasida pogʻonali peshtoq va qavariq yoy, pastida uchta pogʻona bor. ~ Над широкой гладкой полосой ступенчатый верх и выпуклая дуга, снизу три ступени. ~ A stepped top and a convex curve above a wide flat band, with three steps below.
TISHLI KARNIZ ~ КАРНИЗ С ЗУБЦАМИ ~ DENTIL CORNICE
Yuqori va pastki hoshiyalar orasida bir qatorga tizilgan 17 ta toʻgʻri toʻrtburchak oʻyiq bor. ~ Между верхней и нижней каймой в один ряд идут 17 прямоугольных вырезов. ~ A row of 17 rectangular recesses between the upper and lower borders.
KARNIZ 18×120, POGʻONALI ~ КАРНИЗ 18×120, СТУПЕНЧАТЫЙ ~ CORNICE 18×120, STEPPED
Yuqorida uchta ingichka pogʻona, pastda ikkita keng tekis tasma bor. ~ Сверху три тонкие ступени, снизу две широкие гладкие полосы. ~ Three thin steps at the top, two wide flat bands at the bottom.
KARNIZ 18×120, BOʻRTMA QIRRALI ~ КАРНИЗ 18×120, С ВАЛИКОМ ~ CORNICE 18×120, BEADED
Peshtoq ostida yumaloq qirra, undan pastda ikkita tekis tasma bor. ~ Под верхней полкой скруглённая грань, ниже две гладкие полосы. ~ A rounded edge below the top ledge, then two flat bands.
KARNIZ 18×120, YOYLI ~ КАРНИЗ 18×120, ДУГОВОЙ ~ CORNICE 18×120, CURVED
Botiq yoy va valikdan keyin tekis tasma keladi. Pastki qirrasi yumaloq. ~ После вогнутой дуги и валика идёт гладкая полоса. Нижняя грань скруглена. ~ A concave curve and a bead, then a flat band. The lower edge is rounded.
KARNIZ 35×120, CHUQUR YOYLI ~ КАРНИЗ 35×120, ГЛУБОКАЯ ДУГА ~ CORNICE 35×120, DEEP CURVE
Peshtoq ostida chuqur botiq yoy, pastda tekis tasma va yumaloq valik bor. ~ Под верхней полкой глубокая вогнутая дуга, снизу гладкая полоса и валик. ~ A deep concave curve below the top ledge, with a flat band and a rounded bead at the bottom.
KARNIZ 35×120, KENG YOYLI ~ КАРНИЗ 35×120, ШИРОКАЯ ДУГА ~ CORNICE 35×120, WIDE CURVE
Keng botiq yoy pastdagi ikki pogʻonaga tutashadi. ~ Широкая вогнутая дуга переходит в две ступени снизу. ~ A wide concave curve runs into two steps at the bottom.
RAVOQLI NAQSHLI KARNIZ ~ КАРНИЗ С АРОЧНЫМ УЗОРОМ ~ CORNICE WITH ARCH PATTERN
Uch qavat ravoqchalar va qirrali boʻrtmalardan iborat milliy naqsh. Tom ostiga oʻrnatiladi. ~ Национальный узор из трёх ярусов арочек и гранёных выступов. Устанавливается под крышей. ~ A national pattern of three tiers of small arches and faceted projections. Installed under the roof.
TYAGA 15×120 ~ ТЯГА 15×120 ~ MOULDING 15×120
Baland tekis qism ravon botiq yoy orqali yumaloq valikka oʻtadi. Tor profil. ~ Высокая гладкая часть плавной вогнутой дугой переходит в валик. Узкий профиль. ~ A high flat part flows through a smooth concave curve into a rounded bead. Narrow profile.
IKKI ARIQCHALI TYAGA ~ ТЯГА С ДВУМЯ КАНАВКАМИ ~ TWO-GROOVE MOULDING
Tekis yuzada ikki boʻylama ariqcha oʻtgan tor profil. ~ Узкий профиль с двумя продольными канавками на гладкой поверхности. ~ A narrow profile with two lengthwise grooves on a flat face.
TYAGA 15×120, POGʻONALI ~ ТЯГА 15×120, СТУПЕНЧАТАЯ ~ MOULDING 15×120, STEPPED
Tekis oʻzakning bir cheti pogʻonali, ikkinchi cheti yumaloq. Deraza atrofini hoshiyalaydi. ~ Гладкая середина, один край ступенчатый, другой скруглён. Обрамляет окно. ~ A flat core with one stepped edge and one rounded edge. Frames a window.
PILYASTRA 30×120 ~ ПИЛЯСТРА 30×120 ~ PILASTER 30×120
Keng tekis yuzali pilyastra. Ikki uzun cheti qiya qirra va pogʻona bilan tugaydi. ~ Пилястра с широкой гладкой поверхностью. Два длинных края заканчиваются фаской и ступенью. ~ A pilaster with a wide flat face. Both long edges end in a bevel and a step.
PILYASTRA 20×120 ~ ПИЛЯСТРА 20×120 ~ PILASTER 20×120
Markazida yoysimon boʻrtma, ikki yonida pogʻonali chiziqlar. ~ В центре дугообразный выступ, по бокам ступенчатые линии. ~ A curved ridge in the centre with stepped lines on both sides.
PILYASTRA 10×120 ~ ПИЛЯСТРА 10×120 ~ PILASTER 10×120
Tor pilyastra: tekis markaz ikki tomondan pogʻona bilan koʻtarilgan. ~ Узкая пилястра: гладкий центр приподнят ступенями с двух сторон. ~ A narrow pilaster: the flat centre is raised by steps on both sides.
ARIQCHALI PILYASTRA ~ ПИЛЯСТРА С КАННЕЛЮРАМИ ~ FLUTED PILASTER
Ikki qismdan iborat: yuqorida ariqchalarning uchi yumaloq, tanada ariqchalar uzluksiz. Eni 30 va 40 sm da 5 ta, 50 sm da 6 ta ariqcha. ~ Из двух частей: сверху каннелюры со скруглёнными концами, ниже сплошные. При ширине 30 и 40 см их 5, при 50 см — 6. ~ Two parts: flutes with rounded ends at the top, continuous flutes on the shaft. 5 flutes at 30 and 40 cm wide, 6 at 50 cm.
RAMKALI PILYASTRA ~ ПИЛЯСТРА С РАМКОЙ ~ FRAMED PILASTER
Ikki qismdan iborat: yuqorida pogʻonali ramka uch tomondan oʻraydi, tanada ikki yonda davom etadi. Eni 5 xil: 30 va 40 sm lisi ramkasiz. ~ Из двух частей: сверху ступенчатая рамка с трёх сторон, ниже — с двух. 5 размеров по ширине: 30 и 40 см без рамки. ~ Two parts: a stepped frame on three sides at the top, continuing on two sides of the shaft. 5 widths: 30 and 40 cm come without a frame.
PILYASTRA 40×120 ~ ПИЛЯСТРА 40×120 ~ PILASTER 40×120
Uchta keng boʻylama ariqcha tekis tasmalarni bir-biridan ajratadi. ~ Три широкие продольные канавки разделяют гладкие полосы. ~ Three wide lengthwise grooves separate the flat bands.
Tekis yuzaning bir uzun cheti boʻylab valik va pogʻonali chiziqlar oʻtgan. ~ По одному длинному краю гладкой поверхности идут валик и ступенчатые линии. ~ A bead and stepped lines run along one long edge of the flat face.
PILYASTRA 40×120, CHETLI ~ ПИЛЯСТРА 40×120, С КАНТОМ ~ PILASTER 40×120, EDGED
Tekis yuzaning ikkala uzun cheti boʻylab ariqcha oʻtgan. ~ Вдоль обоих длинных краёв гладкой поверхности идёт канавка. ~ A groove runs along both long edges of the flat face.
KAPITEL / BAZA, BALAND ~ КАПИТЕЛЬ / БАЗА, ВЫСОКАЯ ~ CAPITAL / BASE, TALL
Keng tayanch, yumaloq valik va past pogʻonadan iborat. Pilyastraning kapiteli yoki bazasi boʻladi. Shakli bir xil, 2 xil oʻlchamda. ~ Широкое основание, валик и низкая ступень. Служит капителью или базой пилястры. Одна форма, 2 размера. ~ A wide foot, a rounded bead and a low step. Used as a pilaster capital or base. One shape, 2 sizes.
YONLARI QAYTMA KAPITEL ~ КАПИТЕЛЬ С ВОЗВРАТОМ ~ CAPITAL WITH RETURNS
Tekis boʻyin ustida pogʻonali peshtoq, ostida yumaloq valik bor. Ikki yoni devorga qaytib tutashadi. ~ Над гладкой шейкой ступенчатый верх, снизу валик. Обе стороны возвращаются к стене. ~ A stepped top above a flat neck, with a rounded bead below. Both sides return to the wall.
KAPITEL / BAZA 125 MM ~ КАПИТЕЛЬ / БАЗА 125 ММ ~ CAPITAL / BASE 125 MM
Baland tayanch qism, botiq oʻtish va yumaloq valikli qisqa profil. Shakli bir xil, 4 xil oʻlchamda. ~ Короткий профиль: высокое основание, вогнутый переход и валик. Одна форма, 4 размера. ~ A short profile: a high foot, a concave transition and a rounded bead. One shape, 4 sizes.
YOYLI KAPITEL 125×350 ~ ДУГОВАЯ КАПИТЕЛЬ 125×350 ~ CURVED CAPITAL 125×350
Keng tekis peshtoq, chuqur botiq yoy va ostida ingichka valik bor. Pilyastra tepasiga oʻrnatiladi. ~ Широкая гладкая полка, глубокая вогнутая дуга и тонкий валик снизу. Ставится на верх пилястры. ~ A wide flat ledge, a deep concave curve and a thin bead below. Installed at the top of a pilaster.
SOKOL 75×40 ~ ЦОКОЛЬ 75×40 ~ PLINTH 75×40
Uchta kichik kvadrat katta ramkaning tepasida joylashgan. Fasad boʻylab kvadratlar bir chiziqda davom etadi. ~ Три малых квадрата над большой рамкой. Вдоль фасада квадраты продолжаются в одну линию. ~ Three small squares above a large frame. Along the facade the squares continue in one line.
SOKOL, BIR BOʻLIMLI ~ ЦОКОЛЬ, ОДНА СЕКЦИЯ ~ PLINTH, ONE PANEL
Katta ramka tepasida bitta uzun boʻlim bor. Fasad boʻylab ular bitta tasma hosil qiladi. ~ Над большой рамкой одна длинная секция. Вдоль фасада они образуют единую полосу. ~ One long panel above a large frame. Along the facade they form a single band.
SOKOL, IKKI BOʻLIMLI ~ ЦОКОЛЬ, ДВЕ СЕКЦИИ ~ PLINTH, TWO PANELS
Katta ramka tepasida ikkita kichik boʻlim va yumaloq ustki qirra bor. ~ Над большой рамкой две малые секции и скруглённая верхняя грань. ~ Two small panels and a rounded top edge above a large frame.
SOKOL 75×50 ~ ЦОКОЛЬ 75×50 ~ PLINTH 75×50
Toʻrtta kichik kvadrat katta ramkaning tepasida bir qatorda joylashgan. ~ Четыре малых квадрата в ряд над большой рамкой. ~ Four small squares in a row above a large frame.
SOKOL 60×40 ~ ЦОКОЛЬ 60×40 ~ PLINTH 60×40
Bitta katta boʻrtma ramka va yumaloq ustki valik. ~ Одна большая выпуклая рамка и валик сверху. ~ One large raised frame and a rounded bead on top.
SOKOL 80×60 ~ ЦОКОЛЬ 80×60 ~ PLINTH 80×60
Yonma-yon ikki boʻrtma ramka. Yuqorida pogʻonali karniz, pastda poydevor tokchasi bor. ~ Две выпуклые рамки рядом. Сверху ступенчатый карниз, снизу полка фундамента. ~ Two raised frames side by side, with a stepped cornice on top and a foundation ledge below.
QOYA RELYEFLI DEVOR GʻISHTI ~ СТЕНОВОЙ КИРПИЧ «СКАЛА» ~ ROCK-FACE WALL BRICK
Yuzasi yorilgan tosh kabi. Bitta panelda ikki qator, toʻrtta gʻisht. ~ Поверхность как у колотого камня. В одной панели два ряда, четыре кирпича. ~ A split-stone face. Two rows and four bricks in one panel.
QATLAMLI RELYEFLI GʻISHT ~ КИРПИЧ «СЛОИСТЫЙ» ~ LAYERED-RELIEF BRICK
Mayin notekis yuza va egri chuqur izlar. Bitta panelda ikki qator, toʻrtta gʻisht. ~ Мягкая неровная поверхность с глубокими изогнутыми линиями. В одной панели два ряда, четыре кирпича. ~ A gently uneven face with deep curved lines. Two rows and four bricks in one panel.
POGʻONALI GʻISHT PANELI ~ ПАНЕЛЬ «КИРПИЧНАЯ КЛАДКА» ~ STAGGERED BRICK PANEL
Silliq yuzali, qirrasi yumaloq gʻishtlar. Bitta panelda olti qator, oʻn ikkita gʻisht. ~ Гладкие кирпичи со скруглёнными краями. В одной панели шесть рядов, двенадцать кирпичей. ~ Smooth bricks with rounded edges. Six rows and twelve bricks in one panel.
Fasad qoliplari — Toshkentdagi zavoddan ~ Формы для фасада|с завода в Ташкенте ~ Facade molds|from the factory in Tashkent
''')

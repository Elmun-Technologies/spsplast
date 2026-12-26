# RU -> (UZ, EN). '|' — majburiy yangi satr.
D={}
def add(s):
    for l in s.strip('\n').split('\n'):
        if not l.strip() or l.startswith('#'): continue
        p=[x.strip() for x in l.split(' ~ ')]; assert len(p)==3,l; D[p[0]]=(p[1],p[2])
add('''
# --- umumiy
О КОМПАНИИ ~ KOMPANIYA HAQIDA ~ ABOUT US
Завод в Ташкенте ~ Toshkentdagi|zavod ~ Factory|in Tashkent
ПРОИЗВОДСТВО · ТАШКЕНТ ~ ISHLAB CHIQARISH · TOSHKENT ~ PRODUCTION · TASHKENT
лет ~ yil ~ years
стран ~ davlat ~ countries
м² ~ m² ~ m²
ОПЫТА ~ TAJRIBA ~ EXPERIENCE
ОПЫТ ~ TAJRIBA ~ EXPERIENCE
В МЕСЯЦ ~ OYIGA ~ PER MONTH
ОБЪЕКТОВ ~ OBYEKT ~ PROJECTS
ЭКСПОРТ ~ EKSPORT ~ EXPORT
СТРАН ЭКСПОРТА ~ EKSPORT DAVLATI ~ EXPORT COUNTRIES
ЭКСПОРТ В 9 СТРАН ~ 9 DAVLATGA EKSPORT ~ EXPORT TO 9 COUNTRIES
Россия · Казахстан · Беларусь · Кыргызстан · Таджикистан · Азербайджан · Армения · Грузия · Афганистан ~ Rossiya · Qozogʻiston · Belarus · Qirgʻiziston · Tojikiston · Ozarbayjon · Armaniston · Gruziya · Afgʻoniston ~ Russia · Kazakhstan · Belarus · Kyrgyzstan · Tajikistan · Azerbaijan · Armenia · Georgia · Afghanistan
Россия ~ Rossiya ~ Russia
Казахстан ~ Qozogʻiston ~ Kazakhstan
Беларусь ~ Belarus ~ Belarus
Кыргызстан ~ Qirgʻiziston ~ Kyrgyzstan
Таджикистан ~ Tojikiston ~ Tajikistan
Азербайджан ~ Ozarbayjon ~ Azerbaijan
Армения ~ Armaniston ~ Armenia
Грузия ~ Gruziya ~ Georgia
Афганистан ~ Afgʻoniston ~ Afghanistan
ТАШКЕНТ ~ TOSHKENT ~ TASHKENT
КОНТАКТЫ ~ ALOQA ~ CONTACTS
ЗАКАЗ ~ BUYURTMA ~ ORDER
ОТДЕЛ ПРОДАЖ · ЗВОНОК И WHATSAPP ~ SAVDO BOʻLIMI · QOʻNGʻIROQ VA WHATSAPP ~ SALES · CALLS AND WHATSAPP
ПРОДАЖИ · WHATSAPP ~ SAVDO · WHATSAPP ~ SALES · WHATSAPP
ПРОДАЖИ ~ SAVDO ~ SALES
ОФИС ~ OFIS ~ OFFICE
САЙТ ~ SAYT ~ WEBSITE
НА САЙТЕ ~ SAYTDA ~ ONLINE
АДРЕС ЗАВОДА ~ ZAVOD MANZILI ~ FACTORY ADDRESS
Ташкент, Учтепинский район, ул. Халка йули, 7A ~ Toshkent, Uchtepa tumani,|Halqa yoʻli koʻchasi, 7A ~ 7A Khalka Yuli Street,|Uchtepa district, Tashkent
Ташкент, Учтепинский район, ул. Халка йули, 7A Пн–Сб · 09:00–18:00 ~ Toshkent, Uchtepa tumani, Halqa yoʻli koʻchasi, 7A|Dush–Shan · 09:00–18:00 ~ 7A Khalka Yuli Street, Uchtepa district, Tashkent|Mon–Sat · 09:00–18:00
Ташкент, Учтепинский район, ул. Халка йули, ~ Toshkent, Uchtepa tumani, ~ 7A Khalka Yuli Street,
7А ~ Halqa yoʻli koʻchasi, 7A ~ Uchtepa district, Tashkent
Пн–Сб · 09:00–18:00 ~ Dush–Shan · 09:00–18:00 ~ Mon–Sat · 09:00–18:00
МАТЕРИАЛ ~ MATERIAL ~ MATERIAL
Полипропилен ~ Polipropilen ~ Polypropylene
Полипропилен (PP) ~ Polipropilen (PP) ~ Polypropylene (PP)
РАЗМЕР, ММ ~ OʻLCHAM, MM ~ SIZE, MM
НА 1 М² ~ 1 M² GA ~ PER 1 M²
ТОЛЩИНА ~ QALINLIK ~ THICKNESS
НОВИНКА ~ YANGI ~ NEW
КОЛЛЕКЦИЯ ~ KOLLEKSIYA ~ COLLECTION
КАТАЛОГ ~ KATALOG ~ CATALOG
ДОСТАВКА ~ YETKAZIB BERISH ~ DELIVERY
ОТГРУЗКА С ЗАВОДА ~ ZAVODDAN JOʻNATISH ~ DISPATCH FROM THE FACTORY
ВЫБЕРИТЕ МОДЕЛЬ ~ MODELNI TANLANG ~ CHOOSE A MODEL
ОСТАВЬТЕ ЗАЯВКУ ~ ZAYAFKA QOLDIRING ~ SEND A REQUEST
Как заказать формы ~ Qolipga qanday|buyurtma beriladi ~ How to order|molds
В каталоге или на сайте spsplast.uz. Название модели указано на каждой странице. ~ Katalogdan yoki spsplast.uz saytidan. Model nomi har bir betda yozilgan. ~ In this catalog or at spsplast.uz. The model name is on every page.
Формы комплектуются и отгружаются со склада в Ташкенте. ~ Qoliplar Toshkentdagi ombordan yigʻib joʻnatiladi. ~ Molds are packed and dispatched from our warehouse in Tashkent.
По Узбекистану и в страны СНГ — с инвойсом и упаковочным листом. ~ Oʻzbekiston va MDH davlatlariga: invoys va oʻram varagʻi bilan. ~ Across Uzbekistan and the CIS, with an invoice and a packing list.
Цены в каталоге не указаны: стоимость зависит от модели, материала формы и объёма заказа. ~ Katalogda narx koʻrsatilmagan: u modelga, qolip materialiga va buyurtma hajmiga bogʻliq. ~ Prices are not listed: they depend on the model, the mold material and the order volume.
# --- 1 bruschatka
Формы для тротуарной плитки ~ Trotuar|plitkasi|qoliplari ~ Paving|stone|molds
Stone Profy Servise (SPS) 20 лет производит пластиковые формы для тротуарной плитки, фасадного декора, еврозаборов и малых архитектурных форм. Собственное производство из полипропилена (PP) и ABS-пластика: вы покупаете у завода, без посредников. ~ Stone Profy Servise (SPS) 20 yildan beri trotuar plitkasi, fasad dekori, yevropanjara va kichik meʼmoriy shakllar uchun plastik qoliplar ishlab chiqaradi. Oʻz zavodimizda polipropilen (PP) va ABS plastikdan: vositachisiz, zavoddan olasiz. ~ For 20 years Stone Profy Servise (SPS) has been making plastic molds for paving stones, facade decor, concrete fences and garden architecture. We produce them ourselves from polypropylene (PP) and ABS plastic: you buy from the factory, with no middlemen.
ФОРМЫ ДЛЯ ~ QOLIPLAR ~ MOLDS FOR
Тротуарной плитки ~ Trotuar plitkasi ~ Paving stones
Фасадной плитки ~ Fasad plitkasi ~ Facade tiles
Термопанелей ~ Termopanel ~ Thermal panels
Фасадного декора ~ Fasad dekori ~ Facade decor
Еврозаборов ~ Yevropanjara ~ Concrete fences
Скамеек ~ Skameyka ~ Benches
Напрямую с завода ~ Zavodning oʻzidan ~ Factory direct
Форма в 3D ~ 3D qolip ~ Molds in 3D
Под ваш проект ~ Loyihangizga mos ~ For your project
Производство, склад и отгрузка — в одном месте. ~ Ishlab chiqarish, ombor va joʻnatish bir joyda. ~ Production, warehouse and dispatch in one place.
QR-код на странице модели открывает форму и раскладку плитки в 3D. ~ Betdagi QR kod qolip va terilgan plitkani 3D da ochadi. ~ The QR code on a page opens the mold and the laid paving in 3D.
Изготовим форму по вашему образцу или чертежу. ~ Namunangiz yoki chizmangiz boʻyicha qolip tayyorlaymiz. ~ We make a mold from your sample or drawing.
НОВИНКИ ~ YANGILIKLAR ~ NEW MODELS
Коллекция ~ Kolleksiya ~ Collection
Новые формы сезона — в начале каталога: национальные орнаменты, плиты крупного формата, тактильная плитка и бордюры. ~ Mavsumning yangi qoliplari katalog boshida: milliy naqshlar, yirik plitalar, taktil plitka va bordyurlar. ~ The new molds of the season open the catalog: national ornaments, large slabs, tactile paving and kerbs.
Страницы новинок отмечены этим знаком. ~ Yangi modellar betida shu belgi bor. ~ Pages with new models carry this mark.
Новые формы сезона ~ Mavsumning|yangi|qoliplari ~ New molds|of the|season
ЭСКИЗ · РАЗМЕР ПЛИТКИ, ММ ~ ESKIZ · PLITKA OʻLCHAMI, MM ~ SKETCH · STONE SIZE, MM
В ОДНОЙ ФОРМЕ ~ BITTA QOLIPDA ~ IN ONE MOLD
ВЕС КОМПЛЕКТА ФОРМ НА 1 М² ~ 1 M² GA QOLIPLAR VAZNI ~ MOLD SET WEIGHT PER 1 M²
ВЕС КОМПЛЕКТА|ФОРМ НА 1 М² ~ 1 M² GA|QOLIPLAR VAZNI ~ MOLD SET|WEIGHT PER 1 M²
ВЕС ФОРМЫ ~ QOLIP VAZNI ~ MOLD WEIGHT
ПРИМЕЧАНИЕ ~ IZOH ~ NOTE
две фактуры ~ ikki xil faktura ~ two textures
КОМПЛЕКТ ИЗ 3 ФОРМ ~ 3 QOLIPLI TOʻPLAM ~ SET OF 3 MOLDS
* размер уточняйте у менеджера ~ * oʻlchamni menejerdan aniqlang ~ * please confirm the size with a manager
ЛЕВЫЙ + ПРАВЫЙ ~ CHAP + OʻNG ~ LEFT + RIGHT
СЕТКА ~ SETKA ~ MESH
Наши ~ Bizning ~ Our
формы ~ qoliplar ~ molds
Тротуарная плитка ~ Trotuar plitkasi ~ Paving stones
Комплекты показаны вместе с формами- партнёрами. ~ Toʻplamlar birga ishlatiladigan qoliplari bilan koʻrsatilgan. ~ Sets are shown together with their companion molds.
тип А · радиусная тип Б · радиусная ~ A turi · radiusli|B turi · radiusli ~ type A · radial|type B · radial
форма 3 в 1 · 300 г ~ 3 tasi 1 qolipda · 300 g ~ 3-in-1 mold · 300 g
590 г · комплект ~ 590 g · toʻplam ~ 590 g · set
770 г · комплект ~ 770 g · toʻplam ~ 770 g · set
6 форм ~ 6 qolip ~ 6 molds
С РИСУНКОМ ~ NAQSHLI ~ PATTERNED
В ЦЕХЕ КЛИЕНТА ~ MIJOZ SEXIDA ~ IN YOUR WORKSHOP
Работа с формой — 4 шага ~ Qolip bilan ishlash: 4 qadam ~ Using the mold: 4 steps
Полипропилен — форма на годы ~ Polipropilen:|uzoq yillik qolip ~ Polypropylene:|made to last
ПОДГОТОВКА ~ TAYYORLASH ~ PREPARATION
ЗАЛИВКА ~ QUYISH ~ CASTING
ТВЕРДЕНИЕ ~ QOTISH ~ CURING
РАСПАЛУБКА ~ QOLIPDAN OLISH ~ DEMOLDING
Все формы для тротуарной плитки SPS выпускаются из полипропилена (PP). Фасадные, заборные и декоративные формы — также из ABS-пластика. ~ SPS trotuar plitkasi qoliplarining hammasi polipropilendan (PP) ishlab chiqariladi. Fasad, zabor va dekor qoliplari ABS plastikdan ham boʻladi. ~ All SPS paving stone molds are made of polypropylene (PP). Facade, fence and decor molds are also available in ABS plastic.
Форма должна быть чистой и сухой. Внутрь наносится тонкий слой смазки. ~ Qolip toza va quruq boʻlsin. Ichiga yupqa moy surtiladi. ~ The mold must be clean and dry. Apply a thin coat of release agent inside.
Смесь заливается в форму и уплотняется на вибростоле — так рисунок получается чётким. ~ Qorishma quyilib, vibrostolda zichlanadi: naqsh aniq chiqadi. ~ Pour the mix and compact it on a vibrating table for a crisp pattern.
PP · ПОЛИПРОПИЛЕН ~ PP · POLIPROPILEN ~ PP · POLYPROPYLENE
Чёрная форма. Гибкая и ударостойкая, легко снимается с изделия и выдерживает многократную заливку. ~ Qora qolip. Egiluvchan va zarbaga chidamli, mahsulotdan oson ajraladi, koʻp marta quyishga yaraydi. ~ A black mold. Flexible and impact-resistant, it releases easily and withstands repeated casting.
Форма стоит на ровной поверхности 24–48 часов. Срок зависит от цемента и температуры. ~ Qolip tekis joyda 24–48 soat turadi. Muddat sement va haroratga bogʻliq. ~ Leave the mold on a level surface for 24–48 hours, depending on cement and temperature.
Изделие извлекается из формы. Форма моется и готова к следующей заливке. ~ Mahsulot qolipdan olinadi. Qolip yuvilib, yana quyishga tayyor boʻladi. ~ Take the piece out. Wash the mold and it is ready for the next pour.
Общие рекомендации. По составу смеси и технологии заливки менеджер даст отдельную консультацию. ~ Umumiy tavsiyalar. Qorishma tarkibi va quyish texnologiyasi boʻyicha menejer alohida maslahat beradi. ~ General recommendations. A manager will advise you on the mix and the casting process.
Позвоните или напишите в Telegram / WhatsApp. Назовите модель и площадь — менеджер рассчитает количество форм и стоимость. ~ Qoʻngʻiroq qiling yoki Telegram / WhatsApp ga yozing. Model va maydonni ayting: menejer qolip soni va narxini hisoblaydi. ~ Call us or write on Telegram / WhatsApp. Tell us the model and the area: a manager will work out the number of molds and the price.
3D ОНЛАЙН ~ 3D ONLAYN ~ 3D ONLINE
Каждая форма в 3D ~ Har bir qolip 3D da ~ Every mold in 3D
QR-код на странице модели открывает 3D-просмотр: форму можно повернуть и рассмотреть со всех сторон. ~ Model betidagi QR kod 3D koʻrinishni ochadi: qolipni aylantirib, har tomondan koʻrish mumkin. ~ The QR code on a model page opens a 3D view: turn the mold and look at it from every side.
КАТАЛОГ 3D-МОДЕЛЕЙ ~ 3D MODELLAR KATALOGI ~ 3D MODEL CATALOG
Рассчитаем ваш заказ ~ Buyurtmangizni|hisoblaymiz ~ Get your|order priced
''')
# --- modellar (1)
N={}
def names(s):
    for l in s.strip().split('\n'):
        for it in l.split(' ; '):
            a,b,c=it.split('=') ; N[a.strip()]=(b.strip(),c.strip())
names('''АЛТАЙ=OLTOY=ALTAY ; АНТАРА=ANTARA=ANTARA ; АНТАРА 2=ANTARA 2=ANTARA 2 ; НАЦИОНАЛ 1=NATSIONAL 1=NATSIONAL 1 ; НАЦИОНАЛ 2=NATSIONAL 2=NATSIONAL 2
МИЛЛИОН=MILLION=MILLION ; КРЫМ=QRIM=CRIMEA ; ВАЛДАЙ=VALDAY=VALDAI ; САЯНЫ=SAYAN=SAYANY ; ЛАБИРИНТ=LABIRINT=LABYRINTH
ДОРОЖКА КРУГЛАЯ=TAKTIL, DUMALOQ=TACTILE, DOMES ; ДОРОЖКА ПОЛОСА=TAKTIL, CHIZIQLI=TACTILE, BARS ; ПЛЕТЁНКА=TOʻQIMA=BASKET WEAVE ; ПАРКЕТ=PARKET=PARQUET
СПИЛ ДЕРЕВА=DARAXT KESIMI=TREE SLICE ; КАДАМ=QADAM=FOOTPRINT ; БОРДЮР ВЕРСАЧЕ=VERSACHE BORDYUR=VERSACE KERB ; БОРДЮР ВЕРСАЧЕ СЕТКА=VERSACHE BORDYUR SETKA=VERSACE KERB MESH ; ТЕРРАЦЦО=TERRATSSO=TERRAZZO
МОНАКО=MONAKO=MONACO ; ОРНАМЕНТ=ORNAMENT=ORNAMENT ; ЯЛТА=YALTA=YALTA ; ЦВЕТОК=GUL=FLOWER ; МАГНА=MAGNA=MAGNA ; АЗАРА=AZARA=AZARA ; ПАРУС=PARUS=PARUS
ТРАВЕРТИНО=TRAVERTINO=TRAVERTINO ; ВЕРСАЧЕ 1=VERSACHE 1=VERSACE 1 ; ВЕРСАЧЕ 2=VERSACHE 2=VERSACE 2 ; ЗАНЖИР=ZANJIR=ZANJIR ; РИО=RIO=RIO ; ВИКИНГ=VIKING=VIKING
ШЕРША 1=SHERSHA 1=SHERSHA 1 ; ШЕРША 2=SHERSHA 2=SHERSHA 2 ; ФЛОРИЯ=FLORIYA=FLORIYA ; СТРЕЛКА=STRELKA=ARROW ; ПОЛОСА=POLOSA=STRIPE ; КАЛИФОРНИЯ Г=KALIFORNIYA G=CALIFORNIA G
ШАШКА=SHASHKA=CHECKER ; МАГНА С КУБИКОМ=KUBIKLI MAGNA=MAGNA WITH CUBE ; 3D=3D=3D ; 4D=4D=4D ; ВЕРСАЛ=VERSAL=VERSAILLES ; ЧАРОГОН 1=CHAROGʻON 1=CHAROGON 1 ; ЧАРОГОН 2=CHAROGʻON 2=CHAROGON 2
ЗИНА 1=ZINA 1=STEP 1 ; ЗИНА 2=ZINA 2=STEP 2 ; СТУПЕНЬ=ZINAPOYA=STAIR TREAD ; ДУБАЙ=DUBAY=DUBAI ; УЗОР 4 ГУЛ=NAQSH 4 GUL=UZOR 4 GUL ; ТАРОК=TAROQ=TAROQ ; ОКЕАН=OKEAN=OCEAN ; КУБИКИ=KUBIKLAR=CUBES
ШЕРШАВЫЙ=GʻADIR-BUDUR=TEXTURED ; КИРПИЧ 5 СМ=GʻISHT 5 SM=BRICK 5 CM ; ГЛАДКИЙ=SILLIQ=SMOOTH ; ДОЖДИК=YOMGʻIR=RAIN ; ТОМИР 1=TOMIR 1=TOMIR 1 ; ТОМИР 2=TOMIR 2=TOMIR 2 ; ТОМИР 3=TOMIR 3=TOMIR 3 ; ТОМИР 4=TOMIR 4=TOMIR 4
БОДОМ 1=BODOM 1=BODOM 1 ; БОДОМ 2=BODOM 2=BODOM 2 ; БОДОМ 3=BODOM 3=BODOM 3 ; БОДОМ=BODOM=ALMOND ; НОВВОТ=NOVVOT=NOVVOT ; УЗОР=NAQSH=UZOR ; МОЗАЙКА=MOZAIKA=MOSAIC ; ГУРУЧ=GURUCH=GURUCH ; ФАЙЗ=FAYZ=FAYZ ; АСТАНА=OSTONA=ASTANA
ЮЛДУЗ=YULDUZ=YULDUZ ; ТУРКМАН ГУЛИ=TURKMAN GULI=TURKMAN GULI ; ЭКСКЛЮЗИВ=EKSKLYUZIV=EXCLUSIVE ; ГЛЯНЕЦ=YALTIROQ=GLOSSY ; САПФИР=SAPFIR=SAPPHIRE ; КАБАНЧИК=KABANCHIK=KABANCHIK ; ВЬЕТНАМ=VYETNAM=VIETNAM ; КИТАЙСКИЙ=XITOYCHA=CHINESE
НИКОЛАЙ=NIKOLAY=NIKOLAY ; НИКОЛАЙ 3=NIKOLAY 3=NIKOLAY 3 ; АЛЕЯ=ALEYA=ALEYA ; АЛЕЯ 1=ALEYA 1=ALEYA 1 ; АЛЕЯ 2=ALEYA 2=ALEYA 2 ; АЛЕЯ 3=ALEYA 3=ALEYA 3 ; АЛЕЯ УЗОР=ALEYA NAQSHLI=ALEYA PATTERNED ; САХАРА=SAHARA=SAHARA
АЗАЛИЯ 1=AZALIYA 1=AZALEA 1 ; АЗАЛИЯ 2=AZALIYA 2=AZALEA 2 ; АЗИЯ=AZIYA=ASIA ; АЗИЯ 1=AZIYA 1=ASIA 1 ; АЗИЯ 2=AZIYA 2=ASIA 2 ; АЗИЯ 3=AZIYA 3=ASIA 3 ; БУХОРО=BUXORO=BUKHARA ; АФИНА=AFINA=ATHENS ; РОККИ=ROKKI=ROCKY
РОЯЛЬ 1=ROYAL 1=ROYAL 1 ; РОЯЛЬ 2=ROYAL 2=ROYAL 2 ; МАРОКАШ=MAROKASH=MARRAKESH ; МУМТОЗ=MUMTOZ=MUMTOZ ; ХОККЕЙ=XOKKEY=HOCKEY ; ПАЛЬМА=PALMA=PALM ; ВЕНТИЛЯТОР=VENTILYATOR=FAN ; ВИНДОВС=VINDOVS=WINDOWS ; ОРХИДЕЯ=ORXIDEYA=ORCHID
БУМЕРАНГ=BUMERANG=BOOMERANG ; РОМБИК=ROMBIK=DIAMOND ; СТАРЫЙ=ESKI=CLASSIC ; НОВЫЙ=YANGI=NEW ; ЗВЕЗДА=YULDUZSIMON=STAR ; АФСОНА=AFSONA=AFSONA ; ФЛАЖОК=BAYROQCHA=FLAG ; КАМЕННЫЙ=TOSHLI=STONE ; ОКРУЖНОСТЬ=AYLANA=CIRCLE ; ВЕГАС 1=VEGAS 1=VEGAS 1 ; ВЕГАС 2=VEGAS 2=VEGAS 2''')
add('''
# --- 3 tayyor fasad
Готовые фасадные элементы ~ Tayyor|fasad|elementlari ~ Finished|facade|elements
Stone Profy Servise (SPS) производит и поставляет готовые фасадные элементы: термопанели, декоративные панели, карнизы, тяги, пилястры, капители, цоколь и фасадный камень — на собственном заводе в Ташкенте. Поставки в Узбекистан, страны СНГ и Афганистан. ~ Stone Profy Servise (SPS) Toshkentdagi oʻz zavodida tayyor fasad elementlarini ishlab chiqaradi va yetkazib beradi: termopanel, dekor panel, karniz, tyaga, pilyastra, kapitel, sokol va fasad toshi. Oʻzbekiston, MDH davlatlari va Afgʻonistonga yetkazamiz. ~ Stone Profy Servise (SPS) makes and supplies finished facade elements at its own factory in Tashkent: thermal panels, decor panels, cornices, mouldings, pilasters, capitals, plinths and facade stone. We deliver across Uzbekistan, the CIS and Afghanistan.
С завода ~ Zavoddan ~ From the factory
Производство, склад и отгрузка в одном месте — без посредников. ~ Ishlab chiqarish, ombor va joʻnatish bir joyda, vositachisiz. ~ Production, warehouse and dispatch in one place, with no middlemen.
Весь фасад ~ Butun fasad ~ The whole facade
Все элементы фасада от одного производителя, в одном стиле и цвете. ~ Fasadning hamma elementi bitta ishlab chiqaruvchidan, bir uslub va bir rangda. ~ Every facade element from one manufacturer, in one style and colour.
Расчёт бесплатно ~ Hisoblash bepul ~ Free estimate
Менеджер подберёт элементы и рассчитает количество по фото или проекту. ~ Menejer foto yoki loyiha boʻyicha elementlarni tanlab, sonini hisoblaydi. ~ A manager selects the elements and works out quantities from a photo or a project.
ПОЧЕМУ ФАСАД SPS ~ NEGA SPS FASADI ~ WHY AN SPS FACADE
Фасад от завода. Под ключ ~ Zavoddan fasad.|Toʻliq toʻplam ~ Factory facade.|Complete set
Собственное производство ~ Oʻz ishlab chiqarishimiz ~ Our own production
Завод в Ташкенте: производство, склад и отгрузка в одном месте — без посредников. ~ Toshkentdagi zavod: ishlab chiqarish, ombor va joʻnatish bir joyda, vositachisiz. ~ A factory in Tashkent: production, warehouse and dispatch in one place, with no middlemen.
Весь фасад от одного производителя ~ Butun fasad bitta ishlab chiqaruvchidan ~ The whole facade from one manufacturer
Термопанели, декоративные панели, карнизы, тяги, пилястры, капители, цоколь и камень — в одном стиле и цвете. ~ Termopanel, dekor panel, karniz, tyaga, pilyastra, kapitel, sokol va tosh: bir uslub va bir rangda. ~ Thermal panels, decor panels, cornices, mouldings, pilasters, capitals, plinths and stone in one style and colour.
Расчёт фасада — бесплатно ~ Fasadni hisoblash bepul ~ Free facade estimate
Менеджер подберёт элементы и рассчитает количество по фото или проекту здания. ~ Menejer bino fotosi yoki loyihasi boʻyicha elementlarni tanlab, sonini hisoblaydi. ~ A manager selects the elements and works out quantities from a photo or the building project.
Доставка и экспорт ~ Yetkazib berish va eksport ~ Delivery and export
По Узбекистану и в 9 стран — с инвойсом и упаковочным листом. ~ Oʻzbekiston boʻylab va 9 davlatga: invoys va oʻram varagʻi bilan. ~ Across Uzbekistan and to 9 countries, with an invoice and a packing list.
Расчёт фасада — бесплатно у менеджера ~ Fasadni menejer bepul hisoblab beradi ~ Free facade estimate from a manager
9 стран ~ 9 davlat ~ 9 countries
Фасадные элементы SPS работают на объектах от Минска до Кабула, от Баку до Астаны. Отгрузка — напрямую с завода в Ташкенте, с инвойсом и упаковочным листом. ~ SPS fasad elementlari Minskdan Kobulgacha, Bokudan Ostonagacha boʻlgan obyektlarda oʻrnatilgan. Toshkentdagi zavoddan toʻgʻridan-toʻgʻri, invoys va oʻram varagʻi bilan joʻnatamiz. ~ SPS facade elements are installed on projects from Minsk to Kabul and from Baku to Astana. We ship directly from the factory in Tashkent, with an invoice and a packing list.
Ищем дилеров и дистрибьюторов ~ Diler va distribyutorlar izlayapmiz ~ Dealers and distributors wanted
Условия для партнёров — по запросу. ~ Hamkorlik shartlari soʻrov boʻyicha. ~ Partner terms on request.
СОДЕРЖАНИЕ ~ MUNDARIJA ~ CONTENTS
76 элементов ~ 76 element ~ 76 elements
КОМПЛЕКТ ФАСАДА ~ FASAD TOʻPLAMI ~ FACADE SET
Один фасад — один поставщик ~ Bitta fasad,|bitta yetkazib beruvchi ~ One facade,|one supplier
Фасад здания собирается из элементов одной системы: стены — термопанели и панели, низ — цоколь, углы и простенки — пилястры с капителями и базами, окна — тяги и наличники, этажи и кровля — карнизы, акценты — декоративные панели и камень. Все элементы SPS сочетаются по размерам, фактуре и цвету. ~ Bino fasadi bitta tizim elementlaridan yigʻiladi: devorga termopanel va panellar, pastiga sokol, burchak va oraliqlarga kapitel va bazali pilyastra, derazaga tyaga va nalichnik, qavatlar va tomga karniz, urgʻu joylariga dekor panel va tosh. SPS elementlari oʻlcham, faktura va rang boʻyicha bir-biriga mos. ~ A facade is assembled from the elements of one system: thermal and Beeline panels for walls, a plinth at the bottom, pilasters with capitals and bases at corners, mouldings and trims around windows, cornices for floors and roof, decor panels and stone for accents. All SPS elements match in size, texture and colour.
Термопанели ~ Termopanel ~ Thermal panels
Панели билайн ~ Bilayn panel ~ Beeline panels
Декоративные панели ~ Dekor panel ~ Decor panels
Карнизы ~ Karniz ~ Cornices
Тяги ~ Tyaga ~ Mouldings
Пилястры и наличник ~ Pilyastra va nalichnik ~ Pilasters and trim
Капители и базы ~ Kapitel va baza ~ Capitals and bases
Цоколь ~ Sokol ~ Plinth
Фасадный камень ~ Fasad toshi ~ Facade stone
Частные дома и коттеджи, коммерческие здания, обновление старых фасадов. ~ Xususiy uy va kottejlar, tijorat binolari, eski fasadni yangilash. ~ Private houses and cottages, commercial buildings, renovation of old facades.
Гладкие участки стен, межэтажные пояса, обрамление окон. ~ Devorning silliq joylari, qavatlar orasidagi belbogʻ, deraza atrofi. ~ Plain wall areas, floor-line bands, window surrounds.
Простенки, вставки между пилястрами, акцентные зоны над окнами и входом. ~ Deraza oraligʻi, pilyastralar orasi, deraza va eshik tepasi. ~ Piers, inserts between pilasters, accents above windows and entrances.
Подкровельный карниз, межэтажный пояс, надоконный карниз. ~ Tom osti karnizi, qavatlar orasidagi belbogʻ, deraza tepasi karnizi. ~ Eaves cornice, floor-line band, window head cornice.
ФОТО ИЛИ ПРОЕКТ ~ FOTO YOKI LOYIHA ~ PHOTO OR PROJECT
ПОДБОР И РАСЧЁТ ~ TANLASH VA HISOBLASH ~ SELECTION AND ESTIMATE
КОМПЛЕКТ С ЗАВОДА ~ ZAVODDAN TOʻPLAM ~ SET FROM THE FACTORY
Обрамление окон и дверей, горизонтальные и вертикальные пояса. ~ Deraza va eshik atrofi, gorizontal va vertikal belbogʻlar. ~ Window and door surrounds, horizontal and vertical bands.
Пришлите фото дома или чертёж фасада. ~ Uy fotosi yoki fasad chizmasini yuboring. ~ Send a photo of the house or a facade drawing.
Менеджер подберёт элементы и посчитает м² и штуки — бесплатно. ~ Menejer elementlarni tanlab, m² va donasini bepul hisoblaydi. ~ A manager selects the elements and counts m² and pieces free of charge.
Весь фасад отгружается одной партией со склада в Ташкенте. ~ Butun fasad Toshkentdagi ombordan bitta partiyada joʻnatiladi. ~ The whole facade ships in one batch from Tashkent.
Углы здания, простенки между окнами, входные группы, обрамление окон. ~ Bino burchaklari, deraza oraliqlari, kirish qismi, deraza atrofi. ~ Building corners, piers between windows, entrances, window surrounds.
Верх и низ пилястр, колонн и выступов фасада. ~ Pilyastra, ustun va fasad chiqiqlarining tepasi va pasti. ~ Tops and bottoms of pilasters, columns and facade projections.
Цоколь домов и коммерческих зданий, ограждения. ~ Uy va tijorat binolari sokoli, panjara devorlar. ~ Plinths of houses and commercial buildings, fences.
Облицовка стен, цоколя, колонн и ограждений. ~ Devor, sokol, ustun va panjara devorlarni qoplash. ~ Cladding of walls, plinths, columns and fences.
СОВРЕМЕННЫЙ СТАНДАРТ ФАСАДНОЙ ОТДЕЛКИ ~ FASAD PARDOZINING ZAMONAVIY STANDARTI ~ A MODERN STANDARD OF FACADE FINISHING
ПРЕИМУЩЕСТВА ТЕРМОПАНЕЛЕЙ ~ TERMOPANEL AFZALLIKLARI ~ ADVANTAGES OF THERMAL PANELS
Новый уровень фасадных решений ~ Fasad yechimlarining yangi darajasi ~ A new level of facade solutions
ВЫСОКАЯ ПРОЧНОСТЬ ~ YUQORI MUSTAHKAMLIK ~ HIGH STRENGTH
БЫСТРЫЙ И УДОБНЫЙ МОНТАЖ ~ TEZ VA QULAY MONTAJ ~ QUICK AND EASY INSTALLATION
Панели обладают прочной структурой и устойчивы к механическим воздействиям. ~ Panellar mustahkam tuzilgan, mexanik taʼsirga chidamli. ~ The panels have a strong structure and resist mechanical impact.
Лёгкий вес и продуманная форма позволяют быстро устанавливать панели. ~ Yengil vazn va oʻylangan shakl panelni tez oʻrnatishga imkon beradi. ~ Low weight and a well-designed shape make installation fast.
**Термопанели** — современное решение для оформления фасадов и интерьеров. ~ **Termopanel** fasad va interyerni bezash uchun zamonaviy yechim. ~ **Thermal panels** are a modern way to finish facades and interiors.
Они придают зданию эстетичный и аккуратный внешний вид, одновременно защищая стены от внешних воздействий. Благодаря прочной и лёгкой конструкции монтаж выполняется быстро и удобно. ~ Binoga chiroyli va tartibli koʻrinish beradi, devorni tashqi taʼsirdan himoya qiladi. Mustahkam va yengil boʻlgani uchun montaj tez va qulay. ~ They give a building a neat, attractive look and protect the walls from the elements. Their strong, light structure makes installation quick and easy.
УСТОЙЧИВОСТЬ К ВЛАГЕ ~ NAMGA CHIDAMLILIK ~ MOISTURE RESISTANCE
ЭСТЕТИЧНЫЙ ВНЕШНИЙ ВИД ~ CHIROYLI KOʻRINISH ~ ATTRACTIVE APPEARANCE
Компания **SPS PLAST** производит термопанели с учётом современных требований к качеству и надёжности строительных материалов. Проверенные технологии и материалы позволяют добиться прочности, долговечности и стабильного качества каждой панели. ~ **SPS PLAST** termopanelni qurilish materiallari sifati va ishonchliligiga qoʻyiladigan zamonaviy talablarga mos ishlab chiqaradi. Sinovdan oʻtgan texnologiya va materiallar har bir panelning mustahkam, uzoq yillik va bir xil sifatli boʻlishini taʼminlaydi. ~ **SPS PLAST** makes thermal panels to modern requirements for the quality and reliability of building materials. Proven technologies and materials ensure the strength, durability and consistent quality of every panel.
Материал не боится влаги и сохраняет свои свойства даже при воздействии дождя и сырости. ~ Material namdan qoʻrqmaydi, yomgʻir va zaxda ham xususiyatini saqlaydi. ~ The material is not affected by moisture and keeps its properties in rain and damp.
Панели создают современный и аккуратный фасад, подчёркивая архитектуру здания. ~ Fasad zamonaviy va tartibli koʻrinadi, bino meʼmorchiligi ajralib turadi. ~ The panels give a modern, neat facade and bring out the architecture.
Материал устойчив к влаге, перепадам температур и другим факторам окружающей среды, поэтому термопанели долго сохраняют форму и первоначальный внешний вид. ~ Material namga, harorat oʻzgarishiga va boshqa tashqi omillarga chidamli, shuning uchun termopanel shakli va dastlabki koʻrinishini uzoq saqlaydi. ~ The material withstands moisture, temperature swings and other environmental factors, so thermal panels keep their shape and original look for a long time.
УСТОЙЧИВОСТЬ К ПЕРЕПАДАМ ТЕМПЕРАТУР ~ HARORAT OʻZGARISHIGA|CHIDAMLILIK ~ RESISTANCE TO|TEMPERATURE SWINGS
ДОЛГОВЕЧНОСТЬ ~ UZOQ XIZMAT QILADI ~ DURABILITY
Материал сохраняет форму, цвет и качество на протяжении долгого времени. ~ Material shakli, rangi va sifatini uzoq vaqt saqlaydi. ~ The material keeps its shape, colour and quality for a long time.
Термопанели хорошо переносят жару и холод, не деформируются со временем. ~ Termopanel issiq va sovuqqa chidaydi, vaqt oʻtib deformatsiyalanmaydi. ~ Thermal panels tolerate heat and cold and do not warp over time.
АССОРТИМЕНТ ~ ASSORTIMENT ~ PRODUCT RANGE
В нашем ассортименте вы найдёте ~ Bizning assortimentimizda ~ What you will find in our range
НАЛИЧНИКИ ~ NALICHNIK ~ WINDOW TRIMS
ПОДОКОННИКИ ~ DERAZA OSTI ~ WINDOW SILLS
ПИЛЯСТРЫ ~ PILYASTRA ~ PILASTERS
РУСТЫ ~ RUST ~ RUSTICATION
ДЕКОРЫ ~ DEKOR ~ DECOR
КАПИТЕЛИ ~ KAPITEL ~ CAPITALS
МОЛДИНГИ ~ MOLDING ~ MOULDINGS
КРОНШТЕЙНЫ ~ KRONSHTEYN ~ BRACKETS
БАЛЯСИНЫ ~ BALYASINA ~ BALUSTERS
Элементы фасадного декора **SPS PLAST** открывают широкие возможности для создания выразительной архитектуры. Разнообразие форм и деталей позволяет гармонично оформить фасад, подчеркнуть стиль здания и придать ему завершённый архитектурный образ. ~ **SPS PLAST** fasad dekori elementlari ifodali meʼmorchilik uchun keng imkoniyat beradi. Shakl va detallar xilma-xil: fasad uygʻun bezaladi, bino uslubi taʼkidlanadi va yaxlit meʼmoriy koʻrinish hosil boʻladi. ~ **SPS PLAST** facade decor opens up wide possibilities for expressive architecture. The variety of shapes and details lets you finish a facade in harmony, bring out the style of the building and give it a complete architectural look.
20 лет ~ 20 yil ~ 20 years
18 000 м² ~ 18 000 m² ~ 18,000 m²
ОПЫТА В ИНДУСТРИИ ~ SOHADAGI TAJRIBA ~ IN THE INDUSTRY
ПРОИЗВОДСТВЕННАЯ МОЩНОСТЬ ~ ISHLAB CHIQARISH QUVVATI ~ PRODUCTION CAPACITY
РЕАЛИЗОВАННЫХ ОБЪЕКТОВ ~ BAJARILGAN OBYEKT ~ COMPLETED PROJECTS
Более двух десятилетий мы работаем в сфере производства бетонных изделий и архитектурных элементов для экстерьера. ~ Yigirma yildan beri beton buyumlar va tashqi meʼmoriy elementlar ishlab chiqarish bilan shugʻullanamiz. ~ For two decades we have been making concrete products and exterior architectural elements.
Современное оборудование позволяет выпускать до 18 000 м² продукции ежемесячно. ~ Zamonaviy uskunalar oyiga 18 000 m² gacha mahsulot chiqarishga imkon beradi. ~ Modern equipment lets us produce up to 18,000 m² every month.
Фасады с использованием нашей продукции успешно реализованы в частных и коммерческих проектах. ~ Mahsulotlarimiz bilan xususiy va tijorat obyektlarida fasadlar muvaffaqiyatli bajarilgan. ~ Facades with our products have been completed on private and commercial projects.
НА КАКИЕ СТЕНЫ МОНТИРУЮТСЯ ТЕРМОПАНЕЛИ ~ TERMOPANEL QANDAY DEVORGA OʻRNATILADI ~ WHICH WALLS SUIT THERMAL PANELS
ПОДОЙДУТ ЛИ ТЕРМОПАНЕЛИ ДЛЯ СТАРЫХ СТЕН С НЕРОВНОЙ ГЕОМЕТРИЕЙ? ~ TERMOPANEL NOTEKIS ESKI DEVORGA MOS KELADIMI? ~ DO THERMAL PANELS SUIT OLD, UNEVEN WALLS?
ПОДХОДЯТ ЛИ ТЕРМОПАНЕЛИ ДЛЯ КИРПИЧНЫХ СТЕН? ~ TERMOPANEL GʻISHT DEVORGA MOS KELADIMI? ~ DO THERMAL PANELS SUIT BRICK WALLS?
Саманная стена ~ Samon devor ~ Adobe wall
Кирпичная стена ~ Gʻisht devor ~ Brick wall
Термопанель с текстурой кирпича — эффективное решение для обновления старых частных домов с глиняными стенами. Лицевая поверхность из мраморной крошки формирует выразительный кирпичный фасад, а теплоизоляционная основа повышает энергоэффективность здания. ~ Gʻisht naqshli termopanel loy devorli eski uylarni yangilash uchun qulay yechim. Marmar kroshkali yuza ifodali gʻisht fasad koʻrinishini beradi, issiqlikni saqlaydigan asos esa binoning energiya tejamkorligini oshiradi. ~ A brick-textured thermal panel is an effective way to renew old private houses with clay walls. The marble-chip face forms an expressive brick facade, and the insulating base makes the building more energy efficient.
Термопанель с двухслойной структурой: верхний слой слегка выступает, создавая мягкий рельеф с плавными закруглёнными краями. Лицевая поверхность из мраморной крошки — белая, как мрамор, или цвета травертина. ~ Ikki qatlamli termopanel: ustki qatlam biroz boʻrtib, yumaloq chetli mayin relyef hosil qiladi. Yuzasi marmar kroshkadan: marmardek oq yoki travertin rangida. ~ A thermal panel with a two-layer structure: the top layer stands out slightly and forms a soft relief with rounded edges. The marble-chip face is marble-white or travertine-coloured.
Панели можно монтировать напрямую на кирпичную стену уже на этапе возведения коробки, без дополнительной подготовки основания. ~ Panellarni bino qutisi qurilayotgandayoq, asosni qoʻshimcha tayyorlamasdan gʻisht devorga oʻrnatish mumkin. ~ The panels can be fixed straight to a brick wall while the shell is being built, with no extra preparation.
Монтаж возможен напрямую на глиняную стену уже на этапе коробки или при реконструкции, без сложной подготовки. ~ Loy devorga toʻgʻridan-toʻgʻri, qurilish bosqichida yoki rekonstruksiyada, murakkab tayyorgarliksiz oʻrnatiladi. ~ They can be fixed straight to a clay wall during construction or renovation, with no complex preparation.
ПОДХОДИТ ~ MOS KELADI ~ SUITABLE
МОЖНО ЛИ КРЕПИТЬ ТЕРМОПАНЕЛИ НА ОШТУКАТУРЕННУЮ ПОВЕРХНОСТЬ? ~ TERMOPANELNI SUVOQLI YUZAGA MAHKAMLASA BOʻLADIMI? ~ CAN THERMAL PANELS BE FIXED TO PLASTER?
МОЖНО ЛИ УСТАНАВЛИВАТЬ ТЕРМОПАНЕЛИ НА СТЕНУ ИЗ ГАЗОБЕТОНА? ~ TERMOPANELNI GAZOBETON DEVORGA OʻRNATSA BOʻLADIMI? ~ CAN THERMAL PANELS BE FIXED TO AERATED CONCRETE?
Штукатурка ~ Shtukaturka ~ Plaster
Пеноблок, газобетон ~ Penoblok, gazobeton ~ Foam block, aerated concrete
Термопанель «Билайн» — архитектурное решение для ровных оштукатуренных стен. Верхняя поверхность формирует объёмный рельеф с чёткими выступами и аккуратными гранями, подчёркивая ритм фасада. ~ «Bilayn» termopaneli tekis suvoqli devorlar uchun meʼmoriy yechim. Ustki yuzasi aniq chiqiq va tartibli qirrali hajmdor relyef hosil qilib, fasad ritmini taʼkidlaydi. ~ The Beeline thermal panel is an architectural solution for even plastered walls. Its face forms a raised relief with clear projections and neat edges that brings out the rhythm of the facade.
Термопанели «Куба» формируют объёмный рельеф с чёткими выступами и аккуратными гранями. Геометрическая структура придаёт зданию ощущение монументальности и визуальной глубины. ~ «Kuba» termopaneli aniq chiqiq va tartibli qirrali hajmdor relyef hosil qiladi. Geometrik tuzilishi binoga salobat va chuqurlik beradi. ~ Cuba thermal panels form a raised relief with clear projections and neat edges. The geometric structure gives the building a sense of solidity and visual depth.
Монтаж возможен напрямую на подготовленное основание, без дополнительной подготовки. ~ Tayyor asosga toʻgʻridan-toʻgʻri, qoʻshimcha ishsiz oʻrnatiladi. ~ They are fixed straight to a prepared base, with no extra work.
Монтаж возможен напрямую на подготовленное основание, включая кирпич, пеноблок или газобетон. ~ Tayyor asosga, jumladan gʻisht, penoblok yoki gazobetonga toʻgʻridan-toʻgʻri oʻrnatiladi. ~ They are fixed straight to a prepared base, including brick, foam block or aerated concrete.
МОЖНО ЛИ МОНТИРОВАТЬ ТЕРМОПАНЕЛИ НА ШЛАКОБЛОЧНУЮ СТЕНУ? ~ TERMOPANELNI SHLAKOBLOK DEVORGA OʻRNATSA BOʻLADIMI? ~ CAN THERMAL PANELS BE FIXED TO CINDER BLOCK?
МОЖНО ЛИ КЛЕИТЬ ТЕРМОПАНЕЛИ НА OSB-ПАНЕЛИ? ~ TERMOPANELNI OSB PANELGA YELIMLASA BOʻLADIMI? ~ CAN THERMAL PANELS BE GLUED TO OSB BOARDS?
Шлакоблок ~ Shlakoblok ~ Cinder block
OSB-панели ~ OSB panel ~ OSB boards
Объёмная поверхность термопанелей с чёткими гранями и выразительными выступами создаёт эффект динамичного рельефа и придаёт фасаду архитектурную выразительность. ~ Termopanelning aniq qirra va ifodali chiqiqli hajmdor yuzasi jonli relyef hosil qilib, fasadga meʼmoriy ifoda beradi. ~ The raised surface with clear edges and bold projections makes a dynamic relief and gives the facade architectural character.
Термопанели подходят для монтажа на панели OSB с использованием пеноклея: быстро, надёжно и без дополнительной подготовки основания. ~ Termopanel OSB panelga koʻpik yelim (penokley) bilan oʻrnatiladi: tez, ishonchli va asosni qoʻshimcha tayyorlamasdan. ~ Thermal panels are fixed to OSB boards with foam adhesive: fast, reliable and with no extra preparation.
Панели легко монтируются на подготовленное основание, включая кирпич, шлакоблок, пеноблок или газобетон. ~ Panellar tayyor asosga, jumladan gʻisht, shlakoblok, penoblok yoki gazobetonga oson oʻrnatiladi. ~ The panels are easily fixed to a prepared base, including brick, cinder block, foam block or aerated concrete.
Объёмная поверхность с чёткими гранями подчёркивает игру света и тени на фасаде. ~ Aniq qirrali hajmdor yuza fasadda nur va soya oʻyinini kuchaytiradi. ~ The raised surface with clear edges brings out the play of light and shadow on the facade.
МАТЕРИАЛЫ И ЦВЕТА ~ MATERIAL VA RANGLAR ~ MATERIALS AND COLOURS
Лёгкий элемент. Прочный фасад ~ Yengil element.|Mustahkam fasad ~ Light element.|Strong facade
Лицевой слой ~ Yuz qatlami ~ Face layer
Мраморная крошка: прочная декоративная поверхность с чётким рельефом. ~ Marmar kroshka: aniq relyefli mustahkam bezak yuzasi. ~ Marble chips: a strong decorative surface with crisp relief.
Основа — пенопласт ~ Penoplast asos ~ EPS foam base
Лёгкая теплоизоляционная основа: элементы легко поднимать и монтировать. ~ Yengil, issiqlikni saqlaydigan asos: elementni koʻtarish va oʻrnatish oson. ~ A light insulating base: the elements are easy to lift and install.
Основа — базальт ~ Bazalt asos ~ Basalt base
Для термопанелей: теплоизоляционная основа из базальта. ~ Termopanel uchun: bazaltdan issiqlikni saqlaydigan asos. ~ For thermal panels: an insulating basalt base.
Свойства ~ Xususiyatlari ~ Properties
КАРНИЗ В РАЗРЕЗЕ: ЛИЦЕВОЙ СЛОЙ И ОСНОВА ~ KARNIZ KESIMI: YUZ QATLAMI VA ASOS ~ CORNICE SECTION: FACE LAYER AND BASE
Устойчивость к влаге и перепадам температур, сохранение формы и цвета на долгие годы. ~ Namga va harorat oʻzgarishiga chidamli, shakli va rangini uzoq yillar saqlaydi. ~ Resistant to moisture and temperature swings; keeps its shape and colour for many years.
ЦВЕТА ~ RANGLAR ~ COLOURS
Покраска ~ Boʻyash ~ Painting
Лицевой слой можно оставить в натуральном цвете или окрасить фасадной краской по проекту. ~ Yuz qatlamini tabiiy rangida qoldirish yoki loyiha boʻyicha fasad boʻyogʻi bilan boʻyash mumkin. ~ The face layer can keep its natural colour or be painted with facade paint to suit the project.
ТРАВЕРТИН ~ TRAVERTIN ~ TRAVERTINE
МРАМОР ~ MARMAR ~ MARBLE
Тёплый бежевый тон натурального травертина. ~ Tabiiy travertinning iliq bej rangi. ~ The warm beige of natural travertine.
Белый лицевой слой, как мрамор. ~ Marmardek oq yuz qatlami. ~ A white, marble-like face layer.
МОНТАЖ ~ MONTAJ ~ INSTALLATION
Монтаж за 5 шагов ~ Montaj:|5 qadam ~ Installation|in 5 steps
Основание ~ Asos ~ Base
Стена очищается и выравнивается. Подходят кирпич, газобетон, пеноблок, шлакоблок, штукатурка, OSB и саманные стены. ~ Devor tozalanadi va tekislanadi. Gʻisht, gazobeton, penoblok, shlakoblok, shtukaturka, OSB va samon devorlar mos keladi. ~ Clean and level the wall. Brick, aerated concrete, foam block, cinder block, plaster, OSB and adobe walls are suitable.
Раскладка ~ Joylashtirish ~ Layout
Элементы раскладываются по схеме фасада снизу вверх: цоколь, панели, пояса, карнизы. ~ Elementlar fasad sxemasi boʻyicha pastdan yuqoriga joylanadi: sokol, panel, belbogʻ, karniz. ~ Lay the elements out from bottom to top following the facade plan: plinth, panels, bands, cornices.
Крепление ~ Mahkamlash ~ Fixing
Элементы крепятся на клей; карнизы и крупные элементы дополнительно фиксируются анкерами-аграфами. ~ Elementlar yelimga oʻrnatiladi; karniz va yirik elementlar agraf ankerlar bilan ham mahkamlanadi. ~ Elements are glued; cornices and large elements are also secured with metal anchors.
КАРНИЗ С ОСНОВОЙ И АНКЕРАМИ-АГРАФАМИ ~ ASOSI VA AGRAF ANKERLARI BILAN KARNIZ ~ CORNICE WITH BASE AND METAL ANCHORS
Швы ~ Choklar ~ Joints
Швы между элементами заполняются и затираются — фасад выглядит цельным. ~ Elementlar orasidagi choklar toʻldirilib, silliqlanadi: fasad yaxlit koʻrinadi. ~ Joints between the elements are filled and smoothed, so the facade looks seamless.
Отделка ~ Pardoz ~ Finishing
Фасад остаётся в натуральном цвете лицевого слоя или окрашивается фасадной краской. ~ Fasad yuz qatlamining tabiiy rangida qoladi yoki fasad boʻyogʻi bilan boʻyaladi. ~ The facade keeps the natural colour of the face layer or is painted with facade paint.
Схема монтажа и расход материалов для вашего фасада — у менеджера SPS. ~ Fasadingiz uchun montaj sxemasi va material sarfini SPS menejeri beradi. ~ Ask an SPS manager for the installation plan and material quantities for your facade.
СТЕНА · КЛЕЙ · ОСНОВА ИЗ ПЕНОПЛАСТА · ТЕРМОПАНЕЛЬ ~ DEVOR · YELIM · PENOPLAST ASOS · TERMOPANEL ~ WALL · ADHESIVE · EPS FOAM BASE · THERMAL PANEL
Отделка и утепление фасада за один монтаж: декоративный лицевой слой на основе из пенопласта или базальта. Фактуры кирпича, камня, гладкие и геометрические. ~ Bitta montajda ham pardoz, ham isitish: penoplast yoki bazalt asosdagi bezakli yuz qatlami. Gʻisht, tosh, silliq va geometrik fakturalar. ~ Facade finishing and insulation in one installation: a decorative face layer on an EPS foam or basalt base. Brick and stone textures, smooth and geometric.
ЭСКИЗ · РАЗМЕР ИЗДЕЛИЯ, ММ ~ ESKIZ · MAHSULOT OʻLCHAMI, MM ~ SKETCH · PRODUCT SIZE, MM
ЭСКИЗ · РАСКЛАДКА КОМПЛЕКТА, ММ ~ ESKIZ · TOʻPLAM JOYLASHUVI, MM ~ SKETCH · SET LAYOUT, MM
ОСНОВА ~ ASOS ~ BASE
Пенопласт ~ Penoplast ~ EPS foam
Базальт ~ Bazalt ~ Basalt
ЦВЕТ ~ RANG ~ COLOUR
Травертин ~ Travertin ~ Travertine
Мрамор ~ Marmar ~ Marble
РАСЧЁТ ФАСАДА ~ FASADNI HISOBLASH ~ FACADE ESTIMATE
Бесплатно у менеджера ~ Menejerdan bepul ~ Free from a manager
Бетон ~ Beton ~ Concrete
Крупноформатные панели длиной 1200 мм с горизонтальным рустом: быстро закрывают большие плоскости и задают спокойный ритм фасада. ~ Uzunligi 1200 mm, gorizontal rustli yirik panellar: katta yuzani tez yopadi, fasadga sokin ritm beradi. ~ Large 1200 mm panels with horizontal rustication: they cover large surfaces quickly and give the facade a calm rhythm.
Объёмный рельеф для акцентных зон: волна, ромб, круги, 3D-грани. Свет и тень делают фасад выразительным в любое время дня. ~ Urgʻu joylari uchun hajmdor relyef: toʻlqin, romb, doira, 3D qirralar. Nur va soya fasadni kunning istalgan vaqtida jonli koʻrsatadi. ~ Raised relief for accent areas: wave, diamond, circles, 3D facets. Light and shadow make the facade expressive at any time of day.
Завершают фасад и делят его по этажам. Высота профиля от 180 до 500 мм, вынос до 135 мм — от лёгкого пояса до массивного подкровельного карниза. ~ Fasadni yakunlaydi va qavatlarga ajratadi. Profil balandligi 180 mm dan 500 mm gacha, chiqishi 135 mm gacha: yengil belbogʻdan tom ostidagi yirik karnizgacha. ~ They finish the facade and divide it by floors. Profile height from 180 to 500 mm, projection up to 135 mm: from a light band to a massive eaves cornice.
Узкие профили шириной 150 мм для аккуратного обрамления и разделения плоскостей фасада. ~ Eni 150 mm ingichka profillar: fasad yuzalarini hoshiyalaydi va ajratadi. ~ Narrow 150 mm profiles for neat framing and dividing of facade surfaces.
Вертикальные элементы шириной от 100 до 500 мм: подчёркивают углы, простенки и входные группы, придают фасаду классическую строгость. ~ Eni 100 mm dan 500 mm gacha tik elementlar: burchak, deraza oraligʻi va kirish qismini ajratib koʻrsatadi, fasadga klassik ohang beradi. ~ Vertical elements 100 to 500 mm wide: they emphasise corners, piers and entrances and give the facade classic rigour.
Завершают пилястру сверху и снизу — пилястра превращается в классическую колонну. ~ Pilyastraning tepasi va pastini yakunlaydi: pilyastra klassik ustunga aylanadi. ~ They finish a pilaster at the top and bottom, turning it into a classic column.
Панели с рамочным рисунком для нижней части фасада: защищают и оформляют цоколь здания. ~ Fasadning pastki qismi uchun ramkali panellar: bino sokolini himoya qiladi va bezaydi. ~ Panels with a framed pattern for the lower part of the facade: they protect and finish the plinth.
Тонкая облицовка толщиной 15 мм с фактурой природного камня и травертина. ~ Tabiiy tosh va travertin fakturali, qalinligi 15 mm yupqa qoplama. ~ Thin 15 mm cladding with the texture of natural stone and travertine.
ЗАМЕТКИ ~ QAYDLAR ~ NOTES
Для заметок ~ Qaydlar uchun ~ For your notes
ПАРТНЁРАМ ~ HAMKORLARGA ~ FOR PARTNERS
Дилерам и строителям ~ Diler va|quruvchilarga ~ For dealers|and builders
Ищем дилеров и дистрибьюторов в Узбекистане и странах СНГ. Оптовым клиентам и строительным компаниям — специальные условия по запросу. ~ Oʻzbekiston va MDH davlatlarida diler va distribyutorlar izlayapmiz. Ulgurji mijozlar va qurilish kompaniyalariga maxsus shartlar soʻrov boʻyicha. ~ We are looking for dealers and distributors in Uzbekistan and the CIS. Special terms for wholesale customers and construction companies on request.
Прямые поставки с завода ~ Zavoddan toʻgʻridan-toʻgʻri ~ Direct supply from the factory
Без посредников — со склада в Ташкенте. ~ Vositachisiz, Toshkentdagi ombordan. ~ No middlemen: straight from our warehouse in Tashkent.
Весь фасад в одном ассортименте ~ Butun fasad bitta assortimentda ~ The whole facade in one range
Термопанели, декор, карнизы, тяги, пилястры, капители, цоколь, камень. ~ Termopanel, dekor, karniz, tyaga, pilyastra, kapitel, sokol, tosh. ~ Thermal panels, decor, cornices, mouldings, pilasters, capitals, plinths, stone.
Отгрузка с документами ~ Hujjatlar bilan joʻnatish ~ Dispatch with documents
Инвойс и упаковочный лист для экспорта. ~ Eksport uchun invoys va oʻram varagʻi. ~ An invoice and a packing list for export.
Расчёт по проекту ~ Loyiha boʻyicha hisob ~ Project estimate
Подбор элементов и расчёт количества — бесплатно у менеджера. ~ Menejer elementlarni tanlab, sonini bepul hisoblaydi. ~ A manager selects the elements and works out quantities free of charge.
УСЛОВИЯ ДЛЯ ПАРТНЁРОВ ~ HAMKORLIK SHARTLARI ~ PARTNER TERMS
Как заказать фасад ~ Fasadga qanday|buyurtma beriladi ~ How to order|a facade
ВЫБЕРИТЕ ЭЛЕМЕНТЫ ~ ELEMENTLARNI TANLANG ~ CHOOSE THE ELEMENTS
В каталоге или на сайте spsplast.uz. Код модели указан на каждой странице. ~ Katalogdan yoki spsplast.uz saytidan. Model kodi har bir betda yozilgan. ~ In this catalog or at spsplast.uz. The model code is on every page.
ПОЛУЧИТЕ РАСЧЁТ ~ HISOBNI OLING ~ GET AN ESTIMATE
Пришлите фото или проект фасада — менеджер бесплатно рассчитает м² и количество элементов. ~ Fasad fotosi yoki loyihasini yuboring: menejer m² va elementlar sonini bepul hisoblaydi. ~ Send a photo or project of the facade: a manager will work out the m² and number of elements free of charge.
ПРОИЗВОДСТВО И ОТГРУЗКА ~ ISHLAB CHIQARISH VA JOʻNATISH ~ PRODUCTION AND DISPATCH
Элементы комплектуются и отгружаются со склада в Ташкенте. ~ Elementlar Toshkentdagi ombordan yigʻib joʻnatiladi. ~ Elements are packed and dispatched from our warehouse in Tashkent.
ДОСТАВКА И МОНТАЖ ~ YETKAZIB BERISH VA MONTAJ ~ DELIVERY AND INSTALLATION
Доставка по Узбекистану и в 9 стран, консультация по монтажу. ~ Oʻzbekiston boʻylab va 9 davlatga yetkazamiz, montaj boʻyicha maslahat beramiz. ~ Delivery across Uzbekistan and to 9 countries, with installation advice.
ОНЛАЙН ~ ONLAYN ~ ONLINE
Все элементы на сайте ~ Hamma element saytda ~ All elements online
QR-код на странице модели открывает её страницу на сайте spsplast.uz. ~ Model betidagi QR kod uning spsplast.uz saytidagi sahifasini ochadi. ~ The QR code on a model page opens that model at spsplast.uz.
Сайт и каталог моделей ~ Sayt va modellar katalogi ~ Website and model catalog
Заказ ~ Buyurtma ~ Order
Подбор элементов, бесплатный расчёт фасада, отгрузка и доставка — звоните или пишите в Telegram и WhatsApp. ~ Element tanlash, fasadni bepul hisoblash, joʻnatish va yetkazib berish boʻyicha qoʻngʻiroq qiling yoki Telegram va WhatsApp ga yozing. ~ Element selection, a free facade estimate, dispatch and delivery: call us or write on Telegram and WhatsApp.
# --- 4 zabor / skameyka
Формы для еврозаборов и скамеек ~ Yevropanjara|va skameyka|qoliplari ~ Concrete fence|and bench|molds
Stone Profy Servise (SPS) 20 лет производит пластиковые формы для тротуарной плитки, фасадного декора, еврозаборов и малых архитектурных форм. Собственное производство из полипропилена (PP): вы покупаете у завода, без посредников. ~ Stone Profy Servise (SPS) 20 yildan beri trotuar plitkasi, fasad dekori, yevropanjara va kichik meʼmoriy shakllar uchun plastik qoliplar ishlab chiqaradi. Oʻz zavodimizda polipropilendan (PP): vositachisiz, zavoddan olasiz. ~ For 20 years Stone Profy Servise (SPS) has been making plastic molds for paving stones, facade decor, concrete fences and garden architecture. We produce them ourselves from polypropylene (PP): you buy from the factory, with no middlemen.
Формы из полипропилена (PP) ~ Polipropilen (PP) qoliplar ~ Polypropylene (PP) molds
Еврозабор: панель 500 мм по высоте, толщина 50 мм, секция — 4 панели ~ Yevropanjara: panel balandligi 500 mm, qalinligi 50 mm, seksiya 4 panel ~ Fence: panel 500 mm high, 50 mm thick, 4 panels per section
НА НАШЕМ ЗАВОДЕ ~ BIZNING ZAVODDA ~ AT OUR FACTORY
Панели разных форм можно сочетать в одной секции ~ Bitta seksiyada turli qolip panellarini birga ishlatish mumkin ~ Panels from different molds can be combined in one section
Формы на фото — с производства SPS ~ Fotodagi qoliplar SPS zavodidan ~ The molds in the photos are from the SPS factory
Колпаки на столбы и парапеты для верха стены забора ~ Ustun qopqogʻi va devor tepasi uchun parapetlar ~ Post caps and copings for the top of the wall
Все формы в каталоге сфотографированы на нашем заводе. Изображения забора построены по рельефу этих форм; скамейки — фотографии готовых изделий из наших форм. ~ Katalogdagi hamma qolip oʻz zavodimizda suratga olingan. Panjara tasvirlari shu qoliplar relyefi boʻyicha qurilgan; skameykalar qoliplarimizda quyilgan tayyor buyumlar surati. ~ All molds in this catalog were photographed at our factory. The fence images are built from the relief of these molds; the benches are photos of finished products cast in our molds.
Скамейка: две бетонные боковины и деревянные рейки ~ Skameyka: ikkita beton yon qism va yogʻoch reykalar ~ Bench: two concrete sides and wooden slats
РАЗДЕЛ 1 · МОДЕЛЬНЫЙ РЯД ~ 1-BOʻLIM · MODELLAR ~ SECTION 1 · MODELS
РАЗДЕЛ 2 · МОДЕЛЬНЫЙ РЯД ~ 2-BOʻLIM · MODELLAR ~ SECTION 2 · MODELS
РАЗДЕЛ 3 · БЕТОН И ДЕРЕВО · ПРОИЗВОДСТВО SPS ~ 3-BOʻLIM · BETON VA YOGʻOCH · SPS ISHLAB CHIQARGAN ~ SECTION 3 · CONCRETE AND WOOD · MADE BY SPS
Бетонные панели 500 мм с рельефом. Ниже — вид готовой панели из каждой формы. ~ 500 mm relyefli beton panellar. Quyida har bir qolipdan chiqadigan tayyor panel. ~ 500 mm concrete panels with relief. Below is the finished panel from each mold.
Формы для еврозаборов ~ Yevropanjara qoliplari ~ Concrete fence molds
СЕКЦИЯ — 4 ПАНЕЛИ ~ SEKSIYA: 4 PANEL ~ SECTION: 4 PANELS
Панели разных форм можно сочетать в одной секции: сверху арка или орнамент, ниже — камень или кирпич. ~ Bitta seksiyada turli qolip panellarini birga ishlatish mumkin: tepada arka yoki ornament, pastda tosh yoki gʻisht. ~ Panels from different molds can be combined in one section: an arch or ornament on top, stone or brick below.
ЕВРОЗАБОР ~ YEVROPANJARA ~ CONCRETE FENCE
ЕВРОЗАБОР · ПАНЕЛЬ 500×1900 ~ YEVROPANJARA · PANEL 500×1900 ~ CONCRETE FENCE · PANEL 500×1900
Секция, мм ~ Seksiya, mm ~ Section, mm
ИЗДЕЛИЕ ~ MAHSULOT ~ PRODUCT
ПАНЕЛЬ ~ PANEL ~ PANEL
Бетонная панель еврозабора ~ Beton yevropanjara paneli ~ Concrete fence panel
МАТЕРИАЛ ФОРМЫ ~ QOLIP MATERIALI ~ MOLD MATERIAL
КОЛПАК «СОТЫ» ~ «SOTY» QOPQOQ ~ HONEYCOMB CAP
КОЛПАК НА СТОЛБ ~ USTUN QOPQOGʻI ~ POST CAP
ЧЕТЫРЁХСКАТНЫЙ ~ TOʻRT QIYALI ~ FOUR-SLOPE
КОЛПАК НА ЗАБОР ~ DEVOR QOPQOGʻI ~ WALL COPING
ДВУСКАТНЫЙ ~ IKKI QIYALI ~ TWO-SLOPE
ПАРАПЕТ «СОТЫ» ~ «SOTY» PARAPET ~ HONEYCOMB COPING
Эскиз ~ Eskiz ~ Sketch
ФОРМА ~ QOLIP ~ MOLD
уточняется ~ aniqlanmoqda ~ on request
Бетонный колпак на столб ~ Beton ustun qopqogʻi ~ Concrete post cap
ОПИСАНИЕ ~ TAVSIF ~ DESCRIPTION
Четыре ската с шестигранным рисунком «соты», по центру гребень в виде X. ~ Toʻrt qiyali, olti burchakli «soty» naqshi, markazida X shaklidagi tizma. ~ Four slopes with a hexagonal honeycomb pattern and an X-shaped ridge in the centre.
вид сверху и сбоку ~ tepadan va yondan ~ top and side view
Бетонный двускатный парапет ~ Ikki qiyali beton parapet ~ Concrete two-slope coping
Конёк вдоль длинной оси, на обоих скатах рисунок «соты», торцы скруглены. Для верха стены забора и ограждений. ~ Tizma uzunasiga oʻtgan, ikki qiyasida «soty» naqshi, uchlari yumaloq. Devor va panjara tepasi uchun. ~ A ridge along the long axis, a honeycomb pattern on both slopes, rounded ends. For the top of walls and fences.
Формы для садовых скамеек ~ Bogʻ|skameykasi|qoliplari ~ Garden|bench|molds
Форма отливает боковину скамейки из бетона. Скамейка собирается из двух одинаковых боковин и деревянных реек сиденья и спинки — рейки крепятся к боковинам болтами. ~ Qolipda skameykaning beton yon qismi quyiladi. Skameyka ikkita bir xil yon qism hamda oʻrindiq va suyanchiqning yogʻoch reykalaridan yigʻiladi: reykalar yon qismga bolt bilan mahkamlanadi. ~ The mold casts a concrete bench side. A bench is assembled from two identical sides and wooden slats for the seat and back; the slats are bolted to the sides.
2 боковины + рейки ~ 2 yon qism + reykalar ~ 2 sides + slats
Две боковины на одну скамейку ~ Bitta skameykaga ikkita yon qism ~ Two sides per bench
Белый бетон — рельеф формы переходит на изделие без потерь ~ Oq beton: qolip relyefi buyumga toʻliq oʻtadi ~ White concrete: the mold relief is reproduced in full
Длину скамейки задают рейки ~ Skameyka uzunligini reykalar belgilaydi ~ The slats set the bench length
САДОВАЯ СКАМЕЙКА · БОКОВИНА ~ BOGʻ SKAMEYKASI · YON QISM ~ GARDEN BENCH · SIDE
Скамейка ~ Skameyka ~ Bench
СКАМЕЙКА ~ SKAMEYKA ~ BENCH
РАЗМЕР ФОРМЫ, ММ ~ QOLIP OʻLCHAMI, MM ~ MOLD SIZE, MM
ГЛУБИНА ~ CHUQURLIK ~ DEPTH
Акантовый орнамент в двойной рамке, розетки на ножках и на спинке. Под волнообразное сиденье. ~ Qoʻsh ramkadagi akant naqshi, oyoq va suyanchiqda rozetkalar. Toʻlqinsimon oʻrindiq uchun. ~ Acanthus ornament in a double frame, rosettes on the legs and back. For a wave-shaped seat.
Боковина · 2 шт. ~ Yon qism · 2 dona ~ Side · 2 pcs
Плотная растительная вязь по всей боковине, двойной кант по контуру. Под волнообразное сиденье. ~ Butun yon qism boʻylab zich oʻsimlik naqshi, chetida qoʻsh hoshiya. Toʻlqinsimon oʻrindiq uchun. ~ Dense floral pattern over the whole side with a double edge line. For a wave-shaped seat.
Ромбическая решётка в центре, завитки и волюты на ножках и на спинке. ~ Markazida romb panjara, oyoq va suyanchiqda jingalak naqshlar. ~ A diamond lattice in the centre, scrolls and volutes on the legs and back.
Высокая спинка и подлокотник в одной отливке. Крупный лиственный орнамент, жемчужный пояс по краю. ~ Baland suyanchiq va tirsak qoʻygich bitta quymada. Yirik barg naqshi, chetida marvarid tizma. ~ A high back and armrest in one casting. Large leaf ornament with a beaded edge.
Боковина с подлокотником и сквозным проёмом. Орнамент по всему контуру ножек и спинки. ~ Tirsak qoʻygichli, oʻrtasi ochiq yon qism. Oyoq va suyanchiq chetlari boʻylab naqsh. ~ A side with an armrest and an open centre. Ornament along the legs and back.
Z-образная боковина без передней ножки. Национальный орнамент по контуру, гладкое поле в центре. ~ Old oyogʻi yoʻq, Z shaklidagi yon qism. Chetida milliy naqsh, oʻrtasi silliq. ~ A Z-shaped side with no front leg. National ornament along the edge, plain centre.
ГОТОВЫЕ СКАМЕЙКИ И УРНЫ ~ TAYYOR SKAMEYKA VA URNALAR ~ FINISHED BENCHES AND BINS
Трапециевидные опоры со сквозным проёмом, сиденье из деревянных реек. ~ Oʻrtasi ochiq trapetsiya tayanchlar, yogʻoch reykali oʻrindiq. ~ Open trapezoid supports, wooden slat seat.
Овальная кольцевая опора из бетона с крошкой, сиденье из реек. ~ Kroshkali betondan oval halqa tayanch, reykali oʻrindiq. ~ Oval ring support in terrazzo concrete, slat seat.
Литые боковины с подлокотниками, сиденье и спинка из реек. ~ Tirsak qoʻygichli quyma yon qismlar, reykali oʻrindiq va suyanchiq. ~ Cast sides with armrests, slat seat and back.
Боковины с растительным орнаментом, изогнутое сиденье со спинкой. ~ Oʻsimlik naqshli yon qismlar, egik oʻrindiq va suyanchiq. ~ Sides with floral ornament, curved seat with a back.
Боковина и спинка в одной отливке, сиденье и спинка из реек. ~ Yon qism va suyanchiq bitta quymada, reykali oʻrindiq va suyanchiq. ~ Side and back support in one casting, slat seat and back.
Боковины с подлокотником и проёмом, сиденье со спинкой. ~ Tirsak qoʻygichli, ochiq yon qismlar, suyanchiqli oʻrindiq. ~ Open sides with armrests, seat with a back.
Боковины-рамы со сквозным проёмом, скамейка без спинки. ~ Oʻrtasi ochiq rama yon qismlar, suyanchiqsiz skameyka. ~ Open frame sides, bench without a back.
Боковины в форме волюты, сиденье и спинка из реек. ~ Voluta shaklidagi yon qismlar, reykali oʻrindiq va suyanchiq. ~ Volute-shaped sides, slat seat and back.
Бетонный блок со встроенной урной, сиденье и спинка из реек. ~ Ichiga urna oʻrnatilgan beton blok, reykali oʻrindiq va suyanchiq. ~ Concrete block with a built-in bin, slat seat and back.
Опоры из тёмного бетона, спинка на металлической раме. ~ Toʻq rangli beton tayanchlar, metall ramali suyanchiq. ~ Dark concrete supports, back on a metal frame.
Опоры из тёмного бетона с крошкой, длинное сиденье без спинки. ~ Toʻq rangli kroshkali beton tayanchlar, suyanchiqsiz uzun oʻrindiq. ~ Dark terrazzo concrete supports, long seat without a back.
Блок со скруглёнными торцами и встроенной урной, сиденье из реек. ~ Uchlari yumaloq, ichiga urna oʻrnatilgan blok, reykali oʻrindiq. ~ Block with rounded ends and a built-in bin, slat seat.
Дуговая скамейка: изогнутое бетонное основание, радиальные рейки. ~ Yoysimon skameyka: egik beton asos, radial reykalar. ~ Curved bench: arched concrete base, radial slats.
Модульная скамейка с центральным вазоном для растений. ~ Oʻrtasida gul idishi bor modulli skameyka. ~ Modular bench with a central planter.
Бетонные опоры, длинное сиденье с короткой спинкой. ~ Beton tayanchlar, kalta suyanchiqli uzun oʻrindiq. ~ Concrete supports, long seat with a short back.
Наклонные треугольные боковины, сиденье и спинка из реек. ~ Qiya uchburchak yon qismlar, reykali oʻrindiq va suyanchiq. ~ Slanted triangular sides, slat seat and back.
Бетонный блок, спинка на металлической раме. ~ Beton blok, metall ramali suyanchiq. ~ Concrete block, back on a metal frame.
Прямоугольный бетонный блок, сиденье из реек без спинки. ~ Toʻgʻri burchakli beton blok, suyanchiqsiz reykali oʻrindiq. ~ Rectangular concrete block, slat seat without a back.
Шестигранная скамейка-пуф, сиденье из реек. ~ Olti qirrali puf-skameyka, reykali oʻrindiq. ~ Hexagonal pouf bench, slat seat.
Арочное бетонное основание, сиденье и спинка из реек. ~ Arkasimon beton asos, reykali oʻrindiq va suyanchiq. ~ Arched concrete base, slat seat and back.
Назовите код изделия (например, S-009 или U-003) и количество — менеджер сообщит цену и срок. Цены в каталоге не указаны. ~ Mahsulot kodi (masalan, S-009 yoki U-003) va sonini ayting: menejer narx va muddatni aytadi. Katalogda narx koʻrsatilmagan. ~ Tell us the product code (for example, S-009 or U-003) and quantity: a manager will give you the price and lead time. Prices are not listed.
УРНА ~ URNA ~ BIN
Цилиндр с металлическим поясом, металлическая вставка. ~ Metall belbogʻli silindr, ichi metall. ~ Cylinder with a metal band, metal liner.
Цилиндр, металлическая вставка. ~ Silindr, ichi metall. ~ Cylinder, metal liner.
Квадратная урна из двух блоков с металлическим поясом. ~ Ikki blokdan iborat kvadrat urna, metall belbogʻli. ~ Square bin of two blocks with a metal band.
Урна со скошенными гранями, металлическая вставка. ~ Qirralari qiya kesilgan urna, ichi metall. ~ Bin with bevelled edges, metal liner.
Позвоните или напишите в Telegram / WhatsApp. Назовите модели, длину забора или количество скамеек — менеджер рассчитает количество форм и стоимость. ~ Qoʻngʻiroq qiling yoki Telegram / WhatsApp ga yozing. Model, panjara uzunligi yoki skameyka sonini ayting: menejer qolip soni va narxini hisoblaydi. ~ Call us or write on Telegram / WhatsApp. Tell us the models, the fence length or the number of benches: a manager will work out the number of molds and the price.
''')
N3={}
_n=N; N=N3
names('''КИРПИЧ=GʻISHT=BRICK ; БИЛАЙН=BILAYN=BEELINE ; ГЛАДКИЙ=SILLIQ=SMOOTH ; КУБА=KUBA=CUBA ; КРУГЛАЯ=DUMALOQ=ROUND ; БРИЛЛИАНТ=BRILLIANT=BRILLIANT ; ЛАБИРИНТ=LABIRINT=LABYRINTH ; 3D=3D=3D
КАРНИЗ=KARNIZ=CORNICE ; ТЯГА=TYAGA=MOULDING ; ПИЛЯСТРА=PILYASTRA=PILASTER ; РИФЛЕНЫЙ=ARIQCHALI=FLUTED ; НАЛИЧНИК=NALICHNIK=WINDOW TRIM ; КАПИТЕЛЬ БАЗА=KAPITEL BAZA=CAPITAL BASE ; ЦОКОЛЬ=SOKOL=PLINTH
ТРАВЕРТИН 4 ШТ=TRAVERTIN, 4 DONA=TRAVERTINE, 4 PCS ; КАМЕНЬ 4 ШТ=TOSH, 4 DONA=STONE, 4 PCS ; КАМЕНЬ 6 ШТ=TOSH, 6 DONA=STONE, 6 PCS ; КОРКА 15×30=KORKA 15×30=ROCK FACE 15×30
ТЕРМОПАНЕЛИ=TERMOPANEL=THERMAL PANELS ; ПАНЕЛИ БИЛАЙН=BILAYN PANEL=BEELINE PANELS ; ДЕКОРАТИВНЫЕ ПАНЕЛИ=DEKOR PANEL=DECOR PANELS ; КАРНИЗЫ=KARNIZ=CORNICES ; ТЯГИ=TYAGA=MOULDINGS
ПИЛЯСТРЫ И НАЛИЧНИК=PILYASTRA VA NALICHNIK=PILASTERS AND TRIM ; КАПИТЕЛИ И БАЗЫ=KAPITEL VA BAZA=CAPITALS AND BASES ; ФАСАДНЫЙ КАМЕНЬ=FASAD TOSHI=FACADE STONE''')
for k in range(1,9): N3[f'ДЕКОР {k}']=(f'DEKOR {k}',f'DECOR {k}'); N3[f'БИЛАЙН {k}']=(f'BILAYN {k}',f'BEELINE {k}')
N4={}; N=N4
names('''МИЛЛИ АРКА=MILLIY ARKA=MILLI ARCH ; МИЛЛИ КРУГ=MILLIY DOIRA=MILLI CIRCLE ; МИЛЛИ ЛАБИРИНТ=MILLIY LABIRINT=MILLI LABYRINTH ; ОРНАМЕНТ=ORNAMENT=ORNAMENT ; КИРПИЧ=GʻISHT=BRICK ; КАМЕНЬ=TOSH=STONE ; ПЛИТНЯК=PLITNYAK=FLAGSTONE ; РЕЙКИ=REYKALAR=SLATS ; КАМЕННЫЕ БЛОКИ=TOSH BLOKLAR=STONE BLOCKS
КЛАССИК=KLASSIK=CLASSIC ; УСИМЛИК=OʻSIMLIK=USIMLIK ; ПАНЖАРА=PANJARA=PANJARA ; РОЯЛ=ROYAL=ROYAL ; КОМФОРТ=KOMFORT=COMFORT ; МОДЕРН=MODERN=MODERN''')
NAMES={1:_n,3:N3,4:N4}
# --- nomlar saytdagidek (menejer va mijoz bir xil nom ko'rsin)
for k,v in {'АЛТАЙ':('ALTAY','ALTAY'),'ДОРОЖКА КРУГЛАЯ':('DOROJKA DUMALOQ','TACTILE, DOMES'),'ДОРОЖКА ПОЛОСА':('DOROJKA POLOSA','TACTILE, BARS'),'ПЛЕТЁНКА':('PLETYONKA','BASKET WEAVE'),
 'МОНАКО':('MONAKO','MONAKO'),'ЦВЕТОК':('TSVETOK','TSVETOK'),'СТРЕЛКА':('STRELKA','STRELKA'),'ПОЛОСА':('POLOSA','POLOSA'),'КАЛИФОРНИЯ Г':('KALIFORNIYA G','KALIFORNIYA G'),'ШАШКА':('SHASHKA','SHASHKA'),
 'ДУБАЙ':('DUBAY','DUBAY'),'УЗОР 4 ГУЛ':('UZOR 4 GUL','UZOR 4 GUL'),'УЗОР':('UZOR','UZOR'),'ШЕРШАВЫЙ':('SHERSHAVIY','TEXTURED'),'КИРПИЧ 5 СМ':('KERPICH 5 SM','BRICK 5 CM'),'ГЛАДКИЙ':('GLADKIY','SMOOTH'),'ДОЖДИК':('DOJDIK','DOJDIK'),
 'ФАЙЗ':('FAIZ','FAIZ'),'АСТАНА':('ASTANA','ASTANA'),'ГЛЯНЕЦ':('GLYANETS','GLOSSY'),'САПФИР':('SAFIR','SAPPHIRE'),'ВЬЕТНАМ':('VETNAM','VIETNAM'),'АЛЕЯ УЗОР':('ALEYA UZOR','ALEYA UZOR'),
 'АЗАЛИЯ 1':('AZALIYA 1','AZALIYA 1'),'АЗАЛИЯ 2':('AZALIYA 2','AZALIYA 2'),'АЗИЯ':('AZIYA','AZIYA'),'АЗИЯ 1':('AZIYA 1','AZIYA 1'),'АЗИЯ 2':('AZIYA 2','AZIYA 2'),'АЗИЯ 3':('AZIYA 3','AZIYA 3'),'БУХОРО':('BUXORO','BUXORO'),'АФИНА':('AFINA','AFINA'),
 'РОККИ':('ROKKI','ROKKI'),'МАРОКАШ':('MAROKESH','MAROKASH'),'ХОККЕЙ':('XOKKEY','XOKKEY'),'ПАЛЬМА':('PALMA','PALMA'),'ВЕНТИЛЯТОР':('VENTILYATOR','VENTILYATOR'),'ВИНДОВС':('VINDOVS','VINDOVS'),'ОРХИДЕЯ':('ORXIDEYA','ORXIDEYA'),
 'БУМЕРАНГ':('BUMERANG','BUMERANG'),'РОМБИК':('ROMBIK','ROMBIK'),'СТАРЫЙ':('ESKI','OLD'),'ФЛАЖОК':('FLAJOK','FLAG'),'ОКЕАН':('OKEAN','OCEAN'),'ЭКСКЛЮЗИВ':('EKSKLYUZIV','EXCLUSIVE'),'БОДОМ':('BODOM','ALMOND'),'САЯНЫ':('SAYANI','SAYANY'),'МОЗАЙКА':('MOZAIKA','MOZAIKA')}.items():
    assert k in NAMES[1],k; NAMES[1][k]=v
for k,v in {'МИЛЛИ АРКА':('MILLI ARKA','MILLI ARCH'),'МИЛЛИ КРУГ':('MILLI DOIRA','MILLI CIRCLE'),'МИЛЛИ ЛАБИРИНТ':('MILLI LABIRINT','MILLI LABYRINTH'),'УСИМЛИК':('USIMLIK','USIMLIK')}.items(): NAMES[4][k]=v

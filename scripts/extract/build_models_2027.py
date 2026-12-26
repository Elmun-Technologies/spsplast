#!/usr/bin/env python3
"""SPS Plast — `data/models-2027.json` generator (redesign-2027, bosqich 0).

Manbalar (ustuvorlik bilan, docs/design-handoff/data-sources/README.md bo'yicha):
  1. SPS_yakuniy_jadval.xlsx            — trotuar modellari (asosiy)
  2. SPS_real_malumotlar_bazasi.xlsx    — fasad/dekor/skameyka + surat↔model bog'lanishi
  3. src/data/catalog.json (2026)       — faqat RASM manbai sifatida (studiya fotolari)

Qoidalar:
  * Raqam o'ylab topilmaydi. Manbada yo'q bo'lsa -> null (+ docs/data-questions.md).
  * Tarjimalar (ru kirill / en) repoda YO'Q (yakuniy PDF kutilmoqda) -> null.
  * Bo'limlar: trotuar = yakuniy jadval; fasad/dekor/skameyka = 3-varaq,
    bo'limga tegishligi docs/REAL-CATALOG.md 2.B tasnifi bo'yicha (savol sifatida belgilangan).
  * Skript deterministik: bir xil manba -> bir xil JSON.

Chiqish:
  data/models-2027.json          — sayt o'qiydigan yagona katalog
  data/image-jobs-2027.json      — build_images_2027.py uchun manba->nishon ro'yxati
  docs/data-questions.md         — biznesdan so'raladigan savollar (generator yozadi)
"""
import json
import os
import re
import unicodedata

import openpyxl

import sys
sys.path.insert(0, os.path.dirname(__file__))
from cutout_2027 import write_catalog  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HANDOFF_XLSX = os.path.join(ROOT, "docs/design-handoff/data-sources/SPS_yakuniy_jadval.xlsx")
REAL_XLSX = os.path.join(ROOT, "docs/design-handoff/data-sources/SPS_real_malumotlar_bazasi.xlsx")
CATALOG_2026 = os.path.join(ROOT, "docs/legacy/catalog-2026.json")  # Stage 5: arxiv nusxa
OUT_JSON = os.path.join(ROOT, "data/models-2027.json")
OUT_TS = os.path.join(ROOT, "src/data/models2027.ts")
OUT_JOBS = os.path.join(ROOT, "data/image-jobs-2027.json")
OUT_QUESTIONS = os.path.join(ROOT, "docs/data-questions.md")
CATALOG3D = os.path.join(ROOT, "data/catalog3d-2027.json")       # build_3d_catalog_2027.py
TERMOPANEL = os.path.join(ROOT, "data/termopanel-2027.json")     # build_termopanel_2027.py
OUT_MODEL3D = os.path.join(ROOT, "src/components/model2027/model3d.generated.ts")
OUT_MOVED = os.path.join(ROOT, "data/moved-2027.json")           # build_redirects_2027.py o'qiydi
LIVE_DIR = os.path.join(ROOT, "media-src/live")                  # tirik suratlar (H4)

SECTION_OF_PREFIX = {  # docs/REAL-CATALOG.md 2.B tasnifi (2026 sayt kategoriyalari)
    "fasad": ["fasad", "beeline", "kirpich", "quba", "qubba", "rus ", "rus2", "rus3",
              "labirint", "brilliant", "shershaviy", "3d"],
    "dekor": ["karniz", "pilyastr", "kapitel", "sokol", "kalonna", "nakonechnik", "zina", "rom "],
    "skameyka": ["skameyka"],
}

# HANDOFF.md 5-bo'lim: "Ko'p so'raladigan" tartibi (kod bo'yicha)
POPULARITY = ["70", "01", "85", "83", "42", "89", "F17", "Z05", "30", "22", "64", "05"]

QUESTIONS: list[str] = []

# Qo'lda qo'shiladigan, generator qayta yozsa ham yo'qolmaydigan savollar.
MANUAL_QUESTIONS: list[str] = [
    "Kontakt handledari zid: eski saytda Telegram @sps_stone va Instagram sps.stone, "
    "HANDOFF 1-bo'limda @spsplastuz va @spsplast.uz. Qaysi biri to'g'ri?",
    "PDF katalog: sayt hozircha 2026 (uz, 130 model) PDF'ga havola beradi. "
    "2027 uch tilli PDF qachon tayyor bo'ladi va qayerga joylanadi?",
    "Bo'lim nomlari RU/EN (hozir: Тротуарная плитка / Paving slabs ...) — yakuniy PDF'dagi "
    "rasmiy nomlar bilan almashtirilishi kerak.",
    "E-pochta: HANDOFF'da [E-POCHTA] placeholder, eski saytda stoneprofyservise@mail.ru edi. "
    "Yangi saytda ko'rsatiladimi?",
]


def q(text: str) -> None:
    if text not in QUESTIONS:
        QUESTIONS.append(text)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).lower()
    s = re.sub(r"[«»\"'().,/·—–\-]", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def uz_typo(s: str) -> str:
    """Bo'g'in ichidagi apostrofni tipografik qiladi: o'/g' -> ‘, boshqasi (tutuq) -> ’."""
    return re.sub(r"([A-Za-z])['‘’ʻʼ](?=[a-z])", lambda m: m.group(1) + ("‘" if m.group(1) in "oOgG" else "’"), s)


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).lower()
    s = s.replace("‘", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def num(s) -> str | None:
    """Manbadagi sonni '3,52' ko'rinishiga keltiradi (uz o'nlik vergul)."""
    if s is None:
        return None
    t = str(s).strip().replace(",", ".")
    if not t or t == "-":
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    txt = f"{v:.3f}".rstrip("0").rstrip(".")
    return txt.replace(".", ",")


def parse_molds_cell(cell: str):
    """Yakuniy jadval 'Qoliplar' katagi -> molds[] (A|B|V bo'laklari)."""
    molds = []
    if not cell:
        return molds
    parts = [p.strip() for p in str(cell).split("|")]
    letters = "ABC"
    for i, part in enumerate(parts):
        letter = letters[i] if i < len(letters) else "D"
        m_lab = re.match(r"^([A-Z])\s*:", part)
        if m_lab:
            letter = m_lab.group(1)
            part = part[m_lab.end():]
        size = None
        m_size = re.search(r"(\d{2,3})\s*[×x]\s*(\d{2,3})(?:\s*[×x]\s*(\d{2,3}))?\s*mm", part)
        if m_size:
            a, b, c = m_size.groups()
            size = f"{a}×{b}" + (f"×{c}" if c else "")
            depth = c
        else:
            depth = None
            m_cm = re.search(r"(\d{1,3}(?:[.,]\d+)?)\s*[×x]\s*(\d{1,3}(?:[.,]\d+)?)", part)
            if m_cm:  # kitobcha uslubi: sm da yozilgan (30×40, 17,5×17,5)
                a, b = m_cm.groups()
                size = f"{int(round(float(a.replace(',', '.')) * 10))}×{int(round(float(b.replace(',', '.')) * 10))}"
            m_ch = re.search(r"chuq\.?\s*([\d.,]+)\s*sm", part)
            if m_ch:
                depth = str(int(round(float(m_ch.group(1).replace(",", ".")) * 10)))
        g = None
        m_g = re.search(r"([\d.,]+)\s*g\b", part)
        if m_g:
            g = int(round(float(m_g.group(1).replace(",", "."))))
        per = None
        # "1 m² ga 11 dona" / "15 + 15 dona". Avvalgi variant `[\d.,]+` bilan
        # vergulni ham ushlab, per="," chiqarar edi — endi faqat raqam.
        m_d = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:\+\s*(\d+(?:[.,]\d+)?)\s*)?dona", part)
        if m_d:
            first = num(m_d.group(1))
            second = num(m_d.group(2)) if m_d.group(2) else None
            per = f"{first} + {second}" if second else first
        if size is None and depth is None and g is None and per is None:
            continue
        molds.append({"l": letter, "size": size, "depth": depth, "g": g, "_per": per})
    return molds


def load_trotuar():
    wb = openpyxl.load_workbook(HANDOFF_XLSX, data_only=True)
    ws = wb["Yakuniy jadval"]
    models = []
    for row in list(ws.iter_rows(values_only=True))[2:]:
        bet, code, name, manba, molds_cell, kg, kg_old, holat = (list(row) + [None] * 8)[:8]
        if not name:
            continue
        holat = str(holat or "").strip()
        if holat == "olib tashlanadi":
            q(f"Model `{name}` (bet {bet}) 'olib tashlanadi' deb belgilangan — katalogga kiritilmadi. Tasdiqlang.")
            continue
        name = re.sub(r"\s*\(oldin:.*?\)", "", str(name)).strip()
        name = re.sub(r"\s*—\s*nomi aniqlanadi$", "", name).strip()
        code = None if code in (None, "YANGI") else str(code).strip().zfill(2)
        if code is None:
            q(f"`{name}` modeli yangi qo'shilmoqchi, lekin katalog kodi berilmagan (yakuniy jadval, bet {bet}). Kodni biznes bersin.")
        molds = parse_molds_cell(molds_cell)
        if not molds:
            q(f"`{name}` uchun qolip o'lchami/vazni o'qilmadi (manba: {manba}).")
        tiles = []
        for m in molds:
            per = m.pop("_per", None)
            tiles.append({"l": m["l"], "size": m["size"], "per": per, "cap": None})
        if not kg:
            q(f"`{name}` uchun '1 m², kg (yakuniy)' yo'q — kalkulyator vaznni ko'rsatmaydi.")
        models.append({
            "key": f"t{code or slugify(name)}",
            "code": code,
            "slug": f"{code}-{slugify(name)}" if code else slugify(name),
            "section": "trotuar",
            "name": {"uz": name, "ru": None, "en": None},
            "subtitle": {"uz": None, "ru": None, "en": None},
            "kg": num(kg),
            "molds": molds,
            "tiles": tiles,
            "specs": [],
            "sizeEstimated": False,
            "images": {"scene": None, "sceneSm": None, "molds": {}, "tiles": {}},
            "_src": str(manba or ""),
            "_name_norm": norm(name),
        })
    return models


def load_other_sections():
    """3-varaq (fasad/dekor/skameyka qoliplari). Faqat nomi VA o'lchovi bor qatorlar."""
    wb = openpyxl.load_workbook(REAL_XLSX, data_only=True)
    ws = wb["3 Fasad qoliplari"]
    seen: dict[str, dict] = {}
    for row in list(ws.iter_rows(values_only=True))[3:]:
        dsc, name, size, depth, dona, abs_kg, pp_kg, izoh = (list(row) + [None] * 8)[:8]
        name = str(name or "").strip()
        if not name or name == "o'qilmadi" or name.startswith("("):
            continue
        base = re.sub(r"\s*\d+\s*[×x]\s*\d+.*$", "", name).strip()
        key = norm(base)
        has_nums = any(v not in (None, "") for v in (size, depth, dona, abs_kg, pp_kg))
        if key in seen:
            if has_nums and not seen[key]["_has_nums"]:
                seen[key].update(_dsc=dsc, _size=size, _depth=depth, _dona=dona,
                                 _abs=abs_kg, _pp=pp_kg, _has_nums=True, _izoh=izoh)
            continue
        seen[key] = {"name": base, "_dsc": dsc, "_size": size, "_depth": depth, "_dona": dona,
                     "_abs": abs_kg, "_pp": pp_kg, "_has_nums": has_nums, "_izoh": izoh}
    models = []
    for key, r in seen.items():
        if not r["_has_nums"]:
            continue  # raqamsiz qator -> ma'lumot yetarli emas (savolga chiqadi)
        low = key + " "
        section = next((s for s, prefs in SECTION_OF_PREFIX.items() if any(p in low for p in prefs)), None)
        if section is None:
            q(f"3-varaqdagi `{r['name']}` qaysi bo'limga kiradi (fasad / dekor / zabor)?")
            continue
        size = None
        m = re.search(r"(\d{2,3})\s*[×x]\s*(\d{2,3})", str(r["_size"] or ""))
        if m:
            size = f"{int(m.group(1)) * 10}×{int(m.group(2)) * 10}"
        depth = None
        if r["_depth"]:
            depth = str(int(round(float(str(r["_depth"]).replace(",", ".")) * 10)))
        per = num(r["_dona"])
        molds = [{"l": "A", "size": size, "depth": depth, "g": None}]
        tiles = [{"l": "A", "size": size, "per": per, "cap": None}]
        specs = []
        if r["_abs"]:
            specs.append({"k": {"uz": "ABS, kg/m²", "ru": None, "en": None},
                          "v": {"uz": num(r["_abs"]), "ru": None, "en": None}})
        if r["_pp"]:
            specs.append({"k": {"uz": "PP, kg/m²", "ru": None, "en": None},
                          "v": {"uz": num(r["_pp"]), "ru": None, "en": None}})
        models.append({
            "key": f"{section[0]}-{slugify(r['name'])}",
            "code": None,
            "slug": slugify(r["name"]),
            "section": section,
            "name": {"uz": r["name"], "ru": None, "en": None},
            "subtitle": {"uz": None, "ru": None, "en": None},
            "kg": num(r["_abs"]),  # menejer varag'ida ABS vazni asosiy deb kelishilgan
            "molds": molds,
            "tiles": tiles,
            "specs": specs,
            "sizeEstimated": True,
            "images": {"scene": None, "sceneSm": None, "molds": {}, "tiles": {}},
            "_src": f"3-varaq {r['_dsc']}",
            "_name_norm": key,
        })
    return models


# --------------------------------------------------------------------------
# 3D katalog (public/3d) — fasad, termopanel, fasad dekor, zabor, dekor, skameyka
# --------------------------------------------------------------------------
# Biznesning to'liq mahsulot ro'yxati 3D paketlarda (data/catalog3d-2027.json):
# kod, ruscha nom, aniq o'lcham va qolip chuqurligi. Bo'limlar admin bazasidagi
# DEFAULT_SECTIONS (src/server/catalog.ts) bilan bir xil kalitlarda.
SECTION_OF_3D_PREFIX = {
    "tp": "termopanel",
    "f": "fasad",
    "bp": "fasad_dekor", "fsd": "fasad_dekor", "nl": "fasad_dekor", "krn": "fasad_dekor",
    "pl": "fasad_dekor", "kpl": "fasad_dekor", "sl": "fasad_dekor",
    "d": "dekor",
    "s": "skameyka",
    "z": "zabor",
}

# Termopanel/fasad dekor: uz nom va tavsif data/termopanel-2027.json dan (xlsx 6-varaq),
# ru/en — 3D katalogdagi ruscha nomdan va quyidagi so'z lug'atidan.
SUBTITLE_I18N = {
    "Termopanel": ("Термопанель", "Thermal panel"),
    "Dekor panel": ("Декор-панель", "Decor panel"),
    "Beeline panel": ("Панель «Билайн»", "Beeline panel"),
    "Tyaga": ("Тяга", "Moulding"),
    "Karniz": ("Карниз", "Cornice"),
    "Pilyastra": ("Пилястра", "Pilaster"),
    "Kapitel baza": ("База капители", "Capital base"),
    "Sokol": ("Цоколь", "Plinth"),
}
EN_WORDS = {
    "kirpich": "Brick", "gladkiy": "Smooth", "beeline": "Beeline", "kuba": "Cuba",
    "pryamaya": "Straight", "kruglaya": "Round", "3d": "3D", "brilliant": "Brilliant",
    "labirint": "Labyrinth", "dekor": "Decor", "kapitel": "Capital", "baza": "base",
    "karniz": "Cornice", "tyaga": "Moulding", "pilyastra": "Pilaster", "riflyoniy": "Fluted",
    "nalichnik": "Window trim", "sokol": "Plinth",
}

# Dekor panellar, skameyka oyoqlari, zabor va fasad plitkalari: termopanel varag'ida yo'q,
# shuning uchun uz/en nomlar shu yerda (ruscha asl nom 3D katalogdan). Biznes admin'da tuzatadi.
NAMES_3D = {
    "d01": ("Ramkali panel", "Framed panel"),
    "d02": ("Ramka, 2 kvadrat", "Frame, 2 squares"),
    "d03": ("Yon tasmali ramka", "Frame with side band"),
    "d04": ("Ramka, 4 kvadrat", "Frame, 4 squares"),
    "d05": ("Ramka, 3 kvadrat", "Frame, 3 squares"),
    "d06": ("Oddiy ramka", "Simple frame"),
    "d07": ("Ramkadagi kvadrat", "Square in a frame"),
    "d08": ("Rombli panjara", "Diamond lattice"),
    "d09": ("3D piramida", "3D pyramid"),
    "d10": ("Ko'p ramkali, keng", "Multi-frame, wide"),
    "d11": ("Ko'p ramkali", "Multi-frame"),
    "d12": ("To'lqinsimon panel", "Wave panel"),
    "d13": ("Tosh panel", "Stone panel"),
    "d14": ("Donador panel", "Grain panel"),
    "d15": ("Tishli friz", "Dentil frieze"),
    "d16": ("Rombli tasmali panel", "Panel with diamond band"),
    "d17": ("Qirrali panel", "Ribbed panel"),
    "d18": ("Keng qirrali panel", "Wide ribbed panel"),
    "z01": ("Yevrozabor «Okovka»", "Euro fence «Wrought»"),
    "z02": ("Yevrozabor «G'unchalar»", "Euro fence «Buds»"),
    "z03": ("Yevrozabor «Reykalar»", "Euro fence «Slats»"),
    "z04": ("Yevrozabor «To'lqinli tosh»", "Euro fence «Wave stone»"),
    "z05": ("Yevrozabor «Gul»", "Euro fence «Flower»"),
    "z06": ("Yevrozabor «Silliq»", "Euro fence «Smooth»"),
    "z07": ("Yevrozabor «G'isht va tosh»", "Euro fence «Brick and stone»"),
    "z08": ("Yevrozabor «Qoya tosh»", "Euro fence «Rock»"),
    "z09": ("Yevrozabor «3D romblar»", "Euro fence «3D diamonds»"),
    "z10": ("Sharqona aylana zabor", "Oriental circle fence"),
    "f23": ("4 tali travertin", "Travertine, 4 pieces"),
    "f24": ("4 tali tosh", "Stone, 4 pieces"),
    "f25": ("6 tali tosh", "Stone, 6 pieces"),
    "f26": ("Korka 15×30", "Bark 15×30"),
}
for _i in range(1, 8):
    NAMES_3D[f"s0{_i}"] = (f"Skameyka oyog'i {_i}", f"Bench leg {_i}")

SUBTITLE_3D = {  # bo'lim -> (uz, ru, en) tavsif (termopanel varag'ida yo'q bo'limlar)
    "dekor": ("Dekor panel", "Декор-панель", "Decor panel"),
    "skameyka": (None, None, None),  # nomning o'zi "Skameyka oyog'i N" — takrorlanmasin
    "zabor": ("Zabor paneli", "Заборная панель", "Fence panel"),
    "fasad": ("Fasad plitkasi", "Фасадная плитка", "Facade tile"),
}

# Eski (3-varaq, 2026) fasad/dekor modellari bilan yarashtirish — docs/unresolved-questions.md.
# 1) Nomi + o'lchami 3D kodga aniq mos: shu kodga birlashadi (eski surat, vazn olinadi,
#    eski manzil 301 bilan yangisiga).
OLD_MERGE = {
    "labirint": "TP-012", "brilliant": "TP-009", "fasad-3d": "TP-008",
    "kirpich-fasad": "TP-007", "quba-fasad": "TP-004", "beeline-3": "BP-003",
}
# 2) 3D katalogda aniq jufti yo'q, lekin haqiqiy surati bor: saytda qoladi (bo'limi aniqlandi).
OLD_KEEP = {
    "rus-2-2": "fasad", "rus-2": "fasad", "rus-3": "fasad",
    "zina-30-120-gladkiy": "fasad_dekor", "sokol": "fasad_dekor", "kapitel-40-tepa": "fasad_dekor",
}
# 3) Qolganlari (suratsiz, o'lchami taxminiy, 3D katalogdagi oilalar bilan takrorlanadi) —
#    katalogdan chiqariladi, manzili bo'lim sahifasiga 301.


def ru_title(s: str) -> str:
    """'25Х50 БИЛАЙН' -> '25×50 Билайн', 'ЕВРОЗАБОР «ОКОВКА»' -> 'Еврозабор «Оковка»',
    '4 ТАЛИ КАМЕНЬ' -> '4 тали камень' (sanoq so'zi bosh harf olmaydi)."""
    s = re.sub(r"(\d)\s*[ХхXx]\s*(\d)", r"\1×\2", s.strip())
    words, capped = [], False
    tokens = s.split(" ")
    for i, w in enumerate(tokens):
        if re.search(r"\d", w) or w.upper() == "3D":
            words.append(w)
            capped = capped or w.upper() == "3D"
            continue
        low = w.lower()
        count_word = i == 1 and re.fullmatch(r"\d", tokens[0])
        if not capped and not count_word:
            low = ("«" + low[1:2].upper() + low[2:]) if low.startswith("«") else low[:1].upper() + low[1:]
        elif low.startswith("«"):
            low = "«" + low[1:2].upper() + low[2:]
        capped = True
        words.append(low)
    return " ".join(words)


SPEC_VALUE_I18N = {
    "Penoplast": ("Пенопласт", "Polystyrene foam"),
    "Penoplast yoki bazalt": ("Пенопласт или базальт", "Polystyrene foam or basalt"),
}


def en_from_uz(uz: str) -> str:
    """'25×50 Labirint' -> '25×50 Labyrinth', '15 Kapitel baza' -> '15 Capital base'."""
    out = []
    for w in uz.split(" "):
        out.append(EN_WORDS.get(w.lower(), w))
    return " ".join(out)


def split_size(size: str | None):
    """'88×220×15' -> ('88×220', '15'); '400×1200' -> ('400×1200', None)."""
    if not size:
        return None, None
    parts = size.split("×")
    if len(parts) >= 3:
        return "×".join(parts[:2]), parts[2]
    return size, None


def load_3d_sections(old_models: list[dict]):
    c3d = json.load(open(CATALOG3D))["items"]
    termo = json.load(open(TERMOPANEL))["items"]
    termo_by = {}
    for t in termo:
        termo_by[(t["code"].upper(), t["size"])] = t
        termo_by.setdefault((t["code"].upper(), None), t)
    old_by_slug = {m["slug"]: m for m in old_models}
    merged_into = {v: k for k, v in OLD_MERGE.items()}
    models, moved = [], []
    for r in c3d:
        if r["family"] == "trotuar":
            continue
        pid = r["id"]
        prefix = re.match(r"[a-z]+", pid).group(0)
        section = SECTION_OF_3D_PREFIX[prefix]
        code = r["label"].split("_")[0].upper()
        size, thick = split_size(r["size"])
        t = termo_by.get((code, size)) or termo_by.get((code, None))
        name_ru = ru_title(r["nameRu"])
        specs = []
        if t:
            slug = t["slug"]
            uz = t["name"]["uz"]
            en = en_from_uz(uz)
            sub_uz = t["subtitle"]["uz"]
            sub_ru, sub_en = SUBTITLE_I18N.get(sub_uz, (None, None))
            for sp in t["specs"]:
                sp = json.loads(json.dumps(sp))
                if sp["k"]["uz"].startswith("O'lcham"):
                    continue  # o'lcham qolip/plitka qatorida bor (3D o'lchami aniqroq, TP-011)
                if sp["v"]["uz"] in SPEC_VALUE_I18N and not sp["v"]["ru"]:
                    sp["v"]["ru"], sp["v"]["en"] = SPEC_VALUE_I18N[sp["v"]["uz"]]
                specs.append(sp)
            if t["size"] != size:
                q(f"`{code}` o'lchami: xlsx 6-varaqda {t['size']}, 3D modelda {size} — saytda 3D o'lchami. Tasdiqlang.")
        else:
            uz, en = NAMES_3D[pid]
            slug = f"{pid.replace('_', '-')}-{slugify(re.sub(r"[\'ʻʼ‘’]", '', uz))}"
            sub_uz, sub_ru, sub_en = SUBTITLE_3D[section]
        if thick:
            specs.append({"k": {"uz": "Qalinlik, mm", "ru": "Толщина, мм", "en": "Thickness, mm"},
                          "v": {"uz": thick, "ru": thick, "en": thick}})
        m = {
            "key": pid.replace("_", "-"),
            "code": code,
            "slug": slug,
            "section": section,
            "name": {"uz": uz, "ru": name_ru, "en": en},
            "subtitle": {"uz": sub_uz, "ru": sub_ru, "en": sub_en},
            "kg": None,
            "molds": [{"l": "A", "size": size, "depth": r["depth"], "g": None}],
            "tiles": [{"l": "A", "size": size, "per": None, "cap": None}],
            "specs": specs,
            "sizeEstimated": False,
            "images": {"scene": None, "sceneSm": None, "molds": {}, "tiles": {}},
            "_src": f"3D {pid}",
            "_name_norm": None,
            "_3d": r,
        }
        old_slug = merged_into.get(code)
        if old_slug and old_slug in old_by_slug:
            old = old_by_slug[old_slug]
            m["_name_norm"] = old["_name_norm"]  # 2026 studiya surati eski nom bilan topiladi
            m["kg"] = old["kg"]
            m["specs"] += [s for s in old["specs"] if s["k"]["uz"] not in {x["k"]["uz"] for x in m["specs"]}]
            if old["tiles"][0].get("per"):
                m["tiles"][0]["per"] = old["tiles"][0]["per"]
            moved.append({"from": [old["section"], old_slug], "to": [section, slug], "name": old["name"]["uz"]})
        models.append(m)
    kept = []
    for old in old_models:
        if old["slug"] in OLD_MERGE:
            continue
        if old["slug"] in OLD_KEEP:
            new_section = OLD_KEEP[old["slug"]]
            if new_section != old["section"]:
                moved.append({"from": [old["section"], old["slug"]], "to": [new_section, old["slug"]],
                              "name": old["name"]["uz"]})
                old["section"] = new_section
            kept.append(old)
            q(f"`{old['name']['uz']}` (eski 3-varaq) 3D katalogda aniq jufti topilmadi, lekin surati bor — "
              f"saytda `{new_section}` bo'limida qoldi. 3D katalogdagi qaysi kodga to'g'ri keladi (takror bo'lishi mumkin)?")
            continue
        moved.append({"from": [old["section"], old["slug"]], "to": [old["section"] if old["section"] != "dekor" else "fasad_dekor", None],
                      "name": old["name"]["uz"]})
    return models + kept, moved


def attach_renders(models, jobs, model3d):
    """Rasmi yo'q joyni 3D render bilan to'ldirish (tirik/studiya surati hamisha ustun).

    qolip_tik.jpg -> qolip (fonsiz, `npm run images:bg` niqobi), r_04 -> obyektdagi sahna.
    Render fayl nomi `-3d.webp` bilan tugaydi (`isRenderImage()`): sayt uni "3D vizualizatsiya"
    deb belgilaydi, alohida maydon kerak emas (brauzerga ketadigan katalog yengil qoladi).
    Tirik surat kelganda nom `-mold-a.webp` bo'ladi — belgi o'zi yo'qoladi.
    """
    stats = {"mold": 0, "scene": 0}
    for m in models:
        e = model3d.get(m["slug"])
        if not e:
            continue
        base = f"public/3d/{e['id']}"
        target = f"{m['section']}-{m['slug']}"
        if "A" not in m["images"]["molds"] and os.path.exists(os.path.join(ROOT, base, "qolip_tik.jpg")):
            dst = f"public/catalog/2027/{target}-mold-a-3d.webp"
            # AI-kattalashtirilgan manba (Real-ESRGAN x4, media-src/upscaled) bo'lsa — tiniqroq, 1200 px.
            up_src = f"media-src/upscaled/{e['id']}-qolip.jpg"
            if os.path.exists(os.path.join(ROOT, up_src)):
                jobs.append({"src": up_src, "dst": dst, "w": 1200, "kind": "render"})
            else:
                jobs.append({"src": f"{base}/qolip_tik.jpg", "dst": dst, "w": CUT_W, "kind": "render"})
            m["images"]["molds"]["A"] = "/" + dst[len("public/"):]
            stats["mold"] += 1
        if not m["images"]["scene"]:
            src = next((f"{base}/{r}.jpg" for r in ("r_04", "r_05")
                        if os.path.exists(os.path.join(ROOT, base, f"{r}.jpg"))), None)
            if src:
                for suffix, w in (("scene", SCENE_W), ("scene-sm", 720)):
                    jobs.append({"src": src, "dst": f"public/catalog/2027/{target}-{suffix}-3d.webp", "w": w, "kind": "render"})
                m["images"]["scene"] = f"/catalog/2027/{target}-scene-3d.webp"
                m["images"]["sceneSm"] = f"/catalog/2027/{target}-scene-sm-3d.webp"
                stats["scene"] += 1
    return stats


LIVE_KIND = {"qolip": "mold", "mold": "mold", "plitka": "tile", "tile": "tile",
             "sahna": "scene", "obyekt": "scene", "scene": "scene"}
LIVE_EXT = (".jpg", ".jpeg", ".png", ".webp")


def live_photos(models, model3d):
    """media-src/live/<KOD>[-qolip|-plitka|-sahna][-2].jpg — tirik suratlar (eng ustun manba).

    KOD — saytdagi model kodi (01, 70, TP-001, D05, Z03, S01, F23), model slugi YOKI 3D raqami
    (t70, krn-004-35 — QR sahifadagi /3d/<id> va bosma katalogdagi raqam). Trotuarda sayt kodi
    va 3D raqami FARQ QILADI: sayt №70 = 3D t75, 3D t70 = sayt №65 — "70" va "t70" boshqa
    modellar (2026-11-14: bosma katalogdan olingan 29 surat 3D raqami bilan nomlangan, lekin
    sayt kodi deb o'qilib, boshqa modellarga tushgan edi). Qoida: media-src/live/README.md.
    Model `key` maydoni (trotuarda "t70" = sayt №70) ataylab hisobga olinmaydi — 3D raqami bilan
    to'qnashadi.
    """
    if not os.path.isdir(LIVE_DIR):
        return {}
    by_key = {}
    by_slug = {m["slug"]: m for m in models}
    for m in models:
        keys = {m["slug"].lower()}
        if m.get("code"):
            keys.add(m["code"].lower())
        for k in keys:
            by_key.setdefault(k, m)
    for slug, e in model3d.items():
        m = by_slug.get(slug)
        if m:
            by_key.setdefault(e["id"].lower().replace("_", "-"), m)
    found: dict[str, dict[str, str]] = {}
    unknown = []
    for f in sorted(os.listdir(LIVE_DIR)):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in LIVE_EXT:
            continue
        s = stem.lower().replace(" ", "-").replace("_", "-")
        mm = re.match(r"^(.*?)(?:-(qolip|mold|plitka|tile|sahna|obyekt|scene))?(?:-(\d+))?$", s)
        code, kind, _n = mm.group(1), LIVE_KIND.get(mm.group(2) or "qolip"), mm.group(3)
        m = by_key.get(code)
        if not m:
            unknown.append(f)
            continue
        found.setdefault(m["slug"], {}).setdefault(kind, f"media-src/live/{f}")
    for f in unknown:
        q(f"Tirik surat `media-src/live/{f}` hech bir model kodiga mos kelmadi — fayl nomini tekshiring.")
    return found


def apply_live(models, jobs, live):
    n = 0
    for m in models:
        got = live.get(m["slug"])
        if not got:
            continue
        target = f"{m['section']}-{m['slug']}"
        if "mold" in got:
            dst = f"public/catalog/2027/{target}-mold-a.webp"
            # Manba kichik bo'lsa ham 1200: kesma baribir kvadratga cho'ziladi, 800 da esa mavjud detal ham yo'qolardi.
            mw = CUT_W
            jobs.append({"src": got["mold"], "dst": dst, "w": mw, "kind": "live"})
            m["images"]["molds"]["A"] = "/" + dst[len("public/"):]
        if "tile" in got:
            dst = f"public/catalog/2027/{target}-tile-a.webp"
            jobs.append({"src": got["tile"], "dst": dst, "w": CUT_W, "kind": "live"})
            m["images"]["tiles"]["A"] = "/" + dst[len("public/"):]
        if "scene" in got:
            for suffix, w in (("scene", SCENE_W), ("scene-sm", 720)):
                jobs.append({"src": got["scene"], "dst": f"public/catalog/2027/{target}-{suffix}.webp", "w": w, "kind": "live"})
            m["images"]["scene"] = f"/catalog/2027/{target}-scene.webp"
            m["images"]["sceneSm"] = f"/catalog/2027/{target}-scene-sm.webp"
        n += 1
    return n


def load_model3d_map():
    """Mavjud trotuar xaritasi (sayt slugi -> 3D id) — PR #42 dan, slug'lar o'zgarmaydi."""
    s = open(OUT_MODEL3D, encoding="utf-8").read()
    return json.loads(s[s.index("= {") + 2:s.rindex("}") + 1])


def write_model3d_map(model3d):
    body = json.dumps(model3d, ensure_ascii=False, indent=2)
    open(OUT_MODEL3D, "w", encoding="utf-8").write(
        "/** GENERATED: sayt model slugi -> 3D paket (public/3d/<id>). Qo'lda tahrirlamang.\n"
        " *  Trotuar xaritasi PR #42 dan saqlanadi, qolgan bo'limlar scripts/extract/build_models_2027.py\n"
        " *  (data/catalog3d-2027.json) dan qo'shiladi. */\n"
        "export const MODEL3D: Record<string, { id: string; have: string[]; poster: boolean }> = "
        + body + ";\n")


def load_image_sources(models):
    """Rasm manbalari: 2026 studiya fotolari (nom bo'yicha) yoki 5-varaq DSC bog'lanishi."""
    cat = json.load(open(CATALOG_2026))
    prods = {}
    for p in cat["products"]:
        uz = next(t for t in p["translations"] if t["locale"] == "uz")
        # 2026 nomi: «Floriya» qolipi -> floriya (faqat aniq moslik qabul qilinadi)
        key = norm(re.sub(r"\s*qolipi$", "", uz["name"].replace("«", "").replace("»", "")))
        prods.setdefault(key, p)
    wb = openpyxl.load_workbook(REAL_XLSX, data_only=True)
    ws = wb["5 Surat-model"]
    have = {re.match(r"(DSC\d+)", f).group(1): f
            for f in sorted(os.listdir(os.path.join(ROOT, "media-src/factory"))) if re.match(r"DSC\d", f)}
    sheet5 = []
    for row in list(ws.iter_rows(values_only=True))[3:]:
        dsc, _guruh, model, _izoh, conf = (list(row) + [None] * 5)[:5]
        if not dsc or not model:
            continue
        d = str(dsc).strip()
        if d in have:
            nums = {int(x) for x in re.findall(r"№\s*(\d+)", str(model))}
            sheet5.append((conf, norm(model), have[d], nums))
    jobs, stats = [], {"studio": 0, "dsc": 0, "none": 0}
    used_dsc = set()
    for m in models:
        target = m["slug"]
        p = prods.get(m["_name_norm"])  # faqat aniq nom mosligi — noto'g'ri rasm xavfli
        if p:
            media = {x["type"]: x["url"] for x in p["media"]}
            mold = media.get("MAIN")
            if mold:
                jobs.append({"src": f"public{mold}", "dst": f"public/catalog/2027/{m['section']}-{target}-mold-a.webp", "w": CUT_W})
                m["images"]["molds"]["A"] = f"/catalog/2027/{m['section']}-{target}-mold-a.webp"
            # 2026-11-16: trotuarda 2026 studiya plitka/sahna suratlari juda kichik (obyekt ~190 px,
            # 9–17 KB) — saytda xira. Bosma katalog kabi: qolip (tirik surat) + sahna (3D r_04).
            sharp_only = m["section"] == "trotuar"
            tile = None if sharp_only else media.get("FINISHED_RESULT")
            if tile:
                jobs.append({"src": f"public{tile}", "dst": f"public/catalog/2027/{m['section']}-{target}-tile-a.webp", "w": CUT_W})
                m["images"]["tiles"]["A"] = f"/catalog/2027/{m['section']}-{target}-tile-a.webp"
            env = None if sharp_only else media.get("USAGE")
            if env:
                jobs.append({"src": f"public{env}", "dst": f"public/catalog/2027/{m['section']}-{target}-scene.webp", "w": SCENE_W})
                jobs.append({"src": f"public{env}", "dst": f"public/catalog/2027/{m['section']}-{target}-scene-sm.webp", "w": 720})
                m["images"]["scene"] = f"/catalog/2027/{m['section']}-{target}-scene.webp"
                m["images"]["sceneSm"] = f"/catalog/2027/{m['section']}-{target}-scene-sm.webp"
            stats["studio"] += 1
            continue
        hit = next((s for s in sheet5 if s[0] == "ishonchli" and m["_name_norm"] and m["_name_norm"] in s[1]), None) \
            or next((s for s in sheet5 if s[0] == "taxminiy" and m["_name_norm"] and m["_name_norm"] in s[1]), None)
        if hit is None:  # kitobcha raqami orqali bog'lash: "Kitobcha №56" <-> "(№56)"
            m_num = re.search(r"Kitobcha №\s*(\d+)", m.get("_src", ""))
            if m_num:
                n = int(m_num.group(1))
                hit = next((s for s in sheet5 if s[0] == "ishonchli" and n in s[3]), None) \
                    or next((s for s in sheet5 if s[0] == "taxminiy" and n in s[3]), None)
        if hit and hit[2] not in used_dsc:
            used_dsc.add(hit[2])
            jobs.append({"src": f"media-src/factory/{hit[2]}", "dst": f"public/catalog/2027/{m['section']}-{target}-mold-a.webp", "w": CUT_W})
            m["images"]["molds"]["A"] = f"/catalog/2027/{m['section']}-{target}-mold-a.webp"
            stats["dsc"] += 1
        else:
            stats["none"] += 1
    return jobs, stats


# 3D raqami bosma katalog (2026-11-23) bo'yicha ko'z bilan tasdiqlangan, lekin trotuar xaritasida
# (PR #42) yo'q bo'lgan statik modellar.
EXTRA_3D = {
    "vegas-2-shershaviy": "t93",
    "ornament-18-36": "t94",
    "dubay-aylana-okrujnost": "t95",
    "bumerang": "t96",
    "29-eksklyuziv-30-30-4-sakkiz-qirra": "t33",
    # 2026-12-25: scripts/3d/trotuar/gen.py paketlari (t113–t130 — bosma katalogdagi QR raqamlari)
    "glyanets-15-15": "t97",
    "tomir-15-15": "t98",
    "bodom-15-15": "t99",
    "tomir-20-20-kvadrat": "t100",
    "zina-1": "t101",
    "zina-2": "t102",
    "yulduz-yulduzsimon": "t103",
    "afsona": "t104",
    "versal": "t105",
    "charogon-1": "t106",
    "charogon-2": "t107",
    "flajok": "t108",
    "okean-25-50": "t109",
    "kubiki-25-50": "t110",
    "shershaviy-25-50": "t111",
    "travertino-30-40": "t112",
    "oltiburchak-galka": "t113",
    "antara-1": "t114",
    "kristall": "t115",
    "girih": "t116",
    "natsional-3": "t117",
    "qrim-valday-sayani": "t118",
    "meandr-30-30": "t119",
    "taktil-konus-30-30": "t120",
    "taktil-chiziq-30-30": "t121",
    "pletyonka": "t122",
    "taxta-parket": "t123",
    "daraxt-kesimi": "t124",
    "oyoq-izi": "t125",
    "naqshli-bordyur": "t126",
    "versache-setka-bordyur": "t127",
    "tomir-20-20-x1": "t128",
    "faiz-20-20-x4": "t129",
    "sahara-aleya": "t130",
    "altay": "t131",
    "terratsso-1": "t132",
    "terratsso-2": "t133",
    "terratsso-3": "t134",
    "gidroponika-eko-gazon": "t135",
}


def model3d_entry(tid):
    have = [k for k in ("qolip", "mahsulot", "terilgan")
            if os.path.exists(os.path.join(ROOT, "public/3d", tid, f"{k}.glb"))]
    return {"id": tid, "have": have, "poster": False} if have else None


def _existing_images(im):
    """sync faylidagi rasm yo'llari (repoda mavjud fayllar) — tirik surat/render bo'lmasa shular qoladi."""
    ok = lambda u: u if u and os.path.exists(os.path.join(ROOT, "public" + u.split("?")[0])) else None
    im = im or {}
    out = {"scene": ok(im.get("scene")), "sceneSm": ok(im.get("sceneSm")),
           "molds": {k: v for k, v in (im.get("molds") or {}).items() if ok(v)},
           "tiles": {k: v for k, v in (im.get("tiles") or {}).items() if ok(v)}}
    if not (out["scene"] and out["sceneSm"]):
        out["scene"] = out["sceneSm"] = None
    return out


def apply_refresh(models, jobs):
    """`refresh` (scripts/catalog-add-*.json, `"applyStatic": true` bo'lsa) statik katalogga ham: qolip/mahsulot rasmlari
    katalog agentining fonsiz manbasidan (build_ready_fasad_2027.py). Tirik surat (nomida `-3d` yo'q) ustun — tegilmaydi.
    Almashtirilgan eski render job'lari olib tashlanadi; eski fayl bazadagi yo'l uchun catalog-keep-*.txt da saqlanadi."""
    by_slug = {m["slug"]: m for m in models}
    dropped, n = set(), 0
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not (fn.startswith("catalog-add-") and fn.endswith(".json")):
            continue
        data = json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8"))
        if not data.get("applyStatic"):
            continue
        for slug, new in data.get("refresh", {}).items():
            m = by_slug.get(slug)
            if not m:
                continue
            im = m["images"]
            # `"force": true` — egasi so'ragan almashtirish (studiya kadri): tirik kesmadan ham ustun, job'lar va eski fayllar qoladi
            # (bazadagi eski yo'l va keyingi kesma uchun manba).
            force = data.get("force") is True
            if not force and any(p and not p.endswith("-3d.webp") for p in [*im["molds"].values(), *im["tiles"].values()]):
                continue
            old = [im["scene"], im["sceneSm"], *im["molds"].values(), *im["tiles"].values()]
            paths = [new["scene"], new["sceneSm"], *new["molds"].values(), *new["tiles"].values()]
            if force:
                paths = [p for p in paths if p]  # sahnasi hali yo'q modelda faqat qolip rasmi almashadi
            if not all(p and os.path.exists(os.path.join(ROOT, "public", p.lstrip("/"))) for p in paths):
                continue
            if not force:
                dropped |= {"public" + p for p in old if p and p not in paths}
            im["scene"], im["sceneSm"] = new["scene"], new["sceneSm"]
            im["molds"], im["tiles"] = dict(new["molds"]), dict(new["tiles"])
            n += 1
    return [j for j in jobs if j["dst"] not in dropped], n


# Fonsiz qolip/plitka kesmasi kengligi. 2026-11-24: 800 -> 1200 — model sahifasidagi sahna retina ekranda
# ~1400 qurilma pikseli; 800 px fayl cho'zilib xiralashardi (tirik suratlar 1400, 3D renderlar 1000x1400).
CUT_W = 1200
# Sahna ("Natija") eng uzun tomoni (2026-11-29, egasi: sifat birinchi o'rinda). 1400 da kartochka/model sahifasida retina ekranda
# cho'zilib xira ko'rinardi; manba kichikroq bo'lsa kattalashtirilmaydi (`-resize WxW>`). 2600: model sahifasidagi kvadrat sahna
# yotiq rasmni balandlik bo'yicha to'ldiradi — 2x ekranda ~1400 px BALANDLIK kerak, ya'ni kenglik ~2000–2500.
SCENE_W = 2600

PATCHABLE = ("name", "subtitle", "note", "kg", "molds", "tiles", "sizeEstimated")


def apply_patches(models):
    """`patch` (scripts/catalog-add-*.json) — egasi tasdiqlagan nom/o'lcham tuzatishlari statik katalogga ham
    (bazada catalog-sync.ts xuddi shu maydonlarni ustidan yozadi). Slug (URL) o'zgarmaydi."""
    by_slug = {m["slug"]: m for m in models}
    n = 0
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not (fn.startswith("catalog-add-") and fn.endswith(".json")):
            continue
        for slug, raw in json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8")).get("patch", {}).items():
            m = by_slug.get(slug)
            if not m:
                continue
            for k in PATCHABLE:
                if k in raw:
                    m[k] = raw[k]
            n += 1
    return n


def apply_ru_names(models):
    """`ruNames` (scripts/catalog-add-*.json): bosma katalogdagi ruscha nom — faqat bo'sh bo'lsa (bazada catalog-sync.ts
    ham faqat bo'sh `name.ru` ga yozadi). `patch` dan oldin qo'llanadi, shuning uchun patch ustun."""
    by_slug = {m["slug"]: m for m in models}
    n = 0
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not (fn.startswith("catalog-add-") and fn.endswith(".json")):
            continue
        for slug, ru in json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8")).get("ruNames", {}).items():
            m = by_slug.get(slug)
            if m and not (m.get("name") or {}).get("ru"):
                m["name"] = {**(m.get("name") or {}), "ru": ru}
                n += 1
    return n


def apply_retire(models):
    """`retire` (scripts/catalog-add-*.json): {"eski-slug": "qoladigan-slug" | null} — bir xil qolip ikki marta kiritilgan
    bo'lsa bittasi katalogdan olinadi va sahifasi qoladiganiga 301 bo'ladi; `null` — bo'lim sahifasiga 301
    (bazada catalog-sync.ts `archived` qiladi)."""
    by_slug = {m["slug"]: m for m in models}
    gone, moved = set(), []
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not (fn.startswith("catalog-add-") and fn.endswith(".json")):
            continue
        for slug, to in json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8")).get("retire", {}).items():
            m, t = by_slug.get(slug), by_slug.get(to) if to else None
            if not m or (to and not t) or slug in gone:
                continue
            gone.add(slug)
            # `to: null` — o'rnini bosadigan model yo'q (SPS ishlab chiqarmaydi): 301 bo'lim sahifasiga.
            moved.append({"from": [m["section"], slug], "to": [t["section"], to] if t else [m["section"], None], "name": m["name"]["uz"]})
    return [m for m in models if m["slug"] not in gone], moved


def load_added_models(models, model3d):
    """Bazaga sync skripti bilan qo'shilgan mahsulotlar (scripts/catalog-add-*.json `add`): trotuar qoliplari
    va boshqa bo'limlar, jumladan tayyor mahsulotlar (`section`: tayyor_fasad, tayyor_skameyka …).

    Statik katalog ham ularni bilsin: bazasiz build (CI, lokal) prod bilan bir xil bo'ladi, tirik
    suratlar (media-src/live/<3D id yoki slug>-...) va 3D render job'lari ularga ham tushadi.
    Mavjud slug o'zgartirilmaydi. `model3d` maydoni ("/3d/t98/") 3D xaritaga yoziladi.
    """
    have = {m["slug"] for m in models}
    added = []
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not (fn.startswith("catalog-add-") and fn.endswith(".json")):
            continue
        for x in json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8")).get("add", []):
            if x["slug"] in have:
                continue
            have.add(x["slug"])
            added.append({
                "key": x.get("key") or x["slug"], "code": x.get("code"), "slug": x["slug"],
                "section": x.get("section", "trotuar"), "name": dict(x["name"]),
                "subtitle": dict(x.get("subtitle") or {"uz": None, "ru": None, "en": None}),
                "note": x.get("note"),
                "kg": x.get("kg"), "molds": x.get("molds", []), "tiles": x.get("tiles", []),
                "specs": x.get("specs", []), "sizeEstimated": bool(x.get("sizeEstimated")),
                "images": _existing_images(x.get("images")),
                "_name_norm": None,  # eski 2026 suratlariga nom bo'yicha bog'lanmasin
                "_novinka": bool(x.get("novinka")),
                "_top": bool(x.get("top")),
                "_after": x.get("after"),
            })
            tid = (x.get("model3d") or "").strip("/").split("/")[-1]
            e = model3d_entry(tid) if tid else None
            if e:
                model3d[x["slug"]] = e
    # `moldPer` — bosma qolip katalogidagi "1 m² da" (faqat bo'sh bo'lsa; bazada catalog-sync bilan bir xil qoida).
    for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if fn.startswith("catalog-add-") and fn.endswith(".json"):
            per = json.load(open(os.path.join(ROOT, "scripts", fn), encoding="utf-8")).get("moldPer", {})
            for m in models:
                if m["slug"] in per and m["tiles"] and not m["tiles"][0].get("per"):
                    m["tiles"][0]["per"] = per[m["slug"]]
    for slug, tid in EXTRA_3D.items():
        e = model3d_entry(tid)
        if e and slug not in model3d:
            model3d[slug] = e
    return added


def main():
    other, moved = load_3d_sections(load_other_sections())
    models = load_trotuar() + other
    for i, m in enumerate(models):
        if m["code"] in POPULARITY:
            m["_pop"] = POPULARITY.index(m["code"])
        else:
            m["_pop"] = 1000 + i
    models.sort(key=lambda m: (m["_pop"], m["slug"]))
    model3d = load_model3d_map()
    extra = load_added_models(models, model3d)
    # Novinkalar (sync faylida `novinka: true`) statik katalogda ham birinchi — catalog:sync bilan bir xil tartib.
    # `top: true` — eng yangi novinka ro'yxat boshida (bazada catalog:sync yangi novinkani baribir eng tepaga qo'yadi).
    for i, m in enumerate(extra):
        m["_pop"] = (-2000 if m.pop("_top", False) else -1000 if m.pop("_novinka", False) else 5000) + i
        m.pop("_novinka", None)
    models += extra
    # `after: <slug>` — shu modeldan keyin (sync skripti bazada ham shunday joylaydi).
    pop = {m["slug"]: m["_pop"] for m in models}
    for m in extra:
        a = m.pop("_after", None)
        if a in pop:
            m["_pop"] = pop[a] + 0.5
    apply_ru_names(models)
    apply_patches(models)
    models, retired = apply_retire(models)
    # Zanjir: oldin shu modelga ko'chirilgan eski manzillar ham yangi joyga to'g'ridan-to'g'ri 301 bo'lsin.
    gone = {tuple(mv["from"]): mv["to"] for mv in retired}
    for mv in moved:
        seen = 0
        while tuple(mv["to"]) in gone and seen < 5:
            mv["to"] = list(gone[tuple(mv["to"])]); seen += 1
    moved += retired
    models.sort(key=lambda m: m["_pop"])  # barqaror: mavjud tartib o'zgarmaydi, novinkalar boshga
    jobs, stats = load_image_sources(models)
    for m in models:
        r = m.get("_3d")
        if r:
            have = [k for k in ("qolip", "mahsulot", "terilgan") if k in r["glb"]]
            if have:
                model3d[m["slug"]] = {"id": r["id"], "have": have, "poster": False}
    live = live_photos(models, model3d)
    live_jobs: list = []
    stats["live"] = apply_live(models, live_jobs, live)
    live_dst = {j["dst"] for j in live_jobs}
    jobs = [j for j in jobs if j["dst"] not in live_dst] + live_jobs

    stats["render"] = attach_renders(models, jobs, model3d)
    jobs, stats["refresh"] = apply_refresh(models, jobs)
    for m in models:
        im = m["images"]
        if not (im["scene"] or im["molds"] or im["tiles"]):
            q(f"`{m['name']['uz']}` ({m['section']}) uchun rasm yo'q: na surat, na 3D render. "
              "Sayt `noindex` qiladi va WhatsApp orqali surat so'rashni taklif qiladi.")
    write_model3d_map(dict(sorted(model3d.items())))
    json.dump({"$comment": "GENERATED — scripts/extract/build_models_2027.py. Ko'chirilgan/chiqarilgan "
               "eski modellar (build_redirects_2027.py 301 yasaydi). to[1] = null -> bo'lim sahifasiga.",
               "moved": moved}, open(OUT_MOVED, "w"), ensure_ascii=False, indent=1)
    for m in models:
        m.pop("_3d", None)
        m.pop("_name_norm", None)
        # O'zbekcha tipografik apostrof (o‘, g‘ — U+2018; tutuq — U+2019), sayt lug'atlari bilan bir xil.
        # Slug allaqachon hisoblangan — URL o'zgarmaydi (tests/foundation2027 test).
        for fld in ("name", "subtitle"):
            if m[fld].get("uz"):
                m[fld]["uz"] = uz_typo(m[fld]["uz"])
        m.pop("_src", None)
        m.pop("_pop", None)
    payload = {
        "$comment": "GENERATED — scripts/extract/build_models_2027.py. Qo'lda tahrirlanmasin!",
        "version": "2027-0",
        "generatedAt": "2026-11-12",
        "source": "docs/design-handoff/data-sources/*.xlsx + src/data/catalog.json (rasmlar)",
        "sections": ["trotuar", "termopanel", "fasad", "fasad_dekor", "zabor", "dekor", "skameyka"],
        "models": models,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    write_catalog(payload)
    json.dump(jobs, open(OUT_JOBS, "w"), ensure_ascii=False, indent=1)
    counts = {}
    for m in models:
        counts[m["section"]] = counts.get(m["section"], 0) + 1
    lines = [
        "# Ma'lumot savollari (biznesdan javob kutiladi)",
        "",
        "> Bu fayl `scripts/extract/build_models_2027.py` tomonidan qayta yoziladi.",
        "> Har bir savol manba fayl va katakka ishora qiladi. Javob kelgacha qiymat `null`; saytda neytral matn chiqadi (`[...]` hech qachon ko'rsatilmaydi).",
        "",
        f"Jami model: **{len(models)}** (HANDOFF dastlabki rejasi: 152; 3D katalog bilan to\'ldirildi). Bo'limlar: "
        + ", ".join(f"{k} {v}" for k, v in counts.items()),
        "",
        "## Manbalar holati",
        "",
        "- Mahsulot ro'yxati, ruscha nomlar, aniq o'lcham va qolip chuqurligi — 3D paketlar (`public/3d`, `data/catalog3d-2027.json`).",
        "- Suratlar: tirik suratlar (`media-src/live/`, eng ustun) → 2026 studiya → 5-varaq DSC → 3D render (fayl nomi `-3d.webp`, saytda \"3D vizualizatsiya\" belgisi).",
        "- Hali yo'q: uch tilli 2027 PDF katalog (uz/en nomlarning rasmiy varianti, sahifa matnlari).",
        "",
        "## Savollar",
        "",
    ]
    lines += [f"{i}. {t}" for i, t in enumerate(QUESTIONS + MANUAL_QUESTIONS, 1)]
    open(OUT_QUESTIONS, "w").write("\n".join(lines) + "\n")
    print(f"models={len(models)} sections={counts} images={stats} questions={len(QUESTIONS)} jobs={len(jobs)}")


if __name__ == "__main__":
    main()

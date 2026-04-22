import re
from io import BytesIO

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="OCR за съставки", page_icon="🔎", layout="wide")

WATCHLIST = {'E102': {'name': 'E102', 'risk': 'Съставка за проверка'}, 'E110': {'name': 'E110', 'risk': 'Съставка за проверка'}, 'E129': {'name': 'E129', 'risk': 'Съставка за проверка'}, 'E133': {'name': 'E133', 'risk': 'Съставка за проверка'}, 'E211': {'name': 'E211', 'risk': 'Съставка за проверка'}, 'E250': {'name': 'E250', 'risk': 'Съставка за проверка'}, 'E320': {'name': 'E320', 'risk': 'Съставка за проверка'}, 'E621': {'name': 'E621', 'risk': 'Съставка за проверка'}, 'E951': {'name': 'E951', 'risk': 'Съставка за проверка'}, 'E952': {'name': 'E952', 'risk': 'Съставка за проверка'}, 'E104': {'name': 'E104', 'risk': 'Съставка за проверка'}, 'E122': {'name': 'E122', 'risk': 'Съставка за проверка'}, 'E124': {'name': 'E124', 'risk': 'Съставка за проверка'}, 'E127': {'name': 'E127', 'risk': 'Съставка за проверка'}, 'E131': {'name': 'E131', 'risk': 'Съставка за проверка'}, 'E132': {'name': 'E132', 'risk': 'Съставка за проверка'}, 'E142': {'name': 'E142', 'risk': 'Съставка за проверка'}, 'E150D': {'name': 'E150D', 'risk': 'Съставка за проверка'}, 'E151': {'name': 'E151', 'risk': 'Съставка за проверка'}, 'E202': {'name': 'E202', 'risk': 'Съставка за проверка'}, 'E210': {'name': 'E210', 'risk': 'Съставка за проверка'}, 'E212': {'name': 'E212', 'risk': 'Съставка за проверка'}, 'E220': {'name': 'E220', 'risk': 'Съставка за проверка'}, 'E223': {'name': 'E223', 'risk': 'Съставка за проверка'}, 'E282': {'name': 'E282', 'risk': 'Съставка за проверка'}, 'Трансмазнини': {'name': 'Трансмазнини', 'risk': 'Съставка за проверка'}, 'Високофруктозен сироп от царевица': {'name': 'Високофруктозен сироп от царевица', 'risk': 'Съставка за проверка'}, 'Рафинирана захар': {'name': 'Рафинирана захар', 'risk': 'Съставка за проверка'}, 'Калиев бромат': {'name': 'Калиев бромат', 'risk': 'Съставка за проверка'}, 'Частично хидрогенирано соево масло': {'name': 'Частично хидрогенирано соево масло', 'risk': 'Съставка за проверка'}, 'Олостра': {'name': 'Олостра', 'risk': 'Съставка за проверка'}, 'Изкуствени ароматизатори': {'name': 'Изкуствени ароматизатори', 'risk': 'Съставка за проверка'}, 'Карагенан': {'name': 'Карагенан', 'risk': 'Съставка за проверка'}, 'Бромиран растителен екстракт': {'name': 'Бромиран растителен екстракт', 'risk': 'Съставка за проверка'}, 'Азодикарбонамид': {'name': 'Азодикарбонамид', 'risk': 'Съставка за проверка'}, 'Малтодекстрин': {'name': 'Малтодекстрин', 'risk': 'Съставка за проверка'}, 'Аспартам': {'name': 'Аспартам', 'risk': 'Съставка за проверка'}, 'Ксилитол': {'name': 'Ксилитол', 'risk': 'Съставка за проверка'}, 'Сорбитол': {'name': 'Сорбитол', 'risk': 'Съставка за проверка'}, 'Натриев захарин': {'name': 'Натриев захарин', 'risk': 'Съставка за проверка'}, 'Палмово масло': {'name': 'Палмово масло', 'risk': 'Съставка за проверка'}, 'Инвертна захар': {'name': 'Инвертна захар', 'risk': 'Съставка за проверка'}, 'Модифицирано нишесте': {'name': 'Модифицирано нишесте', 'risk': 'Съставка за проверка'}, 'Титанов диоксид': {'name': 'Титанов диоксид', 'risk': 'Съставка за проверка'}, 'Гума гуар': {'name': 'Гума гуар', 'risk': 'Съставка за проверка'}, 'Ксантова гума': {'name': 'Ксантова гума', 'risk': 'Съставка за проверка'}, 'Натриев полифосфат': {'name': 'Натриев полифосфат', 'risk': 'Съставка за проверка'}, 'Калиев сорбат': {'name': 'Калиев сорбат', 'risk': 'Съставка за проверка'}, 'Пропилен гликол': {'name': 'Пропилен гликол', 'risk': 'Съставка за проверка'}, 'Етил ванилин': {'name': 'Етил ванилин', 'risk': 'Съставка за проверка'}, 'Тартразин Tartrazine': {'name': 'Тартразин Tartrazine', 'risk': 'Съставка за проверка'}, 'Сънсет жълто FCF Sunset Yellow FCF': {'name': 'Сънсет жълто FCF Sunset Yellow FCF', 'risk': 'Съставка за проверка'}, 'Алура червено AC Allura Red AC': {'name': 'Алура червено AC Allura Red AC', 'risk': 'Съставка за проверка'}, 'Брилянтно синьо FCF Brilliant Blue FCF': {'name': 'Брилянтно синьо FCF Brilliant Blue FCF', 'risk': 'Съставка за проверка'}, 'Натриев бензоат Sodium benzoate': {'name': 'Натриев бензоат Sodium benzoate', 'risk': 'Съставка за проверка'}, 'Натриев нитрит Sodium nitrite': {'name': 'Натриев нитрит Sodium nitrite', 'risk': 'Съставка за проверка'}, 'Бутилхидроксианизол Butylated hydroxyanisole': {'name': 'Бутилхидроксианизол Butylated hydroxyanisole', 'risk': 'Съставка за проверка'}, 'Мононатриев глутамат Monosodium glutamate': {'name': 'Мононатриев глутамат Monosodium glutamate', 'risk': 'Съставка за проверка'}, 'Аспартам Aspartame': {'name': 'Аспартам Aspartame', 'risk': 'Съставка за проверка'}, 'Цикламати Cyclamates': {'name': 'Цикламати Cyclamates', 'risk': 'Съставка за проверка'}, 'Хинолиново жълто Quinoline Yellow': {'name': 'Хинолиново жълто Quinoline Yellow', 'risk': 'Съставка за проверка'}, 'Азорубин Azorubine': {'name': 'Азорубин Azorubine', 'risk': 'Съставка за проверка'}, 'Понсо 4R Ponceau 4R': {'name': 'Понсо 4R Ponceau 4R', 'risk': 'Съставка за проверка'}, 'Еритрозин Erythrosine': {'name': 'Еритрозин Erythrosine', 'risk': 'Съставка за проверка'}, 'Патент синьо V Patent Blue V': {'name': 'Патент синьо V Patent Blue V', 'risk': 'Съставка за проверка'}, 'Индиго кармин Indigo carmine': {'name': 'Индиго кармин Indigo carmine', 'risk': 'Съставка за проверка'}, 'Зелено S Green S': {'name': 'Зелено S Green S', 'risk': 'Съставка за проверка'}, 'Амониев сулфит карамел Sulphite ammonia caramel': {'name': 'Амониев сулфит карамел Sulphite ammonia caramel', 'risk': 'Съставка за проверка'}, 'Брилянтно черно BN Brilliant Black BN': {'name': 'Брилянтно черно BN Brilliant Black BN', 'risk': 'Съставка за проверка'}, 'Калиев сорбат Potassium sorbate': {'name': 'Калиев сорбат Potassium sorbate', 'risk': 'Съставка за проверка'}, 'Бензоена киселина Benzoic acid': {'name': 'Бензоена киселина Benzoic acid', 'risk': 'Съставка за проверка'}, 'Калиев бензоат Potassium benzoate': {'name': 'Калиев бензоат Potassium benzoate', 'risk': 'Съставка за проверка'}, 'Сярен диоксид Sulphur dioxide': {'name': 'Сярен диоксид Sulphur dioxide', 'risk': 'Съставка за проверка'}, 'Натриев метабисулфит Sodium metabisulphite': {'name': 'Натриев метабисулфит Sodium metabisulphite', 'risk': 'Съставка за проверка'}, 'Калциев пропионат Calcium propionate': {'name': 'Калциев пропионат Calcium propionate', 'risk': 'Съставка за проверка'}, 'Trans fats': {'name': 'Trans fats', 'risk': 'Съставка за проверка'}, 'High-fructose corn syrup': {'name': 'High-fructose corn syrup', 'risk': 'Съставка за проверка'}, 'Refined sugar': {'name': 'Refined sugar', 'risk': 'Съставка за проверка'}, 'Potassium bromate': {'name': 'Potassium bromate', 'risk': 'Съставка за проверка'}, 'Partially hydrogenated soybean oil': {'name': 'Partially hydrogenated soybean oil', 'risk': 'Съставка за проверка'}, 'Olestra': {'name': 'Olestra', 'risk': 'Съставка за проверка'}, 'Artificial flavors': {'name': 'Artificial flavors', 'risk': 'Съставка за проверка'}, 'Carrageenan': {'name': 'Carrageenan', 'risk': 'Съставка за проверка'}, 'Brominated vegetable oil': {'name': 'Brominated vegetable oil', 'risk': 'Съставка за проверка'}, 'Azodicarbonamide': {'name': 'Azodicarbonamide', 'risk': 'Съставка за проверка'}, 'Maltodextrin': {'name': 'Maltodextrin', 'risk': 'Съставка за проверка'}, 'Aspartame': {'name': 'Aspartame', 'risk': 'Съставка за проверка'}, 'Xylitol': {'name': 'Xylitol', 'risk': 'Съставка за проверка'}, 'Sorbitol': {'name': 'Sorbitol', 'risk': 'Съставка за проверка'}, 'Saccharin': {'name': 'Saccharin', 'risk': 'Съставка за проверка'}, 'Palm oil': {'name': 'Palm oil', 'risk': 'Съставка за проверка'}, 'Invert sugar': {'name': 'Invert sugar', 'risk': 'Съставка за проверка'}, 'Modified starch': {'name': 'Modified starch', 'risk': 'Съставка за проверка'}, 'Titanium dioxide': {'name': 'Titanium dioxide', 'risk': 'Съставка за проверка'}, 'Guar gum': {'name': 'Guar gum', 'risk': 'Съставка за проверка'}, 'Xanthan gum': {'name': 'Xanthan gum', 'risk': 'Съставка за проверка'}, 'Sodium polyphosphate': {'name': 'Sodium polyphosphate', 'risk': 'Съставка за проверка'}, 'Potassium sorbate': {'name': 'Potassium sorbate', 'risk': 'Съставка за проверка'}, 'Propylene glycol': {'name': 'Propylene glycol', 'risk': 'Съставка за проверка'}, 'Ethyl vanillin': {'name': 'Ethyl vanillin', 'risk': 'Съставка за проверка'}}


@st.cache_resource
def load_reader():
    try:
        import easyocr
    except ModuleNotFoundError:
        st.error("Липсва пакетът 'easyocr'. Провери requirements.txt и redeploy.")
        st.code(
            "streamlit\n"
            "easyocr\n"
            "torch\n"
            "torchvision\n"
            "pillow\n"
            "numpy\n"
            "pandas\n"
            "opencv-python-headless\n"
        )
        st.stop()
    return easyocr.Reader(["bg", "en"], gpu=False)


def normalize_text(text: str) -> str:
    return text.upper().replace("-", " ")


def term_to_patterns(term: str):
    term = term.strip()
    up = term.upper()

    m = re.fullmatch(r'E(\d+[A-Z]?)', up)
    if m:
        bare = m.group(1)
        return [
            r'\bE\s*-?\s*' + re.escape(bare) + r'\b',
            r'\b' + re.escape(bare) + r'\b',
        ]

    escaped = re.escape(up)
    escaped = escaped.replace(r'\ ', r'\s+')
    return [r'\b' + escaped + r'\b']


def find_watchlist_matches(text: str):
    haystack = normalize_text(text)
    found = []

    for key, info in WATCHLIST.items():
        for pattern in term_to_patterns(key):
            if re.search(pattern, haystack, flags=re.IGNORECASE):
                found.append({"match": key, **info})
                break

    unique = []
    seen = set()
    for item in found:
        if item["match"] not in seen:
            seen.add(item["match"])
            unique.append(item)
    return unique


def draw_boxes(image, results):
    img = image.copy().convert("RGB")
    draw = ImageDraw.Draw(img)
    for box, text, conf in results:
        points = [tuple(map(int, p)) for p in box]
        draw.polygon(points, outline="red", width=3)
        x, y = points[0]
        draw.text((x, max(y - 18, 0)), f"{text} ({conf:.2f})", fill="red")
    return img


st.title("OCR приложение за откриване на съставки")
st.write("Качи снимка на етикет. Приложението разпознава текста с EasyOCR и търси E-кодове и текстови съставки.")

uploaded_file = st.file_uploader("Качи изображение", type=["png", "jpg", "jpeg", "webp", "bmp", "tiff"])

with st.expander("Списък с проверявани съставки"):
    st.write(f"Общо записи: {len(WATCHLIST)}")
    st.json(WATCHLIST)

if uploaded_file is not None:
    image = Image.open(BytesIO(uploaded_file.getvalue())).convert("RGB")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Оригинално изображение")
        st.image(image, use_container_width=True)

    reader = load_reader()

    with st.spinner("Извършва се OCR..."):
        results = reader.readtext(np.array(image), detail=1)

    extracted_lines = [item[1] for item in results]
    extracted_text = "\n".join(extracted_lines)
    matches = find_watchlist_matches(extracted_text)
    annotated = draw_boxes(image, results)

    with col2:
        st.subheader("OCR с маркирани зони")
        st.image(annotated, use_container_width=True)

    st.subheader("Разпознат текст")
    st.text_area("Текст", extracted_text, height=220)

    st.subheader("Намерени съвпадения")
    if matches:
        df = pd.DataFrame(matches)
        st.dataframe(df, use_container_width=True)
        for item in matches:
            st.warning(f"Открито: {item['match']}")
    else:
        st.success("Не бяха намерени съвпадения от текущия списък.")

    with st.expander("Сурови OCR резултати"):
        raw_df = pd.DataFrame(
            [{"text": text, "confidence": conf, "box": box} for box, text, conf in results]
        )
        st.dataframe(raw_df, use_container_width=True)

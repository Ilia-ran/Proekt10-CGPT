import re
from io import BytesIO

import easyocr
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="OCR за добавки", page_icon="🔎", layout="wide")

# Примерен списък с кодове/добавки за проверка.
# Може да се разширява според нуждите.
ADDITIVE_DB = {
    "E621": {
        "name": "Мононатриев глутамат",
        "risk": "Потенциално нежелана добавка за някои потребители",
    },
    "E620": {
        "name": "Глутаминова киселина",
        "risk": "Добавка за проверка",
    },
    "E627": {
        "name": "Динатриев гуанилат",
        "risk": "Добавка за проверка",
    },
    "E631": {
        "name": "Динатриев инозинат",
        "risk": "Добавка за проверка",
    },
    "E635": {
        "name": "Динатриев 5-рибонуклеотид",
        "risk": "Добавка за проверка",
    },
    "E950": {
        "name": "Ацесулфам K",
        "risk": "Подсладител за проверка",
    },
    "E951": {
        "name": "Аспартам",
        "risk": "Подсладител за проверка",
    },
    "E952": {
        "name": "Цикламова киселина и соли",
        "risk": "Подсладител за проверка",
    },
    "E954": {
        "name": "Захарин",
        "risk": "Подсладител за проверка",
    },
    "E955": {
        "name": "Сукралоза",
        "risk": "Подсладител за проверка",
    },
}


@st.cache_resource
def load_reader() -> easyocr.Reader:
    return easyocr.Reader(["bg", "en"], gpu=False)



def normalize_text(text: str) -> str:
    text = text.upper().replace(" ", "")
    # Позволява разпознаване на варианти като E-621, E 621, 621
    text = text.replace("-", "")
    return text



def find_additives(text: str):
    normalized = normalize_text(text)
    found = []
    # Търси както E621, така и самостоятелно 621
    for code, info in ADDITIVE_DB.items():
        bare = code.replace("E", "")
        patterns = [rf"\b{code}\b", rf"\b{bare}\b"]
        for pattern in patterns:
            if re.search(pattern, normalized):
                found.append({"code": code, **info})
                break
    # Премахване на дубликати
    unique = []
    seen = set()
    for item in found:
        if item["code"] not in seen:
            seen.add(item["code"])
            unique.append(item)
    return unique



def draw_boxes(image: Image.Image, results):
    img = image.copy().convert("RGB")
    draw = ImageDraw.Draw(img)
    for item in results:
        box, text, conf = item
        points = [tuple(map(int, p)) for p in box]
        draw.polygon(points, outline="red", width=3)
        x, y = points[0]
        label = f"{text} ({conf:.2f})"
        draw.text((x, max(y - 18, 0)), label, fill="red")
    return img


st.title("OCR приложение за откриване на добавки")
st.write(
    "Качи снимка на етикет. Приложението разпознава текста с EasyOCR и търси кодове като E621 или 621."
)

uploaded_file = st.file_uploader(
    "Качи изображение", type=["png", "jpg", "jpeg", "webp", "bmp"]
)

with st.expander("Списък с проверявани кодове"):
    st.json(ADDITIVE_DB)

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
    matches = find_additives(extracted_text)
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
            st.warning(f"Открито: {item['code']} — {item['name']} — {item['risk']}")
    else:
        st.success("Не бяха намерени съвпадения от текущия списък.")

    with st.expander("Сурови OCR резултати"):
        raw_df = pd.DataFrame(
            [
                {
                    "text": text,
                    "confidence": conf,
                    "box": box,
                }
                for box, text, conf in results
            ]
        )
        st.dataframe(raw_df, use_container_width=True)

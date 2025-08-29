import pandas as pd
from io import BytesIO
import streamlit as st
from extractor import extract_height_cm

st.set_page_config(page_title="Height Extractor", layout="wide")
st.title("Height Extractor (to cm)")

uploaded = st.file_uploader("Upload Excel (.xlsx)", type=["xlsx"])
sheet_name = st.text_input("Sheet name (optional)")
col_hint = st.text_input("Source column (index or name). Leave blank for first column.", "")

if uploaded is not None:
    xl = pd.ExcelFile(uploaded)
    sheet = sheet_name or xl.sheet_names[0]
    df = xl.parse(sheet)

    src_col = df.columns[0] if col_hint.strip()=="" else (df.columns[int(col_hint)] if col_hint.isdigit() else col_hint)
    st.write("Detected source column:", src_col)

    heights = df[src_col].apply(extract_height_cm)
    out = df.copy()
    if "Height (cm)" in out.columns:
        out["Height (cm)"] = heights
    else:
        out.insert(1, "Height (cm)", heights)

    st.subheader("Preview")
    st.dataframe(out.head(50))

    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as w:
        out.to_excel(w, index=False, sheet_name=sheet)
    bio.seek(0)
    st.download_button("Download Excel with Height", bio, file_name="with_height.xlsx")

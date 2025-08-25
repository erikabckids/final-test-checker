# FINAL TEST CHECKER – Shareable Web App with Streamlit Cloud/Spaces
# ---------------------------------------------------------------
# Versi ini siap dijalankan di platform hosting gratis seperti:
#  - Streamlit Community Cloud (https://share.streamlit.io)
#  - Hugging Face Spaces (dengan template Streamlit)
#
# Guru cukup upload PDF ujian, pilih bahasa, dan hasil pemeriksaan bisa diakses via link.
#
# Cara pakai:
# 1) Upload file ini ke GitHub repo Anda.
# 2) Deploy ke Streamlit Cloud atau HuggingFace Spaces.
# 3) Share link aplikasi ke guru-guru lain.

import re
import fitz  # PyMuPDF
import pandas as pd
import streamlit as st
import language_tool_python

# --------------------
# Utilitas aturan titik
# --------------------
def apply_fill_in_rules(text: str):
    violations = []
    lines = text.split("\n")
    new_lines = []
    for i, line in enumerate(lines):
        # Ubah ... di akhir kalimat menjadi ....
        if line.strip().endswith("...") and not line.strip().endswith("...."):
            line = line.rstrip("...") + "...."
        # Deteksi .... di tengah kalimat
        if "...." in line and not line.strip().endswith("...."):
            violations.append({
                "line": i+1,
                "found": "....",
                "message": "Empat titik ditemukan di tengah kalimat, gunakan tiga titik.",
                "suggest": "..."
            })
        new_lines.append(line)
    return "\n".join(new_lines), violations

# --------------------
# Ekstraksi PDF
# --------------------
def extract_text_from_pdf(file):
    text = ""
    doc = fitz.open(stream=file.read(), filetype="pdf")
    for page in doc:
        text += page.get_text()
    return text

# --------------------
# Pemeriksaan bahasa
# --------------------
def run_language_check(text, lang_code):
    tool = language_tool_python.LanguageToolPublicAPI(lang_code)
    matches = tool.check(text)
    data = []
    for m in matches:
        data.append({
            "Rule": m.ruleId,
            "Message": m.message,
            "Context": m.context,
            "Suggestions": ", ".join(m.replacements[:5]) if m.replacements else ""
        })
    return pd.DataFrame(data)

# --------------------
# Streamlit UI
# --------------------
st.set_page_config(page_title="FINAL TEST CHECKER", page_icon="✅", layout="wide")
st.title("FINAL TEST CHECKER ✏️")
st.caption("Upload PDF final test, cek ejaan, tanda baca, dan aturan isian.")

uploaded = st.file_uploader("Upload PDF Final Test", type=["pdf"])
lang_choice = st.radio("Pilih bahasa dokumen:", ["Indonesia", "English"], horizontal=True)
lang_code = "id-ID" if lang_choice == "Indonesia" else "en-US"

if uploaded:
    with st.spinner("Mengekstrak teks dari PDF..."):
        text = extract_text_from_pdf(uploaded)

    fixed_text, fill_violations = apply_fill_in_rules(text)

    with st.spinner("Memeriksa ejaan dan tanda baca..."):
        df = run_language_check(fixed_text, lang_code)

    st.subheader("Hasil Pemeriksaan")
    st.text_area("Teks dengan aturan isian diterapkan", fixed_text, height=250)

    if fill_violations:
        st.write("### Pelanggaran aturan isian")
        st.dataframe(pd.DataFrame(fill_violations))

    if not df.empty:
        st.write("### Temuan LanguageTool")
        st.dataframe(df)
    else:
        st.success("Tidak ada kesalahan terdeteksi.")

    st.download_button(
        "Unduh hasil sebagai TXT",
        data=fixed_text.encode("utf-8"),
        file_name="final_test_checked.txt",
        mime="text/plain"
    )

st.caption("© 2025 FINAL TEST CHECKER – Dibuat untuk guru.")

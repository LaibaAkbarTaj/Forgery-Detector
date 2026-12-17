import streamlit as st
from PIL import Image, ImageChops, ImageEnhance
import numpy as np
import io

st.set_page_config(page_title="AI Document Forgery Detector", page_icon="🔍", layout="wide")

st.title("🔍 Document Forgery & Tampering Detector")
st.write("Upload any receipt, ID card, screenshot, or photo to detect potential **editing/photoshopping** using **Error Level Analysis (ELA)**.")

def convert_to_ela_image(image, quality=90):
    original = image.convert("RGB")
    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer)
    ela_image = ImageChops.difference(original, resaved)
    extrema = ela_image.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    if max_diff == 0:
        max_diff = 1
    scale = 255.0 / max_diff
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)
    ela_np = np.array(ela_image)
    mean_diff = np.mean(ela_np)
    high_diff_ratio = np.mean(ela_np > 120) * 100
    return original, ela_image, mean_diff, high_diff_ratio

uploaded_file = st.file_uploader("Upload an image (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    quality = st.slider("JPEG Recompression Quality (lower = stricter)", 70, 95, 90)
    original, ela_image, mean_diff, high_diff_ratio = convert_to_ela_image(image, quality=quality)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Original Image")
        st.image(original, use_container_width=True)
    with col2:
        st.subheader("ELA Tampering Heatmap")
        st.image(ela_image, use_container_width=True)

    st.markdown("---")
    st.subheader("📊 Analysis Summary")
    m1, m2 = st.columns(2)
    m1.metric("Average Compression Anomaly", f"{mean_diff:.2f}")
    m2.metric("High-Intensity Suspect Pixels", f"{high_diff_ratio:.2f}%")

    if high_diff_ratio > 8 or mean_diff > 25:
        st.error("⚠️ **High Suspicion of Tampering:** Bright glowing areas in the heatmap indicate regions that may have been edited, pasted, or saved at a different compression level.")
    elif high_diff_ratio > 3 or mean_diff > 15:
        st.warning("🟡 **Moderate Anomaly Detected:** Inspect the bright spots in the heatmap carefully (could be text edits or heavy re-saving).")
    else:
        st.success("✅ **Looks Consistent:** Compression levels appear relatively uniform across the image.")

    st.caption("Disclaimer: Error Level Analysis (ELA) is a forensic screening technique for educational/demo purposes and should not be used as sole legal proof.")
else:
    st.info("👆 Upload any image above to start the forensic analysis.")

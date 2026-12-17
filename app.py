import streamlit as st
from PIL import Image, ImageChops, ImageEnhance
import numpy as np
import io

st.set_page_config(page_title="AI Document Forgery Detector", page_icon="🔍", layout="wide")

st.title("🔍 Document Forgery & Tampering Detector")
st.write("Upload any receipt, ID card, screenshot, or photo to detect potential **editing/photoshopping** using **Error Level Analysis (ELA)**.")

def convert_to_ela_image(image, quality=90):
    # Ensure RGB
    original = image.convert("RGB")
    
    # Resave image at specified JPEG quality into memory
    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer)
    
    # Compute pixel-wise difference
    ela_image = ImageChops.difference(original, resaved)
    
    # Scale brightness so subtle edits glow clearly
    extrema = ela_image.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    if max_diff == 0:
        max_diff = 1
    scale = 255.0 / max_diff
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)
    
    # Calculate a simple tampering anomaly score
    ela_np = np.array(ela_image)
    mean_diff = np.mean(ela_np)
    high_diff_ratio = np.mean(ela_np > 120) * 100
    
    return original, ela_image, mean_diff, high_diff_ratio

uploaded_file = st.file_uploader("Upload an image (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])

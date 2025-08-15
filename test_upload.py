import streamlit as st
from PIL import Image

st.title("Test Image Upload")

selfie = st.file_uploader("Upload Selfie Image", type=["jpg", "jpeg", "png"])
id_card = st.file_uploader("Upload ID Card Image", type=["jpg", "jpeg", "png"])

if selfie is not None:
    img = Image.open(selfie)
    st.image(img, caption="Selfie Preview", width=150)

if id_card is not None:
    img = Image.open(id_card)
    st.image(img, caption="ID Card Preview", width=150)
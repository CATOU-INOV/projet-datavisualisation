import streamlit as st

st.set_page_config(page_title="Actualités & Sorties", page_icon="🔥")

st.title("🔥 Les prochaines sorties")
st.write("Retrouvez ici les titres les plus attendus et les dernières news du marché.")

# On remet tes colonnes promo ici
col_promo1, col_promo2, col_promo3 = st.columns(3)

img_bf = "https://cdn.akamai.steamstatic.com/steam/apps/1517290/library_600x900.jpg"
img_cod = "https://cdn.akamai.steamstatic.com/steam/apps/476600/library_600x900.jpg"

with col_promo1:
    st.image(img_bf, caption="Battlefield™ 2042")
    st.button("Précommander BF 2042", key="bf_page", type="primary")

with col_promo2:
    st.image(img_cod, caption="Call of Duty®: WWII")
    st.button("Précommander COD WWII", key="cod_page")

with col_promo3:
    st.info("📢 **Newsletter Actualités**")
    email = st.text_input("Votre Email", key="email_news")
    if st.button("S'inscrire"):
        st.success(f"Merci ! Inscription validée pour {email}")
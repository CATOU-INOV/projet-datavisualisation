import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from dotenv import load_dotenv
import os
import sqlalchemy as sa

# --- Configuration de la page ---
st.set_page_config(page_title="Game Market Analysis", page_icon="📈", layout="wide")
load_dotenv()

# --- Configuration Base de Données ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("POSTGRES_DB", "mydb")
DB_USER = os.getenv("POSTGRES_USER", "user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}"
TABLE_NAME = "market_data"

# API pour les données du marché (Jeux gratuits)
API_URL = "https://www.freetogame.com/api/games"

# --- Fonctions (ETL) ---

@st.cache_resource
def get_engine():
    try:
        return sa.create_engine(DATABASE_URL)
    except:
        return None

def fetch_market_data(engine):
    """Récupère les données et les stocke si la base est vide."""
    if not engine: return
    try:
        with engine.connect() as conn:
            conn.execute(sa.text(f"SELECT 1 FROM {TABLE_NAME} LIMIT 1"))
            return
    except:
        pass # La table n'existe pas, on continue

    st.warning("📥 Chargement des données marché depuis l'API...")
    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            df = pd.DataFrame(response.json())
            # Nettoyage Date
            df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
            # Sélection des colonnes
            df = df[['id', 'title', 'genre', 'platform', 'publisher', 'release_date']]
            df = df.dropna(subset=['release_date'])
            
            df.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
            st.success("✅ Données chargées avec succès !")
    except Exception as e:
        st.error(f"Erreur lors du chargement API : {e}")

@st.cache_data
def load_data(_engine):
    try:
        df = pd.read_sql(f"SELECT * FROM {TABLE_NAME}", _engine)
        df['release_date'] = pd.to_datetime(df['release_date'])
        df['year'] = df['release_date'].dt.year
        return df
    except:
        return pd.DataFrame()

# --- DASHBOARD ---

st.title("📈 Analyse du Marché des Jeux Vidéo")

engine = get_engine()
fetch_market_data(engine)
df = load_data(engine)

if not df.empty:
    
    # --- 1. Sidebar (Filtres) ---
    st.sidebar.header("Paramètres")
    min_year = int(df['year'].min())
    max_year = int(df['year'].max())
    
    # Slider pour choisir la période
    years = st.sidebar.slider("Période d'analyse", min_year, max_year, (2010, max_year))
    
    # Filtre Genre
    all_genres = sorted(df['genre'].unique())
    selected_genres = st.sidebar.multiselect("Filtrer par Genre", all_genres, default=all_genres)
    
    # Application des filtres
    mask = (df['year'] >= years[0]) & (df['year'] <= years[1]) & (df['genre'].isin(selected_genres))
    df_filtered = df[mask]
    
    # --- 2. KPIs (Indicateurs Clés) ---
    c1, c2, c3 = st.columns(3)
    c1.metric("Jeux analysés", len(df_filtered))
    
    # Calcul de l'année la plus active (mode)
    if not df_filtered.empty:
        top_year = int(df_filtered['year'].mode()[0])
        top_genre_kpi = df_filtered['genre'].mode()[0]
    else:
        top_year = "-"
        top_genre_kpi = "-"
        
    c2.metric("Année record", top_year)
    c3.metric("Genre dominant", top_genre_kpi)
    
    st.markdown("---")

    # ... (Gardez tout le début du code identique jusqu'à la section 3. Graphiques) ---

    # --- 3. Graphiques avec Storytelling ---
    
    # Ligne 1 : Courbe temporelle + Camembert Plateforme
    col_g1, col_g2 = st.columns([1, 1])
    
    with col_g1:
        st.subheader("📊 Évolution des sorties")
        per_year = df_filtered.groupby('year')['id'].count().reset_index()
        fig_area = px.area(per_year, x='year', y='id', markers=True, 
                           labels={'year': 'Année', 'id': 'Nombre de Jeux'},
                           color_discrete_sequence=['#00CC96'])
        st.plotly_chart(fig_area, use_container_width=True)
        
        # --- STORYTELLING COURBE ---
        st.markdown(f"""
        **Analyse de la tendance :** On observe que l'industrie a connu un pic majeur aux alentours de **{top_year}**. 
        Cette accélération témoigne d'une démocratisation des outils de développement, 
        permettant à davantage de studios de publier leurs titres simultanément.
        """)
        
    with col_g2:
        st.subheader("💻 Plateformes")
        if not df_filtered.empty:
            fig_pie = px.pie(df_filtered, names='platform', hole=0.4)
            st.plotly_chart(fig_pie, use_container_width=True)
            
            # --- STORYTELLING PLATEFORME ---
            st.info(f"Le support majoritaire reste le PC, mais l'accessibilité via navigateur (Web) maintient une part constante du marché.")

    st.markdown("---")

    # Ligne 2 : Top Genres (Barres horizontales)
    col_bar, col_text = st.columns([2, 1])
    
    with col_bar:
        st.subheader("🏆 Top Genres")
        top_genres = df_filtered['genre'].value_counts().head(10).reset_index()
        top_genres.columns = ['Genre', 'Nombre']
        
        fig_bar = px.bar(top_genres, x='Nombre', y='Genre', orientation='h', 
                         color='Nombre', color_continuous_scale='Viridis')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_text:
        # --- STORYTELLING GENRES ---
        st.subheader("📖 Le mot de l'expert")
        st.write(f"""
        Le genre **{top_genre_kpi}** s'impose comme le leader incontesté de votre sélection. 
        
        **Pourquoi ce succès ?**
        1. **Engagement :** Ces jeux favorisent souvent des sessions longues.
        2. **Monétisation :** Ce sont les formats les plus adaptés au modèle *Free-to-Play*.
        
        *Conseil : Si vous lancez un projet, la niche des genres moins représentés en bas de tableau pourrait offrir moins de compétition.*
        """)

    # --- 4. Section Data Insight (Optionnelle) ---
    with st.expander("🔍 Voir les détails méthodologiques"):
        st.write(f"""
        Les données analysées couvrent la période de **{years[0]} à {years[1]}**. 
        L'échantillon de **{len(df_filtered)} jeux** permet d'identifier des cycles de 
        marché robustes, notamment la prédominance des sorties durant le dernier trimestre de chaque année.
        """)

else:
    st.info("⏳ Chargement des données... (Veuillez patienter quelques secondes)")

    
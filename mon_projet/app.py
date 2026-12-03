
import streamlit as st
import pandas as pd
import snowflake.connector
#streamlit run app.py
# Configuration de la page
st.set_page_config(
    page_title="Dashboard des communes",
    layout="wide"
)

# Titre
st.title("🏘️ Dashboard des communes")
st.write("Analyse des communes avec Snowflake")

try:
    # Connexion à Snowflake
    conn = snowflake.connector.connect(
    account=st.secrets["snowflake"]["account"],
    user=st.secrets["snowflake"]["user"],
    warehouse=st.secrets["snowflake"]["warehouse"],
    database="IMMOBILIER",
    schema="IMMOBILIER_DATA",
    authenticator="OAUTH_AUTHORIZATION_CODE"
)
   
    st.success("Connexion à Snowflake réussie !")

    # Requête SQL : GROUP BY
    query = """
    SELECT
        CODE_POSTAL,
        COUNT(*) AS NB_COMMUNES
    FROM COMMUNE
    GROUP BY CODE_POSTAL
    ORDER BY NB_COMMUNES DESC;
    """

    # Récupération des données
    df = pd.read_sql(query, conn)
    # affichier le tableau 
    st.dataframe(df, use_container_width=True)
    # Histogramme
    st.subheader("Nombre de communes par code postal")
    st.bar_chart(
        df,
        x="CODE_POSTAL",
        y="NB_COMMUNES"
    )

    conn.close()

except Exception as e:
    st.error(f"Une erreur est survenue : {e}")

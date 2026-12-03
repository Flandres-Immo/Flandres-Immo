import streamlit as st
from vues.accueil import get_connection

con = get_connection()
nb= con.execute("SELECT COUNT(*) FROM ventes").fetchone()[0]
def afficher_synthese():
    st.title("Vue d'ensemble Top 10")
    st.write("Bienvenue dans la synthèse immobilière.")
    st.metric("Nombre total de ventes", nb)
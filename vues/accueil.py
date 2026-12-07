import streamlit as st
import duckdb
from Database.construction_DB import DUCK_DB_FILE, PATH_FOLDER_DB

villes = ["Paris", "Nice", "Lyon", "Bordeaux", "Nantes", "Rennes", "Lille", "Montpellier", "Toulouse", "Marseille"]

@st.cache_resource(scope="session")
def get_connection():
    return duckdb.connect(
        PATH_FOLDER_DB + DUCK_DB_FILE,
        read_only=True
    )

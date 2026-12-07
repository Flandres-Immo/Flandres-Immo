import streamlit as st
import pandas as pd
from vues.accueil import get_connection

def afficher_achat():
    st.title("Marché Achat (DVF)")
    st.write("Bienvenue dans l'analyse des ventes immobilières.")
    
   
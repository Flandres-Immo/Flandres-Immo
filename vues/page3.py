import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from vues.accueil import get_connection

con = get_connection()

def afficher_locatif():

    st.title("🎯 Locatif et Rentabilité")

    st.subheader("Analyse du marché locatif")

    st.write("Analyse des loyers et de la rentabilité immobilière.")
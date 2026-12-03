import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from vues.accueil import get_connection
def afficher_revenus():

    st.title("⏱️ Pouvoir d'Achat et Revenus")

    st.subheader("Analyse du pouvoir d'achat")

    st.write("Analyse des revenus des ménages et de leur capacité d'achat.") 
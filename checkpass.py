from ast import Add
import hmac
import streamlit as st

st.set_page_config(page_title="Référentiel TVA", layout="wide")


def check_password() -> bool:
    """Blocks access to the dashboard until valid credentials are entered."""
    if st.session_state.get("authenticated"):
        return True

    st.title("🔒 Connexion — Référentiel TVA")
    with st.form("login_form"):
        username = st.text_input("Identifiant").strip().lower()
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button("Se connecter")

    if submitted:
        users = st.secrets.get("passwords", {})
        if username in users and hmac.compare_digest(password, users[username]):
            st.session_state["authenticated"] = True
            st.session_state["username"] = username
            st.rerun()
        else:
            st.error("Identifiant ou mot de passe incorrect.")

    return False


if not check_password():
    st.stop()


# logout button to the sidebar

st.sidebar.caption(f"Connecté : **{st.session_state.get('username', '')}**")
if st.sidebar.button("Se déconnecter"):
    st.session_state["authenticated"] = False
    st.rerun()


# Add the Gate + Email Allowlist to app.py

ALLOWED_EMAILS = {"1384ht@gmail.com", "daf@meridian-distribution.fr", "admin@meridian-distribution.fr"}

if not st.user.is_logged_in:
    st.title("🔒 Connexion — Référentiel TVA")
    st.button("Se connecter avec Google", on_click=st.login)
    st.stop()

if st.user.email not in ALLOWED_EMAILS:
    st.error("Accès refusé : votre adresse email n'est pas autorisée.")
    st.button("Se déconnecter", on_click=st.logout)
    st.stop()

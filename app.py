
import streamlit as st
import hmac

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------
st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------------------------
# SECURITY: READ SERVER SECRETS
# ---------------------------------
if "auth" not in st.secrets:
    st.error("Login configuration missing. Please configure Streamlit Secrets.")
    st.stop()

ADMIN_USERNAME = st.secrets["auth"]["username"]
ADMIN_PASSWORD = st.secrets["auth"]["password"]

# ---------------------------------
# LOGIN FUNCTION
# ---------------------------------
def login():
    st.title("🔐 My Personal AI Assistant")
    st.subheader("Private Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login", type="primary", use_container_width=True):
        valid_username = hmac.compare_digest(
            username.encode("utf-8"),
            str(ADMIN_USERNAME).encode("utf-8")
        )
        valid_password = hmac.compare_digest(
            password.encode("utf-8"),
            str(ADMIN_PASSWORD).encode("utf-8")
        )

        if valid_username and valid_password:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect username or password.")

# ---------------------------------
# AUTHENTICATION CHECK
# ---------------------------------
if not st.session_state.get("authenticated", False):
    login()
    st.stop()

# ---------------------------------
# PRIVATE DASHBOARD
# ---------------------------------
st.title("🤖 My Personal AI Assistant")
st.success("Login successful. Welcome to your private dashboard!")

if st.button("Logout"):
    st.session_state["authenticated"] = False
    st.rerun()

st.divider()

st.subheader("Your Personal Workspace")

st.info(
    "Your secure login is active. "
    "AI Chat, Research, Coding and Trading tools will be added here."
)

import streamlit as st
from auth import login_page, register_page, logout
from farmer_dashboard import farmer_dashboard
from admin_dashboard import admin_dashboard
from database import init_db

# Page config
st.set_page_config(
    page_title="🌾 Mfumo wa Mkulima",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Nunito:wght@300;400;600;700&display=swap');

* { font-family: 'Nunito', sans-serif; }

.main { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); min-height: 100vh; }

.stApp {
    background: linear-gradient(135deg, #1a2f1a 0%, #0d1f0d 40%, #162516 100%);
}

.big-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    color: #7dda58;
    text-align: center;
    text-shadow: 0 0 30px rgba(125,218,88,0.4);
    margin-bottom: 0;
}

.subtitle {
    font-size: 1.1rem;
    color: #a8d5a2;
    text-align: center;
    margin-bottom: 2rem;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(125,218,88,0.2);
    border-radius: 16px;
    padding: 1.5rem;
    backdrop-filter: blur(10px);
}

.success-badge {
    background: linear-gradient(90deg, #56ab2f, #a8e063);
    color: white;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 700;
}

div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a1a0a 0%, #1a3a1a 100%);
    border-right: 1px solid rgba(125,218,88,0.2);
}

.stButton > button {
    background: linear-gradient(90deg, #56ab2f, #a8e063);
    color: #0a1a0a;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    font-size: 1rem;
    padding: 0.6rem 2rem;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(125,218,88,0.4);
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(125,218,88,0.3);
    color: #e8f5e9;
    border-radius: 10px;
}

.stSelectbox > div > div {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(125,218,88,0.3);
    color: #e8f5e9;
    border-radius: 10px;
}

label { color: #a8d5a2 !important; font-weight: 600; }
h1, h2, h3 { color: #7dda58 !important; }
p, .stMarkdown { color: #c8e6c9; }
</style>
""", unsafe_allow_html=True)

def main():
    init_db()

    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'page' not in st.session_state:
        st.session_state.page = 'login'

    if not st.session_state.logged_in:
        # Header
        st.markdown('<h1 class="big-title">🌾 Mfumo wa Mkulima</h1>', unsafe_allow_html=True)
        st.markdown('<p class="subtitle">Usimamizi wa Kilimo wa Kisasa</p>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            tab1, tab2 = st.tabs(["🔐 Ingia", "📝 Jisajili"])
            with tab1:
                login_page()
            with tab2:
                register_page()
    else:
        # Sidebar
        with st.sidebar:
            st.markdown(f"""
            <div style='text-align:center; padding: 1rem;'>
                <div style='font-size:3rem;'>👨‍🌾</div>
                <div style='color:#7dda58; font-weight:700; font-size:1.1rem;'>{st.session_state.username}</div>
                <div style='color:#a8d5a2; font-size:0.85rem;'>{'🛡️ Admin' if st.session_state.user_role == 'admin' else '🌱 Mkulima'}</div>
            </div>
            <hr style='border-color: rgba(125,218,88,0.2);'>
            """, unsafe_allow_html=True)

            if st.button("🚪 Toka (Logout)", use_container_width=True):
                logout()
                st.rerun()

        if st.session_state.user_role == 'admin':
            admin_dashboard()
        else:
            farmer_dashboard()

if __name__ == "__main__":
    main()

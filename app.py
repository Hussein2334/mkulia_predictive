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

# Language management
if 'language' not in st.session_state:
    st.session_state.language = 'sw'
if 'persistent' not in st.session_state:
    st.session_state.persistent = False

def t(key):
    texts = {
        'sw': {
            'app_title': '🌾 Mfumo wa Mkulima',
            'app_subtitle': 'Usimamizi wa Kilimo wa Kisasa',
            'login': '🔐 Ingia',
            'register': '📝 Jisajili',
            'logout': '🚪 Toka',
            'admin': '🛡️ Msimamizi',
            'farmer': '🌱 Mkulima',
            'dashboard': 'Dashibodi',
            'overview': 'Muhtasari',
            'predictions': 'Utabiri wa Mazao',
            'compare': 'Linganisha Mazao',
            'my_crops': 'Mazao Yangu',
            'market_prices': 'Bei za Soko',
            'my_stats': 'Takwimu Zangu',
            'all_farmers': 'Wakulima Wote',
            'all_crops': 'Mazao Yote',
            'all_predictions': 'Utabiri Wote',
            'market_management': 'Bei za Soko',
            'weather_data': 'Hali ya Hewa',
            'settings': 'Mipangilio',
            'home': '🏠 Nyumbani',
            'profile': '👤 Profaili',
            'help': '❓ Msaada',
        },
        'en': {
            'app_title': '🌾 Farmer Management System',
            'app_subtitle': 'Modern Agricultural Management',
            'login': '🔐 Login',
            'register': '📝 Register',
            'logout': '🚪 Logout',
            'admin': '🛡️ Admin',
            'farmer': '🌱 Farmer',
            'dashboard': 'Dashboard',
            'overview': 'Overview',
            'predictions': 'Crop Predictions',
            'compare': 'Compare Crops',
            'my_crops': 'My Crops',
            'market_prices': 'Market Prices',
            'my_stats': 'My Statistics',
            'all_farmers': 'All Farmers',
            'all_crops': 'All Crops',
            'all_predictions': 'All Predictions',
            'market_management': 'Market Prices',
            'weather_data': 'Weather Data',
            'settings': 'Settings',
            'home': '🏠 Home',
            'profile': '👤 Profile',
            'help': '❓ Help',
        }
    }
    return texts[st.session_state.language].get(key, key)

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

/* Main Menu Styles */
.main-menu {
    display: flex;
    gap: 0.5rem;
    padding: 0.5rem;
    background: rgba(0,0,0,0.3);
    border-radius: 12px;
    margin-bottom: 1rem;
    flex-wrap: wrap;
}
.menu-item {
    background: rgba(125,218,88,0.1);
    border: 1px solid rgba(125,218,88,0.3);
    border-radius: 8px;
    padding: 0.5rem 1rem;
    cursor: pointer;
    transition: all 0.3s;
    text-align: center;
}
.menu-item:hover {
    background: rgba(125,218,88,0.3);
    transform: translateY(-2px);
}
.menu-active {
    background: #7dda58;
    color: #0a1a0a;
}
.menu-active span {
    color: #0a1a0a;
}

/* Pagination styles */
.pagination-container {
    display: flex;
    justify-content: center;
    gap: 0.5rem;
    margin-top: 1rem;
    flex-wrap: wrap;
}
.pagination-btn {
    background: rgba(125,218,88,0.2);
    border: 1px solid rgba(125,218,88,0.4);
    border-radius: 8px;
    padding: 0.4rem 0.8rem;
    cursor: pointer;
    transition: all 0.3s;
}
.pagination-btn:hover {
    background: rgba(125,218,88,0.4);
}
.pagination-active {
    background: #7dda58;
    color: #0a1a0a;
}

/* CRUD Buttons */
.edit-btn {
    background: #f9ca24;
    color: #0a1a0a;
    border: none;
    border-radius: 6px;
    padding: 0.2rem 0.6rem;
    font-size: 0.8rem;
    cursor: pointer;
}
.delete-btn {
    background: #eb4d4b;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 0.2rem 0.6rem;
    font-size: 0.8rem;
    cursor: pointer;
}
</style>
""", unsafe_allow_html=True)

def main_menu():
    st.markdown('<div class="main-menu">', unsafe_allow_html=True)
    
    menu_items = [
        {"key": "dashboard", "icon": "📊", "label": t("dashboard")},
        {"key": "profile", "icon": "👤", "label": t("profile")},
        {"key": "help", "icon": "❓", "label": t("help")},
    ]
    
    cols = st.columns(len(menu_items))
    for idx, item in enumerate(menu_items):
        with cols[idx]:
            if st.button(f"{item['icon']} {item['label']}", key=f"menu_{item['key']}", use_container_width=True):
                st.session_state.main_menu = item['key']
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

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
    if 'main_menu' not in st.session_state:
        st.session_state.main_menu = 'dashboard'

    if not st.session_state.logged_in:
        col_lang1, col_lang2, col_lang3 = st.columns([1, 4, 1])
        with col_lang1:
            lang_option = st.selectbox("🌐 Language/Lugha", ["Kiswahili", "English"], index=0)
            st.session_state.language = 'sw' if lang_option == "Kiswahili" else 'en'
        
        st.markdown(f'<h1 class="big-title">{t("app_title")}</h1>', unsafe_allow_html=True)
        st.markdown(f'<p class="subtitle">{t("app_subtitle")}</p>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            tab1, tab2 = st.tabs([t("login"), t("register")])
            with tab1:
                login_page()
            with tab2:
                register_page()
    else:
        with st.sidebar:
            st.markdown(f"""
            <div style='text-align:center; padding: 1rem;'>
                <div style='font-size:3rem;'>👨‍🌾</div>
                <div style='color:#7dda58; font-weight:700; font-size:1.1rem;'>{st.session_state.username}</div>
                <div style='color:#a8d5a2; font-size:0.85rem;'>{t('admin') if st.session_state.user_role == 'admin' else t('farmer')}</div>
            </div>
            <hr style='border-color: rgba(125,218,88,0.2);'>
            """, unsafe_allow_html=True)
            
            if st.session_state.user_role == 'admin':
                nav_items = [
                    ("📊", t("overview"), "admin_overview"),
                    ("👥", t("all_farmers"), "admin_farmers"),
                    ("🌾", t("all_crops"), "admin_crops"),
                    ("🔮", t("all_predictions"), "admin_predictions"),
                    ("💰", t("market_management"), "admin_market"),
                    ("🌡️", t("weather_data"), "admin_weather"),
                    ("⚙️", t("settings"), "admin_settings"),
                ]
            else:
                nav_items = [
                    ("🏠", t("overview"), "farmer_overview"),
                    ("🔮", t("predictions"), "farmer_predict"),
                    ("📊", t("compare"), "farmer_compare"),
                    ("🌾", t("my_crops"), "farmer_crops"),
                    ("💰", t("market_prices"), "farmer_market"),
                    ("📈", t("my_stats"), "farmer_stats"),
                ]
            
            for icon, label, key in nav_items:
                if st.button(f"{icon} {label}", key=f"nav_{key}", use_container_width=True):
                    st.session_state.nav_page = key
                    st.rerun()
            
            st.markdown("---")
            
            lang_option = st.selectbox("🌐 Language", ["Kiswahili", "English"], 
                                       index=0 if st.session_state.language == 'sw' else 1)
            st.session_state.language = 'sw' if lang_option == "Kiswahili" else 'en'
            
            if st.button(t("logout"), use_container_width=True):
                logout()
                st.rerun()
        
        main_menu()
        
        if st.session_state.user_role == 'admin':
            admin_dashboard()
        else:
            farmer_dashboard()

if __name__ == "__main__":
    main()
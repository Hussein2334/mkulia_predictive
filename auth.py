import streamlit as st
import sqlite3
from database import get_connection, hash_password

def login_page():
    st.markdown("### 🔐 Ingia kwenye Mfumo")
    
    username = st.text_input("Jina la Mtumiaji", placeholder="Weka jina lako...", key="login_user")
    password = st.text_input("Nywila", type="password", placeholder="Weka nywila...", key="login_pass")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚀 Ingia", use_container_width=True):
            if username and password:
                user = authenticate(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_role = user['role']
                    st.session_state.username = user['username']
                    st.session_state.user_id = user['id']
                    st.session_state.full_name = user['full_name']
                    st.session_state.persistent = True
                    st.success(f"✅ Karibu {user['full_name'] or username}!")
                    st.rerun()
                else:
                    st.error("❌ Jina au nywila si sahihi!")
            else:
                st.warning("⚠️ Jaza sehemu zote!")
    
    with col2:
        if st.button("🔓 Sahau Nywila?", use_container_width=True):
            st.session_state.show_forgot_password = True
            st.rerun()
    
    # Forgot password modal
    if st.session_state.get('show_forgot_password', False):
        with st.expander("🔓 Weka Upya Nywila", expanded=True):
            fp_username = st.text_input("Jina la Mtumiaji", key="fp_user")
            fp_email = st.text_input("Barua Pepe (Iliyosajiliwa)", key="fp_email")
            
            if st.button("Tuma Ombi la Kuweka Upya"):
                if fp_username and fp_email:
                    conn = get_connection()
                    user = conn.execute(
                        "SELECT * FROM users WHERE username=? AND email=?", 
                        (fp_username, fp_email)
                    ).fetchone()
                    conn.close()
                    
                    if user:
                        import random
                        import string
                        new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
                        hashed_password = hash_password(new_password)
                        
                        conn = get_connection()
                        conn.execute(
                            "UPDATE users SET password=? WHERE username=?",
                            (hashed_password, fp_username)
                        )
                        conn.commit()
                        conn.close()
                        
                        # Display new password clearly
                        st.markdown(f"""
                        <div style='background: #56ab2f20; border: 2px solid #56ab2f; border-radius: 10px; padding: 1rem; margin-top: 1rem; text-align: center;'>
                            <span style='color: #7dda58; font-size: 1.2rem;'>✅ NYWILA MPYA IMETENGENEZWA!</span><br>
                            <span style='color: #a8d5a2;'>Jina la mtumiaji: <b>{fp_username}</b></span><br>
                            <span style='color: #a8d5a2;'>Nywila mpya: <b style='font-size: 1.4rem; color: #f9ca24;'>{new_password}</b></span><br><br>
                            <span style='color: #ff6b6b;'>⚠️ Tafadhali nakili nywila hii kwa usahihi kisha ibadilishe baada ya kuingia!</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.session_state.show_forgot_password = False
                    else:
                        st.error("❌ Jina la mtumiaji au barua pepe si sahihi!")
                else:
                    st.warning("⚠️ Jaza sehemu zote!")

def register_page():
    st.markdown("### 📝 Fungua Akaunti Mpya")
    
    full_name = st.text_input("Jina Kamili", placeholder="Mfano: Juma Mwalimu", key="reg_name")
    username = st.text_input("Jina la Mtumiaji", placeholder="Chagua jina la kipekee...", key="reg_user")
    email = st.text_input("Barua Pepe (Inahitajika)", placeholder="mkulima@gmail.com", key="reg_email")
    phone = st.text_input("Nambari ya Simu", placeholder="0712345678", key="reg_phone")
    
    regions = ["Arusha", "Dar es Salaam", "Dodoma", "Geita", "Iringa", "Kagera",
               "Katavi", "Kigoma", "Kilimanjaro", "Lindi", "Manyara", "Mara",
               "Mbeya", "Morogoro", "Mtwara", "Mwanza", "Njombe", "Pwani",
               "Rukwa", "Ruvuma", "Shinyanga", "Simiyu", "Singida", "Tabora", "Tanga"]
    region = st.selectbox("Mkoa", regions, key="reg_region")
    
    password = st.text_input("Nywila", type="password", placeholder="Angalau herufi 6...", key="reg_pass")
    confirm = st.text_input("Thibitisha Nywila", type="password", placeholder="Rudia nywila...", key="reg_confirm")
    
    if st.button("✅ Jisajili Sasa", use_container_width=True):
        if not all([full_name, username, password, confirm, email]):
            st.error("❌ Jaza sehemu zote zinazohitajika!")
        elif password != confirm:
            st.error("❌ Nywila hazifanani!")
        elif len(password) < 6:
            st.error("❌ Nywila lazima iwe na herufi 6 au zaidi!")
        else:
            success, msg = register_user(username, password, full_name, email, phone, region)
            if success:
                st.balloons()
                st.toast("🎉 Hongera! Akaunti imefunguliwa kikamilifu!", icon="✅")
                st.success(f"✅ {msg}")
                st.markdown("""
                <div style='background: #56ab2f20; border: 2px solid #56ab2f; border-radius: 10px; padding: 1rem; margin-top: 1rem; text-align: center;'>
                    <span style='color: #7dda58; font-size: 1.2rem;'>🎊 KARIBU MFUMONI! 🎊</span><br>
                    <span style='color: #a8d5a2;'>Sasa unaweza kuingia kwa kutumia jina lako na nywila.</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error(f"❌ {msg}")

def authenticate(username, password):
    """Authenticate user with proper password hashing"""
    conn = get_connection()
    
    # First, get the user by username only
    user = conn.execute(
        "SELECT * FROM users WHERE username=?", (username,)
    ).fetchone()
    
    if user is None:
        conn.close()
        return None
    
    # For admin special case (admin123 is default)
    if username == 'admin' and password == 'admin123':
        conn.close()
        return user
    
    # Hash the provided password
    hashed_input = hash_password(password)
    
    # Check if hashed password matches
    if user['password'] == hashed_input:
        conn.close()
        return user
    
    # Debug: Print to terminal to see what's happening
    print(f"Login attempt for user: {username}")
    print(f"Stored hash: {user['password'][:20]}...")
    print(f"Input hash: {hashed_input[:20]}...")
    
    conn.close()
    return None

def register_user(username, password, full_name, email, phone, region):
    conn = get_connection()
    try:
        hashed = hash_password(password)
        conn.execute("""
        INSERT INTO users (username, password, full_name, email, phone, region, role)
        VALUES (?, ?, ?, ?, ?, ?, 'farmer')
        """, (username, hashed, full_name, email, phone, region))
        conn.commit()
        conn.close()
        return True, f"Akaunti ya {full_name} imefunguliwa! Sasa ingia."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Jina hilo la mtumiaji tayari lipo. Chagua jingine!"

def logout():
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.username = None
    st.session_state.user_id = None
    st.session_state.persistent = False
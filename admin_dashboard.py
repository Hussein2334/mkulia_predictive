import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime
from database import (get_all_users, get_all_predictions, get_all_crops, 
                      get_market_prices, get_weather_records, add_market_price, get_connection)

def admin_dashboard():
    st.markdown("""
    <div style='background: linear-gradient(135deg, rgba(235,77,75,0.15), rgba(249,202,36,0.05));
    border: 1px solid rgba(235,77,75,0.3); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem;'>
        <h2 style='color:#f9ca24; margin:0;'>🛡️ Paneli ya Msimamizi</h2>
        <p style='color:#a8d5a2; margin:0;'>Udhibiti kamili wa mfumo wa mkulima</p>
    </div>
    """, unsafe_allow_html=True)

    tabs = st.tabs(["📊 Muhtasari", "👥 Wakulima", "🌾 Mazao Yote", 
                    "🔮 Utabiri Wote", "💰 Bei za Soko", "🌡️ Hali ya Hewa", "⚙️ Mipangilio"])
    
    with tabs[0]:
        show_admin_overview()
    with tabs[1]:
        show_all_farmers()
    with tabs[2]:
        show_all_crops()
    with tabs[3]:
        show_all_predictions()
    with tabs[4]:
        show_market_management()
    with tabs[5]:
        show_weather_data()
    with tabs[6]:
        show_settings()

def show_admin_overview():
    users = get_all_users()
    crops = get_all_crops()
    predictions = get_all_predictions()
    prices = get_market_prices()
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    kpis = [
        ("👥 Jumla Wakulima", len(users), "#f9ca24"),
        ("🌾 Jumla Mazao", len(crops), "#56ab2f"),
        ("🔮 Jumla Utabiri", len(predictions), "#686de0"),
        ("💰 Bei za Soko", len(prices), "#e17055"),
    ]
    for col, (label, value, color) in zip([col1, col2, col3, col4], kpis):
        with col:
            st.markdown(f"""
            <div style='background: rgba(255,255,255,0.05); border-left: 4px solid {color}; 
            border-radius: 12px; padding: 1rem; text-align: center;'>
                <div style='font-size: 2rem; font-weight: 700; color: {color};'>{value}</div>
                <div style='color: #a8d5a2; font-size: 0.85rem;'>{label}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if predictions:
            df_pred = pd.DataFrame([dict(p) for p in predictions])
            
            crop_summary = df_pred.groupby('crop_name').agg({
                'predicted_profit': ['sum', 'mean', 'count'],
            }).round(0)
            crop_summary.columns = ['Jumla Faida', 'Wastani Faida', 'Idadi']
            crop_summary = crop_summary.reset_index()
            
            fig = px.bar(
                crop_summary.sort_values('Jumla Faida', ascending=False),
                x='crop_name', y='Jumla Faida',
                color='Idadi', 
                color_continuous_scale=['#a8e063', '#56ab2f'],
                title="🌾 Faida Jumla kwa Zao (TZS)",
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                height=350, coloraxis_showscale=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Hakuna data ya utabiri bado.")
    
    with col2:
        if users:
            df_users = pd.DataFrame([dict(u) for u in users])
            
            if 'region' in df_users.columns:
                region_counts = df_users['region'].value_counts().reset_index()
                region_counts.columns = ['Mkoa', 'Wakulima']
                
                fig2 = px.pie(
                    region_counts.head(10), values='Wakulima', names='Mkoa',
                    title="🗺️ Wakulima kwa Mkoa",
                    color_discrete_sequence=px.colors.qualitative.Set3,
                    hole=0.4,
                )
                fig2.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                    height=350, legend=dict(font=dict(color='#a8d5a2')),
                )
                st.plotly_chart(fig2, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        if predictions:
            df_pred = pd.DataFrame([dict(p) for p in predictions])
            df_pred['created_at'] = pd.to_datetime(df_pred['created_at'])
            
            daily = df_pred.groupby(df_pred['created_at'].dt.date).size().reset_index()
            daily.columns = ['Tarehe', 'Utabiri']
            
            fig3 = go.Figure(go.Scatter(
                x=daily['Tarehe'], y=daily['Utabiri'],
                fill='tozeroy', fillcolor='rgba(125,218,88,0.2)',
                line=dict(color='#7dda58', width=2),
                marker=dict(color='#7dda58'),
            ))
            fig3.update_layout(
                title="📈 Utabiri kwa Siku",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                height=300,
            )
            st.plotly_chart(fig3, use_container_width=True)
    
    with col4:
        if predictions:
            df_pred = pd.DataFrame([dict(p) for p in predictions])
            
            # Risk distribution
            risk_bins = pd.cut(df_pred['risk_score'], bins=[0,30,50,70,100], 
                               labels=['Chini', 'Wastani', 'Juu', 'Hatari Sana'])
            risk_counts = risk_bins.value_counts().reset_index()
            risk_counts.columns = ['Hatari', 'Idadi']
            
            fig4 = go.Figure(go.Bar(
                x=risk_counts['Hatari'], y=risk_counts['Idadi'],
                marker=dict(color=['#56ab2f', '#f9ca24', '#f0932b', '#eb4d4b']),
                text=risk_counts['Idadi'], textposition='outside',
            ))
            fig4.update_layout(
                title="⚠️ Mgawanyo wa Hatari",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                height=300,
            )
            st.plotly_chart(fig4, use_container_width=True)

def show_all_farmers():
    st.markdown("### 👥 Wakulima Wote Waliosajiliwa")
    
    users = get_all_users()
    if not users:
        st.info("Hakuna wakulima waliojisajili bado.")
        return
    
    df = pd.DataFrame([dict(u) for u in users])
    
    # Stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Jumla Wakulima", len(df))
    with col2:
        if 'region' in df.columns:
            st.metric("Mikoa", df['region'].nunique())
    with col3:
        today = pd.Timestamp.now()
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
            new_this_month = len(df[df['created_at'].dt.month == today.month])
            st.metric("Wapya Mwezi Huu", new_this_month)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'region' in df.columns:
            region_counts = df['region'].value_counts().head(10).reset_index()
            region_counts.columns = ['Mkoa', 'Wakulima']
            fig = px.bar(region_counts, x='Mkoa', y='Wakulima',
                        color='Wakulima', color_continuous_scale=['#a8e063', '#56ab2f'],
                        title="Wakulima kwa Mkoa")
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if 'created_at' in df.columns:
            monthly = df.groupby(df['created_at'].dt.to_period('M')).size().reset_index()
            monthly.columns = ['Mwezi', 'Idadi']
            monthly['Mwezi'] = monthly['Mwezi'].astype(str)
            
            fig2 = go.Figure(go.Scatter(
                x=monthly['Mwezi'], y=monthly['Idadi'],
                fill='tozeroy', fillcolor='rgba(249,202,36,0.2)',
                line=dict(color='#f9ca24', width=2),
                marker=dict(color='#f9ca24', size=8),
            ))
            fig2.update_layout(
                title="📈 Usajili kwa Mwezi",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    display_cols = ['username', 'full_name', 'email', 'phone', 'region', 'created_at']
    available = [c for c in display_cols if c in df.columns]
    st.dataframe(
        df[available].rename(columns={
            'username': 'Jina la Mtumiaji', 'full_name': 'Jina Kamili',
            'email': 'Barua Pepe', 'phone': 'Simu', 'region': 'Mkoa', 'created_at': 'Alijisajili'
        }),
        use_container_width=True, hide_index=True,
    )

def show_all_crops():
    st.markdown("### 🌾 Mazao Yote ya Mfumo")
    crops = get_all_crops()
    
    if not crops:
        st.info("Hakuna mazao yaliyowekwa bado.")
        return
    
    df = pd.DataFrame([dict(c) for c in crops])
    
    col1, col2 = st.columns(2)
    with col1:
        crop_counts = df['crop_name'].value_counts().reset_index()
        crop_counts.columns = ['Zao', 'Idadi']
        fig = px.bar(crop_counts, x='Zao', y='Idadi',
                    color='Idadi', color_continuous_scale=['#a8e063', '#56ab2f'],
                    title="🌾 Mazao Yanayolimwa Zaidi")
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        area_by_crop = df.groupby('crop_name')['area_hectares'].sum().reset_index()
        fig2 = px.pie(area_by_crop, values='area_hectares', names='crop_name',
                     title="📐 Eneo Jumla kwa Zao (Hekta)",
                     color_discrete_sequence=px.colors.qualitative.Pastel, hole=0.35)
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#a8d5a2'),
            title_font=dict(color='#f9ca24'), legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    display_cols = ['username', 'crop_name', 'area_hectares', 'planting_date', 'season', 'status']
    available = [c for c in display_cols if c in df.columns]
    st.dataframe(
        df[available].rename(columns={
            'username': 'Mkulima', 'crop_name': 'Zao', 'area_hectares': 'Hekta',
            'planting_date': 'Kupanda', 'season': 'Msimu', 'status': 'Hali',
        }),
        use_container_width=True, hide_index=True,
    )

def show_all_predictions():
    st.markdown("### 🔮 Utabiri Wote wa Mfumo")
    predictions = get_all_predictions()
    
    if not predictions:
        st.info("Hakuna utabiri uliofanywa bado.")
        return
    
    df = pd.DataFrame([dict(p) for p in predictions])
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.box(df, x='crop_name', y='predicted_profit',
                    color='crop_name', title="📊 Usambazaji wa Faida kwa Zao",
                    color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig2 = px.scatter(df, x='area_hectares', y='predicted_yield',
                         color='crop_name', size='predicted_revenue',
                         title="📐 Eneo vs Mavuno",
                         color_discrete_sequence=px.colors.qualitative.Bold)
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Heatmap: crop vs risk
    col3, col4 = st.columns(2)
    with col3:
        pivot = df.groupby(['crop_name'])['risk_score'].mean().sort_values(ascending=False).reset_index()
        fig3 = px.bar(pivot, x='crop_name', y='risk_score',
                     color='risk_score', 
                     color_continuous_scale=['#56ab2f', '#f9ca24', '#eb4d4b'],
                     title="⚠️ Wastani wa Hatari kwa Zao (%)")
        fig3.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    with col4:
        user_activity = df.groupby('username').size().sort_values(ascending=False).head(10).reset_index()
        user_activity.columns = ['Mkulima', 'Utabiri']
        fig4 = px.bar(user_activity, x='Mkulima', y='Utabiri',
                     color='Utabiri', color_continuous_scale=['#a8e063', '#56ab2f'],
                     title="👥 Wakulima Wanaotumia Zaidi")
        fig4.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig4, use_container_width=True)
    
    display_cols = ['username', 'crop_name', 'area_hectares', 'predicted_yield', 
                   'predicted_profit', 'risk_level', 'risk_score', 'created_at']
    available = [c for c in display_cols if c in df.columns]
    st.dataframe(
        df[available].rename(columns={
            'username': 'Mkulima', 'crop_name': 'Zao', 'area_hectares': 'Hekta',
            'predicted_yield': 'Mavuno (t)', 'predicted_profit': 'Faida (TZS)',
            'risk_level': 'Hatari', 'risk_score': 'Alama', 'created_at': 'Tarehe',
        }),
        use_container_width=True, hide_index=True,
    )

def show_market_management():
    st.markdown("### 💰 Usimamizi wa Bei za Soko")
    
    with st.expander("➕ Ongeza Bei Mpya", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            crops = ["Mahindi", "Mpunga", "Mtama", "Viazi", "Ndizi", "Kahawa", 
                    "Pamba", "Alizeti", "Mihogo", "Maharagwe"]
            crop = st.selectbox("Zao", crops, key="mkt_crop")
            price = st.number_input("Bei kwa Kilo (TZS)", min_value=50, max_value=50000, value=500, key="mkt_price")
        with col2:
            regions = ["Arusha", "Dar es Salaam", "Dodoma", "Iringa", "Morogoro", 
                      "Mbeya", "Mwanza", "Kilimanjaro", "Tanga", "Kagera"]
            region = st.selectbox("Mkoa", regions, key="mkt_region")
            date = st.date_input("Tarehe", datetime.today(), key="mkt_date")
        
        if st.button("💾 Hifadhi Bei", use_container_width=True):
            add_market_price(crop, price, region, str(date), st.session_state.user_id)
            st.success("✅ Bei imeongezwa!")
            st.rerun()
    
    prices = get_market_prices()
    if prices:
        df = pd.DataFrame([dict(p) for p in prices])
        
        col1, col2 = st.columns(2)
        with col1:
            avg_prices = df.groupby('crop_name')['price_per_kg'].mean().sort_values(ascending=False).reset_index()
            fig = px.bar(avg_prices, x='crop_name', y='price_per_kg',
                        color='price_per_kg', color_continuous_scale=['#f9ca24', '#56ab2f'],
                        title="💰 Bei ya Wastani kwa Zao (TZS/Kg)")
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig2 = px.box(df, x='crop_name', y='price_per_kg',
                         color='crop_name', title="📊 Tofauti ya Bei kwa Mkoa",
                         color_discrete_sequence=px.colors.qualitative.Set2)
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                showlegend=False,
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        st.dataframe(
            df[['crop_name', 'price_per_kg', 'region', 'date_recorded']].rename(columns={
                'crop_name': 'Zao', 'price_per_kg': 'Bei/Kg', 'region': 'Mkoa', 'date_recorded': 'Tarehe'
            }),
            use_container_width=True, hide_index=True,
        )

def show_weather_data():
    st.markdown("### 🌡️ Takwimu za Hali ya Hewa")
    records = get_weather_records()
    
    if not records:
        st.info("Hakuna takwimu za hali ya hewa.")
        return
    
    df = pd.DataFrame([dict(r) for r in records])
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(df, x='region', y='rainfall_mm',
                    color='season', title="🌧️ Mvua kwa Mkoa (mm)",
                    color_discrete_sequence=['#56ab2f', '#a8e063', '#f9ca24'])
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name='Joto (°C)', x=df['region'], y=df['temperature_c'],
                             marker_color='#f0932b'))
        fig2.add_trace(go.Bar(name='Unyevu (%)', x=df['region'], y=df['humidity_percent'],
                             marker_color='#686de0'))
        fig2.update_layout(
            title="🌡️ Joto na Unyevu kwa Mkoa",
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            barmode='group', legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig2, use_container_width=True)

def show_settings():
    st.markdown("### ⚙️ Mipangilio ya Mfumo")
    
    st.markdown("""
    <div style='background: rgba(249,202,36,0.1); border: 1px solid rgba(249,202,36,0.3); 
    border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem;'>
        <h4 style='color:#f9ca24;'>ℹ️ Taarifa za Mfumo</h4>
        <p style='color:#a8d5a2;'>Mfumo wa Mkulima v1.0.0<br>
        Mtengenezaji: Kilimo Digital Tanzania<br>
        Toleo: 2024<br>
        Lugha: Kiswahili / English</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 👤 Ongeza Msimamizi Mpya")
        new_admin_user = st.text_input("Jina la Mtumiaji", key="new_admin_u")
        new_admin_pass = st.text_input("Nywila", type="password", key="new_admin_p")
        new_admin_name = st.text_input("Jina Kamili", key="new_admin_n")
        
        if st.button("➕ Ongeza Admin", use_container_width=True):
            if new_admin_user and new_admin_pass:
                from database import hash_password
                conn = get_connection()
                try:
                    conn.execute("""
                    INSERT INTO users (username, password, full_name, role)
                    VALUES (?, ?, ?, 'admin')
                    """, (new_admin_user, hash_password(new_admin_pass), new_admin_name))
                    conn.commit()
                    st.success(f"✅ Admin '{new_admin_user}' ameongezwa!")
                except Exception as e:
                    st.error(f"❌ Hitilafu: {e}")
                finally:
                    conn.close()
    
    with col2:
        st.markdown("#### 📊 Takwimu za Database")
        users = get_all_users()
        crops = get_all_crops()
        predictions = get_all_predictions()
        prices = get_market_prices()
        
        stats_data = {
            'Jedwali': ['Wakulima', 'Mazao', 'Utabiri', 'Bei za Soko'],
            'Rekodi': [len(users), len(crops), len(predictions), len(prices)]
        }
        fig = px.bar(pd.DataFrame(stats_data), x='Jedwali', y='Rekodi',
                    color='Rekodi', color_continuous_scale=['#a8e063', '#56ab2f'],
                    title="📊 Idadi ya Rekodi kwa Jedwali")
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#f9ca24'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True)

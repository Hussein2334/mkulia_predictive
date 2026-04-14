import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
from prediction_engine import predict_crop, compare_crops, get_crop_list, SOIL_SCORES, IRRIGATION_SCORES, FERTILIZER_SCORES, SEASON_SCORES
from database import save_prediction, save_crop, get_user_crops, get_user_predictions, get_market_prices

REGIONS = ["Arusha", "Dar es Salaam", "Dodoma", "Geita", "Iringa", "Kagera",
           "Katavi", "Kigoma", "Kilimanjaro", "Lindi", "Manyara", "Mara",
           "Mbeya", "Morogoro", "Mtwara", "Mwanza", "Njombe", "Pwani",
           "Rukwa", "Ruvuma", "Shinyanga", "Simiyu", "Singida", "Tabora", "Tanga"]

def farmer_dashboard():
    user_id = st.session_state.user_id
    full_name = getattr(st.session_state, 'full_name', st.session_state.username)
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, rgba(86,171,47,0.15), rgba(168,224,99,0.05));
    border: 1px solid rgba(125,218,88,0.3); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem;'>
        <h2 style='color:#7dda58; margin:0;'>🌱 Dashibodi ya Mkulima</h2>
        <p style='color:#a8d5a2; margin:0;'>Karibu, {full_name}! Usimamizi wako wa kilimo uko hapa.</p>
    </div>
    """, unsafe_allow_html=True)

    tabs = st.tabs(["🏠 Muhtasari", "🔮 Utabiri wa Mazao", "📊 Linganisha Mazao", 
                    "🌾 Mazao Yangu", "💰 Bei za Soko", "📈 Takwimu zangu"])
    
    with tabs[0]:
        show_farmer_overview(user_id)
    
    with tabs[1]:
        show_prediction_tab(user_id)
    
    with tabs[2]:
        show_comparison_tab()
    
    with tabs[3]:
        show_my_crops(user_id)
    
    with tabs[4]:
        show_market_prices()
    
    with tabs[5]:
        show_my_stats(user_id)

def show_farmer_overview(user_id):
    crops = get_user_crops(user_id)
    predictions = get_user_predictions(user_id)
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = [
        ("🌾 Mazao", len(crops), "Yaliyoingizwa"),
        ("🔮 Utabiri", len(predictions), "Uliofanywa"),
        ("💵 Faida Inayotarajiwa", f"TZS {sum(p['predicted_profit'] for p in predictions):,.0f}" if predictions else "TZS 0", "Jumla"),
        ("📊 Hatari ya Wastani", f"{sum(p['risk_score'] for p in predictions)/len(predictions):.1f}%" if predictions else "0%", "Risk Score"),
    ]
    
    for col, (label, value, sub) in zip([col1, col2, col3, col4], metrics):
        with col:
            st.markdown(f"""
            <div style='background: rgba(125,218,88,0.1); border: 1px solid rgba(125,218,88,0.25); 
            border-radius: 12px; padding: 1rem; text-align: center;'>
                <div style='font-size: 1.8rem; font-weight: 700; color: #7dda58;'>{value}</div>
                <div style='color: #a8d5a2; font-size: 0.85rem;'>{label}</div>
                <div style='color: #6b9e6b; font-size: 0.75rem;'>{sub}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    if predictions:
        col1, col2 = st.columns(2)
        
        with col1:
            # Recent predictions chart
            df = pd.DataFrame([dict(p) for p in predictions[-10:]])
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=df['crop_name'], y=df['predicted_profit']/1000000,
                marker=dict(color='rgba(125,218,88,0.7)', line=dict(color='#7dda58', width=1)),
                text=[f"TZS {v/1000:.0f}K" for v in df['predicted_profit']],
                textposition='outside',
            ))
            fig.update_layout(
                title="💰 Faida Iliyotabiriwa (Milioni TZS)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'),
                title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)', title="Milioni TZS"),
                height=320,
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Risk distribution pie
            risk_counts = {}
            for p in predictions:
                r = p['risk_level'].split('(')[0].strip().split(' ')[-1].strip()
                risk_counts[r] = risk_counts.get(r, 0) + 1
            
            fig2 = go.Figure(go.Pie(
                labels=list(risk_counts.keys()),
                values=list(risk_counts.values()),
                hole=0.5,
                marker=dict(colors=['#56ab2f', '#f9ca24', '#f0932b', '#eb4d4b']),
            ))
            fig2.update_layout(
                title="🎯 Mgawanyo wa Hatari",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'),
                title_font=dict(color='#7dda58'),
                height=320,
                legend=dict(font=dict(color='#a8d5a2')),
            )
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.markdown("""
        <div style='text-align:center; padding: 3rem; color: #a8d5a2;'>
            <div style='font-size:4rem;'>🌱</div>
            <h3 style='color:#7dda58;'>Karibu Mkulima!</h3>
            <p>Anza kwa kufanya utabiri wa zao lako la kwanza kwenye kichupo cha "Utabiri wa Mazao"</p>
        </div>
        """, unsafe_allow_html=True)

def show_prediction_tab(user_id):
    st.markdown("### 🔮 Utabiri wa Mavuno na Faida")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### ⚙️ Ingiza Taarifa za Zao")
        
        crop_name = st.selectbox("🌾 Chagua Zao", get_crop_list())
        area_ha = st.number_input("📐 Eneo (Hekta)", min_value=0.1, max_value=500.0, value=1.0, step=0.5)
        region = st.selectbox("📍 Mkoa", REGIONS)
        season = st.selectbox("🌦️ Msimu", list(SEASON_SCORES.keys()))
        soil_type = st.selectbox("🪨 Aina ya Udongo", list(SOIL_SCORES.keys()))
        irrigation = st.selectbox("💧 Umwagiliaji", list(IRRIGATION_SCORES.keys()))
        fertilizer = st.selectbox("🌿 Mbolea", list(FERTILIZER_SCORES.keys()))
        
        planting_date = st.date_input("📅 Tarehe ya Kupanda", datetime.today())
        
        predict_btn = st.button("🚀 Fanya Utabiri", use_container_width=True)
    
    with col2:
        if predict_btn:
            with st.spinner("🤖 Inakokotoa utabiri..."):
                result = predict_crop(crop_name, area_ha, soil_type, irrigation, fertilizer, season, region)
            
            if result:
                st.session_state.last_prediction = result
                
                # Save to DB
                data = result.copy()
                data['crop_id'] = None
                save_prediction(user_id, data)
                
                st.success("✅ Utabiri umekamilika!")
                
                # Results display
                st.markdown(f"""
                <div style='background: rgba(125,218,88,0.08); border: 2px solid rgba(125,218,88,0.4); 
                border-radius: 16px; padding: 1.5rem;'>
                    <h3 style='color:#7dda58; margin:0 0 1rem 0;'>📊 Matokeo ya Utabiri - {crop_name}</h3>
                    <div style='display:grid; grid-template-columns:1fr 1fr; gap:0.8rem;'>
                        <div style='background:rgba(255,255,255,0.05); border-radius:10px; padding:0.8rem;'>
                            <div style='color:#6b9e6b; font-size:0.8rem;'>🌾 Mavuno Yanayotarajiwa</div>
                            <div style='color:#7dda58; font-size:1.4rem; font-weight:700;'>{result['predicted_yield']:.2f} t</div>
                        </div>
                        <div style='background:rgba(255,255,255,0.05); border-radius:10px; padding:0.8rem;'>
                            <div style='color:#6b9e6b; font-size:0.8rem;'>💵 Mapato Yanayotarajiwa</div>
                            <div style='color:#7dda58; font-size:1.4rem; font-weight:700;'>TZS {result['predicted_revenue']:,.0f}</div>
                        </div>
                        <div style='background:rgba(255,255,255,0.05); border-radius:10px; padding:0.8rem;'>
                            <div style='color:#6b9e6b; font-size:0.8rem;'>💸 Gharama Zinazotarajiwa</div>
                            <div style='color:#f9ca24; font-size:1.4rem; font-weight:700;'>TZS {result['predicted_cost']:,.0f}</div>
                        </div>
                        <div style='background:rgba(255,255,255,0.05); border-radius:10px; padding:0.8rem;'>
                            <div style='color:#6b9e6b; font-size:0.8rem;'>📈 Faida/Hasara</div>
                            <div style='color:{"#56ab2f" if result["predicted_profit"] > 0 else "#eb4d4b"}; font-size:1.4rem; font-weight:700;'>
                                TZS {result["predicted_profit"]:,.0f}
                            </div>
                        </div>
                    </div>
                    <div style='margin-top:1rem; padding:0.8rem; background:rgba(255,255,255,0.05); border-radius:10px;'>
                        <span style='color:#6b9e6b;'>⚠️ Kiwango cha Hatari: </span>
                        <span style='color:#fff; font-weight:700;'>{result['risk_level']}</span>
                        <span style='color:#6b9e6b; margin-left:1rem;'>ROI: </span>
                        <span style='color:#7dda58; font-weight:700;'>{result['roi_percent']:.1f}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("**💡 Mapendekezo:**")
                for rec in result['recommendation'].split(' | '):
                    st.markdown(f"→ {rec}")
    
    # Charts for last prediction
    if 'last_prediction' in st.session_state:
        result = st.session_state.last_prediction
        st.markdown("---")
        st.markdown("### 📊 Grafu za Uchambuzi")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Scores radar chart
            categories = ['Udongo', 'Maji', 'Mbolea', 'Hali ya Hewa', 'Soko']
            values = [result['soil_score'], 
                     result.get('irrigation_score', 75),
                     result.get('fertilizer_score', 75),
                     result['weather_score'],
                     result['market_score']]
            
            fig = go.Figure(go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor='rgba(125,218,88,0.2)',
                line=dict(color='#7dda58', width=2),
                marker=dict(color='#7dda58'),
            ))
            fig.update_layout(
                polar=dict(
                    bgcolor='rgba(0,0,0,0)',
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor='rgba(125,218,88,0.2)', color='#6b9e6b'),
                    angularaxis=dict(gridcolor='rgba(125,218,88,0.2)', color='#a8d5a2'),
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'),
                title=dict(text="🎯 Alama za Sababu", font=dict(color='#7dda58')),
                height=300,
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Financial breakdown
            labels = ['Gharama', 'Faida']
            values_fin = [result['predicted_cost'], max(result['predicted_profit'], 0)]
            colors = ['#f0932b', '#56ab2f']
            
            fig2 = go.Figure(go.Pie(
                labels=labels, values=values_fin,
                marker=dict(colors=colors), hole=0.4,
                textfont=dict(color='white'),
            ))
            fig2.update_layout(
                title=dict(text="💰 Mgawanyo wa Fedha", font=dict(color='#7dda58')),
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'),
                height=300,
                legend=dict(font=dict(color='#a8d5a2')),
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        with col3:
            # Risk gauge
            fig3 = go.Figure(go.Indicator(
                mode="gauge+number",
                value=result['risk_score'],
                title={'text': "⚠️ Kiwango cha Hatari (%)", 'font': {'color': '#7dda58'}},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': '#a8d5a2'},
                    'bar': {'color': '#7dda58'},
                    'bgcolor': 'rgba(0,0,0,0)',
                    'steps': [
                        {'range': [0, 30], 'color': 'rgba(86,171,47,0.3)'},
                        {'range': [30, 50], 'color': 'rgba(249,202,36,0.3)'},
                        {'range': [50, 70], 'color': 'rgba(240,147,43,0.3)'},
                        {'range': [70, 100], 'color': 'rgba(235,77,75,0.3)'},
                    ],
                    'threshold': {'line': {'color': 'white', 'width': 3}, 'thickness': 0.75, 'value': result['risk_score']},
                },
                number={'font': {'color': '#7dda58'}},
            ))
            fig3.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'),
                height=300,
            )
            st.plotly_chart(fig3, use_container_width=True)

def show_comparison_tab():
    st.markdown("### 📊 Linganisha Mazao Yote")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        area_ha = st.number_input("📐 Eneo (Hekta)", min_value=0.1, max_value=100.0, value=1.0, step=0.5, key="cmp_area")
        region = st.selectbox("📍 Mkoa", REGIONS, key="cmp_region")
    with col2:
        soil_type = st.selectbox("🪨 Udongo", list(SOIL_SCORES.keys()), key="cmp_soil")
        irrigation = st.selectbox("💧 Umwagiliaji", list(IRRIGATION_SCORES.keys()), key="cmp_irr")
    with col3:
        fertilizer = st.selectbox("🌿 Mbolea", list(FERTILIZER_SCORES.keys()), key="cmp_fert")
        season = st.selectbox("🌦️ Msimu", list(SEASON_SCORES.keys()), key="cmp_season")
    
    if st.button("🔄 Linganisha Mazao Yote", use_container_width=True):
        with st.spinner("⏳ Inakokotoa..."):
            results = compare_crops(area_ha, soil_type, irrigation, fertilizer, season, region)
        
        df = pd.DataFrame(results)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                df, x='crop_name', y='predicted_profit',
                color='predicted_profit',
                color_continuous_scale=['#eb4d4b', '#f9ca24', '#56ab2f'],
                title="💰 Faida Kwa Kila Zao (TZS)",
                labels={'crop_name': 'Zao', 'predicted_profit': 'Faida (TZS)'},
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                coloraxis_showscale=False, height=380,
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig2 = px.scatter(
                df, x='risk_score', y='predicted_profit',
                size='predicted_yield', color='crop_name',
                hover_data=['predicted_revenue', 'predicted_cost'],
                title="🎯 Hatari vs Faida",
                labels={'risk_score': 'Hatari (%)', 'predicted_profit': 'Faida (TZS)', 'crop_name': 'Zao'},
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                height=380,
                legend=dict(font=dict(color='#a8d5a2')),
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        col3, col4 = st.columns(2)
        
        with col3:
            fig3 = px.bar(
                df.sort_values('roi_percent', ascending=True).tail(10),
                x='roi_percent', y='crop_name',
                orientation='h',
                color='roi_percent',
                color_continuous_scale=['#f9ca24', '#56ab2f'],
                title="📈 ROI (%) kwa Kila Zao",
            )
            fig3.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', title="ROI (%)"),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                coloraxis_showscale=False, height=380,
            )
            st.plotly_chart(fig3, use_container_width=True)
        
        with col4:
            fig4 = px.treemap(
                df, path=['crop_name'], values='predicted_yield',
                color='predicted_profit',
                color_continuous_scale=['#eb4d4b', '#f9ca24', '#56ab2f'],
                title="🌾 Mavuno Yanayotarajiwa (Tone)",
            )
            fig4.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'), title_font=dict(color='#7dda58'),
                height=380,
            )
            st.plotly_chart(fig4, use_container_width=True)
        
        # Top recommendations
        st.markdown("### 🏆 Mazao Bora Zaidi")
        for i, row in df[:3].iterrows():
            emoji = ["🥇", "🥈", "🥉"][df.index.get_loc(i)]
            col_a, col_b, col_c, col_d = st.columns(4)
            with col_a:
                st.markdown(f"**{emoji} {row['crop_name']}**")
            with col_b:
                st.markdown(f"💰 TZS {row['predicted_profit']:,.0f}")
            with col_c:
                st.markdown(f"📈 ROI: {row['roi_percent']:.1f}%")
            with col_d:
                st.markdown(f"⚠️ {row['risk_level']}")

def show_my_crops(user_id):
    st.markdown("### 🌾 Mazao Yangu")
    
    with st.expander("➕ Ongeza Zao Jipya", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            crop_name = st.selectbox("Zao", get_crop_list(), key="new_crop")
            area_ha = st.number_input("Eneo (Hekta)", min_value=0.1, value=1.0, key="new_area")
            planting_date = st.date_input("Tarehe ya Kupanda", key="new_plant")
            expected_harvest = st.date_input("Tarehe ya Kuvuna (Inayotarajiwa)", 
                                             value=datetime.today() + timedelta(days=120), key="new_harvest")
        with col2:
            soil_type = st.selectbox("Aina ya Udongo", list(SOIL_SCORES.keys()), key="new_soil")
            irrigation = st.selectbox("Umwagiliaji", list(IRRIGATION_SCORES.keys()), key="new_irr")
            fertilizer = st.selectbox("Mbolea", list(FERTILIZER_SCORES.keys()), key="new_fert")
            season = st.selectbox("Msimu", list(SEASON_SCORES.keys()), key="new_season")
        
        if st.button("💾 Hifadhi Zao", use_container_width=True):
            data = {
                'crop_name': crop_name, 'area_hectares': area_ha,
                'planting_date': str(planting_date), 'expected_harvest': str(expected_harvest),
                'soil_type': soil_type, 'irrigation': irrigation,
                'fertilizer': fertilizer, 'season': season,
            }
            save_crop(user_id, data)
            st.success("✅ Zao limeongezwa!")
            st.rerun()
    
    crops = get_user_crops(user_id)
    if crops:
        df = pd.DataFrame([dict(c) for c in crops])
        
        fig = px.bar(df, x='crop_name', y='area_hectares', color='season',
                    title="📊 Mazao Yangu kwa Eneo",
                    labels={'crop_name': 'Zao', 'area_hectares': 'Hekta', 'season': 'Msimu'},
                    color_discrete_sequence=['#56ab2f', '#a8e063', '#f9ca24', '#f0932b'])
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(
            df[['crop_name', 'area_hectares', 'planting_date', 'expected_harvest', 'season', 'status']].rename(columns={
                'crop_name': 'Zao', 'area_hectares': 'Hekta', 'planting_date': 'Kupanda',
                'expected_harvest': 'Kuvuna', 'season': 'Msimu', 'status': 'Hali'
            }),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("🌱 Bado hujaweka zao lolote. Ongeza zao lako la kwanza!")

def show_market_prices():
    st.markdown("### 💰 Bei za Soko")
    
    prices = get_market_prices()
    if prices:
        df = pd.DataFrame([dict(p) for p in prices])
        
        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(
                df.sort_values('price_per_kg', ascending=False),
                x='crop_name', y='price_per_kg',
                color='price_per_kg',
                color_continuous_scale=['#f9ca24', '#56ab2f', '#7dda58'],
                title="📊 Bei kwa Kilo (TZS)",
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig2 = px.scatter(
                df, x='crop_name', y='price_per_kg', color='region',
                size='price_per_kg', title="🗺️ Bei kwa Mkoa",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
                xaxis=dict(gridcolor='rgba(125,218,88,0.1)', tickangle=45),
                yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
                legend=dict(font=dict(color='#a8d5a2')),
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        st.dataframe(
            df[['crop_name', 'price_per_kg', 'region', 'date_recorded']].rename(columns={
                'crop_name': 'Zao', 'price_per_kg': 'Bei/Kg (TZS)', 'region': 'Mkoa', 'date_recorded': 'Tarehe'
            }),
            use_container_width=True, hide_index=True,
        )

def show_my_stats(user_id):
    st.markdown("### 📈 Takwimu Zangu")
    predictions = get_user_predictions(user_id)
    
    if not predictions:
        st.info("Bado huna takwimu. Fanya utabiri wa mazao kwanza!")
        return
    
    df = pd.DataFrame([dict(p) for p in predictions])
    df['created_at'] = pd.to_datetime(df['created_at'])
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(
            df.sort_values('created_at'), x='created_at', y='predicted_profit',
            color='crop_name', title="📈 Mwenendo wa Faida Iliyotabiriwa",
            markers=True, color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        crop_summary = df.groupby('crop_name').agg({
            'predicted_profit': 'mean', 'risk_score': 'mean', 'predicted_yield': 'mean'
        }).reset_index()
        
        fig2 = px.scatter(
            crop_summary, x='risk_score', y='predicted_profit',
            size='predicted_yield', color='crop_name',
            title="🎯 Muhtasari wa Mazao Yangu",
            labels={'risk_score': 'Hatari (%)', 'predicted_profit': 'Faida ya Wastani'},
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#a8d5a2'), title_font=dict(color='#7dda58'),
            xaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            yaxis=dict(gridcolor='rgba(125,218,88,0.1)'),
            legend=dict(font=dict(color='#a8d5a2')),
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Summary metrics histogram
    fig3 = make_subplots(rows=1, cols=3, 
                          subplot_titles=("Faida (TZS)", "Mavuno (Tone)", "Hatari (%)"))
    
    fig3.add_trace(go.Histogram(x=df['predicted_profit'], marker_color='#56ab2f', name='Faida'), row=1, col=1)
    fig3.add_trace(go.Histogram(x=df['predicted_yield'], marker_color='#a8e063', name='Mavuno'), row=1, col=2)
    fig3.add_trace(go.Histogram(x=df['risk_score'], marker_color='#f0932b', name='Hatari'), row=1, col=3)
    
    fig3.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#a8d5a2'), title_text="📊 Mgawanyo wa Matokeo Yako",
        title_font=dict(color='#7dda58'), showlegend=False, height=300,
    )
    fig3.update_xaxes(gridcolor='rgba(125,218,88,0.1)')
    fig3.update_yaxes(gridcolor='rgba(125,218,88,0.1)')
    st.plotly_chart(fig3, use_container_width=True)

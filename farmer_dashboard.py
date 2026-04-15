import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
from prediction_engine import predict_crop, compare_crops, get_crop_list, SOIL_SCORES, IRRIGATION_SCORES, FERTILIZER_SCORES, SEASON_SCORES
from database import (
    save_prediction, save_crop, get_user_crops, get_user_predictions, 
    get_market_prices, update_crop, delete_crop, delete_prediction,
    update_user, get_user_by_id
)

REGIONS = ["Arusha", "Dar es Salaam", "Dodoma", "Geita", "Iringa", "Kagera",
           "Katavi", "Kigoma", "Kilimanjaro", "Lindi", "Manyara", "Mara",
           "Mbeya", "Morogoro", "Mtwara", "Mwanza", "Njombe", "Pwani",
           "Rukwa", "Ruvuma", "Shinyanga", "Simiyu", "Singida", "Tabora", "Tanga"]

def paginate_data(data, page, items_per_page=10):
    start_idx = (page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    return data[start_idx:end_idx], len(data)

def pagination_controls(total_items, items_per_page, current_page, key_prefix=""):
    total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)
    
    if total_pages <= 1:
        return current_page
    
    st.markdown('<div class="pagination-container">', unsafe_allow_html=True)
    
    cols = st.columns(min(total_pages + 2, 7))
    col_idx = 0
    
    with cols[col_idx]:
        if st.button("◀", key=f"{key_prefix}_prev"):
            return max(1, current_page - 1)
    col_idx += 1
    
    start_page = max(1, current_page - 2)
    end_page = min(total_pages, current_page + 2)
    
    for page_num in range(start_page, end_page + 1):
        with cols[col_idx]:
            if page_num == current_page:
                st.markdown(f'<div class="pagination-btn pagination-active">{page_num}</div>', unsafe_allow_html=True)
            else:
                if st.button(str(page_num), key=f"{key_prefix}_page_{page_num}"):
                    return page_num
        col_idx += 1
    
    if col_idx < len(cols):
        with cols[col_idx]:
            if st.button("▶", key=f"{key_prefix}_next"):
                return min(total_pages, current_page + 1)
    
    st.markdown('</div>', unsafe_allow_html=True)
    return current_page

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

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    menu_options = [
        ("🏠", "Muhtasari", "overview"),
        ("🔮", "Utabiri", "predict"),
        ("📊", "Linganisha", "compare"),
        ("🌾", "Mazao Yangu", "crops"),
        ("💰", "Bei za Soko", "market"),
        ("📈", "Takwimu", "stats"),
    ]
    
    current_tab = st.session_state.get('farmer_tab', 'overview')
    
    for idx, (icon, label, key) in enumerate(menu_options):
        with eval(f"col{idx+1}"):
            if st.button(f"{icon} {label}", use_container_width=True, key=f"farmer_menu_{key}"):
                current_tab = key
                st.session_state.farmer_tab = key
                st.rerun()
    
    st.markdown("---")
    
    if current_tab == "overview":
        show_farmer_overview(user_id)
    elif current_tab == "predict":
        show_prediction_tab(user_id)
    elif current_tab == "compare":
        show_comparison_tab()
    elif current_tab == "crops":
        show_my_crops(user_id)
    elif current_tab == "market":
        show_market_prices()
    elif current_tab == "stats":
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
            predictions_list = [dict(p) for p in predictions[-10:]]
            df = pd.DataFrame(predictions_list)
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
            risk_counts = {}
            for p in predictions:
                risk_text = p['risk_level']
                if '(' in risk_text:
                    r = risk_text.split('(')[0].strip().split(' ')[-1].strip()
                else:
                    r = risk_text.split(' ')[-1].strip() if ' ' in risk_text else risk_text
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
                
                data = result.copy()
                data['crop_id'] = None
                save_prediction(user_id, data)
                
                st.success("✅ Utabiri umekamilika!")
                
                profit_color = "#56ab2f" if result["predicted_profit"] > 0 else "#eb4d4b"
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
                            <div style='color:{profit_color}; font-size:1.4rem; font-weight:700;'>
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
        
        st.markdown("### 🏆 Mazao Bora Zaidi")
        for i, row in df.head(3).iterrows():
            emoji = ["🥇", "🥈", "🥉"][list(df.head(3).index).index(i)]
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
        crops_list = [dict(crop) for crop in crops]
        
        if 'edit_crop_id' in st.session_state:
            crop_to_edit = next((c for c in crops_list if c['id'] == st.session_state.edit_crop_id), None)
            if crop_to_edit:
                with st.expander("✏️ Hariri Zao", expanded=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_crop_name = st.selectbox("Zao", get_crop_list(), 
                                                      index=get_crop_list().index(crop_to_edit['crop_name']) if crop_to_edit['crop_name'] in get_crop_list() else 0)
                        edit_area = st.number_input("Eneo (Hekta)", value=float(crop_to_edit['area_hectares']))
                        edit_planting = st.date_input("Tarehe ya Kupanda", 
                                                      value=pd.to_datetime(crop_to_edit['planting_date']).date() if crop_to_edit.get('planting_date') else datetime.today())
                    with col2:
                        edit_soil = st.selectbox("Udongo", list(SOIL_SCORES.keys()), 
                                                 index=list(SOIL_SCORES.keys()).index(crop_to_edit['soil_type']) if crop_to_edit.get('soil_type') in SOIL_SCORES else 0)
                        edit_irrigation = st.selectbox("Umwagiliaji", list(IRRIGATION_SCORES.keys()), 
                                                       index=list(IRRIGATION_SCORES.keys()).index(crop_to_edit['irrigation']) if crop_to_edit.get('irrigation') in IRRIGATION_SCORES else 0)
                        edit_fertilizer = st.selectbox("Mbolea", list(FERTILIZER_SCORES.keys()), 
                                                       index=list(FERTILIZER_SCORES.keys()).index(crop_to_edit['fertilizer']) if crop_to_edit.get('fertilizer') in FERTILIZER_SCORES else 0)
                        edit_season = st.selectbox("Msimu", list(SEASON_SCORES.keys()), 
                                                   index=list(SEASON_SCORES.keys()).index(crop_to_edit['season']) if crop_to_edit.get('season') in SEASON_SCORES else 0)
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("💾 Hifadhi Mabadiliko"):
                            update_crop(crop_to_edit['id'], edit_crop_name, edit_area, str(edit_planting), 
                                       str(crop_to_edit.get('expected_harvest', '')), edit_soil, edit_irrigation, edit_fertilizer, edit_season)
                            st.success("✅ Zao limehaririwa!")
                            del st.session_state.edit_crop_id
                            st.rerun()
                    with col_b:
                        if st.button("❌ Ghairi"):
                            del st.session_state.edit_crop_id
                            st.rerun()
        
        page = st.session_state.get('crops_page', 1)
        items_per_page = 5
        
        paginated_crops, total = paginate_data(crops_list, page, items_per_page)
        
        for crop in paginated_crops:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 1, 1])
                with col1:
                    st.markdown(f"**🌾 {crop.get('crop_name', '-')}**")
                with col2:
                    st.markdown(f"📐 {crop.get('area_hectares', 0)} Hekta")
                with col3:
                    st.markdown(f"🌦️ {crop.get('season', '-')}")
                with col4:
                    if st.button("✏️", key=f"edit_crop_{crop['id']}"):
                        st.session_state.edit_crop_id = crop['id']
                        st.rerun()
                with col5:
                    if st.button("🗑️", key=f"delete_crop_{crop['id']}"):
                        if st.session_state.get(f'confirm_delete_crop_{crop["id"]}', False):
                            delete_crop(crop['id'])
                            st.success(f"✅ Zao {crop.get('crop_name', '')} limefutwa!")
                            st.rerun()
                        else:
                            st.session_state[f'confirm_delete_crop_{crop["id"]}'] = True
                            st.warning(f"Bonyeza tena kufuta {crop.get('crop_name', '')}")
                st.markdown("---")
        
        new_page = pagination_controls(total, items_per_page, page, "crops")
        if new_page != page:
            st.session_state.crops_page = new_page
            st.rerun()
        
        df_crops = pd.DataFrame(crops_list)
        if 'crop_name' in df_crops.columns and 'area_hectares' in df_crops.columns:
            fig = px.bar(df_crops, x='crop_name', y='area_hectares', color='season',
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
    else:
        st.info("🌱 Bado hujaweka zao lolote. Ongeza zao lako la kwanza!")

def show_market_prices():
    st.markdown("### 💰 Bei za Soko")
    
    prices = get_market_prices()
    if prices:
        prices_list = [dict(p) for p in prices]
        df = pd.DataFrame(prices_list)
        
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
        
        page = st.session_state.get('market_page', 1)
        items_per_page = 8
        
        paginated_prices, total = paginate_data(prices_list, page, items_per_page)
        st.dataframe(
            pd.DataFrame(paginated_prices)[['crop_name', 'price_per_kg', 'region', 'date_recorded']].rename(columns={
                'crop_name': 'Zao', 'price_per_kg': 'Bei/Kg (TZS)', 'region': 'Mkoa', 'date_recorded': 'Tarehe'
            }),
            use_container_width=True, hide_index=True,
        )
        
        new_page = pagination_controls(total, items_per_page, page, "market")
        if new_page != page:
            st.session_state.market_page = new_page
            st.rerun()

def show_my_stats(user_id):
    st.markdown("### 📈 Takwimu Zangu")
    predictions = get_user_predictions(user_id)
    
    if not predictions:
        st.info("Bado huna takwimu. Fanya utabiri wa mazao kwanza!")
        return
    
    predictions_list = [dict(p) for p in predictions]
    df = pd.DataFrame(predictions_list)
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
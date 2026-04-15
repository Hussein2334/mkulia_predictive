import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime
from database import (
    get_all_users, get_all_predictions, get_all_crops, 
    get_market_prices, get_weather_records, add_market_price, 
    get_connection, update_user, delete_user, update_market_price, 
    delete_market_price, delete_prediction
)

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
            predictions_list = [dict(p) for p in predictions]
            df_pred = pd.DataFrame(predictions_list)
            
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
            users_list = [dict(u) for u in users]
            df_users = pd.DataFrame(users_list)
            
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

def show_all_farmers():
    st.markdown("### 👥 Wakulima Wote Waliosajiliwa")
    
    users = get_all_users()
    if not users:
        st.info("Hakuna wakulima waliojisajili bado.")
        return
    
    users_list = [dict(u) for u in users]
    df = pd.DataFrame(users_list)
    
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
    
    if 'edit_user_id' in st.session_state:
        user_to_edit = next((u for u in users_list if u['id'] == st.session_state.edit_user_id), None)
        if user_to_edit:
            with st.expander("✏️ Hariri Mkulima", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    edit_full_name = st.text_input("Jina Kamili", value=user_to_edit.get('full_name', ''))
                    edit_email = st.text_input("Barua Pepe", value=user_to_edit.get('email', '') or "")
                with col2:
                    edit_phone = st.text_input("Simu", value=user_to_edit.get('phone', '') or "")
                    region_options = ["Arusha", "Dar es Salaam", "Dodoma", "Iringa", "Morogoro", 
                                     "Mbeya", "Mwanza", "Kilimanjaro", "Tanga", "Kagera"]
                    current_region = user_to_edit.get('region', 'Arusha')
                    region_index = region_options.index(current_region) if current_region in region_options else 0
                    edit_region = st.selectbox("Mkoa", region_options, index=region_index)
                
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("💾 Hifadhi Mabadiliko"):
                        update_user(user_to_edit['id'], edit_full_name, edit_email, edit_phone, edit_region)
                        st.success("✅ Taarifa za mkulima zimebadilishwa!")
                        del st.session_state.edit_user_id
                        st.rerun()
                with col_b:
                    if st.button("❌ Ghairi"):
                        del st.session_state.edit_user_id
                        st.rerun()
    
    page = st.session_state.get('farmers_page', 1)
    items_per_page = 10
    
    paginated_users, total = paginate_data(users_list, page, items_per_page)
    
    for user in paginated_users:
        with st.container():
            col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 2, 2, 1, 1])
            with col1:
                st.markdown(f"**{user.get('full_name', '-')}**")
            with col2:
                st.markdown(f"@{user.get('username', '-')}")
            with col3:
                st.markdown(f"📞 {user.get('phone', '-')}")
            with col4:
                st.markdown(f"📍 {user.get('region', '-')}")
            with col5:
                if st.button("✏️", key=f"edit_user_{user['id']}"):
                    st.session_state.edit_user_id = user['id']
                    st.rerun()
            with col6:
                if st.button("🗑️", key=f"delete_user_{user['id']}"):
                    if st.session_state.get(f'confirm_delete_user_{user["id"]}', False):
                        delete_user(user['id'])
                        st.success(f"✅ Mkulima {user.get('full_name', '')} amefutwa!")
                        st.rerun()
                    else:
                        st.session_state[f'confirm_delete_user_{user["id"]}'] = True
                        st.warning(f"Bonyeza tena kufuta {user.get('full_name', '')}")
            st.markdown("---")
    
    new_page = pagination_controls(total, items_per_page, page, "farmers")
    if new_page != page:
        st.session_state.farmers_page = new_page
        st.rerun()

def show_all_crops():
    st.markdown("### 🌾 Mazao Yote ya Mfumo")
    crops = get_all_crops()
    
    if not crops:
        st.info("Hakuna mazao yaliyowekwa bado.")
        return
    
    crops_list = [dict(c) for c in crops]
    df = pd.DataFrame(crops_list)
    
    col1, col2 = st.columns(2)
    with col1:
        if 'crop_name' in df.columns:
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
        if 'crop_name' in df.columns and 'area_hectares' in df.columns:
            area_by_crop = df.groupby('crop_name')['area_hectares'].sum().reset_index()
            fig2 = px.pie(area_by_crop, values='area_hectares', names='crop_name',
                         title="📐 Eneo Jumla kwa Zao (Hekta)",
                         color_discrete_sequence=px.colors.qualitative.Pastel, hole=0.35)
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#a8d5a2'),
                title_font=dict(color='#f9ca24'), legend=dict(font=dict(color='#a8d5a2')),
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    page = st.session_state.get('crops_admin_page', 1)
    items_per_page = 10
    
    paginated_crops, total = paginate_data(crops_list, page, items_per_page)
    
    display_cols = []
    if 'username' in df.columns:
        display_cols.append('username')
    if 'crop_name' in df.columns:
        display_cols.append('crop_name')
    if 'area_hectares' in df.columns:
        display_cols.append('area_hectares')
    if 'planting_date' in df.columns:
        display_cols.append('planting_date')
    if 'season' in df.columns:
        display_cols.append('season')
    if 'status' in df.columns:
        display_cols.append('status')
    
    if not display_cols:
        display_cols = list(df.columns)
    
    display_df = pd.DataFrame(paginated_crops)
    if display_cols:
        display_df = display_df[display_cols]
    
    rename_map = {
        'username': 'Mkulima',
        'crop_name': 'Zao',
        'area_hectares': 'Hekta',
        'planting_date': 'Kupanda',
        'season': 'Msimu',
        'status': 'Hali',
    }
    existing_rename = {k: v for k, v in rename_map.items() if k in display_df.columns}
    display_df = display_df.rename(columns=existing_rename)
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    new_page = pagination_controls(total, items_per_page, page, "crops_admin")
    if new_page != page:
        st.session_state.crops_admin_page = new_page
        st.rerun()

def show_all_predictions():
    st.markdown("### 🔮 Utabiri Wote wa Mfumo")
    predictions = get_all_predictions()
    
    if not predictions:
        st.info("Hakuna utabiri uliofanywa bado.")
        return
    
    predictions_list = [dict(p) for p in predictions]
    df = pd.DataFrame(predictions_list)
    
    col1, col2 = st.columns(2)
    with col1:
        if 'crop_name' in df.columns and 'predicted_profit' in df.columns:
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
        if 'area_hectares' in df.columns and 'predicted_yield' in df.columns and 'crop_name' in df.columns:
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
    
    page = st.session_state.get('predictions_page', 1)
    items_per_page = 10
    
    paginated_predictions, total = paginate_data(predictions_list, page, items_per_page)
    
    for pred in paginated_predictions:
        with st.container():
            col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 2, 2, 1, 1])
            with col1:
                st.markdown(f"**{pred.get('full_name', pred.get('username', '-'))}**")
            with col2:
                st.markdown(f"🌾 {pred.get('crop_name', '-')}")
            with col3:
                profit = pred.get('predicted_profit', 0)
                st.markdown(f"💰 TZS {profit:,.0f}" if profit else "💰 -")
            with col4:
                risk = pred.get('risk_score', 0)
                st.markdown(f"⚠️ {risk:.0f}%" if risk else "⚠️ -")
            with col5:
                if st.button("📊", key=f"view_pred_{pred['id']}"):
                    st.session_state.selected_prediction = pred['id']
            with col6:
                if st.button("🗑️", key=f"delete_pred_{pred['id']}"):
                    if st.session_state.get(f'confirm_delete_pred_{pred["id"]}', False):
                        delete_prediction(pred['id'])
                        st.success(f"✅ Utabiri umefutwa!")
                        st.rerun()
                    else:
                        st.session_state[f'confirm_delete_pred_{pred["id"]}'] = True
                        st.warning(f"Bonyeza tena kufuta")
            st.markdown("---")
    
    new_page = pagination_controls(total, items_per_page, page, "predictions")
    if new_page != page:
        st.session_state.predictions_page = new_page
        st.rerun()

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
        prices_list = [dict(p) for p in prices]
        df = pd.DataFrame(prices_list)
        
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
        
        if 'edit_price_id' in st.session_state:
            price_to_edit = next((p for p in prices_list if p['id'] == st.session_state.edit_price_id), None)
            if price_to_edit:
                with st.expander("✏️ Hariri Bei", expanded=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        crop_options = ["Mahindi", "Mpunga", "Mtama", "Viazi", "Ndizi", "Kahawa", "Pamba", "Alizeti", "Mihogo", "Maharagwe"]
                        edit_crop = st.selectbox("Zao", crop_options, 
                                                index=crop_options.index(price_to_edit['crop_name']))
                        edit_price = st.number_input("Bei kwa Kilo (TZS)", value=float(price_to_edit['price_per_kg']))
                    with col2:
                        region_options = ["Arusha", "Dar es Salaam", "Dodoma", "Iringa", "Morogoro", "Mbeya", "Mwanza", "Kilimanjaro", "Tanga", "Kagera"]
                        edit_region = st.selectbox("Mkoa", region_options,
                                                  index=region_options.index(price_to_edit['region']))
                        edit_date = st.date_input("Tarehe", value=pd.to_datetime(price_to_edit['date_recorded']).date())
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("💾 Hifadhi Mabadiliko"):
                            update_market_price(price_to_edit['id'], edit_crop, edit_price, edit_region, str(edit_date))
                            st.success("✅ Bei imebadilishwa!")
                            del st.session_state.edit_price_id
                            st.rerun()
                    with col_b:
                        if st.button("❌ Ghairi"):
                            del st.session_state.edit_price_id
                            st.rerun()
        
        page = st.session_state.get('market_admin_page', 1)
        items_per_page = 10
        
        paginated_prices, total = paginate_data(prices_list, page, items_per_page)
        
        for price in paginated_prices:
            with st.container():
                col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 2, 2, 1, 1])
                with col1:
                    st.markdown(f"**{price['crop_name']}**")
                with col2:
                    st.markdown(f"💰 TZS {price['price_per_kg']:,.0f}")
                with col3:
                    st.markdown(f"📍 {price['region']}")
                with col4:
                    st.markdown(f"📅 {price['date_recorded']}")
                with col5:
                    if st.button("✏️", key=f"edit_price_{price['id']}"):
                        st.session_state.edit_price_id = price['id']
                        st.rerun()
                with col6:
                    if st.button("🗑️", key=f"delete_price_{price['id']}"):
                        if st.session_state.get(f'confirm_delete_price_{price["id"]}', False):
                            delete_market_price(price['id'])
                            st.success(f"✅ Bei ya {price['crop_name']} imefutwa!")
                            st.rerun()
                        else:
                            st.session_state[f'confirm_delete_price_{price["id"]}'] = True
                            st.warning(f"Bonyeza tena kufuta")
                st.markdown("---")
        
        new_page = pagination_controls(total, items_per_page, page, "market_admin")
        if new_page != page:
            st.session_state.market_admin_page = new_page
            st.rerun()

def show_weather_data():
    st.markdown("### 🌡️ Takwimu za Hali ya Hewa")
    records = get_weather_records()
    
    if not records:
        st.info("Hakuna takwimu za hali ya hewa.")
        return
    
    records_list = [dict(r) for r in records]
    df = pd.DataFrame(records_list)
    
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
    
    st.dataframe(df, use_container_width=True, hide_index=True)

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
import streamlit as st
import sqlite3
import pandas as pd
import metrics
import revops
import mock_generator
import plotly.express as px

# Page Config
st.set_page_config(
    page_title="Mansion of Marble | ERP & Catalog",
    page_icon="🏛️",
    layout="wide"
)

# Database Connection
def get_connection():
    return sqlite3.connect("mansion.db")

# Load Data Functions
def load_products():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df

# CSS / Styling (Modern & Premium)
st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .product-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border: 1px solid #41424C;
    }
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
    }
    </style>
    """, unsafe_allow_html=True)

# Application Logic
def main():
    st.title("🏛️ Mansion of Marble")
    st.subheader("Sistema Integral de Gestión y Catálogo")

    menu = st.sidebar.selectbox("Navegación", ["Catálogo Digital", "Concierge IA (Premium)", "Métricas (Próximamente)", "Gestión RevOps (Próximamente)"])

    if menu == "Catálogo Digital":
        show_catalog()
    elif menu == "Concierge IA (Premium)":
        show_concierge()
    elif menu == "Métricas (Próximamente)":
        show_metrics()
    elif menu == "Gestión RevOps (Próximamente)":
        show_revops()

def show_catalog():
    st.markdown("### 💎 Catálogo de Materiales")
    
    # Load Data
    df = load_products()
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        category_filter = st.multiselect("Filtrar por Tipo", options=df['category'].unique(), default=df['category'].unique())
    with col2:
        finish_filter = st.multiselect("Filtrar por Acabado", options=df['finish'].unique(), default=df['finish'].unique())
    
    filtered_df = df[
        (df['category'].isin(category_filter)) &
        (df['finish'].isin(finish_filter))
    ]
    
    st.markdown(f"**Resultados:** {len(filtered_df)} materiales encontrados")
    
    # Display Grid
    # Calculate rows needed
    num_cols = 3
    
    for i in range(0, len(filtered_df), num_cols):
        cols = st.columns(num_cols)
        for j, col in enumerate(cols):
            if i + j < len(filtered_df):
                product = filtered_df.iloc[i + j]
                with col:
                    with st.container():
                        st.image(product['image_url'], use_container_width=True)
                        st.markdown(f"### {product['name']}")
                        st.markdown(f"**Tipo:** {product['category']} | **Acabado:** {product['finish']}")
                        st.markdown(f"**Precio:** ${product['price_m2']}/m²")
                        
                        if product['stock_m2'] < 20:
                            st.warning(f"⚠️ Stock Bajo: {product['stock_m2']} m²")
                        else:
                            st.success(f"✅ Disponible: {product['stock_m2']} m²")
                        
                        # Lead Generation Form (RevOps Meta 5)
                        with st.expander("📝 Cotizar / Info"):
                            with st.form(key=f"lead_form_{product['id']}"):
                                name_in = st.text_input("Nombre")
                                email_in = st.text_input("Email")
                                phone_in = st.text_input("Teléfono")
                                submit = st.form_submit_button("Enviar Solicitud")
                                
                                if submit:
                                    if name_in and email_in:
                                        success = revops.add_lead(name_in, email_in, phone_in, product['name'])
                                        if success:
                                            st.success("¡Solicitud enviada!")
                                        else:
                                            st.error("Error al enviar.")
                                    else:
                                        st.warning("Nombre y Email obligatorios.")

def show_metrics():
    st.markdown("### 📊 Tablero de Control (KPIs)")
    
    # 1. Top Level Metrics
    total_val = metrics.get_total_inventory_valuation()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Valor Total Inventario", f"${total_val:,.2f}")
    
    # 2. Stock Alerts
    low_stock_df = metrics.get_stock_alerts(threshold=50)
    if not low_stock_df.empty:
        col2.warning(f"⚠️ {len(low_stock_df)} Productos con Stock Crítico")
        with st.expander("Ver Alertas de Stock"):
            st.dataframe(low_stock_df)
    else:
        col2.success("✅ Stock Saludable")
        
    # 3. Lead Conversion Visuals
    st.markdown("---")
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown("#### Estado de Leads (Funnel)")
        lead_stats = metrics.get_lead_stats()
        if not lead_stats.empty:
            fig = px.pie(lead_stats, values='count', names='status', title='Distribución de Leads', hole=0.4)
            st.plotly_chart(fig, use_container_width=True)
            
    with c2:
        st.markdown("#### Interés por Material")
        top_products = metrics.get_top_interested_products()
        if not top_products.empty:
            fig2 = px.bar(top_products, x='interest', y='count', title='Top Materiales Solicitados')
            st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 📈 Negocio e Ingresos (Meta 7)")
    
    tab_m1, tab_m2 = st.tabs(["Ingresos Mensuales", "Evolución de Leads"])
    
    with tab_m1:
        rev_df = metrics.get_revenue_over_time()
        if not rev_df.empty:
            fig_rev = px.line(rev_df, x='month', y='revenue', title='Ingresos Históricos', markers=True)
            st.plotly_chart(fig_rev, use_container_width=True)
        else:
            st.info("Sin datos de ventas. Genere datos demo en RevOps.")
            
    with tab_m2:
        lead_time_df = metrics.get_monthly_leads()
        if not lead_time_df.empty:
            fig_leads = px.bar(lead_time_df, x='month', y='leads', title='Nuevos Leads por Mes')
            st.plotly_chart(fig_leads, use_container_width=True)
        else:
            st.info("Sin datos de leads.")

def show_revops():
    st.markdown("### 🛠️ Centro de Operaciones (RevOps)")
    
    tab1, tab2 = st.tabs(["⚡ Gestión de Leads", "📦 Inventario"])
    
    with tab1:
        # Demo Data Button (Meta 6)
        with st.expander("🛠️ Herramientas de Demo (Solo Admin)"):
            if st.button("Generar Datos Históricos (Demo Magic)"):
                with st.spinner("Creando 6 meses de historia..."):
                    mock_generator.batch_generate_leads(50)
                    mock_generator.batch_generate_sales(25)
                st.success("¡Datos Demo Cargados! Revisa la pestaña de Métricas.")
                st.rerun()

        with st.expander("🚨 Zona de Peligro (Reset)"):
            st.warning("Esto borrará TODAS las ventas y leads creados.")
            if st.button("REINICIAR SISTEMA (Borrar BD)"):
                res, msg = revops.hard_reset()
                if res:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(f"Error: {msg}")

        st.markdown("#### Pipeline de Ventas")
        leads_df = metrics.get_lead_stats() # Get summary
        leads_raw = pd.read_sql("SELECT * FROM leads ORDER BY created_at DESC", metrics.get_connection())
        st.dataframe(leads_raw, use_container_width=True)
        
        st.markdown("##### Cerrar Venta")
        with st.form("close_deal_form"):
            c1, c2 = st.columns(2)
            lead_id_close = c1.number_input("ID de Lead a cerrar", min_value=1, step=1)
            qty_sold = c2.number_input("M² Vendidos", min_value=1.0, value=10.0)
            
            # Simple lookup to help user
            if not leads_raw.empty and lead_id_close in leads_raw['id'].values:
                lead_data = leads_raw[leads_raw['id'] == lead_id_close].iloc[0]
                st.caption(f"Cerrando lead: {lead_data['name']} (Interés: {lead_data['interest']})")
                
            close_btn = st.form_submit_button("Registrar Venta y Descontar Stock")
            
            if close_btn:
                # Find product name from lead ID
                if not leads_raw.empty and lead_id_close in leads_raw['id'].values:
                    prod_name = leads_raw[leads_raw['id'] == lead_id_close].iloc[0]['interest']
                    status, msg = revops.register_sale(lead_id_close, prod_name, qty_sold)
                    if status:
                        st.success(msg)
                    else:
                        st.error(f"Error: {msg}")
                else:
                    st.error("ID de Lead no válido.")

    with tab2:
        st.markdown("#### Control de Inventario")
        df_inv = load_products()
        
        # Simpler Inventory Editor
        edited_df = st.data_editor(df_inv[['id', 'name', 'stock_m2', 'price_m2']], num_rows="fixed", disabled=["id", "name"])
        
        if st.button("Guardar Cambios de Inventario"):
            # Iterate and update (naive approach for prototype)
            conn = metrics.get_connection() # Helper to get conn
            # In a real app we'd calculate delta, here we just update all for simplicity in demo
            for index, row in edited_df.iterrows():
                revops.update_inventory(row['id'], row['stock_m2'])
            st.success("Inventario Actualizado.")

def show_concierge():
    st.markdown("### 🤖 Concierge de Mármol (Algoritmo de Recomendación)")
    st.markdown("Respondé 3 preguntas y te diré qué piedra usar.")
    
    with st.form("concierge_form"):
        uso = st.selectbox("1. ¿Dónde se va a instalar?", ["Interior (Cocina/Baño)", "Exterior (Fachada/Piso)"])
        estilo = st.selectbox("2. ¿Qué estilo buscas?", ["Elegante / Brillante", "Natural / Mate"])
        presupuesto = st.slider("3. Presupuesto Máximo por m² ($)", 50, 500, 200, step=10)
        
        btn = st.form_submit_button("🔍 Buscar Recomendación")
        
    if btn:
        df = load_products()
        # Logic Tree (Not Neural Network, just smart filtering)
        
        # 1. Filter by Price
        matches = df[df['price_m2'] <= presupuesto]
        
        # 2. Filter by Use (Simplified Logic)
        if "Exterior" in uso:
            # Granite/Quartzite is better for exterior than Marble generally
            matches = matches[matches['category'].isin(['Granito', 'Cuarcita', 'Travertino'])]
        
        # 3. Filter by Finish
        if "Brillante" in estilo:
            matches = matches[matches['finish'] == 'Pulido']
        elif "Mate" in estilo:
            matches = matches[matches['finish'].isin(['Mate', 'Rustico'])]
            
        if not matches.empty:
            st.success(f"¡Encontré {len(matches)} opciones perfectas para ti!")
            st.dataframe(matches[['name', 'category', 'price_m2', 'stock_m2']], use_container_width=True)
            
            # Show top match image
            best = matches.iloc[0]
            st.image(best['image_url'], caption=f"Mejor Opción: {best['name']}")
        else:
            st.error("No encontré piedras con esos criterios exactos. Intenta subir el presupuesto.")

if __name__ == "__main__":
    main()

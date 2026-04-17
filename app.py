import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px
import plotly.graph_objects as go
import sys

# Ensure src modules are discoverable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
DB_PATH = os.path.join(BASE_DIR, "data", "incentive_system.db")

from src.payout_engine import PayoutEngine

st.set_page_config(page_title="Incentive Compensation System", page_icon="💸", layout="wide")

# Custom CSS for that enterprise feel
st.markdown("""
<style>
    /* Premium Look */
    .reportview-container .main .block-container{
        padding-top: 2rem;
    }
    .metric-card {
        background-color: #1e1e1e;
        border-radius: 10px;
        padding: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 10px 0;
        color: #00d2ff;
    }
    .metric-title {
        font-size: 1rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #b0b0b0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    if not os.path.exists(DB_PATH):
        return None, None, None
    try:
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query("SELECT * FROM final_analytical_dataset", conn)
            rules = pd.read_sql_query("SELECT * FROM incentive_rules", conn)
            sales = pd.read_sql_query("SELECT * FROM sales_data", conn)
        return df, rules, sales
    except Exception:
        return None, None, None

df, rules_df, raw_sales = load_data()

if df is None:
    st.error("Database not found or tables missing. Please run the ETL pipeline first:")
    st.code("python src/generate_dataset.py\npython src/data_loader.py\npython src/transform.py\npython src/payout_engine.py\npython src/anomaly.py")
    st.stop()

st.title("💸 AI-Powered Incentive Compensation System")
st.markdown("Internal Analytics & Payout Intelligence Portal")

tabs = st.tabs(["📊 Dashboard", "👤 Employee Analysis", "🚨 Anomaly Detection", "⚡ What-If Simulation"])

# ---------------------------------------------------------
# TAB 1: DASHBOARD
# ---------------------------------------------------------
with tabs[0]:
    st.header("Executive Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    total_sales = df['total_sales'].sum()
    total_payout = df['payout'].sum()
    avg_perf = df['performance_ratio'].mean()
    anomalies = df['anomaly_flag'].sum()
    
    col1.markdown(f'<div class="metric-card"><div class="metric-title">Total Sales</div><div class="metric-value">${total_sales:,.0f}</div></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="metric-card"><div class="metric-title">Total Payouts</div><div class="metric-value">${total_payout:,.0f}</div></div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="metric-card"><div class="metric-title">Avg Performance</div><div class="metric-value">{avg_perf * 100:.1f}%</div></div>', unsafe_allow_html=True)
    col4.markdown(f'<div class="metric-card"><div class="metric-title">Detected Anomalies</div><div class="metric-value" style="color: #ff4b4b;">{anomalies}</div></div>', unsafe_allow_html=True)
    
    st.write("---")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Region-wise Performance")
        region_perf = df.groupby('region')[['total_sales', 'payout']].sum().reset_index()
        fig = px.bar(region_perf, x='region', y=['total_sales', 'payout'], barmode='group',
                     title="Sales vs Payout by Region",
                     color_discrete_map={'total_sales': '#00d2ff', 'payout': '#3a7bd5'})
        fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
        
    with col_chart2:
        st.subheader("Sales Trends")
        # Ensure sales_month is sorted
        trend = df.groupby('sales_month')['total_sales'].sum().reset_index().sort_values('sales_month')
        fig2 = px.line(trend, x='sales_month', y='total_sales', title="Monthly Sales Generation", markers=True)
        fig2.update_traces(line_color='#00d2ff', line_width=3)
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------
# TAB 2: EMPLOYEE ANALYSIS
# ---------------------------------------------------------
with tabs[1]:
    st.header("Employee Performance Review")
    
    employees = sorted(df['employee_id'].unique())
    selected_emp = st.selectbox("Select Employee", employees)
    
    emp_data = df[df['employee_id'] == selected_emp]
    
    if not emp_data.empty:
        role = emp_data['role'].iloc[0]
        region = emp_data['region'].iloc[0]
        
        st.markdown(f"**Role:** {role} | **Region:** {region}")
        
        c1, c2, c3 = st.columns(3)
        st_emp_sales = emp_data['total_sales'].sum()
        st_emp_target = emp_data['total_target'].sum()
        st_emp_payout = emp_data['payout'].sum()
        
        c1.metric("Total Sales", f"${st_emp_sales:,.2f}")
        c2.metric("Total Target", f"${st_emp_target:,.2f}")
        c3.metric("Total Payout earned", f"${st_emp_payout:,.2f}")
        
        st.write("### Monthly Breakdown")
        st.dataframe(emp_data[['sales_month', 'total_sales', 'total_target', 'performance_ratio', 'payout', 'anomaly_score']].style.format({
            "total_sales": "${:,.2f}",
            "total_target": "${:,.2f}",
            "performance_ratio": "{:.2%}",
            "payout": "${:,.2f}",
            "anomaly_score": "{:.2f}"
        }), use_container_width=True)

# ---------------------------------------------------------
# TAB 3: ANOMALY DETECTION
# ---------------------------------------------------------
with tabs[2]:
    st.header("🚨 AI Anomaly Detection")
    st.info("The Isolation Forest model flags records with unusual sales-to-payout ratios, excessive spikes, or impossibly high performance.")
    
    anomaly_df = df[df['anomaly_flag'] == 1].copy()
    anomaly_df.sort_values('anomaly_score', ascending=False, inplace=True)
    
    st.subheader(f"Found {len(anomaly_df)} suspicious records")
    
    if not anomaly_df.empty:
        st.dataframe(anomaly_df[['employee_id', 'sales_month', 'total_sales', 'payout', 'performance_ratio', 'anomaly_score']].style.format({
            "total_sales": "${:,.2f}",
            "payout": "${:,.2f}",
            "performance_ratio": "{:.2%}",
            "anomaly_score": "{:.2f}"
        }).applymap(lambda x: "background-color: #ff4b4b; color: white", subset=['anomaly_score']), use_container_width=True)
        
        # Plot
        fig3 = px.scatter(df, x='total_sales', y='payout', color='anomaly_flag', 
                          hover_data=['employee_id'], title="Total Sales vs Payout (Anomalies Highlighted)",
                          color_continuous_scale=["#00d2ff", "#ff4b4b"])
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.success("No anomalies detected in the current dataset.")

# ---------------------------------------------------------
# TAB 4: WHAT-IF SIMULATION
# ---------------------------------------------------------
with tabs[3]:
    st.header("⚡ Scenario Planning: What-If Simulation")
    st.write("Modify the incentive plan rules and immediately see the impact on total company payout.")
    
    st.subheader("Adjust Bonus Percentages for Overachievers (>1.0 to 1.5 ratio)")
    
    c_role, c_bonus = st.columns(2)
    selected_role_sim = c_role.selectbox("Select Role to Modify", rules_df['role'].unique())
    
    current_rule = rules_df[(rules_df['role'] == selected_role_sim) & (rules_df['threshold_min'] >= 1.0) & (rules_df['threshold_max'] <= 1.5)]
    current_bonus_val = current_rule['bonus_percentage'].iloc[0] if not current_rule.empty else 0.10
    
    new_bonus = c_bonus.slider("New Bonus Percentage", min_value=0.0, max_value=0.5, value=float(current_bonus_val), step=0.01)
    
    if st.button("Run Simulation"):
        with st.spinner("Recalculating Payouts..."):
            # Deep copy base dataframe and rules
            sim_df = df.copy()
            sim_rules = rules_df.copy()
            
            # Update the rule in the dataframe
            mask = (sim_rules['role'] == selected_role_sim) & (sim_rules['threshold_min'] >= 1.0) & (sim_rules['threshold_max'] <= 1.5)
            sim_rules.loc[mask, 'bonus_percentage'] = new_bonus
            
            engine = PayoutEngine()
            
            # Recalculate
            updated_df = engine.calculate_payout(sim_df, custom_rules=sim_rules)
            
            old_payout = df['payout'].sum()
            new_payout = updated_df['payout'].sum()
            diff = new_payout - old_payout
            
            st.write("### Simulation Results")
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("Original Total Payout", f"${old_payout:,.2f}")
            sc2.metric("New Simulated Payout", f"${new_payout:,.2f}", delta=f"${diff:,.2f}", delta_color="inverse")
            
            if diff > 0:
                st.warning(f"This change will cost the company an additional ${diff:,.2f}.")
            else:
                st.success(f"This change will save the company ${abs(diff):,.2f}.")
                
            st.subheader("Payout Distribution (Before vs After)")
            
            comp_df = pd.DataFrame({
                "Employee": updated_df['employee_id'],
                "Original Payout": df['payout'],
                "Simulated Payout": updated_df['payout']
            }).head(100) # Show sample
            
            fig_comp = go.Figure()
            fig_comp.add_trace(go.Bar(x=comp_df['Employee'], y=comp_df['Original Payout'], name='Original', marker_color='#00d2ff'))
            fig_comp.add_trace(go.Bar(x=comp_df['Employee'], y=comp_df['Simulated Payout'], name='Simulated', marker_color='#ff4b4b'))
            fig_comp.update_layout(barmode='group', title='Payout Change by Employee (Sample)')
            st.plotly_chart(fig_comp, use_container_width=True)

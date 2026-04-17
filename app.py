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

# --- Configuration & Theme ---
st.set_page_config(page_title="Incentive Analytics Portal", page_icon="📈", layout="wide")

# Custom CSS for polished enterprise look
st.markdown("""
<style>
    /* Premium Look */
    .reportview-container .main .block-container{ padding-top: 2rem; }
    .metric-card {
        background-color: #f7f9fc;
        border-radius: 8px;
        padding: 20px;
        color: #1a1a1a;
        text-align: center;
        border-left: 5px solid #0052cc;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
    }
    .metric-card-dark {
        background-color: #1e1e1e;
        border-radius: 8px;
        padding: 20px;
        color: #ffffff;
        text-align: center;
        border-left: 5px solid #00d2ff;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    .metric-value { font-size: 2rem; font-weight: 700; margin: 10px 0; color: #0052cc; }
    .metric-value-dark { font-size: 2rem; font-weight: 700; margin: 10px 0; color: #00d2ff; }
    .metric-title { font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; color: #505f79; }
    .metric-title-dark { font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; color: #b0b0b0; }
    .anomaly-card { border-left-color: #ff5630 !important; }
    .anomaly-val { color: #ff5630 !important; }
    
    hr { margin-top: 10px; margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)


# --- Data Loading (Cached) ---
@st.cache_data
def load_data():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame(), pd.DataFrame()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query("SELECT * FROM final_analytical_dataset", conn)
            rules = pd.read_sql_query("SELECT * FROM incentive_rules", conn)
        return df, rules
    except Exception:
        return pd.DataFrame(), pd.DataFrame()

df, rules_df = load_data()


# --- Main App Execution ---
if df.empty:
    st.error("Database not found or tables missing. Please run the ETL pipeline first via `python3 src/transform.py`.")
    st.stop()


# --- Sidebar Navigation & Global Filters ---
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Novartis_logo.svg/512px-Novartis_logo.svg.png", width=150)
st.sidebar.markdown("### AI Incentive Engine")
st.sidebar.markdown("---")

navigation = st.sidebar.radio(
    "Navigation",
    ["📊 Executive Dashboard", "👤 Employee Analysis", "🚨 Anomaly Intelligence", "⚡ What-If Simulation"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Global Filters")
selected_regions = st.sidebar.multiselect("Region", options=df['region'].unique(), default=df['region'].unique())
selected_roles = st.sidebar.multiselect("Role", options=df['role'].unique(), default=df['role'].unique())

# Filter Dataset
filtered_df = df[(df['region'].isin(selected_regions)) & (df['role'].isin(selected_roles))]


# --- Helper Functions ---
def render_kpi_cards(data):
    col1, col2, col3, col4 = st.columns(4)
    sales = data['total_sales'].sum()
    payout = data['payout'].sum()
    avg_perf = data['performance_ratio'].mean()
    anomalies = data['anomaly_flag'].sum()
    
    col1.markdown(f'<div class="metric-card-dark"><div class="metric-title-dark">Total Sales</div><div class="metric-value-dark" title="Sum of all closed sales">${sales:,.0f}</div></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="metric-card-dark"><div class="metric-title-dark">Total Payouts</div><div class="metric-value-dark" title="Sum of all commissions generated">${payout:,.0f}</div></div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="metric-card-dark"><div class="metric-title-dark">Avg Performance</div><div class="metric-value-dark" title="Average Target Achievement">{avg_perf * 100:.1f}%</div></div>', unsafe_allow_html=True)
    col4.markdown(f'<div class="metric-card-dark anomaly-card"><div class="metric-title-dark">Flagged Anomalies</div><div class="metric-value-dark anomaly-val" title="Number of highly suspicious records detected by AI">{anomalies}</div></div>', unsafe_allow_html=True)


# ==========================================
# PAGE 1: EXECUTIVE DASHBOARD
# ==========================================
if navigation == "📊 Executive Dashboard":
    st.title("📊 Executive Performance Dashboard")
    st.markdown("Real-time aggregation of corporate incentive dynamics and sales execution mapped perfectly against quota targets.")
    
    render_kpi_cards(filtered_df)
    st.markdown("---")
    
    # Advanced feature: Summary Insights
    st.subheader("💡 Automated AI Insights")
    best_region = filtered_df.groupby('region')['total_sales'].sum().idxmax()
    worst_region = filtered_df.groupby('region')['total_sales'].sum().idxmin()
    high_spenders = filtered_df[filtered_df['payout'] > filtered_df['payout'].quantile(0.95)]['employee_id'].nunique()
    
    st.info(f"**Insight Engine:** The **{best_region}** region is driving maximum top-line revenue, whilst **{worst_region}** is lagging. Additionally, the top 5% of your compensation pool makes up a significant share of payout—distributing across **{high_spenders}** top performing representatives.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### Region-wise Sales vs Payout Effectiveness")
        region_perf = filtered_df.groupby('region')[['total_sales', 'payout']].sum().reset_index()
        fig_bar = px.bar(region_perf, x='region', y=['total_sales', 'payout'], barmode='group',
                     color_discrete_sequence=['#00d2ff', '#ff3366'])
        fig_bar.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", legend_title_text='Metric')
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col2:
        st.markdown("##### Monthly Sales Trajectory")
        trend = filtered_df.groupby('sales_month')['total_sales'].sum().reset_index().sort_values('sales_month')
        fig_line = px.line(trend, x='sales_month', y='total_sales', markers=True)
        fig_line.update_traces(line_color='#00d2ff', line_width=3)
        fig_line.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_line, use_container_width=True)
        
    # Top Performers Table & Export
    st.markdown("##### 🏆 Top 10 Platinum Performers")
    top_emps = filtered_df.groupby(['employee_id', 'role'])[['total_sales', 'payout', 'performance_ratio']].mean().reset_index()
    top_emps = top_emps.sort_values(by='total_sales', ascending=False).head(10)
    
    st.dataframe(top_emps.style.format({
        "total_sales": "${:,.2f}",
        "payout": "${:,.2f}",
        "performance_ratio": "{:.2%}"
    }), use_container_width=True, hide_index=True)
    
    # Advanced feature: Data Download
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(label="📥 Download Secure Dashboard Core Data", data=csv, file_name='executive_core_data.csv', mime='text/csv')


# ==========================================
# PAGE 2: EMPLOYEE ANALYSIS
# ==========================================
elif navigation == "👤 Employee Analysis":
    st.title("👤 Individual Contributor Analysis")
    st.markdown("Deep dive into performance parity, quota achievement, and compensation outcomes at the granular level.")
    
    employees = sorted(filtered_df['employee_id'].unique())
    selected_emp = st.selectbox("Search & Select Representative ID", employees)
    
    emp_data = filtered_df[filtered_df['employee_id'] == selected_emp]
    
    if not emp_data.empty:
        role = emp_data['role'].iloc[0]
        region = emp_data['region'].iloc[0]
        
        st.markdown(f"**Operating Role:** {role} &nbsp;&nbsp;|&nbsp;&nbsp; **Territory:** {region}")
        st.markdown("---")
        
        col1, col2, col3, col4 = st.columns(4)
        emp_sales = emp_data['total_sales'].sum()
        emp_target = emp_data['total_target'].sum()
        emp_payout = emp_data['payout'].sum()
        emp_perf = (emp_sales / emp_target) if emp_target > 0 else 0
        
        global_avg_perf = filtered_df['performance_ratio'].mean()
        perf_delta = emp_perf - global_avg_perf
        
        col1.metric("Lifetime Sales Generation", f"${emp_sales:,.2f}")
        col2.metric("Cumulative Quota Target", f"${emp_target:,.2f}")
        col3.metric("Lifetime Earned Payout", f"${emp_payout:,.2f}")
        # Show comparison delta against the company average
        col4.metric("Average Win / Quota Ratio", f"{emp_perf:.2%}", f"{perf_delta * 100:.2f}% vs Corporate Avg")
        
        st.markdown("<br>", unsafe_allow_html=True)
        rc1, rc2 = st.columns(2)
        with rc1:
            st.markdown("##### 📈 Historical Target vs Achievement")
            history = emp_data.sort_values('sales_month')
            fig_st = go.Figure()
            fig_st.add_trace(go.Bar(x=history['sales_month'], y=history['total_sales'], name='Actual Sales', marker_color='#00d2ff'))
            fig_st.add_trace(go.Scatter(x=history['sales_month'], y=history['total_target'], name='Target Quota', mode='lines+markers', line=dict(color='#ff3366', width=3)))
            fig_st.update_layout(barmode='group', plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_st, use_container_width=True)
            
        with rc2:
            st.markdown("##### 💸 Compensation Log")
            st.dataframe(emp_data[['sales_month', 'total_sales', 'performance_ratio', 'payout']].sort_values('sales_month').style.format({
                "total_sales": "${:,.2f}",
                "performance_ratio": "{:.2%}",
                "payout": "${:,.2f}"
            }), use_container_width=True, hide_index=True)


# ==========================================
# PAGE 3: ANOMALY INTELLIGENCE
# ==========================================
elif navigation == "🚨 Anomaly Intelligence":
    st.title("🚨 Predictive Anomaly & Fraud Detection")
    st.markdown("Our bespoke Isolation Forest machine learning model constantly scans for records where compensation structures might have been abused, sales data is fundamentally broken, or impossibly high metrics slipped through.")
    
    anomalies = filtered_df[filtered_df['anomaly_flag'] == 1].copy()
    anomalies = anomalies.sort_values('anomaly_score', ascending=False)
    
    st.error(f"**System Warning:** The AI Model has isolated {len(anomalies)} highly anomalous events within the selected filters.")
    st.markdown("---")
    
    if not anomalies.empty:
        col1, col2 = st.columns([1.5, 1])
        
        with col2:
            st.markdown("##### Risk Distribution Visualizer")
            fig_scatter = px.scatter(
                filtered_df, x='performance_ratio', y='payout', color='anomaly_flag', 
                hover_data=['employee_id'],
                color_continuous_scale=["#b0b0b0", "#ff3366"]
            )
            fig_scatter.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_scatter, use_container_width=True)
            
        with col1:
            st.markdown("##### Flagged Transactions Ledger")
            # Logic to explain the anomaly dynamically
            def explain_anomaly(row):
                if row['performance_ratio'] > 3.0: return "Excessive Quota Crushing (>300%)"
                if row['payout'] > row['total_sales'] * 0.25: return "Suspiciously High Commission Rate"
                if row['total_sales'] == 0.0 and row['payout'] > 0: return "Payout on Zero Sales"
                return "Multivariate Isolation Profile Match"
                
            anomalies['System Explanation'] = anomalies.apply(explain_anomaly, axis=1)
            
            show_cols = ['employee_id', 'sales_month', 'payout', 'anomaly_score', 'System Explanation']
            st.dataframe(anomalies[show_cols].style.format({
                "payout": "${:,.2f}",
                "anomaly_score": "{:.2f}"
            }).applymap(lambda x: "background-color: rgba(255, 51, 102, 0.15); color: #ff3366; font-weight: bold", subset=['anomaly_score']), use_container_width=True, hide_index=True)


# ==========================================
# PAGE 4: WHAT-IF SIMULATION
# ==========================================
elif navigation == "⚡ What-If Simulation":
    st.title("⚡ Strategy Lab: What-If Simulator")
    st.markdown("Dynamically orchestrate compensation strategy changes and instantly recalculate the macro financial impact across the workforce dataset.")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Simulation Controls")
    sim_role = st.sidebar.selectbox("Target Role for Modification", options=rules_df['role'].unique())
    
    # Grab current bonus for the >100% threshold to simulate
    base_mask = (rules_df['role'] == sim_role) & (rules_df['threshold_min'] >= 1.0) & (rules_df['threshold_max'] <= 1.5)
    current_bns = rules_df[base_mask]['bonus_percentage'].iloc[0] if not rules_df[base_mask].empty else 0.10
    
    st.sidebar.markdown(f"**Current Bonus Layer:** {current_bns * 100:.1f}%")
    new_bonus = st.sidebar.slider("Adjust Outstanding Bonus Multiplier (%)", min_value=0.0, max_value=50.0, value=float(current_bns*100), step=1.0) / 100.0
    
    st.info(f"**Scenario:** You are adjusting the primary compensation payout structure for **{sim_role}s** hitting between 100% and 150% of their target. Currently set to **{new_bonus*100:.1f}%** in this simulation memory space.")
    
    col1, col2 = st.columns(2)
    
    if st.button("🚀 Execute Strategic Simulation", type="primary"):
        with st.spinner("Processing scenario through Business Engine..."):
            sim_df = filtered_df.copy()
            sim_rules_df = rules_df.copy()
            sim_rules_df.loc[base_mask, 'bonus_percentage'] = new_bonus
            
            # Recalculate leveraging modular logic
            engine = PayoutEngine()
            
            # Since PayoutEngine parses through df assuming standard format, let's remap
            # The original DB has 'total_sales' and 'performance_ratio'
            sim_df = engine.calculate_payout(sim_df, custom_rules=sim_rules_df)
            
            old_cost = filtered_df['payout'].sum()
            new_cost = sim_df['payout'].sum()
            variance = new_cost - old_cost
            
            st.markdown("---")
            cc1, cc2, cc3 = st.columns(3)
            cc1.metric("Original Overhead Expense", f"${old_cost:,.2f}")
            cc2.metric("New Simulated Overhead", f"${new_cost:,.2f}", f"${variance:,.2f} Variance", delta_color="inverse")
            
            if variance > 0:
                cc3.error(f"**Strategy Analysis**: This change is highly expensive. Expect a massive +${variance:,.2f} increase in operational overhead payload.")
            elif variance == 0:
                cc3.info("**Strategy Analysis**: No mathematical variance detected. Rule modification hit zero applicable thresholds.")
            else:
                cc3.success(f"**Strategy Analysis**: Excellent efficiency cut. Projected lifecycle savings equal ${abs(variance):,.2f}.")
                
            st.markdown("##### Cost Vector Analysis (Original vs Simulation Limit)")
            
            role_sum_old = filtered_df.groupby('role')['payout'].sum().reset_index()
            role_sum_old['Type'] = 'Original'
            role_sum_new = sim_df.groupby('role')['payout'].sum().reset_index()
            role_sum_new['Type'] = 'Simulated'
            
            combined_role = pd.concat([role_sum_old, role_sum_new])
            fig_sim = px.bar(combined_role, x='role', y='payout', color='Type', barmode='group',
                             color_discrete_sequence=['#505f79', '#00d2ff'])
            fig_sim.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_sim, use_container_width=True)

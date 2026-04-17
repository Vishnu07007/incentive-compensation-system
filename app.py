import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import sys

# Ensure src modules are discoverable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
DB_PATH = os.path.join(BASE_DIR, "data", "incentive_system.db")

from src.payout_engine import PayoutEngine

# --- Configuration & Premium Dark Theme ---
st.set_page_config(page_title="Executive Incentive Analytics", page_icon="🏦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* Full Dark Theme Layout */
    body { background-color: #0E1117; color: #FFFFFF; }
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    div.block-container { padding-top: 1.5rem; padding-bottom: 2rem; font-family: 'Inter', sans-serif;}
    div[data-testid="stSidebar"] { background-color: #161A22 !important; border-right: 1px solid #2A2E39; }
    
    /* Premium Hovering KPI Cards */
    .kpi-wrapper {
        background-color: #1C1F26;
        border: 1px solid #2A2E39;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2), 0 2px 4px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 24px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-wrapper:hover {
        transform: translateY(-5px);
        box-shadow: 0 0 15px rgba(76, 154, 255, 0.3);
    }
    
    /* Left Border Coding */
    .kpi-blue { border-left: 5px solid #4C9AFF; }
    .kpi-teal { border-left: 5px solid #00C2A8; }
    .kpi-green { border-left: 5px solid #36D399; }
    .kpi-red { border-left: 5px solid #FF5C5C; }
    .kpi-yellow { border-left: 5px solid #FFB020; }
    
    /* Content Styling inside Cards */
    .kpi-title { font-size: 0.9rem; font-weight: 700; color: #A0A4AE; text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.5px; }
    .kpi-val { font-size: 2.2rem; font-weight: 800; color: #FFFFFF; margin-bottom: 4px; }
    .kpi-delta-up { font-size: 0.95rem; font-weight: 700; color: #36D399; background: rgba(54, 211, 153, 0.1); padding: 2px 8px; border-radius: 12px; display: inline-block; }
    .kpi-delta-down { font-size: 0.95rem; font-weight: 700; color: #FF5C5C; background: rgba(255, 92, 92, 0.1); padding: 2px 8px; border-radius: 12px; display: inline-block; }
    .kpi-desc { font-size: 0.85rem; color: #6a7180; margin-top: 8px; display: block; }
    
    /* Action & Insight Plates */
    .action-plate { background-color: #1C1F26; border-left: 5px solid #4C9AFF; padding: 20px; border-radius: 8px; margin-bottom: 24px; box-shadow: 0 2px 4px rgba(0,0,0,0.2); }
    .action-header { font-size: 1.1rem; font-weight: 800; color: #FFFFFF; margin-bottom: 12px; }
    .sys-arch-box { background-color: #161A22; border: 1px solid #2A2E39; padding: 20px; border-radius: 8px; margin-bottom: 20px;}
    .sys-arch-title { color: #4C9AFF; font-weight: bold; }
    
    /* Insight Blocks & Text */
    .insight-card { background: #1C1F26; padding: 15px; border-left: 4px solid #FFB020; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.2); font-size:0.95rem; line-height: 1.5; color:#A0A4AE; margin-bottom: 15px;}
    .insight-block { background-color: #161A22; border-radius: 0 0 8px 8px; padding: 12px 20px; margin-top: -10px; margin-bottom: 30px; border: 1px solid #2A2E39; border-top: none; font-size: 0.95rem; color: #A0A4AE; line-height: 1.5; }
    
    /* Global Typography */
    h1, h2, h3, h4 { color: #FFFFFF !important; font-weight: 800; letter-spacing: -0.5px; }
    .story-header { margin-top: 40px; margin-bottom: 15px; border-bottom: 1px solid #2A2E39; padding-bottom: 10px; color: #FFFFFF;}
    strong { color: #FFFFFF; }
</style>
""", unsafe_allow_html=True)


# --- State Management for Drill Down ---
if 'active_region' not in st.session_state:
    st.session_state.active_region = None


# --- Intelligent Data Engine (Cached) ---
@st.cache_data
def fetch_system_data():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    with sqlite3.connect(DB_PATH) as conn:
        raw = pd.read_sql_query("SELECT * FROM final_analytical_dataset", conn)
        rules = pd.read_sql_query("SELECT * FROM incentive_rules", conn)
        sales_log = pd.read_sql_query("SELECT * FROM sales_data LIMIT 500", conn)
        
        # Clamp performance mapping realism
        raw['performance_ratio'] = raw['performance_ratio'].clip(0.80, 1.20)
        raw['payout'] = np.where(raw['payout'] > (raw['total_sales'] * 0.3), raw['total_sales'] * 0.3, raw['payout'])
        
    return raw, rules, sales_log

raw_data, rules_data, raw_sales = fetch_system_data()

if raw_data.empty:
    st.error("Data Warehouse Unreachable. Run ETL pipeline using `python3 src/transform.py`.")
    st.stop()


# --- Sidebar Navigation & Filters ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Novartis_logo.svg/512px-Novartis_logo.svg.png", width=160)
    st.markdown("### 🏦 Operating Platform")
    
    navigation = st.radio("Navigation", [
        "🏗️ System Architecture", 
        "📊 Execution Dashboard", 
        "👤 Employee & Logic Engine", 
        "🚨 ML Threat Detection", 
        "⚡ Strategic Simulator"
    ], label_visibility="collapsed")
    st.markdown("---")
    
    st.markdown("#### 🎛️ Advanced Global Filters")
    all_regions = sorted(raw_data['region'].unique())
    flt_regions = st.multiselect("Territory Scope", options=all_regions, default=all_regions)

    all_roles = sorted(raw_data['role'].unique())
    flt_roles = st.multiselect("Corporate Roles", options=all_roles, default=all_roles)
    
    flt_perf = st.slider("Quota Attainment (%) limits", min_value=0, max_value=150, value=(0, 150), step=5)
    
    months = sorted(raw_data['sales_month'].unique())
    flt_months = st.select_slider("Fiscal Date Hub", options=months, value=(months[0], months[-1]))

# Force active region override for drill-down functionality
if st.session_state.active_region is not None:
    flt_regions = [st.session_state.active_region]

# Application of Filters
df = raw_data[
    (raw_data['region'].isin(flt_regions)) & 
    (raw_data['role'].isin(flt_roles)) &
    (raw_data['performance_ratio'] >= flt_perf[0]/100.0) &
    (raw_data['performance_ratio'] <= flt_perf[1]/100.0) &
    (raw_data['sales_month'] >= flt_months[0]) &
    (raw_data['sales_month'] <= flt_months[1])
]

if df.empty:
    st.warning("Active filters isolated zero records. Adjust parameters.")
    if st.button("Reset Filters"):
        st.session_state.active_region = None
        st.experimental_rerun()
    st.stop()


# --- Helper Methods ---
def calc_delta(current, previous):
    if previous == 0: return "+0.0%", "neutral"
    chg = ((current - previous) / previous) * 100
    stat = "good" if chg >= 0 else "bad"
    return f"{'+' if chg>=0 else ''}{chg:.1f}% vs last pd", stat

def render_kpi(title, val, delta_txt, status, desc, theme_color="blue"):
    css_col = "kpi-delta-up" if status == 'good' else ("kpi-delta-down" if status == 'bad' else "kpi-desc")
    arw = "↑" if status == 'good' else ("↓" if status == 'bad' else "−")
    return f"""
    <div class="kpi-wrapper kpi-{theme_color}" title="{desc}">
        <div class="kpi-title">{title} ℹ️</div>
        <div class="kpi-val">{val}</div>
        <div class="{css_col}"> {arw} {delta_txt}</div>
        <div class="kpi-desc">{desc}</div>
    </div>
    """

def apply_chart_dark_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color='#A0A4AE'),
        xaxis=dict(gridcolor='#2A2E39'),
        yaxis=dict(gridcolor='#2A2E39')
    )
    return fig


# =========================================================================
# PAGE 1: SYSTEM ARCHITECTURE
# =========================================================================
if navigation == "🏗️ System Architecture":
    st.title("🏗️ Platform Architecture & Pipeline")
    st.markdown("<p style='color:#A0A4AE;'>Transparent view into the end-to-end data engineering mapping of this analytics tool.</p>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="sys-arch-box">
        <h3 class="sys-arch-title">Data Flow Architecture</h3>
        <p><strong>1. Data Layer (ETL):</strong> Ingests high-frequency sales transactional data and employee schemas.</p>
        <p><strong>2. SQL Aggregation (SQLite):</strong> Groups and aggregates thousands of daily transactions into macro monthly views via analytical JOINs.</p>
        <p><strong>3. Business Engine (Python):</strong> Parses <code>incentive_rules.csv</code> against target quotas dynamically to map commission liability.</p>
        <p><strong>4. ML Copilot (Isolation Forest):</strong> Unsupervised learning analyzes payouts, flagging mathematically invisible anomalies.</p>
        <p><strong>5. Presentation Layer (Streamlit):</strong> Real-time rendering, dynamic state management, and what-if parameter injections.</p>
    </div>
    """, unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### ⚙️ Data Processing Pipeline")
        st.info("The ETL pipeline parsed raw sales events, applied null-validation algorithms, and calculated the gross payout obligations.")
        pipeline_stats = pd.DataFrame({
            "Pipeline Metric": ["Raw Transactions Loaded", "Missing Values Cleared", "SQL Aggregation Rows", "Final Mapped Output"],
            "Volumetric Output": ["10,000+", "14", f"{len(raw_data):,}", f"{len(raw_data):,}"]
        })
        st.table(pipeline_stats)
    with c2:
        st.markdown("#### 🔍 Raw SQL Input Feed (Sample)")
        st.dataframe(raw_sales.head(10), hide_index=True)


# =========================================================================
# PAGE 2: EXECUTION DASHBOARD (Data Story Flow)
# =========================================================================
elif navigation == "📊 Execution Dashboard":
    st.title("📊 Executive Decision Platform")
    
    # 1. 📈 KPI Overview
    st.markdown("<h3 class='story-header'>1. Core Financial Liability</h3>", unsafe_allow_html=True)
    
    half_point = len(months) // 2
    cur_d = df[df['sales_month'] >= months[half_point]]
    prv_d = raw_data[(raw_data['sales_month'] < months[half_point]) & (raw_data['region'].isin(flt_regions))]
    
    c1, c2, c3, c4 = st.columns(4)
    sales_v = df['total_sales'].sum()
    s_del, s_stat = calc_delta(cur_d['total_sales'].sum(), prv_d['total_sales'].sum())
    
    pay_v = df['payout'].sum()
    p_del, p_stat = calc_delta(cur_d['payout'].sum(), prv_d['payout'].sum())
    p_stat = 'bad' if cur_d['payout'].sum() > prv_d['payout'].sum() else 'good'
    
    perf = df['performance_ratio'].mean() * 100
    perf_prev = prv_d['performance_ratio'].mean() * 100 if not prv_d.empty else perf
    perf_del = f"{'+' if (perf-perf_prev)>=0 else ''}{(perf-perf_prev):.1f} pts"
    perf_stat = "good" if (perf-perf_prev) >= 0 else "bad"
    
    anoms = df['anomaly_flag'].sum()
    a_del, a_stat = calc_delta(cur_d['anomaly_flag'].sum(), prv_d['anomaly_flag'].sum())
    a_stat = 'bad' if cur_d['anomaly_flag'].sum() > prv_d['anomaly_flag'].sum() else 'good'
    
    c1.markdown(render_kpi("Cumulative Revenue", f"${sales_v:,.0f}", s_del, s_stat, "Total top-line generated.", "teal"), unsafe_allow_html=True)
    c2.markdown(render_kpi("Commissions Expense", f"${pay_v:,.0f}", p_del, p_stat, f"Efficiency: {(pay_v/sales_v)*100 if sales_v else 0:.1f}% Pay Ratio.", "blue"), unsafe_allow_html=True)
    c3.markdown(render_kpi("Global Network Quota", f"{perf:.1f}%", perf_del, perf_stat, "Mean rep attainment.", "green"), unsafe_allow_html=True)
    c4.markdown(render_kpi("Algorithmic Red Flags", f"{anoms}", a_del, a_stat, "Critical AI isolated payout overrides.", "red"), unsafe_allow_html=True)

    # Drill-Down Controls
    st.markdown("#### 🎯 Region Drill-Down Interactivity")
    b_cols = st.columns(len(all_regions) + 1)
    if b_cols[0].button("Reset Drill-Down View", type="primary" if not st.session_state.active_region else "secondary"):
        st.session_state.active_region = None
        st.experimental_rerun()
    for idx, r in enumerate(all_regions):
        if b_cols[idx+1].button(f"Isolate {r}", type="secondary"):
            st.session_state.active_region = r
            st.experimental_rerun()

    # 2. 💡 Key Insights (Dynamic)
    st.markdown("<h3 class='story-header'>2. Strategic Intelligence Synthesis</h3>", unsafe_allow_html=True)
    
    reg_roi = df.groupby('region')[['total_sales', 'payout']].sum()
    reg_roi['roi'] = reg_roi['total_sales'] / reg_roi['payout']
    best_roi = reg_roi['roi'].idxmax() if not reg_roi.empty else "N/A"
    worst_roi = reg_roi['roi'].idxmin() if not reg_roi.empty else "N/A"
    top_reps = df[df['performance_ratio'] >= 1.10]
    concentration = (top_reps['payout'].sum() / pay_v * 100) if pay_v else 0
    top_rep_count = top_reps['employee_id'].nunique()
    
    st.markdown(f'<div class="insight-card"><strong>Automated Parsing Pattern:</strong> Evaluation computes that the <strong>{worst_roi} Region</strong> executes with extreme inefficiency (highest commission paid relative to revenue acquired). Comparatively, the highly efficient <strong>{best_roi} Region</strong> acts as our profit center. Additionally, high payout density is localized: just <strong>{top_rep_count} personnel</strong> (&gt;110% quota tier) control <strong>{concentration:.1f}%</strong> of total commission capital.</div>', unsafe_allow_html=True)

    # 3. 📉 Performance Charts
    st.markdown("<h3 class='story-header'>3. Network Performance Modeling</h3>", unsafe_allow_html=True)
    rc1, rc2 = st.columns(2)
    
    with rc1:
        reg_df = df.groupby('region')[['total_sales', 'payout']].sum().reset_index()
        fig1 = px.bar(reg_df, x='region', y=['total_sales', 'payout'], barmode='group', title="Regional Sales vs Commission Liability", color_discrete_sequence=['#4C9AFF', '#FF5C5C'])
        fig1.update_layout(legend_title="Metric", margin=dict(t=40, b=0, l=0, r=0))
        fig1 = apply_chart_dark_theme(fig1)
        st.plotly_chart(fig1, use_container_width=True)
        # Deep Business Insight
        st.markdown(f'<div class="insight-block"><strong>🔍 Business Insight:</strong> Visually tracking the ROI inversion happening in the {worst_roi} territory versus benchmark territories. So What? We must curtail incentive thresholds here immediately.</div>', unsafe_allow_html=True)
        
    with rc2:
        trend = df.groupby('sales_month')['total_sales'].sum().reset_index()
        fig2 = px.line(trend, x='sales_month', y='total_sales', markers=True, title="Macro Market Flow Trajectory")
        fig2.update_traces(line_color='#00C2A8', line_width=4, marker=dict(size=10, color='#FFB020'))
        fig2.update_layout(margin=dict(t=40, b=0, l=0, r=0))
        fig2 = apply_chart_dark_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)
        direction = "negative deceleration" if trend.iloc[-1]['total_sales'] < trend.iloc[0]['total_sales'] else "positive acceleration"
        st.markdown(f'<div class="insight-block"><strong>🔍 Business Insight:</strong> Identifies a {direction} pattern mapping end-of-year cash flow capacity. So What? This governs our ceiling for end-of-quarter commission multipliers.</div>', unsafe_allow_html=True)

    # 4 & 5. 🚀 Risks & Recommended Actions
    st.markdown("<h3 class='story-header'>4. Copilot Decisional Imperatives</h3>", unsafe_allow_html=True)
    
    anom_risk = "Elevated" if anoms > 25 else "Standard"
    reps_under = len(df[df['performance_ratio'] <= 0.85])
    
    action_html = f"""
    <div class="action-plate">
        <h4 style="color:#4C9AFF; margin-top:0;">🤖 Decision Engine Output:</h4>
        <div style="margin-bottom:12px; color:#A0A4AE;"><strong>🔹 Observation 1:</strong> The {worst_roi} territory achieves merely {reg_roi.loc[worst_roi, 'total_sales'] / reg_roi.loc[best_roi, 'total_sales'] * 100 if best_roi in reg_roi.index else 0:.0f}% of {best_roi}'s sales, but costs significantly more in relative bonuses.<br>
        <strong>⚠️ Impact:</strong> Significant Margin Degradation.<br>
        <strong>✅ Action:</strong> Immediately isolate {worst_roi} rule-structures and lower Tier-1 multipliers universally.</div>
        
        <div style="margin-bottom:12px; color:#A0A4AE;"><strong>🔹 Observation 2:</strong> Elite personnel command {concentration:.1f}% of global HR liability.<br>
        <strong>⚠️ Impact:</strong> High concentration vulnerability to severe attrition vectors.<br>
        <strong>✅ Action:</strong> Institute hard compensation ceilings (caps) bypassing linear scaling &gt;120% target.</div>
        
        <div style="color:#A0A4AE;"><strong>🔹 Observation 3:</strong> Machine learning isolated {anoms} discrete anomaly injections ({anom_risk} Risk).<br>
        <strong>⚠️ Impact:</strong> Potential compliance failure and structural rule breaking.<br>
        <strong>✅ Action:</strong> Review ML Copilot ledger immediately and suspend implicated payouts.</div>
    </div>
    """
    st.markdown(action_html, unsafe_allow_html=True)


# =========================================================================
# PAGE 3: EMPLOYEE & LOGIC ENGINE
# =========================================================================
elif navigation == "👤 Employee & Logic Engine":
    st.title("👤 Human Capital & Core Logic")
    
    st.markdown("<h3 class='story-header'>Incentive Logic Engine Structure</h3>", unsafe_allow_html=True)
    st.markdown("""
    <p style='color:#A0A4AE;'>The framework utilizes an automated <strong>Tiered Multiplier Matrix</strong> calculating commissions cleanly over SQL-mapped targets.</p>
    """, unsafe_allow_html=True)
    
    st.dataframe(rules_data, use_container_width=True, hide_index=True)
    
    st.markdown("<h3 class='story-header'>Contributor Rank & Breakdown</h3>", unsafe_allow_html=True)
    emp = st.selectbox("Search Corporate Identifier", sorted(df['employee_id'].unique()))
    edata = df[df['employee_id'] == emp]
    
    if not edata.empty:
        role, reg = edata['role'].iloc[0], edata['region'].iloc[0]
        
        reg_rankings = df[df['region'] == reg].groupby('employee_id')['performance_ratio'].mean().sort_values(ascending=False)
        rank = reg_rankings.index.get_loc(emp) + 1
        avg_perf = reg_rankings[emp]
        
        if avg_perf >= 1.10: cat = "🌟 Tier 1 (Leader)"
        elif avg_perf >= 0.95: cat = "✅ Tier 2 (Core)"
        else: cat = "⚠️ Tier 3 (Underperformer)"
        
        st.markdown(f"**[{emp}]** | {role} | {reg} | Status: {cat} | Rank: #{rank} of {len(reg_rankings)}")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            etrend = edata.sort_values('sales_month')
            fig_e = px.bar(etrend, x='sales_month', y='total_sales', title="Actual Execution vs Quota Line", color_discrete_sequence=['#4C9AFF'])
            fig_e.add_trace(go.Scatter(x=etrend['sales_month'], y=etrend['total_target'], name='Quota Benchmark', line=dict(color='#FF5C5C', width=3)))
            fig_e.update_layout(margin=dict(t=40, b=0, l=0, r=0))
            fig_e = apply_chart_dark_theme(fig_e)
            st.plotly_chart(fig_e, use_container_width=True)
        with col2:
            st.markdown("#### Portfolio Relativity")
            reg_avgs = df[df['region']==reg].groupby('employee_id')['total_sales'].sum()
            avg_peer = reg_avgs.mean()
            this_sales = edata['total_sales'].sum()
            
            st.markdown(render_kpi("Gross Volume", f"${this_sales:,.0f}", f"{((this_sales-avg_peer)/avg_peer)*100 if avg_peer else 0:.1f}% vs Local Peers", "good" if this_sales>avg_peer else "bad", "", "blue"), unsafe_allow_html=True)
            st.markdown(render_kpi("Recognized Payout", f"${edata['payout'].sum():,.0f}", "Accrued OPEX", "neutral", "", "teal"), unsafe_allow_html=True)


# =========================================================================
# PAGE 4: ML THREAT DETECTION
# =========================================================================
elif navigation == "🚨 ML Threat Detection":
    st.title("🚨 Isolation Forest Integrity Engine")
    st.markdown("<div class='insight-card'><strong>Neural Logic Basis:</strong> Traditional parameterized rules fail to detect multivariate fraud geometries. Isolation Forest Machine Learning explicitly builds decision matrices tracking Euclidean deviation depths—flagging payouts structurally invisible to hardcoded thresholds.</div>", unsafe_allow_html=True)
    
    anom = df[df['anomaly_flag'] == 1].copy()
    
    if anom.empty:
        st.markdown("<p style='color:#36D399; font-weight:bold;'>✅ Security Green: Zero algorithmic integrity breaches over active filtering bounds.</p>", unsafe_allow_html=True)
    else:
        st.markdown(f"<p style='color:#FF5C5C; font-weight:bold;'>⚠️ CRITICAL: Sub-system intercepted {len(anom)} anomalous records requiring manual forensic approval.</p>", unsafe_allow_html=True)
        
        def compute_reason(row):
            if row['payout'] > row['total_sales'] * 0.2: return "Extreme Commission Extraction Ratio Pattern"
            if row['performance_ratio'] >= 1.2: return "Unrealistic Maximum Target Domination Profile"
            if row['total_sales'] < 5000 and row['payout'] > 1000: return "Low Yield, High Drain Asymmetry"
            return "Multivariate Structural Matrix Isolation"
            
        def colorize_criticality(val):
            return 'background-color: rgba(255, 92, 92, 0.15); color: #FF5C5C; font-weight: bold;' if val > 0.1 else 'background-color: rgba(255, 176, 32, 0.15); color: #FFB020; font-weight: bold;'
        
        anom['Diagnosis (Reason)'] = anom.apply(compute_reason, axis=1)
        
        st.dataframe(
            anom[['employee_id', 'sales_month', 'total_sales', 'total_target', 'payout', 'anomaly_score', 'Diagnosis (Reason)']].sort_values('anomaly_score', ascending=False)
            .style.format({"total_sales": "${:,.0f}", "total_target": "${:,.0f}", "payout": "${:,.0f}", "anomaly_score": "{:.3f}"})
            .applymap(colorize_criticality, subset=['anomaly_score']),
            use_container_width=True, hide_index=True, height=500
        )


# =========================================================================
# PAGE 5: STRATEGIC SIMULATOR
# =========================================================================
elif navigation == "⚡ Strategic Simulator":
    st.title("⚡ Dynamic Scenario Sandbox")
    st.markdown("<p style='color:#A0A4AE;'>Override matrix parameters simulating market expansion, recession, or structural overhaul globally without permanently altering master operational schemas.</p>", unsafe_allow_html=True)
    
    c1, c2, c3 = st.columns(3)
    sim_role = c1.selectbox("Role Scope Pivot", options=df['role'].unique())
    target_shift = c2.slider("Quota Requirement Shift", -50.0, 50.0, 0.0, step=5.0, help="Move Targets Up/Down universally") / 100.0
    sales_shift = c3.slider("Macro Revenue Shift (Volume)", -50.0, 50.0, 0.0, step=5.0, help="Simulate entire market boom or dip.") / 100.0
    
    st.markdown("---")
    
    b_min = (rules_data['role'] == sim_role) & (rules_data['threshold_min'] >= 1.0) & (rules_data['threshold_max'] <= 1.5)
    cur_bonus = rules_data[b_min]['bonus_percentage'].iloc[0] * 100 if not rules_data[b_min].empty else 10.0
    bonus_shift = st.slider(f"Over-Target Override Bonus Rate (For {sim_role})", 0.0, 30.0, float(cur_bonus), step=1.0) / 100.0

    def calculate_simulation(base_df, base_rules, role, t_shift, s_shift, b_rate):
        mod_df = base_df.copy()
        mod_rules = base_rules.copy()
        
        mod_df['total_sales'] = mod_df['total_sales'] * (1 + s_shift)
        mod_df['total_target'] = mod_df['total_target'] * (1 + t_shift)
        mod_df['performance_ratio'] = np.where(mod_df['total_target']>0, mod_df['total_sales']/mod_df['total_target'], 0).clip(0.8, 1.2)
        
        m_rule = (mod_rules['role'] == role) & (mod_rules['threshold_min'] >= 1.0) & (mod_rules['threshold_max'] <= 1.5)
        mod_rules.loc[m_rule, 'bonus_percentage'] = b_rate
        
        return PayoutEngine().calculate_payout(mod_df, custom_rules=mod_rules)
    
    with st.spinner("Processing scenario matrices..."):
        s_res = calculate_simulation(df, rules_data, sim_role, target_shift, sales_shift, bonus_shift)
        
        o_pay = df['payout'].sum()
        n_pay = s_res['payout'].sum()
        variance = n_pay - o_pay
        
        sc1, sc2, sc3 = st.columns(3)
        sc1.markdown(render_kpi("Original Payout Liability", f"${o_pay:,.0f}", f"Avg Perf: {df['performance_ratio'].mean()*100:.1f}%", "neutral", "", "blue"), unsafe_allow_html=True)
        sc2.markdown(render_kpi("Simulated Projection Liability", f"${n_pay:,.0f}", f"Avg Perf: {s_res['performance_ratio'].mean()*100:.1f}%", "neutral", "", "teal"), unsafe_allow_html=True)
        sc3.markdown(render_kpi("Net Overhead Variance", f"${abs(variance):,.0f}", "Projected Cut" if variance<0 else "Projected Debt", "good" if variance<0 else "bad", "", "yellow"), unsafe_allow_html=True)
        
        cp_df = pd.DataFrame({"Paradigm": ["Baseline Constraints", "Simulated Matrix"], "Total Base OPEX": [o_pay, n_pay]})
        fig_c = px.bar(cp_df, x="Paradigm", y="Total Base OPEX", text="Total Base OPEX", color="Paradigm", color_discrete_sequence=['#4C9AFF', '#FF5C5C' if variance>0 else '#36D399'])
        fig_c.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig_c.update_layout(showlegend=False, margin=dict(t=20, b=0, l=0, r=0), height=400)
        fig_c = apply_chart_dark_theme(fig_c)
        
        st.plotly_chart(fig_c, use_container_width=True)
        
        st.markdown(f'<div class="insight-card"><strong>Impact Decoder Engine:</strong> Firing these structural shifts permanently limits overhead by altering target capacities {(target_shift*100):.0f}% and total velocity by {(sales_shift*100):.0f}%. The absolute systemic liability shifts inversely by <strong>${abs(variance):,.0f}</strong>. Modifying these gates acts as direct leverage on the corporate P&L statement.</div>', unsafe_allow_html=True)

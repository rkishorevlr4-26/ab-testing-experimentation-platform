import streamlit as st
import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, proportion_confint
import plotly.graph_objects as go

st.set_page_config(page_title="A/B Testing Platform", layout="wide")

st.title("🧪 End-to-End A/B Testing & Experimentation Platform")
st.markdown("Upload an A/B test CSV (`user_id`, `group`, `landing_page`, `converted`) to audit data quality, check for Sample Ratio Mismatch (SRM), and make a statistically sound **Ship / Don't Ship** decision.")

uploaded_file = st.file_uploader("Upload ab_data.csv", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # --- 1. DATA CLEANING ---
    raw_rows = len(df)
    valid_mask = (
        ((df['group'] == 'control') & (df['landing_page'] == 'old_page')) |
        ((df['group'] == 'treatment') & (df['landing_page'] == 'new_page'))
    )
    mismatched_removed = int((~valid_mask).sum())
    clean_df = df[valid_mask]

    dup_removed = int(clean_df.duplicated(subset=['user_id'], keep='first').sum())
    clean_df = clean_df.drop_duplicates(subset=['user_id'], keep='first')

    # --- 2. SRM CHECK (Chi-Square) ---
    counts = clean_df['group'].value_counts().reindex(['control', 'treatment'])
    observed = counts.values
    expected = np.array([0.5, 0.5]) * observed.sum()
    chi2_stat, srm_p = stats.chisquare(f_obs=observed, f_exp=expected)
    srm_pass = srm_p >= 0.01

    # --- 3. HYPOTHESIS TEST (Two-Proportion Z-Test) ---
    alpha = st.sidebar.slider("Significance Level (Alpha)", 0.01, 0.10, 0.05, 0.01)

    c_buyers = int(clean_df[clean_df['group'] == 'control']['converted'].sum())
    t_buyers = int(clean_df[clean_df['group'] == 'treatment']['converted'].sum())
    c_users = int(observed[0])
    t_users = int(observed[1])

    c_rate = c_buyers / c_users
    t_rate = t_buyers / t_users
    lift = ((t_rate - c_rate) / c_rate) * 100

    z_stat, p_val = proportions_ztest([t_buyers, c_buyers], [t_users, c_users])

    # 95% Confidence Intervals
    ci_low, ci_high = proportion_confint([c_buyers, t_buyers], [c_users, t_users], alpha=alpha)

    # --- DISPLAY: DECISION BANNER ---
    st.subheader("1. Final Experiment Decision")
    if not srm_pass:
        st.error(f"🚨 EXPERIMENT INVALID: Sample Ratio Mismatch detected (SRM p-value = {srm_p:.4f}). Fix traffic split before deciding.")
    elif p_val < alpha and t_rate > c_rate:
        st.success(f"✅ SHIP IT! Treatment beats Control by {lift:+.2f}% (p-value = {p_val:.4f} < {alpha}).")
    elif p_val < alpha and t_rate < c_rate:
        st.error(f"❌ DO NOT SHIP! Treatment performs significantly WORSE than Control ({lift:+.2f}%, p-value = {p_val:.4f}).")
    else:
        st.warning(f"⏸️ DO NOT SHIP (No Real Difference): Observed lift is {lift:+.2f}%, which is likely random noise (p-value = {p_val:.4f} >= {alpha}).")

    # --- DISPLAY: KEY METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Control Conversion", f"{c_rate:.2%}", f"{c_users:,} users")
    col2.metric("Treatment Conversion", f"{t_rate:.2%}", f"{lift:+.2f}% relative lift")
    col3.metric("Z-Test P-Value", f"{p_val:.4f}", f"Alpha = {alpha}")
    col4.metric("SRM Check", "PASS" if srm_pass else "FAIL", f"p = {srm_p:.4f}")

    # --- DISPLAY: CONFIDENCE INTERVAL CHART ---
    st.subheader("2. Conversion Rate Comparison (with Confidence Intervals)")
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Control (Old Page)", "Treatment (New Page)"],
        y=[c_rate * 100, t_rate * 100],
        error_y=dict(
            type='data',
            array=[(ci_high[0] - c_rate) * 100, (ci_high[1] - t_rate) * 100],
            arrayminus=[(c_rate - ci_low[0]) * 100, (t_rate - ci_low[1]) * 100],
            visible=True
        ),
        marker_color=["#636EFA", "#00CC96"]
    ))
    fig.update_layout(yaxis_title="Conversion Rate (%)", height=400)
    st.plotly_chart(fig, use_container_width=True)

    # --- DISPLAY: DATA AUDIT ---
    with st.expander("🔍 View Data Cleaning Audit Log"):
        st.write(f"- **Raw rows uploaded:** {raw_rows:,}")
        st.write(f"- **Mismatched rows removed:** {mismatched_removed:,}")
        st.write(f"- **Duplicate user_ids removed:** {dup_removed:,}")
        st.write(f"- **Final clean users analyzed:** {len(clean_df):,}")
else:
    st.info("👆 Upload `ab_data.csv` above to run the full A/B test analysis.")

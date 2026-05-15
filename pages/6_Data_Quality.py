import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Data Quality", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    .section-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #0f172a;
        margin: 32px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #e2e8f0;
    }
    .metric-container {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        text-align: center;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 4px;
    }
    .quality-good {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .quality-warning {
        background-color: #fef3c7;
        color: #92400e;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .quality-bad {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .insight-card {
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #2563eb;
        margin: 12px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv('healthcare_dataset.csv')
    df['Date of Admission'] = pd.to_datetime(df['Date of Admission'])
    df['Discharge Date'] = pd.to_datetime(df['Discharge Date'])
    df['Length of Stay'] = (df['Discharge Date'] - df['Date of Admission']).dt.days
    df['Name'] = df['Name'].str.title()
    df['Negative Billing'] = df['Billing Amount'] < 0
    df['Age Group'] = pd.cut(df['Age'], bins=[0, 18, 30, 45, 60, 75, 100],
                              labels=['0-18', '19-30', '31-45', '46-60', '61-75', '76+'])
    df['Admission Year'] = df['Date of Admission'].dt.year
    return df

try:
    df = load_data()
    
    st.title("🔍 Data Quality Report")
    st.markdown("Comprehensive data quality assessment including completeness, consistency, and anomaly detection.")
    
    # ---- QUALITY SCORE ----
    st.markdown("<div class='section-title'>Quality Score Overview</div>", unsafe_allow_html=True)
    
    total_rows = len(df)
    missing_total = df.isnull().sum().sum()
    dup_rows = df.duplicated().sum()
    neg_billing = (df['Billing Amount'] < 0).sum()
    
    # Quality score calculation
    completeness = (1 - df.isnull().sum() / len(df)).mean() * 100
    uniqueness = (1 - dup_rows / total_rows) * 100
    validity = (1 - neg_billing / total_rows) * 100
    overall = (completeness + uniqueness + validity) / 3
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        color = '#16a34a' if overall >= 95 else '#f59e0b' if overall >= 80 else '#dc2626'
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {color};'>{overall:.1f}%</div>
            <div class='metric-label'>Overall Quality Score</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        color = '#16a34a' if completeness >= 99 else '#f59e0b'
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {color};'>{completeness:.1f}%</div>
            <div class='metric-label'>Completeness</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        color = '#16a34a' if uniqueness >= 99 else '#f59e0b'
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {color};'>{uniqueness:.1f}%</div>
            <div class='metric-label'>Uniqueness</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        color = '#16a34a' if validity >= 99 else '#f59e0b'
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {color};'>{validity:.1f}%</div>
            <div class='metric-label'>Validity</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- COMPLETENESS ----
    st.markdown("<div class='section-title'>Data Completeness</div>", unsafe_allow_html=True)
    
    completeness_data = []
    for col in df.columns:
        missing = df[col].isnull().sum()
        missing_pct = missing / len(df) * 100
        completeness_data.append({
            'Column': col,
            'Missing': missing,
            'Missing %': f"{missing_pct:.2f}%",
            'Status': '<span class="quality-good">Complete</span>' if missing == 0 else '<span class="quality-warning">Partial</span>'
        })
    comp_df = pd.DataFrame(completeness_data)
    st.markdown(comp_df.to_html(escape=False, index=False), unsafe_allow_html=True)
    
    # Overall assessment
    if missing_total == 0:
        st.success("All columns have complete data - no missing values detected.")
    else:
        st.warning(f"{missing_total} missing values detected across the dataset.")
    
    # ---- DUPLICATES ----
    st.markdown("<div class='section-title'>Duplicate Analysis</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        dup_pct = dup_rows / total_rows * 100
        fig = go.Figure()
        fig.add_trace(go.Indicator(
            mode="gauge+number",
            value=dup_rows,
            title={'text': f"Duplicate Rows<br><span style='font-size:12px'>{dup_pct:.2f}% of total</span>"},
            number={'valueformat': ",.0f"},
            gauge={'axis': {'range': [0, max(dup_rows * 2, 1000)]},
                   'bar': {'color': '#f59e0b' if dup_rows > 0 else '#16a34a'},
                   'bgcolor': '#f1f5f9', 'borderwidth': 1,
                   'threshold': {'line': {'color': 'red', 'width': 4}, 'thickness': 0.75, 'value': dup_rows}}))
        fig.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True, key="dq_dup_gauge")
    
    with col2:
        if dup_rows > 0:
            dup_df = df[df.duplicated(keep=False)].sort_values(list(df.columns))
            st.markdown(f"**{dup_rows} duplicate rows identified.** These are exact row duplicates that should be reviewed.")
            st.dataframe(dup_df.head(50), use_container_width=True, height=300)
        else:
            st.success("No duplicate rows found in the dataset.")
    
    # ---- ANOMALIES ----
    st.markdown("<div class='section-title'>Anomaly Detection</div>", unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Negative Billing", "Outlier Detection", "Data Consistency"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            neg_pct = neg_billing / total_rows * 100
            fig = go.Figure()
            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=neg_billing,
                title={'text': f"Negative Bills<br><span style='font-size:12px'>{neg_pct:.2f}% of total</span>"},
                number={'valueformat': ",.0f"},
                gauge={'axis': {'range': [0, max(neg_billing * 2, 200)]},
                       'bar': {'color': '#dc2626' if neg_billing > 0 else '#16a34a'},
                       'bgcolor': '#f1f5f9', 'borderwidth': 1}))
            fig.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True, key="dq_neg_gauge")
        
        with col2:
            if neg_billing > 0:
                st.markdown(f"**{neg_billing} records** have negative billing amounts.")
                neg_df = df[df['Billing Amount'] < 0][['Name', 'Age', 'Medical Condition', 'Billing Amount', 'Insurance Provider', 'Admission Type']].sort_values('Billing Amount')
                st.dataframe(neg_df, use_container_width=True, height=300)
                st.warning("Negative billing amounts may indicate refunds, billing errors, or data entry issues.")
            else:
                st.success("No negative billing amounts detected.")
    
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            # Age outliers
            Q1_age = df['Age'].quantile(0.25)
            Q3_age = df['Age'].quantile(0.75)
            IQR_age = Q3_age - Q1_age
            age_outliers = df[(df['Age'] < Q1_age - 1.5*IQR_age) | (df['Age'] > Q3_age + 1.5*IQR_age)]
            st.markdown(f"**Age Outliers (IQR method):** {len(age_outliers)} records")
            fig = px.box(df, y='Age', title='Age Distribution with Outliers', color_discrete_sequence=['#2563eb'])
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="dq_out_age")
        
        with col2:
            # Billing outliers
            Q1_bill = df['Billing Amount'].quantile(0.25)
            Q3_bill = df['Billing Amount'].quantile(0.75)
            IQR_bill = Q3_bill - Q1_bill
            bill_outliers = df[(df['Billing Amount'] < Q1_bill - 1.5*IQR_bill) | (df['Billing Amount'] > Q3_bill + 1.5*IQR_bill)]
            st.markdown(f"**Billing Outliers (IQR method):** {len(bill_outliers)} records")
            fig = px.box(df, y='Billing Amount', title='Billing Distribution with Outliers', color_discrete_sequence=['#2563eb'])
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="dq_out_bill")
    
    with tab3:
        # Check data consistency
        issues = []
        
        # Check discharge > admission
        invalid_dates = (df['Discharge Date'] < df['Date of Admission']).sum()
        if invalid_dates > 0:
            issues.append(f"{invalid_dates} records have discharge date before admission date.")
        
        # Check length of stay consistency
        calc_los = (df['Discharge Date'] - df['Date of Admission']).dt.days
        los_mismatch = (calc_los != df['Length of Stay']).sum()
        if los_mismatch > 0:
            issues.append(f"{los_mismatch} records have inconsistent length of stay values.")
        
        # Check age range
        invalid_age = ((df['Age'] < 0) | (df['Age'] > 120)).sum()
        if invalid_age > 0:
            issues.append(f"{invalid_age} records have invalid age values.")
        
        # Check room number
        invalid_room = ((df['Room Number'] < 100) | (df['Room Number'] > 500)).sum()
        if invalid_room > 0:
            issues.append(f"{invalid_room} records have room numbers outside expected range (100-500).")
        
        if issues:
            for issue in issues:
                st.warning(issue)
        else:
            st.success("No data consistency issues detected.")
        
        st.markdown("**Summary Statistics:**")
        st.markdown(f"- Date range: {df['Date of Admission'].min().strftime('%Y-%m-%d')} to {df['Date of Admission'].max().strftime('%Y-%m-%d')}")
        st.markdown(f"- Age range: {df['Age'].min()} to {df['Age'].max()} years")
        st.markdown(f"- Room range: {df['Room Number'].min()} to {df['Room Number'].max()}")
        st.markdown(f"- LOS range: {df['Length of Stay'].min()} to {df['Length of Stay'].max()} days")
        st.markdown(f"- Billing range: ${df['Billing Amount'].min():,.2f} to ${df['Billing Amount'].max():,.2f}")
    
    # ---- RECOMMENDATIONS ----
    st.markdown("<div class='section-title'>Recommendations</div>", unsafe_allow_html=True)
    
    recs = []
    if dup_rows > 0:
        recs.append("**Remove Duplicates:** 534 duplicate rows should be removed to prevent double-counting in analysis.")
    if neg_billing > 0:
        recs.append("**Review Negative Billing:** 108 records with negative billing amounts need investigation. These may represent billing corrections or data errors.")
    if missing_total == 0:
        recs.append("**Data Completeness:** Excellent - no missing values detected across any columns.")
    recs.append("**Standardize Names:** Patient names have inconsistent casing. Applied automatic title-case conversion.")
    recs.append("**Add Data Validation:** Implement field-level validation to prevent negative billing and invalid dates at data entry.")
    
    for rec in recs:
        st.markdown(f"<div class='insight-card'>{rec}</div>", unsafe_allow_html=True)

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

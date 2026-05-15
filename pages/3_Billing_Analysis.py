import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Billing Analysis", page_icon="💰", layout="wide")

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
        color: #0f172a;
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
    df['Billing Category'] = pd.cut(df['Billing Amount'],
                                     bins=[-float('inf'), 0, 15000, 30000, 45000, float('inf')],
                                     labels=['Negative', 'Low (<$15K)', 'Medium ($15K-$30K)', 
                                            'High ($30K-$45K)', 'Very High (>$45K)'])
    return df

try:
    df = load_data()
    
    st.title("💰 Billing & Financial Analysis")
    st.markdown("Comprehensive analysis of billing patterns, insurance coverage, and financial metrics.")
    
    # ---- FILTERS ----
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        f_condition = st.multiselect("Condition", options=sorted(df['Medical Condition'].unique()), default=[])
    with col2:
        f_insurance = st.multiselect("Insurance", options=sorted(df['Insurance Provider'].unique()), default=[])
    with col3:
        f_admission = st.multiselect("Admission Type", options=sorted(df['Admission Type'].unique()), default=[])
    with col4:
        f_gender = st.multiselect("Gender", options=sorted(df['Gender'].unique()), default=[])
    
    filtered = df.copy()
    if f_condition:
        filtered = filtered[filtered['Medical Condition'].isin(f_condition)]
    if f_insurance:
        filtered = filtered[filtered['Insurance Provider'].isin(f_insurance)]
    if f_admission:
        filtered = filtered[filtered['Admission Type'].isin(f_admission)]
    if f_gender:
        filtered = filtered[filtered['Gender'].isin(f_gender)]
    
    # ---- FINANCIAL KPIs ----
    st.markdown("<div class='section-title'>Financial Overview</div>", unsafe_allow_html=True)
    
    total_revenue = filtered['Billing Amount'].sum()
    avg_billing = filtered['Billing Amount'].mean()
    median_billing = filtered['Billing Amount'].median()
    std_billing = filtered['Billing Amount'].std()
    neg_count = (filtered['Billing Amount'] < 0).sum()
    neg_value = filtered[filtered['Billing Amount'] < 0]['Billing Amount'].sum()
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${total_revenue/1e6:.1f}M</div>
            <div class='metric-label'>Total Revenue</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${avg_billing:,.0f}</div>
            <div class='metric-label'>Mean Billing</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${median_billing:,.0f}</div>
            <div class='metric-label'>Median Billing</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${std_billing:,.0f}</div>
            <div class='metric-label'>Std Deviation</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {'#dc2626' if neg_count > 0 else '#16a34a'};'>{neg_count}</div>
            <div class='metric-label'>Negative Bills</div>
        </div>
        """, unsafe_allow_html=True)
    with col6:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: #dc2626;'>${neg_value:,.0f}</div>
            <div class='metric-label'>Negative Total</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- BILLING BREAKDOWN ----
    st.markdown("<div class='section-title'>Billing Breakdown</div>", unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4 = st.tabs(["By Condition", "By Insurance", "By Admission Type", "By Demographics"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            billing_by_cond = filtered.groupby('Medical Condition')['Billing Amount'].agg(['sum', 'mean', 'median', 'count']).round(0).reset_index()
            billing_by_cond.columns = ['Condition', 'Total Revenue', 'Mean', 'Median', 'Count']
            billing_by_cond = billing_by_cond.sort_values('Total Revenue', ascending=True)
            fig = px.bar(billing_by_cond, y='Condition', x='Total Revenue', orientation='h',
                         color='Total Revenue', color_continuous_scale='Blues',
                         title='<b>Total Revenue by Condition</b>', text='Total Revenue')
            fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key="bill_cond_rev")
        with col2:
            fig = px.box(filtered, x='Medical Condition', y='Billing Amount',
                         color='Medical Condition', color_discrete_sequence=px.colors.sequential.Blues_r,
                         title='<b>Billing Distribution by Condition</b>')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_cond_box")
    
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            ins_stats = filtered.groupby('Insurance Provider')['Billing Amount'].agg(['sum', 'mean', 'median', 'count']).round(0).reset_index()
            ins_stats.columns = ['Provider', 'Total Revenue', 'Mean', 'Median', 'Count']
            fig = px.bar(ins_stats, x='Provider', y='Total Revenue', color='Provider',
                         color_discrete_sequence=px.colors.sequential.Blues_r,
                         title='<b>Total Revenue by Insurance Provider</b>', text='Total Revenue')
            fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_ins_rev")
        with col2:
            fig = px.box(filtered, x='Insurance Provider', y='Billing Amount',
                         color='Insurance Provider', color_discrete_sequence=px.colors.sequential.Blues_r,
                         title='<b>Billing by Insurance Provider</b>')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_ins_box")
    
    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            adm_stats = filtered.groupby('Admission Type')['Billing Amount'].agg(['sum', 'mean', 'median', 'count']).round(0).reset_index()
            adm_stats.columns = ['Type', 'Total Revenue', 'Mean', 'Median', 'Count']
            colors_adm = ['#1e3a5f', '#2563eb', '#60a5fa']
            fig = px.bar(adm_stats, x='Type', y='Total Revenue', color='Type',
                         color_discrete_sequence=colors_adm,
                         title='<b>Revenue by Admission Type</b>', text='Total Revenue')
            fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_adm_rev")
        with col2:
            colors_adm = ['#1e3a5f', '#2563eb', '#60a5fa']
            fig = px.box(filtered, x='Admission Type', y='Billing Amount',
                         color='Admission Type', color_discrete_sequence=colors_adm,
                         title='<b>Billing by Admission Type</b>')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_adm_box")
    
    with tab4:
        col1, col2 = st.columns(2)
        with col1:
            # By gender
            gender_stats = filtered.groupby('Gender')['Billing Amount'].agg(['sum', 'mean']).round(0).reset_index()
            gender_stats.columns = ['Gender', 'Total Revenue', 'Mean']
            fig = px.bar(gender_stats, x='Gender', y=['Total Revenue'], color='Gender',
                         barmode='group', color_discrete_sequence=['#64748b', '#2563eb'],
                         title='<b>Revenue by Gender</b>', text_auto='.2s')
            fig.update_traces(texttemplate='$%{y:,.0f}', textposition='outside')
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5, legend_title_text='')
            st.plotly_chart(fig, use_container_width=True, key="bill_gen")
        with col2:
            # By age group
            age_stats = filtered.groupby('Age Group')['Billing Amount'].agg(['sum', 'mean']).round(0).reset_index()
            age_stats.columns = ['Age Group', 'Total Revenue', 'Mean']
            fig = px.bar(age_stats, x='Age Group', y='Total Revenue',
                         color='Age Group', color_discrete_sequence=px.colors.sequential.Blues_r,
                         title='<b>Revenue by Age Group</b>', text='Total Revenue')
            fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                             paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="bill_age")
    
    # ---- BILLING CATEGORIES ----
    st.markdown("<div class='section-title'>Billing Categories</div>", unsafe_allow_html=True)
    
    cat_counts = filtered['Billing Category'].value_counts().reset_index()
    cat_counts.columns = ['Category', 'Count']
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(cat_counts, x='Category', y='Count', color='Category',
                     color_discrete_sequence=['#dc2626', '#93c5fd', '#60a5fa', '#2563eb', '#1e3a5f'],
                     title='<b>Distribution by Billing Category</b>', text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="bill_cat")
    with col2:
        fig = px.sunburst(filtered, path=['Billing Category', 'Medical Condition'], 
                          values='Billing Amount', color='Billing Category',
                          color_discrete_sequence=['#dc2626', '#93c5fd', '#60a5fa', '#2563eb', '#1e3a5f'],
                          title='<b>Billing Categories by Condition</b>')
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="bill_sunburst")
    
    # ---- DETAILED TABLE ----
    st.markdown("<div class='section-title'>Detailed Billing Summary</div>", unsafe_allow_html=True)
    
    summary = filtered.groupby(['Medical Condition', 'Insurance Provider']).agg({
        'Billing Amount': ['sum', 'mean', 'median', 'std', 'count'],
        'Length of Stay': 'mean'
    }).round(2)
    summary.columns = ['Total Revenue', 'Mean Billing', 'Median Billing', 'Std Dev', 'Patient Count', 'Avg Stay']
    summary = summary.reset_index()
    st.dataframe(summary, use_container_width=True, height=400)
    
    csv = summary.to_csv(index=False)
    st.download_button("Download Summary CSV", csv, "billing_summary.csv", "text/csv")

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

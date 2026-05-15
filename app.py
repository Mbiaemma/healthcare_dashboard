import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Page config
st.set_page_config(
    page_title="HealthPulse Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---- CUSTOM CSS ----
st.markdown("""
<style>
    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e3a5f 100%);
    }
    [data-testid="stSidebar"] .css-1d391kg {
        background: transparent;
    }
    
    /* Metric cards */
    .metric-container {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03);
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
    .metric-delta {
        font-size: 0.8rem;
        font-weight: 500;
        margin-top: 4px;
    }
    
    /* Section headers */
    .section-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #0f172a;
        margin: 32px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #e2e8f0;
    }
    
    /* Insight cards */
    .insight-card {
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #2563eb;
        margin: 12px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* Data quality badges */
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
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2563eb !important;
        color: white !important;
    }
    
    /* Sidebar nav buttons */
    .stButton button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
        padding: 10px 16px;
        background-color: rgba(255,255,255,0.1);
        color: #e2e8f0;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .stButton button:hover {
        background-color: rgba(255,255,255,0.2);
        color: white;
        border-color: rgba(255,255,255,0.3);
    }
</style>
""", unsafe_allow_html=True)

# ---- DATA LOADING ----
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
    df['Admission Month'] = df['Date of Admission'].dt.month
    df['Month Name'] = df['Date of Admission'].dt.month_name()
    df['Quarter'] = df['Date of Admission'].dt.quarter
    df['Day of Week'] = df['Date of Admission'].dt.day_name()
    return df

# ---- SIDEBAR ----
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <div style="font-size: 2.5rem;">🏥</div>
        <div style="font-size: 1.3rem; font-weight: 800; color: white; margin-top: 8px;">HealthPulse</div>
        <div style="font-size: 0.75rem; color: #94a3b8; margin-top: 4px;">Healthcare Analytics Dashboard</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color: rgba(255,255,255,0.2); margin: 16px 0;'>", unsafe_allow_html=True)
    
    # Try to load data for filter population
    try:
        df_sidebar = load_data()
        
        st.markdown("<p style='color: #94a3b8; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em;'>Filters</p>", unsafe_allow_html=True)
        
        selected_gender = st.multiselect("Gender", options=sorted(df_sidebar['Gender'].unique()), default=[])
        selected_condition = st.multiselect("Medical Condition", options=sorted(df_sidebar['Medical Condition'].unique()), default=[])
        selected_admission = st.multiselect("Admission Type", options=sorted(df_sidebar['Admission Type'].unique()), default=[])
        selected_insurance = st.multiselect("Insurance", options=sorted(df_sidebar['Insurance Provider'].unique()), default=[])
        age_range = st.slider("Age Range", min_value=int(df_sidebar['Age'].min()), max_value=int(df_sidebar['Age'].max()), 
                             value=(int(df_sidebar['Age'].min()), int(df_sidebar['Age'].max())))
        
        if st.button("Reset Filters", key="reset"):
            st.rerun()
    except:
        st.info("Load data to enable filters")
    
    st.markdown("""
    <div style="position: fixed; bottom: 20px; left: 20px; right: 20px;">
        <hr style='border-color: rgba(255,255,255,0.2);'>
        <p style='color: #64748b; font-size: 0.7rem; text-align: center;'>HealthPulse v1.0<br>Healthcare Data Analytics</p>
    </div>
    """, unsafe_allow_html=True)

# ---- MAIN CONTENT ----
st.markdown("""
<div style="text-align: center; padding: 40px 0;">
    <div style="font-size: 3rem;">🏥</div>
    <h1 style="font-size: 2.5rem; font-weight: 800; color: #0f172a; margin: 16px 0 8px 0;">HealthPulse Analytics</h1>
    <p style="font-size: 1.1rem; color: #64748b; max-width: 600px; margin: 0 auto;">
        Comprehensive Healthcare Data Intelligence Platform. Explore patient demographics, 
        clinical outcomes, billing patterns, and operational insights across your healthcare network.
    </p>
</div>
""", unsafe_allow_html=True)

try:
    df = load_data()
    
    # Apply filters
    df_filtered = df.copy()
    if selected_gender:
        df_filtered = df_filtered[df_filtered['Gender'].isin(selected_gender)]
    if selected_condition:
        df_filtered = df_filtered[df_filtered['Medical Condition'].isin(selected_condition)]
    if selected_admission:
        df_filtered = df_filtered[df_filtered['Admission Type'].isin(selected_admission)]
    if selected_insurance:
        df_filtered = df_filtered[df_filtered['Insurance Provider'].isin(selected_insurance)]
    df_filtered = df_filtered[(df_filtered['Age'] >= age_range[0]) & (df_filtered['Age'] <= age_range[1])]
    
    # ---- KPI CARDS ----
    st.markdown("<div class='section-title'>Key Performance Indicators</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{len(df_filtered):,}</div>
            <div class='metric-label'>Total Patients</div>
            <div class='metric-delta' style='color: #2563eb;'>{len(df_filtered)/len(df)*100:.1f}% of dataset</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${df_filtered['Billing Amount'].mean()/1000:.1f}K</div>
            <div class='metric-label'>Avg. Billing</div>
            <div class='metric-delta' style='color: #2563eb;'>${df_filtered['Billing Amount'].median():,.0f} median</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{df_filtered['Length of Stay'].mean():.1f}</div>
            <div class='metric-label'>Avg. Length of Stay</div>
            <div class='metric-delta' style='color: #2563eb;'>{df_filtered['Length of Stay'].median():.0f} days median</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        age_avg = df_filtered['Age'].mean()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{age_avg:.0f}</div>
            <div class='metric-label'>Avg. Patient Age</div>
            <div class='metric-delta' style='color: #2563eb;'>{df_filtered['Age'].min()}-{df_filtered['Age'].max()} range</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- MAIN DASHBOARD CHARTS ----
    st.markdown("<div class='section-title'>Demographic & Clinical Overview</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Medical Condition distribution
        cond_counts = df_filtered['Medical Condition'].value_counts().reset_index()
        cond_counts.columns = ['Condition', 'Count']
        colors_cond = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#dbeafe', '#eff6ff']
        fig = px.bar(cond_counts, x='Condition', y='Count', color='Condition',
                     color_discrete_sequence=colors_cond,
                     title='<b>Patients by Medical Condition</b>',
                     text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', font_size=11,
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Age distribution
        fig = px.histogram(df_filtered, x='Age', nbins=30, color_discrete_sequence=['#2563eb'],
                          title='<b>Patient Age Distribution</b>', 
                          labels={'Age': 'Age (years)', 'count': 'Number of Patients'})
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gender distribution pie
        gender_counts = df_filtered['Gender'].value_counts()
        fig = px.pie(values=gender_counts.values, names=gender_counts.index,
                     color_discrete_sequence=['#2563eb', '#64748b'],
                     title='<b>Gender Distribution</b>', hole=0.55)
        fig.update_traces(textinfo='percent+label', textfont_size=13)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Admission type
        adm_counts = df_filtered['Admission Type'].value_counts().reset_index()
        adm_counts.columns = ['Type', 'Count']
        colors_adm = ['#2563eb', '#3b82f6', '#60a5fa']
        fig = px.bar(adm_counts, x='Type', y='Count', color='Type',
                     color_discrete_sequence=colors_adm,
                     title='<b>Admissions by Type</b>', text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                         paper_bgcolor='rgba(0,0,0,0)', font_size=11,
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    # ---- BILLING & OPERATIONS ----
    st.markdown("<div class='section-title'>Billing & Operations</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Billing by condition box plot
        fig = px.box(df_filtered, x='Medical Condition', y='Billing Amount',
                     color='Medical Condition', color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Billing Amount by Condition</b>')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Length of stay distribution
        fig = px.histogram(df_filtered, x='Length of Stay', nbins=30, color_discrete_sequence=['#2563eb'],
                          title='<b>Length of Stay Distribution</b>',
                          labels={'Length of Stay': 'Days', 'count': 'Patients'})
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Insurance provider
        ins_counts = df_filtered['Insurance Provider'].value_counts().reset_index()
        ins_counts.columns = ['Provider', 'Count']
        fig = px.bar(ins_counts, y='Provider', x='Count', orientation='h',
                     color='Provider', color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Patients by Insurance Provider</b>', text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                         paper_bgcolor='rgba(0,0,0,0)', font_size=11,
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Monthly admissions trend
        monthly = df_filtered.groupby(['Admission Year', 'Month Name']).size().reset_index(name='Admissions')
        month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                       'July', 'August', 'September', 'October', 'November', 'December']
        monthly['Month Name'] = pd.Categorical(monthly['Month Name'], categories=month_order, ordered=True)
        monthly = monthly.sort_values(['Admission Year', 'Month Name'])
        fig = px.line(monthly, x='Month Name', y='Admissions', color='Admission Year',
                      title='<b>Monthly Admissions Trend</b>', markers=True)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, legend_title_text='Year')
        st.plotly_chart(fig, use_container_width=True)
    
    # ---- KEY INSIGHTS ----
    st.markdown("<div class='section-title'>Key Insights</div>", unsafe_allow_html=True)
    
    insights = [
        f"**Dataset Overview:** The filtered dataset contains **{len(df_filtered):,} records** out of 55,500 total healthcare records spanning from 2019 to 2024.",
        f"**Average Billing:** The mean billing amount is **${df_filtered['Billing Amount'].mean():,.2f}** with a standard deviation of ${df_filtered['Billing Amount'].std():,.2f}.",
        f"**Length of Stay:** Patients stay an average of **{df_filtered['Length of Stay'].mean():.1f} days**, ranging from {df_filtered['Length of Stay'].min()} to {df_filtered['Length of Stay'].max()} days.",
        f"**Top Condition:** {df_filtered['Medical Condition'].value_counts().index[0]} is the most common condition with {df_filtered['Medical Condition'].value_counts().values[0]:,} cases.",
        f"**Age Profile:** The average patient age is **{df_filtered['Age'].mean():.0f} years**, with the largest age group being {df_filtered['Age Group'].value_counts().index[0]} ({df_filtered['Age Group'].value_counts().values[0]:,} patients).",
    ]
    
    if df_filtered['Negative Billing'].sum() > 0:
        insights.append(f"**⚠️ Data Quality:** **{df_filtered['Negative Billing'].sum()} records** ({df_filtered['Negative Billing'].mean()*100:.2f}%) have negative billing amounts requiring review.")
    
    for insight in insights:
        st.markdown(f"<div class='insight-card'>{insight}</div>", unsafe_allow_html=True)

    # ---- DATA PREVIEW ----
    st.markdown("<div class='section-title'>Data Preview</div>", unsafe_allow_html=True)
    st.dataframe(df_filtered.head(100), use_container_width=True, height=300)

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.info("Please ensure the healthcare_dataset.csv file is available in the working directory.")

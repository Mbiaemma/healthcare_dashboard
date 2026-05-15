import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Patient Explorer", page_icon="👥", layout="wide")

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
    .patient-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        margin: 12px 0;
    }
    .stat-pill {
        display: inline-block;
        background: #eff6ff;
        color: #1e40af;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 2px 4px 2px 0;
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
    df['Admission Month'] = df['Date of Admission'].dt.month
    df['Month Name'] = df['Date of Admission'].dt.month_name()
    return df

try:
    df = load_data()
    
    st.title("👥 Patient Explorer")
    st.markdown("Search, filter, and explore individual patient records and demographic patterns.")
    
    # ---- SEARCH & FILTERS ----
    st.markdown("<div class='section-title'>Search & Filter Patients</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        search_name = st.text_input("Search by name", placeholder="Enter patient name...")
    with col2:
        filter_condition = st.multiselect("Medical Condition", options=sorted(df['Medical Condition'].unique()), default=[])
    with col3:
        filter_gender = st.multiselect("Gender", options=sorted(df['Gender'].unique()), default=[])
    with col4:
        filter_blood = st.multiselect("Blood Type", options=sorted(df['Blood Type'].unique()), default=[])
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        age_min, age_max = st.slider("Age range", int(df['Age'].min()), int(df['Age'].max()), 
                                     (int(df['Age'].min()), int(df['Age'].max())))
    with col2:
        filter_admission = st.multiselect("Admission Type", options=sorted(df['Admission Type'].unique()), default=[])
    with col3:
        filter_insurance = st.multiselect("Insurance", options=sorted(df['Insurance Provider'].unique()), default=[])
    with col4:
        filter_results = st.multiselect("Test Results", options=sorted(df['Test Results'].unique()), default=[])
    
    # Apply filters
    filtered = df.copy()
    if search_name:
        filtered = filtered[filtered['Name'].str.contains(search_name, case=False, na=False)]
    if filter_condition:
        filtered = filtered[filtered['Medical Condition'].isin(filter_condition)]
    if filter_gender:
        filtered = filtered[filtered['Gender'].isin(filter_gender)]
    if filter_blood:
        filtered = filtered[filtered['Blood Type'].isin(filter_blood)]
    if filter_admission:
        filtered = filtered[filtered['Admission Type'].isin(filter_admission)]
    if filter_insurance:
        filtered = filtered[filtered['Insurance Provider'].isin(filter_insurance)]
    if filter_results:
        filtered = filtered[filtered['Test Results'].isin(filter_results)]
    filtered = filtered[(filtered['Age'] >= age_min) & (filtered['Age'] <= age_max)]
    
    st.markdown(f"<p style='color: #64748b; font-size: 0.9rem;'>Showing <b>{len(filtered):,}</b> of {len(df):,} patients</p>", unsafe_allow_html=True)
    
    # ---- PATIENT TABLE ----
    st.dataframe(filtered[[
        'Name', 'Age', 'Gender', 'Blood Type', 'Medical Condition', 
        'Admission Type', 'Date of Admission', 'Discharge Date', 'Length of Stay',
        'Billing Amount', 'Insurance Provider', 'Test Results', 'Medication'
    ]], use_container_width=True, height=400)
    
    # ---- PATIENT INSIGHTS ----
    st.markdown("<div class='section-title'>Patient Demographics</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{len(filtered):,}</div>
            <div class='metric-label'>Filtered Patients</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        avg_age = filtered['Age'].mean()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{avg_age:.0f}</div>
            <div class='metric-label'>Avg. Age</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        avg_bill = filtered['Billing Amount'].mean()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>${avg_bill:,.0f}</div>
            <div class='metric-label'>Avg. Billing</div>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # Age group distribution
        age_counts = filtered['Age Group'].value_counts().sort_index().reset_index()
        age_counts.columns = ['Age Group', 'Count']
        fig = px.bar(age_counts, x='Age Group', y='Count', color='Age Group',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Patients by Age Group</b>', text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="pe_age")
    
    with col2:
        # Condition by gender
        cond_gender = pd.crosstab(filtered['Medical Condition'], filtered['Gender']).reset_index()
        fig = px.bar(cond_gender, x='Medical Condition', y=['Female', 'Male'],
                     barmode='group', color_discrete_sequence=['#64748b', '#2563eb'],
                     title='<b>Conditions by Gender</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, legend_title_text='')
        st.plotly_chart(fig, use_container_width=True, key="pe_gender")
    
    col1, col2 = st.columns(2)
    with col1:
        # Blood type distribution
        bt_counts = filtered['Blood Type'].value_counts().reset_index()
        bt_counts.columns = ['Blood Type', 'Count']
        fig = px.pie(bt_counts, values='Count', names='Blood Type',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Blood Type Distribution</b>', hole=0.5)
        fig.update_traces(textinfo='percent+label', textfont_size=11)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="pe_blood")
    
    with col2:
        # Age vs Billing scatter
        fig = px.scatter(filtered, x='Age', y='Billing Amount', color='Medical Condition',
                        size='Length of Stay', hover_data=['Name', 'Admission Type'],
                        color_discrete_sequence=px.colors.qualitative.Set2,
                        title='<b>Age vs Billing Amount</b>',
                        opacity=0.6)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="pe_scatter")

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

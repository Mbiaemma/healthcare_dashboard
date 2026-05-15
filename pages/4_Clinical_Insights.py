import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Clinical Insights", page_icon="🏥", layout="wide")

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
    
    st.title("🏥 Clinical Insights")
    st.markdown("Medical condition analysis, treatment patterns, and clinical outcome metrics.")
    
    # ---- CLINICAL KPIs ----
    st.markdown("<div class='section-title'>Clinical Overview</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    conditions = df['Medical Condition'].nunique()
    medications = df['Medication'].nunique()
    avg_los = df['Length of Stay'].mean()
    normal_pct = (df['Test Results'] == 'Normal').mean() * 100
    abnormal_pct = (df['Test Results'] == 'Abnormal').mean() * 100
    
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{conditions}</div>
            <div class='metric-label'>Conditions Tracked</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{medications}</div>
            <div class='metric-label'>Medications</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{avg_los:.1f}d</div>
            <div class='metric-label'>Avg. Length of Stay</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: #16a34a;'>{normal_pct:.1f}%</div>
            <div class='metric-label'>Normal Results</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: #dc2626;'>{abnormal_pct:.1f}%</div>
            <div class='metric-label'>Abnormal Results</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- MEDICAL CONDITIONS ----
    st.markdown("<div class='section-title'>Medical Conditions Analysis</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        cond_counts = df['Medical Condition'].value_counts().reset_index()
        cond_counts.columns = ['Condition', 'Count']
        fig = px.bar(cond_counts, x='Condition', y='Count', color='Condition',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Condition Prevalence</b>', text='Count')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_cond")
    
    with col2:
        # Condition by age group heatmap
        cond_age = pd.crosstab(df['Age Group'], df['Medical Condition'])
        fig = px.imshow(cond_age, text_auto=True, aspect='auto',
                       color_continuous_scale='Blues',
                       title='<b>Conditions by Age Group</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_heatmap")
    
    # ---- TEST RESULTS ----
    st.markdown("<div class='section-title'>Test Results Analysis</div>", unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["By Condition", "By Admission Type", "By Medication"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            results_cond = pd.crosstab(df['Medical Condition'], df['Test Results'], normalize='index') * 100
            fig = px.bar(results_cond, barmode='group',
                         color_discrete_sequence=['#2563eb', '#f59e0b', '#16a34a'],
                         title='<b>Test Results by Condition (%)</b>')
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5, legend_title_text='')
            st.plotly_chart(fig, use_container_width=True, key="cli_res_cond")
        with col2:
            results_counts = df['Test Results'].value_counts().reset_index()
            results_counts.columns = ['Result', 'Count']
            colors_res = {'Normal': '#16a34a', 'Abnormal': '#dc2626', 'Inconclusive': '#f59e0b'}
            fig = px.pie(results_counts, values='Count', names='Result', color='Result',
                         color_discrete_map=colors_res,
                         title='<b>Overall Test Results</b>', hole=0.5)
            fig.update_traces(textinfo='percent+label', textfont_size=13)
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                             title_font_size=14, title_x=0.5)
            st.plotly_chart(fig, use_container_width=True, key="cli_res_pie")
    
    with tab2:
        results_adm = pd.crosstab(df['Admission Type'], df['Test Results'], normalize='index') * 100
        fig = px.bar(results_adm, barmode='group',
                     color_discrete_sequence=['#2563eb', '#f59e0b', '#16a34a'],
                     title='<b>Test Results by Admission Type (%)</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, legend_title_text='')
        st.plotly_chart(fig, use_container_width=True, key="cli_res_adm")
    
    with tab3:
        results_med = pd.crosstab(df['Medication'], df['Test Results'], normalize='index') * 100
        fig = px.bar(results_med, barmode='group',
                     color_discrete_sequence=['#2563eb', '#f59e0b', '#16a34a'],
                     title='<b>Test Results by Medication (%)</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, legend_title_text='')
        st.plotly_chart(fig, use_container_width=True, key="cli_res_med")
    
    # ---- MEDICATION ANALYSIS ----
    st.markdown("<div class='section-title'>Medication Patterns</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        med_counts = df['Medication'].value_counts().reset_index()
        med_counts.columns = ['Medication', 'Prescriptions']
        fig = px.bar(med_counts, x='Medication', y='Prescriptions', color='Medication',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Prescription Frequency</b>', text='Prescriptions')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_med_freq")
    
    with col2:
        # Medication by condition
        med_cond = pd.crosstab(df['Medical Condition'], df['Medication'])
        fig = px.imshow(med_cond, text_auto=True, aspect='auto',
                       color_continuous_scale='Blues',
                       title='<b>Medication by Condition</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_med_cond")
    
    # ---- LENGTH OF STAY ----
    st.markdown("<div class='section-title'>Length of Stay Analysis</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        los_by_cond = df.groupby('Medical Condition')['Length of Stay'].mean().round(1).reset_index()
        los_by_cond.columns = ['Condition', 'Avg LOS']
        los_by_cond = los_by_cond.sort_values('Avg LOS', ascending=True)
        fig = px.bar(los_by_cond, y='Condition', x='Avg LOS', orientation='h',
                     color='Avg LOS', color_continuous_scale='Blues',
                     title='<b>Avg. Length of Stay by Condition</b>', text='Avg LOS')
        fig.update_traces(texttemplate='%{text:.1f}d', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_los_cond")
    
    with col2:
        los_by_adm = df.groupby('Admission Type')['Length of Stay'].mean().round(1).reset_index()
        los_by_adm.columns = ['Type', 'Avg LOS']
        fig = px.bar(los_by_adm, x='Type', y='Avg LOS', color='Type',
                     color_discrete_sequence=['#1e3a5f', '#2563eb', '#60a5fa'],
                     title='<b>Avg. Length of Stay by Admission Type</b>', text='Avg LOS')
        fig.update_traces(texttemplate='%{text:.1f}d', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_los_adm")
    
    # ---- BLOOD TYPE ANALYSIS ----
    st.markdown("<div class='section-title'>Blood Type Distribution</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        bt_counts = df['Blood Type'].value_counts().reset_index()
        bt_counts.columns = ['Blood Type', 'Count']
        fig = px.pie(bt_counts, values='Count', names='Blood Type',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Blood Type Distribution</b>')
        fig.update_traces(textinfo='percent+label', textfont_size=12)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_bt")
    with col2:
        bt_cond = pd.crosstab(df['Blood Type'], df['Medical Condition'])
        fig = px.imshow(bt_cond, text_auto=True, aspect='auto',
                       color_continuous_scale='Blues',
                       title='<b>Blood Type vs Condition</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="cli_bt_cond")

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

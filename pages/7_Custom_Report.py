import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

st.set_page_config(page_title="Custom Report", page_icon="📊", layout="wide")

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
    .report-section {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 16px;
        padding: 32px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        margin: 24px 0;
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
    df['Admission Month'] = df['Date of Admission'].dt.month
    df['Month Name'] = df['Date of Admission'].dt.month_name()
    df['Quarter'] = df['Date of Admission'].dt.quarter
    return df

try:
    df = load_data()
    
    st.title("📊 Custom Report Generator")
    st.markdown("Build your own custom analysis report with selectable metrics, filters, and visualizations.")
    
    # ---- REPORT CONFIGURATION ----
    st.markdown("<div class='section-title'>Report Configuration</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        report_title = st.text_input("Report Title", value="Healthcare Data Analysis Report")
        r_condition = st.multiselect("Filter by Condition", options=sorted(df['Medical Condition'].unique()), default=[])
    with col2:
        r_start_date = st.date_input("Start Date", value=df['Date of Admission'].min().date())
        r_insurance = st.multiselect("Filter by Insurance", options=sorted(df['Insurance Provider'].unique()), default=[])
    with col3:
        r_end_date = st.date_input("End Date", value=df['Date of Admission'].max().date())
        r_admission = st.multiselect("Filter by Admission Type", options=sorted(df['Admission Type'].unique()), default=[])
    
    col1, col2 = st.columns(2)
    with col1:
        r_gender = st.multiselect("Filter by Gender", options=sorted(df['Gender'].unique()), default=[])
    with col2:
        r_age_min, r_age_max = st.slider("Age Range", int(df['Age'].min()), int(df['Age'].max()),
                                          (int(df['Age'].min()), int(df['Age'].max())))
    
    # Apply filters
    rdf = df[(df['Date of Admission'].dt.date >= r_start_date) & (df['Date of Admission'].dt.date <= r_end_date)]
    rdf = rdf[(rdf['Age'] >= r_age_min) & (rdf['Age'] <= r_age_max)]
    if r_condition:
        rdf = rdf[rdf['Medical Condition'].isin(r_condition)]
    if r_insurance:
        rdf = rdf[rdf['Insurance Provider'].isin(r_insurance)]
    if r_admission:
        rdf = rdf[rdf['Admission Type'].isin(r_admission)]
    if r_gender:
        rdf = rdf[rdf['Gender'].isin(r_gender)]
    
    # Chart selections
    st.markdown("**Select Visualizations:**")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        show_summary = st.checkbox("Executive Summary", value=True)
        show_demographics = st.checkbox("Demographics", value=True)
    with col2:
        show_billing = st.checkbox("Billing Analysis", value=True)
        show_clinical = st.checkbox("Clinical Insights", value=True)
    with col3:
        show_trends = st.checkbox("Time Trends", value=True)
        show_table = st.checkbox("Data Table", value=False)
    with col4:
        show_export = st.checkbox("Export Options", value=True)
    
    # ---- GENERATE REPORT ----
    if st.button("Generate Report", type="primary", use_container_width=True):
        st.markdown("---")
        
        # Header
        st.markdown(f"""
        <div style="text-align: center; padding: 30px 0;">
            <h1 style="font-size: 2rem; font-weight: 800; color: #0f172a;">{report_title}</h1>
            <p style="color: #64748b;">Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
            <p style="color: #64748b;">Period: {r_start_date} to {r_end_date} | {len(rdf):,} records</p>
        </div>
        """, unsafe_allow_html=True)
        
        if show_summary:
            st.markdown("<div class='section-title'>Executive Summary</div>", unsafe_allow_html=True)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f"""
                <div class='metric-container'>
                    <div class='metric-value'>{len(rdf):,}</div>
                    <div class='metric-label'>Total Patients</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class='metric-container'>
                    <div class='metric-value'>${rdf['Billing Amount'].sum()/1e6:.2f}M</div>
                    <div class='metric-label'>Total Revenue</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class='metric-container'>
                    <div class='metric-value'>{rdf['Length of Stay'].mean():.1f}d</div>
                    <div class='metric-label'>Avg. Length of Stay</div>
                </div>
                """, unsafe_allow_html=True)
            with col4:
                normal_rate = (rdf['Test Results'] == 'Normal').mean() * 100
                st.markdown(f"""
                <div class='metric-container'>
                    <div class='metric-value' style='color: {'#16a34a' if normal_rate > 33 else '#dc2626'};'>{normal_rate:.1f}%</div>
                    <div class='metric-label'>Normal Test Rate</div>
                </div>
                """, unsafe_allow_html=True)
            
            insights = [
                f"The filtered dataset contains **{len(rdf):,} patient records** with total revenue of **${rdf['Billing Amount'].sum():,.2f}**.",
                f"**{rdf['Medical Condition'].value_counts().index[0]}** is the most prevalent condition ({rdf['Medical Condition'].value_counts().iloc[0]:,} cases).",
                f"Average billing amount is **${rdf['Billing Amount'].mean():,.2f}** with average length of stay of **{rdf['Length of Stay'].mean():.1f} days**.",
                f"**{(rdf['Billing Amount'] < 0).sum()} records** have negative billing amounts requiring review." if (rdf['Billing Amount'] < 0).sum() > 0 else "No negative billing amounts in the filtered dataset.",
            ]
            for ins in insights:
                st.markdown(f"<div class='insight-card'>{ins}</div>", unsafe_allow_html=True)
        
        if show_demographics:
            st.markdown("<div class='section-title'>Demographics</div>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                gender_counts = rdf['Gender'].value_counts().reset_index()
                gender_counts.columns = ['Gender', 'Count']
                fig = px.pie(gender_counts, values='Count', names='Gender',
                             color_discrete_sequence=['#2563eb', '#64748b'],
                             title='<b>Gender Distribution</b>', hole=0.5)
                fig.update_traces(textinfo='percent+label')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_gen")
            with col2:
                age_counts = rdf['Age Group'].value_counts().sort_index().reset_index()
                age_counts.columns = ['Age Group', 'Count']
                fig = px.bar(age_counts, x='Age Group', y='Count', color='Age Group',
                             color_discrete_sequence=px.colors.sequential.Blues_r,
                             title='<b>Age Group Distribution</b>', text='Count')
                fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_age")
        
        if show_billing:
            st.markdown("<div class='section-title'>Billing Analysis</div>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                bill_cond = rdf.groupby('Medical Condition')['Billing Amount'].agg(['sum', 'mean', 'count']).round(0).reset_index()
                bill_cond.columns = ['Condition', 'Total', 'Mean', 'Count']
                fig = px.bar(bill_cond, x='Condition', y='Total',
                             color_discrete_sequence=['#2563eb'],
                             title='<b>Revenue by Condition</b>', text='Total')
                fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_bill")
            with col2:
                fig = px.box(rdf, x='Medical Condition', y='Billing Amount',
                             color_discrete_sequence=['#2563eb'],
                             title='<b>Billing Distribution by Condition</b>')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_bill_box")
        
        if show_clinical:
            st.markdown("<div class='section-title'>Clinical Insights</div>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                results = rdf['Test Results'].value_counts().reset_index()
                results.columns = ['Result', 'Count']
                colors_res = {'Normal': '#16a34a', 'Abnormal': '#dc2626', 'Inconclusive': '#f59e0b'}
                fig = px.pie(results, values='Count', names='Result', color='Result',
                             color_discrete_map=colors_res, title='<b>Test Results</b>', hole=0.5)
                fig.update_traces(textinfo='percent+label')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_res")
            with col2:
                los_cond = rdf.groupby('Medical Condition')['Length of Stay'].mean().round(1).reset_index()
                los_cond.columns = ['Condition', 'Avg LOS']
                fig = px.bar(los_cond, x='Condition', y='Avg LOS', color='Condition',
                             color_discrete_sequence=px.colors.sequential.Blues_r,
                             title='<b>Avg. Length of Stay by Condition</b>', text='Avg LOS')
                fig.update_traces(texttemplate='%{text:.1f}d', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_los")
        
        if show_trends:
            st.markdown("<div class='section-title'>Time Trends</div>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                yearly = rdf.groupby('Admission Year').size().reset_index(name='Admissions')
                fig = px.bar(yearly, x='Admission Year', y='Admissions',
                             color_discrete_sequence=['#2563eb'],
                             title='<b>Admissions by Year</b>', text='Admissions')
                fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_yr")
            with col2:
                yr_rev = rdf.groupby('Admission Year')['Billing Amount'].sum().reset_index()
                fig = px.line(yr_rev, x='Admission Year', y='Billing Amount', markers=True,
                              title='<b>Revenue by Year</b>')
                fig.update_traces(line=dict(color='#2563eb', width=3), marker=dict(size=10))
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="rep_rev_yr")
        
        if show_table:
            st.markdown("<div class='section-title'>Data Table</div>", unsafe_allow_html=True)
            st.dataframe(rdf[['Name', 'Age', 'Gender', 'Medical Condition', 'Billing Amount', 
                              'Length of Stay', 'Test Results', 'Admission Type']], 
                         use_container_width=True, height=400)
        
        if show_export:
            st.markdown("<div class='section-title'>Export</div>", unsafe_allow_html=True)
            csv_data = rdf.to_csv(index=False)
            summary_data = rdf.groupby('Medical Condition').agg({
                'Billing Amount': ['sum', 'mean', 'count'],
                'Length of Stay': 'mean'
            }).round(2).to_csv()
            
            col1, col2 = st.columns(2)
            with col1:
                st.download_button("Download Filtered Data (CSV)", csv_data, 
                                  f"healthcare_report_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv", use_container_width=True)
            with col2:
                st.download_button("Download Summary (CSV)", summary_data,
                                  f"healthcare_summary_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv", use_container_width=True)

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Time Trends", page_icon="📈", layout="wide")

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
    df['Quarter'] = df['Date of Admission'].dt.quarter
    df['Day of Week'] = df['Date of Admission'].dt.day_name()
    df['YearMonth'] = df['Date of Admission'].dt.to_period('M').astype(str)
    return df

try:
    df = load_data()
    
    st.title("📈 Time Trends & Patterns")
    st.markdown("Analyze admissions, billing, and clinical patterns over time.")
    
    # ---- TIME KPIs ----
    st.markdown("<div class='section-title'>Timeline Overview</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{df['Date of Admission'].dt.year.min()}-{df['Date of Admission'].dt.year.max()}</div>
            <div class='metric-label'>Date Range</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        peak_year = df['Admission Year'].value_counts().index[0]
        peak_count = df['Admission Year'].value_counts().iloc[0]
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{peak_year}</div>
            <div class='metric-label'>Peak Year ({peak_count:,} adm.)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        peak_month = df['Month Name'].value_counts().index[0]
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{peak_month[:3]}</div>
            <div class='metric-label'>Peak Month</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        total_days = (df['Date of Admission'].max() - df['Date of Admission'].min()).days
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{total_days:,}</div>
            <div class='metric-label'>Days Span</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- FILTERS ----
    col1, col2, col3 = st.columns(3)
    with col1:
        sel_years = st.multiselect("Years", options=sorted(df['Admission Year'].unique()), 
                                    default=sorted(df['Admission Year'].unique()))
    with col2:
        sel_conditions = st.multiselect("Conditions", options=sorted(df['Medical Condition'].unique()), default=[])
    with col3:
        sel_admission = st.multiselect("Admission Type", options=sorted(df['Admission Type'].unique()), default=[])
    
    fdf = df[df['Admission Year'].isin(sel_years)]
    if sel_conditions:
        fdf = fdf[fdf['Medical Condition'].isin(sel_conditions)]
    if sel_admission:
        fdf = fdf[fdf['Admission Type'].isin(sel_admission)]
    
    # ---- YEARLY TRENDS ----
    st.markdown("<div class='section-title'>Yearly Trends</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        yearly = fdf.groupby('Admission Year').agg({
            'Billing Amount': 'sum',
            'Name': 'count',
            'Length of Stay': 'mean'
        }).round(0).reset_index()
        yearly.columns = ['Year', 'Total Revenue', 'Admissions', 'Avg LOS']
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=yearly['Year'], y=yearly['Admissions'], name='Admissions',
                            marker_color='#93c5fd'), secondary_y=False)
        fig.add_trace(go.Scatter(x=yearly['Year'], y=yearly['Total Revenue'], name='Revenue',
                                  mode='lines+markers', line=dict(color='#2563eb', width=3),
                                  marker=dict(size=8)), secondary_y=True)
        fig.update_layout(title='<b>Admissions & Revenue by Year</b>', 
                         title_font_size=14, title_x=0.5,
                         plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         legend=dict(orientation='h', yanchor='bottom', y=1.02))
        fig.update_yaxes(title_text="Admissions", secondary_y=False)
        fig.update_yaxes(title_text="Revenue ($)", secondary_y=True)
        st.plotly_chart(fig, use_container_width=True, key="trend_yearly")
    
    with col2:
        fig = px.line(yearly, x='Year', y='Avg LOS', markers=True,
                      title='<b>Avg. Length of Stay by Year</b>')
        fig.update_traces(line=dict(color='#2563eb', width=3), marker=dict(size=10))
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="trend_los_yr")
    
    # ---- MONTHLY TRENDS ----
    st.markdown("<div class='section-title'>Monthly & Seasonal Patterns</div>", unsafe_allow_html=True)
    
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    
    col1, col2 = st.columns(2)
    with col1:
        monthly = fdf.groupby(['Admission Year', 'Month Name']).size().reset_index(name='Admissions')
        monthly['Month Name'] = pd.Categorical(monthly['Month Name'], categories=month_order, ordered=True)
        monthly = monthly.sort_values(['Admission Year', 'Month Name'])
        fig = px.line(monthly, x='Month Name', y='Admissions', color='Admission Year',
                      markers=True, title='<b>Monthly Admissions by Year</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, xaxis_title='')
        st.plotly_chart(fig, use_container_width=True, key="trend_monthly")
    
    with col2:
        monthly_rev = fdf.groupby('Month Name')['Billing Amount'].sum().reset_index()
        monthly_rev['Month Name'] = pd.Categorical(monthly_rev['Month Name'], categories=month_order, ordered=True)
        monthly_rev = monthly_rev.sort_values('Month Name')
        fig = px.bar(monthly_rev, x='Month Name', y='Billing Amount',
                     color_discrete_sequence=['#2563eb'],
                     title='<b>Total Revenue by Month</b>', text_auto='.2s')
        fig.update_traces(texttemplate='$%{y:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5, xaxis_title='')
        st.plotly_chart(fig, use_container_width=True, key="trend_monthly_rev")
    
    # ---- DAY OF WEEK & QUARTERLY ----
    col1, col2 = st.columns(2)
    with col1:
        dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow = fdf['Day of Week'].value_counts().reindex(dow_order).reset_index()
        dow.columns = ['Day', 'Admissions']
        fig = px.bar(dow, x='Day', y='Admissions', color_discrete_sequence=['#2563eb'],
                     title='<b>Admissions by Day of Week</b>', text='Admissions')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="trend_dow")
    
    with col2:
        quarterly = fdf.groupby(['Admission Year', 'Quarter']).size().reset_index(name='Admissions')
        fig = px.bar(quarterly, x='Quarter', y='Admissions', color='Admission Year',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     title='<b>Quarterly Admissions by Year</b>', barmode='group')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="trend_quarterly")
    
    # ---- CONDITION TRENDS ----
    st.markdown("<div class='section-title'>Condition Trends Over Time</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        cond_trend = fdf.groupby(['Admission Year', 'Medical Condition']).size().reset_index(name='Count')
        fig = px.line(cond_trend, x='Admission Year', y='Count', color='Medical Condition',
                      markers=True, title='<b>Condition Trends by Year</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="trend_cond")
    
    with col2:
        cond_monthly = fdf.groupby(['Month Name', 'Medical Condition']).size().reset_index(name='Count')
        cond_monthly['Month Name'] = pd.Categorical(cond_monthly['Month Name'], categories=month_order, ordered=True)
        fig = px.line(cond_monthly, x='Month Name', y='Count', color='Medical Condition',
                      markers=True, title='<b>Condition Trends by Month</b>')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5, xaxis_title='')
        st.plotly_chart(fig, use_container_width=True, key="trend_cond_month")
    
    # ---- BILLING TRENDS ----
    st.markdown("<div class='section-title'>Billing Trends Over Time</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        yr_billing = fdf.groupby('Admission Year')['Billing Amount'].agg(['sum', 'mean', 'median']).round(0).reset_index()
        yr_billing.columns = ['Year', 'Total', 'Mean', 'Median']
        fig = px.line(yr_billing, x='Year', y=['Mean', 'Median'],
                      title='<b>Avg & Median Billing by Year</b>', markers=True)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="trend_bill_yr")
    
    with col2:
        mon_billing = fdf.groupby('Month Name')['Billing Amount'].agg(['sum', 'mean']).round(0).reset_index()
        mon_billing.columns = ['Month', 'Total', 'Mean']
        mon_billing['Month'] = pd.Categorical(mon_billing['Month'], categories=month_order, ordered=True)
        mon_billing = mon_billing.sort_values('Month')
        fig = px.bar(mon_billing, x='Month', y='Mean', color_discrete_sequence=['#2563eb'],
                     title='<b>Mean Billing by Month</b>', text='Mean')
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=14, title_x=0.5, xaxis_title='')
        st.plotly_chart(fig, use_container_width=True, key="trend_bill_month")

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is available.")

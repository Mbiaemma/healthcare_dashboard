import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Data Overview", page_icon="📋", layout="wide")

# ---- CUSTOM CSS ----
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
    .insight-card {
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #2563eb;
        margin: 12px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .data-table-container {
        background: #ffffff;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
    }
    .tab-content {
        background: #ffffff;
        border-radius: 0 0 12px 12px;
        padding: 20px;
        border: 1px solid #e2e8f0;
        border-top: none;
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
    return df

try:
    df = load_data()
    
    st.title("📋 Data Overview & Profiling")
    st.markdown("Comprehensive data quality assessment and statistical profiling of the healthcare dataset.")
    
    # ---- DATASET SUMMARY METRICS ----
    st.markdown("<div class='section-title'>Dataset Summary</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{df.shape[0]:,}</div>
            <div class='metric-label'>Total Records</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value'>{df.shape[1]}</div>
            <div class='metric-label'>Columns</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        dups = df.duplicated().sum()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {'#dc2626' if dups > 0 else '#16a34a'};'>{dups:,}</div>
            <div class='metric-label'>Duplicate Rows</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        missing = df.isnull().sum().sum()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {'#16a34a' if missing == 0 else '#dc2626'};'>{missing}</div>
            <div class='metric-label'>Missing Values</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        neg = (df['Billing Amount'] < 0).sum()
        st.markdown(f"""
        <div class='metric-container'>
            <div class='metric-value' style='color: {'#16a34a' if neg == 0 else '#dc2626'};'>{neg}</div>
            <div class='metric-label'>Negative Bills</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ---- TABS ----
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Column Profiles", "🔢 Statistics", "📋 Sample Data", "📈 Distributions", "🔗 Correlations"])
    
    with tab1:
        st.markdown("<div class='section-title'>Column Profiles</div>", unsafe_allow_html=True)
        
        for col in df.columns:
            with st.expander(f"**{col}** — {df[col].dtype} | {df[col].nunique()} unique values"):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.markdown("**Basic Info**")
                    info_data = {
                        'Metric': ['Type', 'Unique Values', 'Missing', 'Most Common'],
                        'Value': [
                            str(df[col].dtype),
                            f"{df[col].nunique():,} ({df[col].nunique()/len(df)*100:.1f}%)",
                            f"{df[col].isnull().sum()} ({df[col].isnull().sum()/len(df)*100:.2f}%)",
                            str(df[col].mode().iloc[0]) if not df[col].mode().empty else 'N/A'
                        ]
                    }
                    st.dataframe(pd.DataFrame(info_data), hide_index=True, use_container_width=True)
                
                with col2:
                    if df[col].dtype in ['int64', 'float64']:
                        st.markdown("**Distribution**")
                        fig = px.histogram(df, x=col, nbins=40, color_discrete_sequence=['#2563eb'],
                                          title=f'Distribution of {col}')
                        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                         showlegend=False, title_font_size=12, margin=dict(l=20, r=20, t=40, b=20))
                        st.plotly_chart(fig, use_container_width=True, key=f"hist_{col}")
                    else:
                        st.markdown("**Top Values**")
                        top_vals = df[col].value_counts().head(10).reset_index()
                        top_vals.columns = ['Value', 'Count']
                        top_vals['Percentage'] = (top_vals['Count'] / len(df) * 100).round(2).astype(str) + '%'
                        st.dataframe(top_vals, hide_index=True, use_container_width=True)
    
    with tab2:
        st.markdown("<div class='section-title'>Statistical Summary</div>", unsafe_allow_html=True)
        
        st.markdown("**Numerical Columns**")
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        # Remove derived/binary columns from stats display
        display_cols = [c for c in num_cols if c not in ['Negative Billing', 'Room Number', 'Admission Year', 'Admission Month', 'Quarter']]
        stats_df = df[display_cols].describe().T.round(2)
        stats_df['missing'] = df[display_cols].isnull().sum()
        stats_df['skewness'] = df[display_cols].skew().round(2)
        stats_df['kurtosis'] = df[display_cols].kurtosis().round(2)
        st.dataframe(stats_df, use_container_width=True)
        
        st.markdown("**Categorical Columns**")
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        cat_summary = []
        for col in cat_cols:
            cat_summary.append({
                'Column': col,
                'Unique': df[col].nunique(),
                'Most Frequent': df[col].mode().iloc[0] if not df[col].mode().empty else 'N/A',
                'Mode Frequency': df[col].value_counts().iloc[0] if len(df[col].value_counts()) > 0 else 0,
                'Mode %': f"{(df[col].value_counts().iloc[0] / len(df) * 100):.1f}%" if len(df[col].value_counts()) > 0 else 'N/A'
            })
        st.dataframe(pd.DataFrame(cat_summary), hide_index=True, use_container_width=True)
    
    with tab3:
        st.markdown("<div class='section-title'>Sample Data</div>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            show_n = st.selectbox("Show rows", [10, 50, 100, 500, 1000], index=0)
        with col2:
            sample_type = st.selectbox("Sample type", ["First rows", "Random sample", "Last rows"], index=0)
        
        if sample_type == "First rows":
            sample_df = df.head(show_n)
        elif sample_type == "Random sample":
            sample_df = df.sample(min(show_n, len(df)))
        else:
            sample_df = df.tail(show_n)
        
        st.dataframe(sample_df, use_container_width=True, height=400)
        
        csv = sample_df.to_csv(index=False)
        st.download_button("Download as CSV", csv, "healthcare_sample.csv", "text/csv")
    
    with tab4:
        st.markdown("<div class='section-title'>Distribution Analysis</div>", unsafe_allow_html=True)
        
        dist_tabs = st.tabs(["Age", "Billing Amount", "Length of Stay", "Categorical"])
        
        with dist_tabs[0]:
            col1, col2 = st.columns(2)
            with col1:
                fig = px.histogram(df, x='Age', nbins=40, color_discrete_sequence=['#2563eb'],
                                  marginal='box', title='Age Distribution')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                 title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="dist_age_hist")
            with col2:
                age_group_counts = df['Age Group'].value_counts().sort_index().reset_index()
                age_group_counts.columns = ['Age Group', 'Count']
                fig = px.bar(age_group_counts, x='Age Group', y='Count', color='Age Group',
                             color_discrete_sequence=px.colors.sequential.Blues_r,
                             title='Age Group Distribution', text='Count')
                fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                 title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="dist_age_group")
        
        with dist_tabs[1]:
            col1, col2 = st.columns(2)
            with col1:
                fig = px.histogram(df, x='Billing Amount', nbins=50, color_discrete_sequence=['#2563eb'],
                                  marginal='box', title='Billing Amount Distribution')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                 title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="dist_billing_hist")
            with col2:
                neg_pct = (df['Billing Amount'] < 0).mean() * 100
                fig = go.Figure()
                fig.add_trace(go.Indicator(
                    mode="gauge+number+delta",
                    value=df['Billing Amount'].mean(),
                    title={'text': "Mean Billing ($)"},
                    number={'prefix': "$", 'valueformat': ",.0f"},
                    gauge={'axis': {'range': [df['Billing Amount'].min(), df['Billing Amount'].max()]},
                           'bar': {'color': '#2563eb'},
                           'bgcolor': '#f1f5f9',
                           'borderwidth': 1,
                           'steps': [{'range': [df['Billing Amount'].min(), 0], 'color': '#fee2e2'},
                                    {'range': [0, 30000], 'color': '#dcfce7'},
                                    {'range': [30000, df['Billing Amount'].max()], 'color': '#dbeafe'}]}))
                fig.update_layout(height=350, paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True, key="dist_billing_gauge")
                if neg_pct > 0:
                    st.warning(f"⚠️ {neg_pct:.2f}% of billing records have negative amounts")
        
        with dist_tabs[2]:
            col1, col2 = st.columns(2)
            with col1:
                fig = px.histogram(df, x='Length of Stay', nbins=30, color_discrete_sequence=['#2563eb'],
                                  marginal='box', title='Length of Stay Distribution')
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                 title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="dist_los_hist")
            with col2:
                los_stats = df.groupby('Medical Condition')['Length of Stay'].mean().round(1).reset_index()
                los_stats.columns = ['Condition', 'Avg Stay']
                fig = px.bar(los_stats, x='Condition', y='Avg Stay', color='Condition',
                             color_discrete_sequence=px.colors.sequential.Blues_r,
                             title='Avg. Length of Stay by Condition', text='Avg Stay')
                fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
                fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                 title_font_size=14, title_x=0.5)
                st.plotly_chart(fig, use_container_width=True, key="dist_los_cond")
        
        with dist_tabs[3]:
            cat_cols_viz = ['Gender', 'Blood Type', 'Medical Condition', 'Admission Type', 
                           'Insurance Provider', 'Medication', 'Test Results']
            for i, col in enumerate(cat_cols_viz):
                if i % 2 == 0:
                    c1, c2 = st.columns(2)
                
                counts = df[col].value_counts().reset_index()
                counts.columns = ['Value', 'Count']
                
                if i % 2 == 0:
                    with c1:
                        fig = px.bar(counts, x='Value', y='Count', color='Value',
                                     color_discrete_sequence=px.colors.sequential.Blues_r,
                                     title=f'{col} Distribution', text='Count')
                        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=13, title_x=0.5)
                        st.plotly_chart(fig, use_container_width=True, key=f"cat_{col}")
                else:
                    with c2:
                        fig = px.bar(counts, x='Value', y='Count', color='Value',
                                     color_discrete_sequence=px.colors.sequential.Blues_r,
                                     title=f'{col} Distribution', text='Count')
                        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', 
                                         paper_bgcolor='rgba(0,0,0,0)', title_font_size=13, title_x=0.5)
                        st.plotly_chart(fig, use_container_width=True, key=f"cat_{col}_2")
    
    with tab5:
        st.markdown("<div class='section-title'>Correlation Analysis</div>", unsafe_allow_html=True)
        
        corr_cols = ['Age', 'Billing Amount', 'Length of Stay']
        corr_matrix = df[corr_cols].corr().round(3)
        
        fig = px.imshow(corr_matrix, text_auto=True, aspect='auto',
                       color_continuous_scale='RdBu_r', zmin=-1, zmax=1,
                       title='Correlation Matrix')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                         title_font_size=14, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True, key="corr_matrix")
        
        st.markdown("**Key Correlations**")
        for i in range(len(corr_cols)):
            for j in range(i+1, len(corr_cols)):
                corr_val = corr_matrix.iloc[i, j]
                st.markdown(f"- **{corr_cols[i]}** vs **{corr_cols[j]}**: {corr_val:.4f} ({'Strong' if abs(corr_val) > 0.5 else 'Moderate' if abs(corr_val) > 0.3 else 'Weak'})")

except Exception as e:
    st.error(f"Error: {e}")
    st.info("Ensure healthcare_dataset.csv is in the working directory.")

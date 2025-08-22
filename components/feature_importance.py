import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from database.connection import get_db_session
from database.models import Company, CreditScore, ScoreExplanation, FinancialData
from utils.helpers import format_percentage, format_currency

def render_feature_importance(company_id: int):
    """Render feature importance analysis for a specific company"""
    
    with get_db_session() as session:
        # Get latest credit score and explanations
        latest_score = session.query(CreditScore).filter(
            CreditScore.company_id == company_id
        ).order_by(CreditScore.date.desc()).first()
        
        if not latest_score:
            st.warning("No credit score data available for feature analysis.")
            return
        
        explanations = session.query(ScoreExplanation).filter(
            ScoreExplanation.score_id == latest_score.id
        ).order_by(ScoreExplanation.importance_rank.asc()).all()
        
        if not explanations:
            st.warning("No feature explanations available.")
            return
        
        company = session.query(Company).filter(Company.id == company_id).first()
        
        if not company:
            st.error("Company not found.")
            return
            
        # Extract company name while in session to avoid DetachedInstanceError
        company_name = company.name
        latest_score_value = latest_score.credit_score
    
    st.subheader(f"🔍 Feature Analysis: {company_name}")
    
    # SHAP values visualization
    render_shap_analysis(explanations, latest_score_value)
    
    # Feature details table
    render_feature_details(explanations, company_id)
    
    # Feature trends over time
    render_feature_trends(company_id)

def render_shap_analysis(explanations, credit_score):
    """Render SHAP values waterfall chart"""
    
    # Prepare data for waterfall chart
    feature_names = []
    shap_values = []
    feature_values = []
    
    # Get top 8 most important features
    top_explanations = explanations[:8]
    
    for exp in top_explanations:
        feature_names.append(exp.feature_name.replace('_', ' ').title())
        shap_values.append(exp.shap_value or 0)
        feature_values.append(exp.feature_value or 0)
    
    if not shap_values:
        st.info("No SHAP values available for visualization.")
        return
    
    # Create waterfall chart
    fig = go.Figure()
    
    # Base value (model's expected value)
    base_value = 50.0  # Assume base score of 50
    
    # Calculate cumulative values for waterfall
    cumulative = [base_value]
    for shap_val in shap_values:
        cumulative.append(cumulative[-1] + shap_val)
    
    # Colors for positive and negative contributions
    colors = ['green' if val > 0 else 'red' for val in shap_values]
    
    # Add base bar
    fig.add_trace(go.Bar(
        x=['Base Score'],
        y=[base_value],
        name='Base Score',
        marker_color='lightblue',
        text=[f'{base_value:.1f}'],
        textposition='inside'
    ))
    
    # Add feature contribution bars
    for i, (name, shap_val, cum_val) in enumerate(zip(feature_names, shap_values, cumulative[1:])):
        fig.add_trace(go.Bar(
            x=[name],
            y=[shap_val],
            base=cumulative[i],
            name=name,
            marker_color=colors[i],
            text=[f'{shap_val:+.1f}'],
            textposition='inside' if abs(shap_val) > 2 else 'outside',
            showlegend=False
        ))
    
    # Add final score bar
    fig.add_trace(go.Bar(
        x=['Final Score'],
        y=[credit_score],
        name='Final Score',
        marker_color='darkblue',
        text=[f'{credit_score:.1f}'],
        textposition='inside'
    ))
    
    fig.update_layout(
        title='Feature Contributions to Credit Score (SHAP Analysis)',
        xaxis_title='Features',
        yaxis_title='Credit Score Impact',
        height=500,
        showlegend=False,
        xaxis={'tickangle': 45}
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_feature_details(explanations, company_id):
    """Render detailed feature analysis table"""
    
    st.subheader("📋 Feature Impact Details")
    
    # Create detailed analysis DataFrame
    feature_data = []
    for exp in explanations[:10]:  # Top 10 features
        
        # Get human-readable feature name and description
        feature_info = get_feature_info(exp.feature_name, exp.feature_value, exp.shap_value)
        
        feature_data.append({
            'Rank': exp.importance_rank,
            'Feature': feature_info['display_name'],
            'Current Value': feature_info['formatted_value'],
            'Impact': f"{exp.shap_value:+.2f}",
            'Direction': '📈' if exp.shap_value > 0 else '📉' if exp.shap_value < 0 else '➡️',
            'Interpretation': feature_info['interpretation']
        })
    
    df_features = pd.DataFrame(feature_data)
    
    # Style the dataframe
    st.dataframe(
        df_features,
        column_config={
            'Rank': st.column_config.NumberColumn('Rank', width='small'),
            'Feature': st.column_config.TextColumn('Feature', width='medium'),
            'Current Value': st.column_config.TextColumn('Value', width='small'),
            'Impact': st.column_config.TextColumn('SHAP Impact', width='small'),
            'Direction': st.column_config.TextColumn('📊', width='small'),
            'Interpretation': st.column_config.TextColumn('Interpretation', width='large')
        },
        use_container_width=True,
        hide_index=True
    )

def render_feature_trends(company_id: int):
    """Render feature trends over time"""
    
    st.subheader("📈 Feature Trends")
    
    with get_db_session() as session:
        # Get historical financial data
        historical_data = session.query(FinancialData).filter(
            FinancialData.company_id == company_id
        ).order_by(FinancialData.date.desc()).limit(12).all()
        
        if len(historical_data) < 2:
            st.info("Insufficient historical data for trend analysis.")
            return
        
        # Prepare trend data
        trend_data = []
        for record in reversed(historical_data):
            trend_data.append({
                'Date': record.date,
                'Debt to Equity': record.debt_to_equity or 0,
                'Current Ratio': record.current_ratio or 0,
                'ROA (%)': (record.return_on_assets or 0) * 100,
                'Interest Coverage': record.interest_coverage or 0,
                'Revenue Growth (%)': (record.revenue_growth or 0) * 100
            })
        
        df_trends = pd.DataFrame(trend_data)
        
        if df_trends.empty:
            st.info("No trend data available.")
            return
        
        # Create trend charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Financial ratios trend
            fig1 = go.Figure()
            
            fig1.add_trace(go.Scatter(
                x=df_trends['Date'],
                y=df_trends['Debt to Equity'],
                mode='lines+markers',
                name='Debt to Equity',
                line=dict(color='red')
            ))
            
            fig1.add_trace(go.Scatter(
                x=df_trends['Date'],
                y=df_trends['Current Ratio'],
                mode='lines+markers',
                name='Current Ratio',
                line=dict(color='blue'),
                yaxis='y2'
            ))
            
            fig1.update_layout(
                title='Liquidity & Leverage Ratios',
                xaxis_title='Date',
                yaxis_title='Debt to Equity',
                yaxis2=dict(
                    title='Current Ratio',
                    overlaying='y',
                    side='right'
                ),
                height=300
            )
            
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Profitability trend
            fig2 = go.Figure()
            
            fig2.add_trace(go.Scatter(
                x=df_trends['Date'],
                y=df_trends['ROA (%)'],
                mode='lines+markers',
                name='ROA (%)',
                line=dict(color='green')
            ))
            
            fig2.add_trace(go.Scatter(
                x=df_trends['Date'],
                y=df_trends['Revenue Growth (%)'],
                mode='lines+markers',
                name='Revenue Growth (%)',
                line=dict(color='orange'),
                yaxis='y2'
            ))
            
            fig2.update_layout(
                title='Profitability Metrics',
                xaxis_title='Date',
                yaxis_title='ROA (%)',
                yaxis2=dict(
                    title='Revenue Growth (%)',
                    overlaying='y',
                    side='right'
                ),
                height=300
            )
            
            st.plotly_chart(fig2, use_container_width=True)
        
        # Feature correlation heatmap
        st.subheader("🔗 Feature Correlation Matrix")
        
        # Calculate correlation matrix
        numeric_cols = ['Debt to Equity', 'Current Ratio', 'ROA (%)', 'Interest Coverage', 'Revenue Growth (%)']
        correlation_data = df_trends[numeric_cols].corr()
        
        fig_corr = px.imshow(
            correlation_data,
            text_auto=True,
            aspect="auto",
            title="Feature Correlation Heatmap",
            color_continuous_scale='RdBu',
            zmin=-1,
            zmax=1
        )
        fig_corr.update_layout(height=400)
        st.plotly_chart(fig_corr, use_container_width=True)

def get_feature_info(feature_name: str, feature_value: float, shap_value: float) -> dict:
    """Get human-readable information about a feature"""
    
    feature_mappings = {
        'debt_to_equity': {
            'display_name': 'Debt-to-Equity Ratio',
            'format_func': lambda x: f'{x:.2f}',
            'good_range': (0, 0.5),
            'interpretation_template': 'measures financial leverage'
        },
        'current_ratio': {
            'display_name': 'Current Ratio',
            'format_func': lambda x: f'{x:.2f}',
            'good_range': (1.5, 3.0),
            'interpretation_template': 'indicates short-term liquidity'
        },
        'return_on_assets': {
            'display_name': 'Return on Assets',
            'format_func': lambda x: f'{x:.1%}',
            'good_range': (0.05, 0.20),
            'interpretation_template': 'shows asset efficiency'
        },
        'interest_coverage': {
            'display_name': 'Interest Coverage Ratio',
            'format_func': lambda x: f'{x:.1f}x',
            'good_range': (5.0, 50.0),
            'interpretation_template': 'ability to pay interest obligations'
        },
        'revenue_growth': {
            'display_name': 'Revenue Growth',
            'format_func': lambda x: f'{x:.1%}',
            'good_range': (0.03, 0.15),
            'interpretation_template': 'business growth trajectory'
        },
        'market_cap_log': {
            'display_name': 'Market Capitalization (Log)',
            'format_func': lambda x: f'{x:.1f}',
            'good_range': (20, 30),
            'interpretation_template': 'company size and stability'
        },
        'news_sentiment_mean': {
            'display_name': 'Average News Sentiment',
            'format_func': lambda x: f'{x:.2f}',
            'good_range': (0.0, 1.0),
            'interpretation_template': 'market perception from news'
        },
        'news_credit_impact': {
            'display_name': 'News Credit Impact',
            'format_func': lambda x: f'{x:+.1f}',
            'good_range': (-2.0, 2.0),
            'interpretation_template': 'estimated impact from recent news'
        }
    }
    
    # Get feature mapping or use default
    if feature_name in feature_mappings:
        mapping = feature_mappings[feature_name]
        display_name = mapping['display_name']
        formatted_value = mapping['format_func'](feature_value)
        
        # Determine if value is in good range
        good_range = mapping['good_range']
        if good_range[0] <= feature_value <= good_range[1]:
            range_status = "within optimal range"
        elif feature_value < good_range[0]:
            range_status = "below optimal range"
        else:
            range_status = "above optimal range"
        
        # Create interpretation
        impact_direction = "positively" if shap_value > 0 else "negatively"
        interpretation = f"This metric {mapping['interpretation_template']} and is {range_status}, impacting the score {impact_direction}."
        
    else:
        # Default formatting for unknown features
        display_name = feature_name.replace('_', ' ').title()
        formatted_value = f'{feature_value:.2f}'
        impact_direction = "positively" if shap_value > 0 else "negatively"
        interpretation = f"This feature impacts the credit score {impact_direction}."
    
    return {
        'display_name': display_name,
        'formatted_value': formatted_value,
        'interpretation': interpretation
    }

def render_feature_comparison():
    """Render feature comparison across companies"""
    
    st.subheader("🔄 Cross-Company Feature Comparison")
    
    with get_db_session() as session:
        # Get latest financial data for all companies
        latest_financial_data = session.query(
            Company.name,
            Company.symbol,
            FinancialData.debt_to_equity,
            FinancialData.current_ratio,
            FinancialData.return_on_assets,
            FinancialData.interest_coverage,
            CreditScore.credit_score
        ).join(FinancialData, Company.id == FinancialData.company_id)\
         .join(CreditScore, Company.id == CreditScore.company_id)\
         .order_by(CreditScore.date.desc())\
         .limit(20).all()
        
        if not latest_financial_data:
            st.info("No financial data available for comparison.")
            return
        
        # Create comparison DataFrame
        comparison_data = []
        for record in latest_financial_data:
            comparison_data.append({
                'Company': f"{record.name} ({record.symbol})",
                'Credit Score': record.credit_score,
                'Debt/Equity': record.debt_to_equity or 0,
                'Current Ratio': record.current_ratio or 0,
                'ROA (%)': (record.return_on_assets or 0) * 100,
                'Interest Coverage': record.interest_coverage or 0
            })
        
        df_comparison = pd.DataFrame(comparison_data)
        
        if df_comparison.empty:
            st.info("No data available for comparison.")
            return
        
        # Feature selection for comparison
        feature_options = ['Debt/Equity', 'Current Ratio', 'ROA (%)', 'Interest Coverage']
        selected_features = st.multiselect(
            "Select features to compare:",
            feature_options,
            default=['Debt/Equity', 'Current Ratio']
        )
        
        if not selected_features:
            st.warning("Please select at least one feature for comparison.")
            return
        
        # Create comparison charts
        for feature in selected_features:
            fig = px.scatter(
                df_comparison,
                x=feature,
                y='Credit Score',
                hover_data=['Company'],
                title=f'Credit Score vs {feature}',
                trendline='ols'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        # Feature ranking table
        st.subheader("📊 Company Feature Rankings")
        
        # Rank companies by each feature
        ranking_data = df_comparison.copy()
        
        # Add rankings for each feature
        for feature in feature_options:
            if feature == 'Debt/Equity':  # Lower is better
                ranking_data[f'{feature}_Rank'] = ranking_data[feature].rank(ascending=True).astype(int)
            else:  # Higher is better
                ranking_data[f'{feature}_Rank'] = ranking_data[feature].rank(ascending=False).astype(int)
        
        # Display ranking table
        display_cols = ['Company', 'Credit Score'] + [f'{f}_Rank' for f in feature_options]
        st.dataframe(
            ranking_data[display_cols].sort_values('Credit Score', ascending=False),
            column_config={
                'Credit Score': st.column_config.NumberColumn('Credit Score', format="%.1f")
            },
            use_container_width=True,
            hide_index=True
        )

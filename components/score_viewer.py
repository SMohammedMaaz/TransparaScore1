import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from database.connection import get_db_session
from database.models import Company, CreditScore, ScoreExplanation
from utils.config import Config
from utils.helpers import get_color_for_score, format_percentage

def render_score_viewer():
    """Render the credit score viewer component"""
    st.header("📊 Credit Score Analysis")
    
    config = Config()
    
    # Company selection and details
    with get_db_session() as session:
        companies = session.query(Company).all()
        if not companies:
            st.warning("No companies found in database. Please wait for initial data loading.")
            return
        
        company_options = {f"{company.name} ({company.symbol})": company.id for company in companies}
        selected_company_name = st.selectbox("Select Company", list(company_options.keys()))
        selected_company_id = company_options[selected_company_name]
        
        # Get selected company details within the same session
        selected_company = session.query(Company).filter(Company.id == selected_company_id).first()
        
        if not selected_company:
            st.error("Selected company not found.")
            return
        
        # Extract company data while in session to avoid DetachedInstanceError
        company_name = selected_company.name
        company_symbol = selected_company.symbol
        company_sector = selected_company.sector or "N/A"
        company_industry = selected_company.industry or "N/A"
        company_market_cap = selected_company.market_cap
    
    # Display company information using extracted data
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Company", company_name)
        st.caption(f"Symbol: {company_symbol}")
    
    with col2:
        st.metric("Sector", company_sector)
        st.caption(f"Industry: {company_industry}")
    
    with col3:
        if company_market_cap:
            from utils.helpers import format_currency
            st.metric("Market Cap", format_currency(company_market_cap))
        else:
            st.metric("Market Cap", "N/A")
    
    # Get latest credit score and historical data
    with get_db_session() as session:
        latest_score = session.query(CreditScore).filter(
            CreditScore.company_id == selected_company_id
        ).order_by(CreditScore.date.desc()).first()
        
        if not latest_score:
            st.warning("No credit score data available for this company. Scores are updated every 15 minutes.")
            return
        
        # Extract latest score data while in session
        score_value = float(latest_score.credit_score)
        score_risk_level = latest_score.risk_level
        score_confidence = latest_score.confidence
        score_model_version = latest_score.model_version or 'v1.0'
        score_date = latest_score.date
        score_sp_rating = latest_score.sp_rating
        score_moody_rating = latest_score.moody_rating
        
        # Get historical scores for trend analysis
        historical_scores = session.query(CreditScore).filter(
            CreditScore.company_id == selected_company_id
        ).order_by(CreditScore.date.desc()).limit(30).all()
        
        # Extract historical data while in session
        historical_data = []
        for score in historical_scores:
            historical_data.append({
                'date': score.date,
                'score': float(score.credit_score),
                'risk_level': score.risk_level
            })
    
    # Display current score
    st.subheader("Current Credit Score")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        score_color = get_color_for_score(score_value)
        st.markdown(f"""
            <div style="text-align: center; padding: 20px; border-radius: 10px; background-color: {score_color}15; border: 2px solid {score_color};">
                <h1 style="color: {score_color}; margin: 0;">{score_value:.1f}</h1>
                <p style="margin: 5px 0 0 0;">Credit Score</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        risk_colors = {
            'Very Low': '#28a745',
            'Low': '#ffc107', 
            'Medium': '#fd7e14',
            'High': '#dc3545',
            'Very High': '#721c24'
        }
        risk_color = risk_colors.get(score_risk_level, '#6c757d')
        st.markdown(f"""
            <div style="text-align: center; padding: 20px; border-radius: 10px; background-color: {risk_color}15; border: 2px solid {risk_color};">
                <h3 style="color: {risk_color}; margin: 0;">{score_risk_level}</h3>
                <p style="margin: 5px 0 0 0;">Risk Level</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        confidence_pct = score_confidence * 100 if score_confidence else 80
        st.metric("Model Confidence", f"{confidence_pct:.1f}%")
        st.caption(f"Model: {score_model_version}")
    
    with col4:
        st.metric("Last Updated", score_date.strftime("%Y-%m-%d %H:%M"))
        if score_sp_rating or score_moody_rating:
            st.caption(f"S&P: {score_sp_rating or 'N/A'} | Moody's: {score_moody_rating or 'N/A'}")
    
    # Score trend chart
    if len(historical_data) > 1:
        st.subheader("📈 Score Trend")
        
        # Prepare data for plotting using extracted data
        trend_data = []
        for data in reversed(historical_data):
            trend_data.append({
                'Date': data['date'],
                'Score': data['score'],
                'Risk Level': data['risk_level']
            })
        
        df_trend = pd.DataFrame(trend_data)
        
        # Create line chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df_trend['Date'],
            y=df_trend['Score'],
            mode='lines+markers',
            name='Credit Score',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=8),
            hovertemplate='<b>Date:</b> %{x}<br><b>Score:</b> %{y:.1f}<br><extra></extra>'
        ))
        
        # Add risk level zones
        fig.add_hline(y=80, line_dash="dash", line_color="green", opacity=0.3)
        fig.add_hline(y=60, line_dash="dash", line_color="orange", opacity=0.3)
        fig.add_hline(y=40, line_dash="dash", line_color="red", opacity=0.3)
        fig.add_hline(y=20, line_dash="dash", line_color="darkred", opacity=0.3)
        
        # Annotations for risk levels
        fig.add_annotation(x=df_trend['Date'].iloc[-1], y=90, text="Very Low Risk", 
                          showarrow=False, font=dict(size=10, color="green"))
        fig.add_annotation(x=df_trend['Date'].iloc[-1], y=70, text="Low Risk", 
                          showarrow=False, font=dict(size=10, color="orange"))
        fig.add_annotation(x=df_trend['Date'].iloc[-1], y=50, text="Medium Risk", 
                          showarrow=False, font=dict(size=10, color="orange"))
        fig.add_annotation(x=df_trend['Date'].iloc[-1], y=30, text="High Risk", 
                          showarrow=False, font=dict(size=10, color="red"))
        
        fig.update_layout(
            title="Credit Score Trend Over Time",
            xaxis_title="Date",
            yaxis_title="Credit Score",
            yaxis=dict(range=[0, 100]),
            height=400,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Score change analysis
        if len(historical_data) >= 2:
            current_score = historical_data[0]['score']
            previous_score = historical_data[1]['score']
            score_change = current_score - previous_score
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                change_color = "green" if score_change > 0 else "red" if score_change < 0 else "gray"
                change_icon = "📈" if score_change > 0 else "📉" if score_change < 0 else "➡️"
                st.metric(
                    "Score Change", 
                    f"{score_change:+.1f}",
                    delta=f"{score_change:+.1f} points"
                )
            
            with col2:
                if len(historical_data) >= 7:
                    week_ago_score = historical_data[6]['score']
                    weekly_change = current_score - week_ago_score
                    st.metric("7-Day Change", f"{weekly_change:+.1f}")
            
            with col3:
                if len(historical_data) >= 30:
                    month_ago_score = historical_data[29]['score']
                    monthly_change = current_score - month_ago_score
                    st.metric("30-Day Change", f"{monthly_change:+.1f}")

def render_score_distribution():
    """Render score distribution across all companies"""
    st.subheader("🎯 Score Distribution")
    
    with get_db_session() as session:
        # Get latest scores for all companies using a simpler approach
        companies = session.query(Company).all()
        latest_scores_data = []
        
        for company in companies:
            latest_score = session.query(CreditScore).filter(
                CreditScore.company_id == company.id
            ).order_by(CreditScore.date.desc()).first()
            
            if latest_score:
                latest_scores_data.append({
                    'Company': company.name,
                    'Score': float(latest_score.credit_score),
                    'Risk Level': latest_score.risk_level,
                    'Sector': company.sector or 'Unknown'
                })
        
        if not latest_scores_data:
            st.info("No score data available yet.")
            return
        
        # Create DataFrame
        scores_df = pd.DataFrame(latest_scores_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Score distribution histogram
            fig_hist = px.histogram(
                scores_df, 
                x='Score', 
                nbins=20,
                title='Credit Score Distribution',
                color_discrete_sequence=['#1f77b4']
            )
            fig_hist.update_layout(height=300)
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            # Risk level pie chart
            risk_counts = scores_df['Risk Level'].value_counts()
            fig_pie = px.pie(
                values=risk_counts.values,
                names=risk_counts.index,
                title='Risk Level Distribution',
                color_discrete_map={
                    'Very Low': '#28a745',
                    'Low': '#ffc107',
                    'Medium': '#fd7e14', 
                    'High': '#dc3545',
                    'Very High': '#721c24'
                }
            )
            fig_pie.update_layout(height=300)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # Sector analysis
        if len(scores_df['Sector'].unique()) > 1:
            st.subheader("📊 Scores by Sector")
            
            fig_box = px.box(
                scores_df,
                x='Sector',
                y='Score',
                title='Credit Score Distribution by Sector'
            )
            fig_box.update_layout(height=400)
            fig_box.update_xaxes(tickangle=45)
            st.plotly_chart(fig_box, use_container_width=True)
        
        # Top and bottom performers
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Top Performers")
            top_performers = scores_df.nlargest(5, 'Score')
            for idx, row in top_performers.iterrows():
                score_color = get_color_for_score(row['Score'])
                st.markdown(f"""
                    <div style="padding: 10px; margin: 5px 0; border-left: 4px solid {score_color}; background-color: {score_color}10;">
                        <strong>{row['Company']}</strong><br>
                        Score: {row['Score']:.1f} | {row['Risk Level']}
                    </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.subheader("⚠️ Bottom Performers")
            bottom_performers = scores_df.nsmallest(5, 'Score')
            for idx, row in bottom_performers.iterrows():
                score_color = get_color_for_score(row['Score'])
                st.markdown(f"""
                    <div style="padding: 10px; margin: 5px 0; border-left: 4px solid {score_color}; background-color: {score_color}10;">
                        <strong>{row['Company']}</strong><br>
                        Score: {row['Score']:.1f} | {row['Risk Level']}
                    </div>
                """, unsafe_allow_html=True)

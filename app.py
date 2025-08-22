import streamlit as st
import logging
from datetime import datetime
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set page configuration
st.set_page_config(
    page_title="TransparaScore - Explainable Credit Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import authentication
from components.auth import check_authentication, render_auth_forms, render_user_menu, init_demo_user, require_auth

# Import components
from components.dashboard import render_dashboard
from components.score_viewer import render_score_viewer, render_score_distribution
from components.feature_importance import render_feature_importance, render_feature_comparison
from components.news_analysis import render_news_analysis
from components.alerts import render_alerts
from components.enhanced_ui import add_custom_css
from services.scheduler import SchedulerService
from database.connection import test_connection
import os

# Initialize services
@st.cache_resource
def initialize_services():
    """Initialize and start background services"""
    try:
        # Test database connection
        if not test_connection():
            st.error("❌ Database connection failed. Please check your database configuration.")
            return None
        
        # Initialize scheduler service
        scheduler_service = SchedulerService()
        scheduler_service.start_scheduler()
        
        logger.info("Services initialized successfully")
        return scheduler_service
    except Exception as e:
        logger.error(f"Error initializing services: {str(e)}")
        st.error(f"❌ Error initializing services: {str(e)}")
        return None

def render_header():
    """Render application header"""
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.title("📊 TransparaScore")
        st.caption("Real-Time Explainable Credit Intelligence Platform")
    
    with col2:
        # System status indicator
        scheduler_service = st.session_state.get('scheduler_service')
        if scheduler_service:
            job_status = scheduler_service.get_job_status()
            if job_status['status'] == 'running':
                st.success("🟢 System Online")
            else:
                st.warning("🟡 System Initializing")
        else:
            st.error("🔴 System Offline")
    
    with col3:
        st.metric("Last Updated", datetime.now().strftime("%H:%M:%S"))

def render_sidebar():
    """Render sidebar navigation"""
    with st.sidebar:
        st.image("data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgdmlld0JveD0iMCAwIDEwMCAxMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiBmaWxsPSIjMWY3N2I0Ii8+Cjx0ZXh0IHg9IjUwIiB5PSI1NSIgZm9udC1mYW1pbHk9IkFyaWFsLCBzYW5zLXNlcmlmIiBmb250LXNpemU9IjM2IiBmaWxsPSJ3aGl0ZSIgdGV4dC1hbmNob3I9Im1pZGRsZSI+VFM8L3RleHQ+Cjwvc3ZnPg==", width=80)
        
        st.markdown("---")
        
        # Navigation menu
        page = st.selectbox(
            "🧭 Navigate",
            [
                "📈 Dashboard Overview",
                "📊 Credit Scores", 
                "🔍 Feature Analysis",
                "📰 News Analysis",
                "🚨 Alerts & Monitoring",
                "📋 System Status"
            ]
        )
        
        st.markdown("---")
        
        # Quick stats
        st.subheader("⚡ Quick Stats")
        
        try:
            from database.connection import get_db_session
            from database.models import Company, CreditScore, NewsItem
            
            with get_db_session() as session:
                company_count = session.query(Company).count()
                score_count = session.query(CreditScore).count()
                news_count = session.query(NewsItem).count()
                
                st.metric("Companies", company_count)
                st.metric("Credit Scores", score_count)
                st.metric("News Articles", news_count)
        
        except Exception as e:
            st.error("Unable to load stats")
        
        st.markdown("---")
        
        # About section
        st.subheader("ℹ️ About")
        st.markdown("""
        **TransparaScore** provides real-time, explainable credit intelligence using:
        
        - 📊 Multi-source financial data
        - 🤖 Machine learning models
        - 🔍 SHAP explainability
        - 📰 News sentiment analysis
        - ⚡ Real-time updates
        """)
        
        # System information
        with st.expander("🔧 System Info"):
            st.code(f"""
API Keys Configured:
- Alpha Vantage: {'✅' if os.getenv('ALPHA_VANTAGE_API_KEY') else '❌'}
- News API: {'✅' if os.getenv('NEWS_API_KEY') else '❌'}
- Database: {'✅' if os.getenv('DATABASE_URL') else '❌'}

Refresh Interval: 15 minutes
Model Version: v1.0
            """)
        
        return page

def main():
    """Main application function"""
    
    # Initialize demo user
    init_demo_user()
    
    # Check authentication
    if not check_authentication():
        render_auth_forms()
        return
    
    # Initialize services if not already done
    if 'scheduler_service' not in st.session_state:
        st.session_state.scheduler_service = initialize_services()
    
    # Add custom CSS for enhanced UI
    add_custom_css()
    
    # Render header
    render_header()
    
    # Render sidebar and get selected page
    selected_page = render_sidebar()
    
    # Render user menu in sidebar
    render_user_menu()
    
    # Main content area
    if selected_page == "📈 Dashboard Overview":
        render_dashboard()
    
    elif selected_page == "📊 Credit Scores":
        tab1, tab2 = st.tabs(["Individual Scores", "Score Distribution"])
        
        with tab1:
            render_score_viewer()
        
        with tab2:
            render_score_distribution()
    
    elif selected_page == "🔍 Feature Analysis":
        tab1, tab2 = st.tabs(["Company Analysis", "Cross-Company Comparison"])
        
        with tab1:
            # Company selection for feature analysis
            from database.connection import get_db_session
            from database.models import Company
            
            try:
                with get_db_session() as session:
                    companies = session.query(Company).all()
                    if companies:
                        company_options = {f"{company.name} ({company.symbol})": int(company.id) for company in companies}
                        selected_company_name = st.selectbox("Select Company for Analysis", list(company_options.keys()))
                        selected_company_id = company_options[selected_company_name]
                        
                        render_feature_importance(selected_company_id)
                    else:
                        st.warning("No companies found in database.")
            except Exception as e:
                st.error(f"Error loading companies: {str(e)}")
        
        with tab2:
            render_feature_comparison()
    
    elif selected_page == "📰 News Analysis":
        render_news_analysis()
    
    elif selected_page == "🚨 Alerts & Monitoring":
        render_alerts()
    
    elif selected_page == "📋 System Status":
        render_system_status()

def render_system_status():
    """Render system status and monitoring information"""
    st.header("📋 System Status & Monitoring")
    
    # Database status
    st.subheader("🗄️ Database Status")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if test_connection():
            st.success("✅ Database connection active")
        else:
            st.error("❌ Database connection failed")
    
    with col2:
        # Database statistics
        try:
            from database.connection import get_db_session
            from database.models import Company, FinancialData, NewsItem, CreditScore, Alert
            
            with get_db_session() as session:
                stats = {
                    "Companies": session.query(Company).count(),
                    "Financial Records": session.query(FinancialData).count(),
                    "News Articles": session.query(NewsItem).count(),
                    "Credit Scores": session.query(CreditScore).count(),
                    "Active Alerts": session.query(Alert).filter(Alert.is_dismissed == False).count()
                }
                
                for stat_name, stat_value in stats.items():
                    st.metric(stat_name, stat_value)
        
        except Exception as e:
            st.error(f"Error loading database statistics: {str(e)}")
    
    # Scheduler status
    st.subheader("⏰ Scheduler Status")
    
    scheduler_service = st.session_state.get('scheduler_service')
    if scheduler_service:
        job_status = scheduler_service.get_job_status()
        
        col1, col2 = st.columns(2)
        
        with col1:
            status_color = "🟢" if job_status['status'] == 'running' else "🔴"
            st.markdown(f"{status_color} **Status:** {job_status['status']}")
        
        with col2:
            st.markdown(f"**Active Jobs:** {len(job_status.get('jobs', []))}")
        
        # Job details
        if job_status.get('jobs'):
            st.subheader("📅 Scheduled Jobs")
            
            job_data = []
            for job in job_status['jobs']:
                job_data.append({
                    'Job ID': job['id'],
                    'Name': job['name'],
                    'Next Run': job['next_run'] or 'Not scheduled'
                })
            
            if job_data:
                df_jobs = pd.DataFrame(job_data)
                st.dataframe(df_jobs, use_container_width=True, hide_index=True)
    else:
        st.error("❌ Scheduler service not available")
    
    # Model performance
    st.subheader("🤖 Model Performance")
    
    try:
        from database.connection import get_db_session
        from database.models import ModelPerformance
        
        with get_db_session() as session:
            # Get latest model metrics
            latest_metrics = session.query(ModelPerformance).order_by(
                ModelPerformance.evaluation_date.desc()
            ).limit(10).all()
            
            if latest_metrics:
                metric_data = []
                for metric in latest_metrics:
                    metric_data.append({
                        'Metric': metric.metric_name,
                        'Value': f"{metric.metric_value:.4f}",
                        'Date': metric.evaluation_date.strftime("%Y-%m-%d %H:%M"),
                        'Model Version': metric.model_version
                    })
                
                df_metrics = pd.DataFrame(metric_data)
                st.dataframe(df_metrics, use_container_width=True, hide_index=True)
            else:
                st.info("No model performance metrics available yet.")
    
    except Exception as e:
        st.error(f"Error loading model performance: {str(e)}")
    
    # System controls
    st.subheader("🔧 System Controls")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh Data Now", help="Manually trigger data refresh"):
            scheduler_service = st.session_state.get('scheduler_service')
            if scheduler_service:
                try:
                    with st.spinner("Refreshing data..."):
                        scheduler_service.refresh_all_data()
                    st.success("✅ Data refresh initiated")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error refreshing data: {str(e)}")
            else:
                st.error("Scheduler service not available")
    
    with col2:
        if st.button("🎯 Retrain Models", help="Manually trigger model retraining"):
            scheduler_service = st.session_state.get('scheduler_service')
            if scheduler_service:
                try:
                    with st.spinner("Retraining models..."):
                        scheduler_service.update_all_credit_scores()
                    st.success("✅ Model retraining initiated")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error retraining models: {str(e)}")
            else:
                st.error("Scheduler service not available")
    
    with col3:
        if st.button("📊 Export Data", help="Export current data for analysis"):
            try:
                # Generate export data
                export_data = generate_export_data()
                if export_data is not None and len(export_data) > 0:
                    st.download_button(
                        label="💾 Download CSV",
                        data=export_data.to_csv(index=False),
                        file_name=f"transparascore_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.error("No data available for export")
            except Exception as e:
                st.error(f"❌ Error generating export: {str(e)}")

def generate_export_data():
    """Generate export data for download"""
    try:
        from database.connection import get_db_session
        from database.models import Company, CreditScore, FinancialData
        
        with get_db_session() as session:
            # Get comprehensive data
            query = session.query(
                Company.symbol,
                Company.name,
                Company.sector,
                CreditScore.credit_score,
                CreditScore.risk_level,
                CreditScore.confidence,
                CreditScore.date.label('score_date'),
                FinancialData.debt_to_equity,
                FinancialData.current_ratio,
                FinancialData.return_on_assets,
                FinancialData.interest_coverage
            ).join(CreditScore, Company.id == CreditScore.company_id)\
             .join(FinancialData, Company.id == FinancialData.company_id)\
             .order_by(CreditScore.date.desc())
            
            df_export = pd.read_sql(query.statement, session.bind)
            return df_export
    
    except Exception as e:
        logger.error(f"Error generating export data: {str(e)}")
        return None

if __name__ == "__main__":
    main()

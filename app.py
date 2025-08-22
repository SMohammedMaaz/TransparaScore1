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
    """Render professional application header"""
    st.markdown("""
        <div class="header-container fade-in">
            <div style="display: flex; justify-content: space-between; align-items: center; position: relative; z-index: 2;">
                <div>
                    <div class="header-title">🏛️ TransparaScore</div>
                    <div class="header-subtitle">Real-Time Explainable Credit Intelligence Platform</div>
                </div>
                <div style="display: flex; flex-direction: column; align-items: end; gap: 1rem;">
                    <div id="system-status" style="font-size: 1.1rem; font-weight: 600;"></div>
                    <div style="font-size: 1rem; opacity: 0.9;">Last Updated: {}</div>
                </div>
            </div>
        </div>
    """.format(datetime.now().strftime("%H:%M:%S")), unsafe_allow_html=True)
    
    # Add system status
    scheduler_service = st.session_state.get('scheduler_service')
    if scheduler_service:
        try:
            job_status = scheduler_service.get_job_status()
            if job_status['status'] == 'running':
                status_html = '<span style="color: #10b981;">🟢 System Online</span>'
            else:
                status_html = '<span style="color: #f59e0b;">🟡 System Initializing</span>'
        except:
            status_html = '<span style="color: #ef4444;">🔴 System Offline</span>'
    else:
        status_html = '<span style="color: #ef4444;">🔴 System Offline</span>'
    
    st.markdown(f"""
        <script>
        document.getElementById('system-status').innerHTML = '{status_html}';
        </script>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render professional sidebar navigation"""
    with st.sidebar:
        # Logo section
        st.markdown("""
            <div style="
                text-align: center;
                padding: 2rem 1rem;
                background: var(--primary-gradient);
                border-radius: var(--border-radius-lg);
                color: white;
                margin-bottom: 2rem;
                box-shadow: var(--shadow-lg);
            ">
                <div style="font-size: 3rem; margin-bottom: 1rem;">🏛️</div>
                <div style="font-size: 1.2rem; font-weight: 700;">TransparaScore</div>
                <div style="font-size: 0.9rem; opacity: 0.9; margin-top: 0.5rem;">Credit Intelligence</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu with improved styling
        page = st.selectbox(
            "🧭 Navigate to Section",
            [
                "📈 Dashboard Overview",
                "📊 Credit Scores", 
                "🔍 Feature Analysis",
                "📰 News Analysis",
                "🚨 Alerts & Monitoring",
                "📋 System Status"
            ],
            help="Select a section to explore"
        )
        
        st.markdown("---")
        
        # Quick stats with enhanced cards
        st.subheader("⚡ Quick Statistics")
        
        try:
            from database.connection import get_db_session
            from database.models import Company, CreditScore, NewsItem
            
            with get_db_session() as session:
                company_count = session.query(Company).count()
                score_count = session.query(CreditScore).count()
                news_count = session.query(NewsItem).count()
                
                # Enhanced metric display
                st.markdown(f"""
                    <div style="display: grid; gap: 1rem; margin: 1rem 0;">
                        <div class="metric-card" style="text-align: center; padding: 1rem;">
                            <div style="font-size: 1.8rem; font-weight: 700; color: var(--info-color);">{company_count}</div>
                            <div style="font-size: 0.9rem; color: var(--text-secondary); margin-top: 0.25rem;">Companies</div>
                        </div>
                        <div class="metric-card" style="text-align: center; padding: 1rem;">
                            <div style="font-size: 1.8rem; font-weight: 700; color: var(--success-color);">{score_count}</div>
                            <div style="font-size: 0.9rem; color: var(--text-secondary); margin-top: 0.25rem;">Credit Scores</div>
                        </div>
                        <div class="metric-card" style="text-align: center; padding: 1rem;">
                            <div style="font-size: 1.8rem; font-weight: 700; color: var(--warning-color);">{news_count}</div>
                            <div style="font-size: 0.9rem; color: var(--text-secondary); margin-top: 0.25rem;">News Articles</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        
        except Exception as e:
            st.error("Unable to load statistics")
        
        st.markdown("---")
        
        # About section with better formatting
        st.subheader("ℹ️ About Platform")
        st.markdown("""
            <div style="
                background: var(--bg-primary);
                padding: 1.5rem;
                border-radius: var(--border-radius-lg);
                border: 1px solid var(--border-color);
                margin: 1rem 0;
            ">
                <p style="margin: 0 0 1rem 0; font-weight: 600; color: var(--text-primary);">TransparaScore Features:</p>
                <ul style="margin: 0; padding-left: 1.5rem; color: var(--text-secondary);">
                    <li>📊 Multi-source financial data</li>
                    <li>🤖 Machine learning models</li>
                    <li>🔍 SHAP explainability</li>
                    <li>📰 News sentiment analysis</li>
                    <li>⚡ Real-time updates</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        # System information with better styling
        with st.expander("🔧 System Information"):
            api_status = {
                'Alpha Vantage': '✅' if os.getenv('ALPHA_VANTAGE_API_KEY') else '❌',
                'News API': '✅' if os.getenv('NEWS_API_KEY') else '❌',
                'Database': '✅' if os.getenv('DATABASE_URL') else '❌'
            }
            
            st.markdown("""
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;">
                    <div style="margin-bottom: 1rem;">
                        <strong>API Status:</strong>
                    </div>
            """, unsafe_allow_html=True)
            
            for api, status in api_status.items():
                st.markdown(f"• {api}: {status}")
            
            st.markdown("""
                **System Info:**
                • Refresh: 15 minutes
                • Model: v1.0
                • Environment: Development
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

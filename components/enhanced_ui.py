import streamlit as st

def add_custom_css():
    """Add custom CSS for professional, modern UI/UX"""
    st.markdown("""
        <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
        
        /* Global Reset and Variables */
        :root {
            --primary-gradient: linear-gradient(135deg, #2563eb 0%, #7c3aed 50%, #db2777 100%);
            --secondary-gradient: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
            --success-color: #10b981;
            --warning-color: #f59e0b;
            --error-color: #ef4444;
            --info-color: #3b82f6;
            --text-primary: #0f172a;
            --text-secondary: #64748b;
            --text-light: #94a3b8;
            --bg-primary: #ffffff;
            --bg-secondary: #f8fafc;
            --bg-accent: #f1f5f9;
            --border-color: #e2e8f0;
            --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
            --border-radius: 12px;
            --border-radius-lg: 16px;
        }
        
        /* Global Typography */
        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        
        .stApp {
            background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 30%, #f1f5f9 100%);
        }
        
        .main {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        
        .main .block-container {
            max-width: 1200px;
            padding-left: 2rem;
            padding-right: 2rem;
        }
        
        /* Header Styles */
        .header-container {
            background: var(--primary-gradient);
            padding: 3rem 2rem;
            border-radius: var(--border-radius-lg);
            margin-bottom: 3rem;
            color: white;
            box-shadow: var(--shadow-xl);
            position: relative;
            overflow: hidden;
        }
        
        .header-container::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="0.5"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
            opacity: 0.3;
        }
        
        .header-title {
            font-size: 3.5rem;
            font-weight: 800;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            letter-spacing: -0.02em;
            position: relative;
            z-index: 1;
        }
        
        .header-subtitle {
            font-size: 1.4rem;
            font-weight: 400;
            opacity: 0.95;
            margin: 1rem 0 0 0;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
            position: relative;
            z-index: 1;
        }
        
        /* Navigation and Sidebar */
        .stSelectbox > div > div {
            background: white;
            border: 2px solid var(--border-color);
            border-radius: var(--border-radius);
            transition: all 0.2s ease;
            font-weight: 500;
        }
        
        .stSelectbox > div > div:hover {
            border-color: var(--info-color);
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }
        
        /* Metric Cards */
        .metric-card {
            background: var(--bg-primary);
            padding: 2rem;
            border-radius: var(--border-radius-lg);
            text-align: center;
            box-shadow: var(--shadow-lg);
            border: 1px solid var(--border-color);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .metric-card:hover {
            transform: translateY(-8px);
            box-shadow: var(--shadow-xl);
            border-color: var(--info-color);
        }
        
        .metric-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: var(--primary-gradient);
        }
        
        .metric-value {
            font-size: 2.75rem;
            font-weight: 800;
            margin: 0;
            color: var(--text-primary);
            letter-spacing: -0.02em;
        }
        
        .metric-label {
            font-size: 1rem;
            font-weight: 500;
            color: var(--text-secondary);
            margin: 0.75rem 0 0 0;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        .metric-delta {
            font-size: 0.9rem;
            font-weight: 600;
            margin: 0.5rem 0 0 0;
        }
        
        /* Cards and Containers */
        .info-card {
            background: var(--bg-primary);
            padding: 2rem;
            border-radius: var(--border-radius-lg);
            box-shadow: var(--shadow-lg);
            border: 1px solid var(--border-color);
            margin: 1.5rem 0;
            transition: all 0.2s ease;
        }
        
        .info-card:hover {
            box-shadow: var(--shadow-xl);
        }
        
        .success-card {
            background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
            border-color: var(--success-color);
            border-left: 4px solid var(--success-color);
        }
        
        .warning-card {
            background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
            border-color: var(--warning-color);
            border-left: 4px solid var(--warning-color);
        }
        
        .error-card {
            background: linear-gradient(135deg, #fef2f2 0%, #fecaca 100%);
            border-color: var(--error-color);
            border-left: 4px solid var(--error-color);
        }
        
        /* Buttons */
        .stButton > button {
            background: var(--primary-gradient) !important;
            color: white !important;
            border: none !important;
            padding: 0.875rem 2rem !important;
            border-radius: var(--border-radius) !important;
            font-weight: 600 !important;
            font-size: 1rem !important;
            transition: all 0.2s ease !important;
            box-shadow: var(--shadow-md) !important;
            text-transform: none !important;
            letter-spacing: 0.01em !important;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: var(--shadow-lg) !important;
        }
        
        .stButton > button:active {
            transform: translateY(0) !important;
        }
        
        /* Form Elements */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            border: 2px solid var(--border-color) !important;
            border-radius: var(--border-radius) !important;
            padding: 1rem !important;
            font-size: 1rem !important;
            font-weight: 500 !important;
            transition: all 0.2s ease !important;
            background: var(--bg-primary) !important;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: var(--info-color) !important;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
        }
        
        /* Status Indicators */
        .status-indicator {
            display: inline-flex;
            align-items: center;
            padding: 0.5rem 1rem;
            border-radius: 50px;
            font-size: 0.875rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        .status-online {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
        }
        
        .status-warning {
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            color: white;
            box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
        }
        
        .status-error {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            color: white;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
        }
        
        /* Activity Items */
        .activity-item {
            padding: 1.5rem;
            margin: 1rem 0;
            border-radius: var(--border-radius-lg);
            background: var(--bg-primary);
            border: 1px solid var(--border-color);
            border-left: 4px solid var(--info-color);
            box-shadow: var(--shadow-md);
            transition: all 0.2s ease;
        }
        
        .activity-item:hover {
            transform: translateX(8px);
            box-shadow: var(--shadow-lg);
        }
        
        /* Charts and Visualizations */
        .chart-container {
            background: var(--bg-primary);
            padding: 2rem;
            border-radius: var(--border-radius-lg);
            box-shadow: var(--shadow-lg);
            border: 1px solid var(--border-color);
            margin: 2rem 0;
        }
        
        /* Loading Indicators */
        .loading-container {
            text-align: center;
            padding: 4rem 2rem;
        }
        
        .loading-spinner {
            width: 64px;
            height: 64px;
            border: 4px solid var(--border-color);
            border-top: 4px solid var(--info-color);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 2rem;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Risk Level Colors */
        .risk-very-low { 
            color: var(--success-color); 
            font-weight: 700;
        }
        .risk-low { 
            color: #22c55e; 
            font-weight: 600;
        }
        .risk-medium { 
            color: var(--warning-color); 
            font-weight: 600;
        }
        .risk-high { 
            color: #f97316; 
            font-weight: 600;
        }
        .risk-very-high { 
            color: var(--error-color); 
            font-weight: 700;
        }
        
        /* Score Colors */
        .score-excellent { 
            color: var(--success-color); 
            font-weight: 800;
        }
        .score-good { 
            color: #22c55e; 
            font-weight: 700;
        }
        .score-fair { 
            color: var(--warning-color); 
            font-weight: 600;
        }
        .score-poor { 
            color: #f97316; 
            font-weight: 600;
        }
        .score-critical { 
            color: var(--error-color); 
            font-weight: 800;
        }
        
        /* Animations */
        .fade-in {
            animation: fadeIn 0.6s ease-out;
        }
        
        @keyframes fadeIn {
            0% { opacity: 0; transform: translateY(20px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        
        .slide-in {
            animation: slideIn 0.4s ease-out;
        }
        
        @keyframes slideIn {
            0% { transform: translateX(-100%); opacity: 0; }
            100% { transform: translateX(0); opacity: 1; }
        }
        
        /* Typography Enhancements */
        h1, h2, h3, h4, h5, h6 {
            color: var(--text-primary) !important;
            font-weight: 700 !important;
            letter-spacing: -0.025em !important;
        }
        
        p, div, span {
            color: var(--text-secondary) !important;
        }
        
        /* Sidebar Enhancements */
        .stSidebar {
            background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
        }
        
        .stSidebar .sidebar-content {
            background: transparent;
        }
        
        /* Table Enhancements */
        .stDataFrame {
            border-radius: var(--border-radius-lg);
            overflow: hidden;
            box-shadow: var(--shadow-lg);
            border: 1px solid var(--border-color);
        }
        
        /* Tab Enhancements */
        .stTabs [data-baseweb="tab-list"] {
            background: var(--bg-primary);
            border-radius: var(--border-radius);
            padding: 0.5rem;
            border: 1px solid var(--border-color);
            box-shadow: var(--shadow-sm);
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: var(--border-radius);
            padding: 0.75rem 1.5rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        
        .stTabs [aria-selected="true"] {
            background: var(--primary-gradient);
            color: white;
        }
        
        /* Responsive Design */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            
            .header-title {
                font-size: 2.5rem;
            }
            
            .header-subtitle {
                font-size: 1.1rem;
            }
            
            .metric-card {
                padding: 1.5rem;
            }
            
            .metric-value {
                font-size: 2rem;
            }
        }
        
        /* Dark Mode Support */
        @media (prefers-color-scheme: dark) {
            :root {
                --text-primary: #f8fafc;
                --text-secondary: #94a3b8;
                --text-light: #64748b;
                --bg-primary: #1e293b;
                --bg-secondary: #0f172a;
                --bg-accent: #334155;
                --border-color: #475569;
            }
        }
        </style>
    """, unsafe_allow_html=True)

def render_loading_spinner(message="Loading...", size="md"):
    """Render a professional loading spinner"""
    size_map = {"sm": "48px", "md": "64px", "lg": "80px"}
    spinner_size = size_map.get(size, "64px")
    
    st.markdown(f"""
        <div class="loading-container fade-in">
            <div class="loading-spinner" style="width: {spinner_size}; height: {spinner_size};"></div>
            <h3 style="color: var(--text-secondary); font-weight: 500; margin: 0;">{message}</h3>
        </div>
    """, unsafe_allow_html=True)

def render_success_message(title, message, icon="✅"):
    """Render a professional success message card"""
    st.markdown(f"""
        <div class="info-card success-card fade-in">
            <h3 style="color: var(--success-color); margin: 0 0 1rem 0; display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.5rem;">{icon}</span>
                {title}
            </h3>
            <p style="color: #065f46; margin: 0; font-weight: 500;">{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_warning_message(title, message, icon="⚠️"):
    """Render a professional warning message card"""
    st.markdown(f"""
        <div class="info-card warning-card fade-in">
            <h3 style="color: var(--warning-color); margin: 0 0 1rem 0; display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.5rem;">{icon}</span>
                {title}
            </h3>
            <p style="color: #92400e; margin: 0; font-weight: 500;">{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_error_message(title, message, icon="❌"):
    """Render a professional error message card"""
    st.markdown(f"""
        <div class="info-card error-card fade-in">
            <h3 style="color: var(--error-color); margin: 0 0 1rem 0; display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.5rem;">{icon}</span>
                {title}
            </h3>
            <p style="color: #991b1b; margin: 0; font-weight: 500;">{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_metric_card(title, value, delta=None, color="var(--info-color)", icon=None):
    """Render an enhanced professional metric card"""
    delta_html = ""
    if delta is not None:
        delta_color = "var(--success-color)" if delta > 0 else "var(--error-color)" if delta < 0 else "var(--text-secondary)"
        delta_icon = "📈" if delta > 0 else "📉" if delta < 0 else "➡️"
        delta_html = f"""
            <div class="metric-delta" style="color: {delta_color};">
                <span style="margin-right: 0.25rem;">{delta_icon}</span>
                {delta:+.1f}
            </div>
        """
    
    icon_html = f'<div style="font-size: 2rem; margin-bottom: 1rem;">{icon}</div>' if icon else ""
    
    st.markdown(f"""
        <div class="metric-card fade-in">
            {icon_html}
            <div class="metric-value" style="color: {color};">{value}</div>
            <div class="metric-label">{title}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)

def render_status_badge(status, type="info"):
    """Render a professional status badge"""
    class_map = {
        "success": "status-online",
        "warning": "status-warning", 
        "error": "status-error",
        "info": "status-online"
    }
    
    css_class = class_map.get(type, "status-online")
    
    return f'<span class="status-indicator {css_class}">{status}</span>'
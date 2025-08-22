import streamlit as st

def add_custom_css():
    """Add custom CSS for enhanced UI/UX"""
    st.markdown("""
        <style>
        /* Global Styles */
        .main {
            padding-top: 1rem;
        }
        
        /* Header Styles */
        .header-container {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 15px;
            margin-bottom: 2rem;
            color: white;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        
        .header-title {
            font-size: 3rem;
            font-weight: 700;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header-subtitle {
            font-size: 1.2rem;
            opacity: 0.9;
            margin: 0.5rem 0 0 0;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
        }
        
        /* Metric Cards */
        .metric-card {
            background: rgba(255, 255, 255, 0.95);
            padding: 1.5rem;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            backdrop-filter: blur(10px);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: 700;
            margin: 0;
        }
        
        .metric-label {
            font-size: 0.9rem;
            opacity: 0.7;
            margin: 0.5rem 0 0 0;
        }
        
        /* Sidebar Enhancements */
        .sidebar .sidebar-content {
            background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
        }
        
        /* Navigation Buttons */
        .nav-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white !important;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
            box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3);
        }
        
        .nav-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 20px rgba(102, 126, 234, 0.4);
        }
        
        /* Status Indicators */
        .status-online {
            background: #28a745;
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        
        .status-warning {
            background: #ffc107;
            color: #212529;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        
        .status-error {
            background: #dc3545;
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        
        /* Cards and Containers */
        .info-card {
            background: rgba(255, 255, 255, 0.95);
            padding: 1.5rem;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-left: 4px solid #667eea;
            margin: 1rem 0;
        }
        
        .success-card {
            background: rgba(40, 167, 69, 0.1);
            border: 1px solid rgba(40, 167, 69, 0.3);
            border-left: 4px solid #28a745;
        }
        
        .warning-card {
            background: rgba(255, 193, 7, 0.1);
            border: 1px solid rgba(255, 193, 7, 0.3);
            border-left: 4px solid #ffc107;
        }
        
        .error-card {
            background: rgba(220, 53, 69, 0.1);
            border: 1px solid rgba(220, 53, 69, 0.3);
            border-left: 4px solid #dc3545;
        }
        
        /* Activity Feed */
        .activity-item {
            padding: 1rem;
            margin: 0.5rem 0;
            border-radius: 10px;
            border-left: 3px solid #667eea;
            background: rgba(102, 126, 234, 0.05);
            transition: all 0.2s ease;
        }
        
        .activity-item:hover {
            background: rgba(102, 126, 234, 0.1);
            transform: translateX(5px);
        }
        
        /* Charts and Visualizations */
        .chart-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 1.5rem;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            margin: 1rem 0;
        }
        
        /* Loading Spinners */
        .loading-container {
            text-align: center;
            padding: 3rem;
        }
        
        .loading-spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 1rem;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Responsive Design */
        @media (max-width: 768px) {
            .header-title {
                font-size: 2rem;
            }
            
            .metric-card {
                padding: 1rem;
            }
            
            .metric-value {
                font-size: 1.8rem;
            }
        }
        
        /* Animations */
        .fade-in {
            animation: fadeIn 0.5s ease-in;
        }
        
        @keyframes fadeIn {
            0% { opacity: 0; transform: translateY(20px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        
        .slide-in {
            animation: slideIn 0.3s ease-out;
        }
        
        @keyframes slideIn {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(0); }
        }
        
        /* Risk Level Colors */
        .risk-very-low { color: #28a745; }
        .risk-low { color: #20c997; }
        .risk-medium { color: #ffc107; }
        .risk-high { color: #fd7e14; }
        .risk-very-high { color: #dc3545; }
        
        /* Score Colors */
        .score-excellent { color: #28a745; font-weight: 700; }
        .score-good { color: #20c997; font-weight: 600; }
        .score-fair { color: #ffc107; font-weight: 600; }
        .score-poor { color: #fd7e14; font-weight: 600; }
        .score-critical { color: #dc3545; font-weight: 700; }
        
        /* Buttons */
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            padding: 0.75rem 2rem;
            border-radius: 25px;
            color: white;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .btn-secondary {
            background: rgba(108, 117, 125, 0.1);
            border: 1px solid #6c757d;
            padding: 0.75rem 2rem;
            border-radius: 25px;
            color: #6c757d;
            font-weight: 600;
        }
        
        /* Form Elements */
        .stTextInput > div > div > input {
            border-radius: 10px;
            border: 2px solid rgba(102, 126, 234, 0.3);
            padding: 0.75rem 1rem;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
        }
        
        .stSelectbox > div > div > div {
            border-radius: 10px;
            border: 2px solid rgba(102, 126, 234, 0.3);
        }
        </style>
    """, unsafe_allow_html=True)

def render_loading_spinner(message="Loading..."):
    """Render a loading spinner with message"""
    st.markdown(f"""
        <div class="loading-container">
            <div class="loading-spinner"></div>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_success_message(title, message):
    """Render a success message card"""
    st.markdown(f"""
        <div class="info-card success-card">
            <h4>✅ {title}</h4>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_warning_message(title, message):
    """Render a warning message card"""
    st.markdown(f"""
        <div class="info-card warning-card">
            <h4>⚠️ {title}</h4>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_error_message(title, message):
    """Render an error message card"""
    st.markdown(f"""
        <div class="info-card error-card">
            <h4>❌ {title}</h4>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)

def render_metric_card(title, value, delta=None, color="#667eea"):
    """Render an enhanced metric card"""
    delta_html = ""
    if delta:
        delta_color = "green" if delta > 0 else "red" if delta < 0 else "gray"
        delta_icon = "📈" if delta > 0 else "📉" if delta < 0 else "➡️"
        delta_html = f'<p style="color: {delta_color}; margin: 0.25rem 0 0 0;">{delta_icon} {delta:+.1f}</p>'
    
    st.markdown(f"""
        <div class="metric-card">
            <h2 class="metric-value" style="color: {color};">{value}</h2>
            <p class="metric-label">{title}</p>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)
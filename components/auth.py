import streamlit as st
import hashlib
import pandas as pd
from datetime import datetime, timedelta
from database.connection import get_db_session
from database.models import User
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return hash_password(password) == hashed

def init_auth():
    """Initialize authentication state"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = 'user'

def check_authentication():
    """Check if user is authenticated"""
    init_auth()
    return st.session_state.authenticated

def get_current_user():
    """Get current authenticated user info"""
    return {
        'user_id': st.session_state.get('user_id'),
        'username': st.session_state.get('username'),
        'role': st.session_state.get('user_role', 'user')
    }

def create_user(username: str, email: str, password: str, role: str = 'user') -> bool:
    """Create a new user account"""
    try:
        with get_db_session() as session:
            # Check if user already exists
            existing_user = session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                return False, "Username or email already exists"
            
            # Create new user
            new_user = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                role=role,
                is_active=True,
                created_at=datetime.utcnow()
            )
            
            session.add(new_user)
            session.commit()
            return True, "Account created successfully"
            
    except Exception as e:
        return False, f"Error creating account: {str(e)}"

def login_user(username: str, password: str) -> tuple:
    """Authenticate user login"""
    try:
        with get_db_session() as session:
            user = session.query(User).filter(
                (User.username == username) | (User.email == username)
            ).first()
            
            if user and verify_password(password, user.password_hash) and user.is_active:
                # Set session state
                st.session_state.authenticated = True
                st.session_state.user_id = user.id
                st.session_state.username = user.username
                st.session_state.user_role = user.role or 'user'
                
                # Update last login
                user.last_login = datetime.utcnow()
                session.commit()
                
                return True, "Login successful"
            else:
                return False, "Invalid username/password or inactive account"
                
    except Exception as e:
        return False, f"Login error: {str(e)}"

def logout_user():
    """Log out current user"""
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.user_role = 'user'

def render_auth_forms():
    """Render professional authentication forms with modern design"""
    init_auth()
    
    # Professional CSS for auth forms
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        .auth-main-container {
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem;
            font-family: 'Inter', sans-serif;
        }
        
        .auth-wrapper {
            background: rgba(255, 255, 255, 0.98);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: 0 32px 64px rgba(0, 0, 0, 0.2);
            padding: 0;
            max-width: 480px;
            width: 100%;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.3);
        }
        
        .auth-header {
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 50%, #db2777 100%);
            padding: 3rem 2rem 2rem;
            text-align: center;
            color: white;
            position: relative;
            overflow: hidden;
        }
        
        .auth-header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="dots" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="1" fill="rgba(255,255,255,0.1)"/></pattern></defs><rect width="100" height="100" fill="url(%23dots)"/></svg>');
            animation: float 20s ease-in-out infinite;
            opacity: 0.3;
        }
        
        @keyframes float {
            0%, 100% { transform: translateX(0) translateY(0); }
            50% { transform: translateX(-20px) translateY(-20px); }
        }
        
        .auth-logo {
            font-size: 4rem;
            margin-bottom: 1rem;
            position: relative;
            z-index: 2;
        }
        
        .auth-title {
            font-size: 2.5rem;
            font-weight: 800;
            margin: 0 0 0.5rem;
            letter-spacing: -0.02em;
            position: relative;
            z-index: 2;
        }
        
        .auth-subtitle {
            font-size: 1.1rem;
            font-weight: 400;
            margin: 0;
            opacity: 0.9;
            position: relative;
            z-index: 2;
        }
        
        .auth-content {
            padding: 2.5rem;
        }
        
        .auth-form-title {
            font-size: 1.75rem;
            font-weight: 700;
            color: #1e293b;
            margin: 0 0 0.5rem;
            text-align: center;
        }
        
        .auth-form-subtitle {
            font-size: 1rem;
            color: #64748b;
            margin: 0 0 2rem;
            text-align: center;
            font-weight: 500;
        }
        
        .stTextInput > label {
            font-weight: 600 !important;
            color: #374151 !important;
            font-size: 0.9rem !important;
            margin-bottom: 0.5rem !important;
        }
        
        .stTextInput > div > div > input {
            border: 2px solid #e5e7eb !important;
            border-radius: 12px !important;
            padding: 1rem 1.25rem !important;
            font-size: 1rem !important;
            font-weight: 500 !important;
            transition: all 0.2s ease !important;
            background: #ffffff !important;
            color: #1f2937 !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #3b82f6 !important;
            box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.1) !important;
        }
        
        .stTextInput > div > div > input::placeholder {
            color: #9ca3af !important;
            font-weight: 400 !important;
        }
        
        .auth-button {
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 1rem 2rem !important;
            font-size: 1.1rem !important;
            font-weight: 700 !important;
            width: 100% !important;
            transition: all 0.2s ease !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3) !important;
            margin-top: 1.5rem !important;
        }
        
        .auth-button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(37, 99, 235, 0.4) !important;
        }
        
        .demo-card {
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
            border: 2px solid #0284c7;
            border-radius: 16px;
            padding: 1.5rem;
            margin-top: 2rem;
            text-align: center;
        }
        
        .demo-title {
            font-size: 1.1rem;
            font-weight: 700;
            color: #0284c7;
            margin: 0 0 1rem;
        }
        
        .demo-credentials {
            background: white;
            border-radius: 12px;
            padding: 1rem;
            font-family: 'JetBrains Mono', monospace;
            border: 1px solid #cbd5e1;
            margin: 0.5rem 0;
        }
        
        .demo-label {
            font-weight: 600;
            color: #374151;
        }
        
        .demo-value {
            color: #0284c7;
            font-weight: 600;
        }
        
        .form-divider {
            text-align: center;
            margin: 2rem 0;
            position: relative;
        }
        
        .form-divider::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 0;
            right: 0;
            height: 1px;
            background: #e5e7eb;
        }
        
        .form-divider span {
            background: white;
            padding: 0 1rem;
            color: #6b7280;
            font-weight: 500;
        }
        
        .auth-tabs {
            display: flex;
            background: #f8fafc;
            border-radius: 12px;
            padding: 0.5rem;
            margin-bottom: 2rem;
        }
        
        .auth-tab {
            flex: 1;
            padding: 0.75rem;
            text-align: center;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            color: #64748b;
        }
        
        .auth-tab.active {
            background: white;
            color: #2563eb;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .error-message {
            background: #fef2f2;
            border: 2px solid #f87171;
            border-radius: 12px;
            padding: 1rem;
            margin: 1rem 0;
            color: #991b1b;
            font-weight: 500;
        }
        
        .success-message {
            background: #f0fdf4;
            border: 2px solid #4ade80;
            border-radius: 12px;
            padding: 1rem;
            margin: 1rem 0;
            color: #166534;
            font-weight: 500;
        }
        
        @media (max-width: 640px) {
            .auth-main-container {
                padding: 1rem;
            }
            
            .auth-wrapper {
                max-width: 100%;
            }
            
            .auth-header {
                padding: 2rem 1.5rem 1.5rem;
            }
            
            .auth-title {
                font-size: 2rem;
            }
            
            .auth-content {
                padding: 2rem 1.5rem;
            }
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Main auth container
    st.markdown("""
        <div class="auth-main-container">
            <div class="auth-wrapper">
                <div class="auth-header">
                    <div class="auth-logo">🏛️</div>
                    <div class="auth-title">TransparaScore</div>
                    <div class="auth-subtitle">Real-Time Explainable Credit Intelligence Platform</div>
                </div>
                <div class="auth-content">
    """, unsafe_allow_html=True)
    
    # Create tabs manually with better styling
    tab_option = st.radio("Choose Action", ["Sign In", "Sign Up"], horizontal=True, key="auth_tabs", label_visibility="hidden")
    
    if tab_option == "Sign In":
        st.markdown("""
            <div class="auth-form-title">Welcome Back</div>
            <div class="auth-form-subtitle">Sign in to access your dashboard</div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form", clear_on_submit=False):
            st.markdown('<div style="margin-bottom: 1rem;">', unsafe_allow_html=True)
            username = st.text_input("👤 Email or Username", placeholder="Enter your email or username", key="login_username")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div style="margin-bottom: 1.5rem;">', unsafe_allow_html=True)
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password", key="login_password")
            st.markdown('</div>', unsafe_allow_html=True)
            
            login_button = st.form_submit_button("🚀 Sign In", use_container_width=True)
            
            if login_button:
                if username and password:
                    with st.spinner("Signing you in..."):
                        success, message = login_user(username, password)
                        if success:
                            st.success("✅ " + message)
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ " + message)
                else:
                    st.error("❌ Please fill in all fields")
        
        # Demo credentials card
        st.markdown("""
            <div class="demo-card">
                <div class="demo-title">🎯 Demo Account</div>
                <div class="demo-credentials">
                    <div><span class="demo-label">Email:</span> <span class="demo-value">demo@transparascore.com</span></div>
                </div>
                <div class="demo-credentials">
                    <div><span class="demo-label">Password:</span> <span class="demo-value">demo123</span></div>
                </div>
                <div style="margin-top: 1rem; color: #64748b; font-size: 0.9rem;">
                    Use these credentials to explore the platform
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    else:  # Sign Up
        st.markdown("""
            <div class="auth-form-title">Create Account</div>
            <div class="auth-form-subtitle">Join us to start analyzing credit intelligence</div>
        """, unsafe_allow_html=True)
        
        with st.form("signup_form", clear_on_submit=False):
            col1, col2 = st.columns(2)
            
            with col1:
                new_username = st.text_input("👤 Username", placeholder="Choose username", key="signup_username")
            
            with col2:
                role = st.selectbox("👥 Role", ["user", "analyst", "admin"], help="Select your role")
            
            new_email = st.text_input("📧 Email Address", placeholder="Enter your email", key="signup_email")
            
            col3, col4 = st.columns(2)
            
            with col3:
                new_password = st.text_input("🔒 Password", type="password", placeholder="Create password", key="signup_password")
            
            with col4:
                confirm_password = st.text_input("🔒 Confirm", type="password", placeholder="Confirm password", key="confirm_password")
            
            signup_button = st.form_submit_button("✨ Create Account", use_container_width=True)
            
            if signup_button:
                if new_username and new_email and new_password and confirm_password:
                    if new_password != confirm_password:
                        st.error("❌ Passwords do not match")
                    elif len(new_password) < 6:
                        st.error("❌ Password must be at least 6 characters long")
                    elif "@" not in new_email or "." not in new_email:
                        st.error("❌ Please enter a valid email address")
                    else:
                        with st.spinner("Creating your account..."):
                            success, message = create_user(new_username, new_email, new_password, role)
                            if success:
                                st.success("✅ " + message + " You can now sign in!")
                                st.balloons()
                            else:
                                st.error("❌ " + message)
                else:
                    st.error("❌ Please fill in all required fields")
    
    # Close containers
    st.markdown("""
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_user_menu():
    """Render professional user menu in sidebar"""
    if not check_authentication():
        return
    
    user = get_current_user()
    
    with st.sidebar:
        st.markdown("---")
        
        # User info with modern styling
        st.markdown(f"""
            <div style="
                padding: 1.5rem; 
                background: var(--primary-gradient);
                border-radius: var(--border-radius-lg); 
                color: white; 
                text-align: center;
                box-shadow: var(--shadow-lg);
                margin: 1rem 0;
            ">
                <div style="font-size: 2.5rem; margin-bottom: 1rem;">👤</div>
                <h3 style="margin: 0 0 0.5rem 0; font-weight: 700; font-size: 1.2rem;">{user['username']}</h3>
                <div style="
                    background: rgba(255,255,255,0.2); 
                    padding: 0.5rem 1rem; 
                    border-radius: 50px; 
                    font-size: 0.9rem; 
                    font-weight: 600;
                    display: inline-block;
                ">
                    {user['role'].title()}
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Logout button with better styling
        if st.button("🚪 Sign Out", use_container_width=True, type="secondary"):
            logout_user()
            st.success("Signed out successfully!")
            st.rerun()

def require_auth(func):
    """Decorator to require authentication for a function"""
    def wrapper(*args, **kwargs):
        if not check_authentication():
            render_auth_forms()
            return None
        return func(*args, **kwargs)
    return wrapper

def require_role(required_role: str):
    """Decorator to require specific role for a function"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not check_authentication():
                render_auth_forms()
                return None
            
            user = get_current_user()
            user_role = user.get('role', 'user')
            
            # Role hierarchy: admin > analyst > user
            role_hierarchy = {'user': 0, 'analyst': 1, 'admin': 2}
            
            if role_hierarchy.get(user_role, 0) < role_hierarchy.get(required_role, 99):
                st.error(f"Access denied. This feature requires {required_role} role or higher.")
                return None
                
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Initialize demo user on startup
def init_demo_user():
    """Initialize demo user if not exists"""
    try:
        with get_db_session() as session:
            demo_user = session.query(User).filter(User.email == "demo@transparascore.com").first()
            if not demo_user:
                demo_user = User(
                    username="demo_user",
                    email="demo@transparascore.com",
                    password_hash=hash_password("demo123"),
                    role="admin",
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                session.add(demo_user)
                session.commit()
    except:
        pass  # Ignore if table doesn't exist yet
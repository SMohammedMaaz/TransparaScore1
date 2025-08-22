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
    """Render authentication forms (login/signup)"""
    init_auth()
    
    # Custom CSS for beautiful auth forms
    st.markdown("""
        <style>
        .auth-container {
            max-width: 400px;
            margin: 2rem auto;
            padding: 2rem;
            border-radius: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        .auth-form {
            background: rgba(255, 255, 255, 0.95);
            padding: 2rem;
            border-radius: 10px;
            backdrop-filter: blur(10px);
        }
        .auth-title {
            text-align: center;
            color: #2c3e50;
            font-size: 2rem;
            margin-bottom: 1rem;
            font-weight: 600;
        }
        .auth-subtitle {
            text-align: center;
            color: #6c757d;
            margin-bottom: 2rem;
        }
        .welcome-text {
            text-align: center;
            color: white;
            font-size: 2.5rem;
            margin-bottom: 1rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .welcome-subtitle {
            text-align: center;
            color: rgba(255,255,255,0.9);
            font-size: 1.2rem;
            margin-bottom: 2rem;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Welcome header
    st.markdown('<div class="welcome-text">🏛️ TransparaScore</div>', unsafe_allow_html=True)
    st.markdown('<div class="welcome-subtitle">Real-Time Explainable Credit Intelligence Platform</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    st.markdown('<div class="auth-form">', unsafe_allow_html=True)
    
    # Authentication tabs
    tab1, tab2 = st.tabs(["🔐 Sign In", "📝 Sign Up"])
    
    with tab1:
        st.markdown('<div class="auth-title">Welcome Back</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subtitle">Sign in to your account</div>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("👤 Username or Email", placeholder="Enter your username or email")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                login_button = st.form_submit_button("🚀 Sign In", use_container_width=True)
            
            if login_button:
                if username and password:
                    success, message = login_user(username, password)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error("Please fill in all fields")
        
        # Demo credentials
        with st.expander("🎯 Demo Credentials"):
            st.info("""
            **Demo Account:**
            - Username: `demo@transparascore.com`
            - Password: `demo123`
            
            Or create your own account using the Sign Up tab!
            """)
    
    with tab2:
        st.markdown('<div class="auth-title">Join Us</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subtitle">Create your account</div>', unsafe_allow_html=True)
        
        with st.form("signup_form"):
            new_username = st.text_input("👤 Username", placeholder="Choose a unique username")
            new_email = st.text_input("📧 Email", placeholder="Enter your email address")
            new_password = st.text_input("🔒 Password", type="password", placeholder="Create a strong password")
            confirm_password = st.text_input("🔒 Confirm Password", type="password", placeholder="Confirm your password")
            
            # Role selection (optional for admin)
            role_options = ["user", "analyst", "admin"]
            role = st.selectbox("👥 Role", role_options, help="Select your role in the organization")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                signup_button = st.form_submit_button("✨ Create Account", use_container_width=True)
            
            if signup_button:
                if new_username and new_email and new_password and confirm_password:
                    if new_password != confirm_password:
                        st.error("Passwords do not match")
                    elif len(new_password) < 6:
                        st.error("Password must be at least 6 characters long")
                    else:
                        success, message = create_user(new_username, new_email, new_password, role)
                        if success:
                            st.success(message + " Please sign in with your new account.")
                        else:
                            st.error(message)
                else:
                    st.error("Please fill in all fields")
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

def render_user_menu():
    """Render user menu in sidebar"""
    if not check_authentication():
        return
    
    user = get_current_user()
    
    with st.sidebar:
        st.markdown("---")
        
        # User info
        st.markdown(f"""
            <div style="padding: 15px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; text-align: center;">
                <h3 style="margin: 0;">👤 {user['username']}</h3>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Role: {user['role'].title()}</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Sign Out", use_container_width=True):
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
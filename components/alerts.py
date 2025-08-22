import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from database.connection import get_db_session
from database.models import Company, Alert, CreditScore
from utils.helpers import format_percentage

def render_alerts():
    """Render alerts and monitoring dashboard"""
    st.header("🚨 Alerts & Monitoring")
    
    # Load alerts data
    alerts_data = load_alerts_data()
    
    if not alerts_data:
        st.warning("No alerts available. The system generates alerts when significant credit changes occur.")
        return
    
    # Key metrics
    render_alert_metrics(alerts_data)
    
    # Alert management
    col1, col2 = st.columns([2, 1])
    
    with col1:
        render_alert_feed(alerts_data)
    
    with col2:
        render_alert_summary(alerts_data)
        render_alert_controls()
    
    # Alert analytics
    render_alert_analytics(alerts_data)

def load_alerts_data():
    """Load alerts data from database"""
    try:
        with get_db_session() as session:
            # Get recent alerts with company information
            recent_alerts = session.query(
                Alert.id,
                Alert.alert_type,
                Alert.severity,
                Alert.title,
                Alert.message,
                Alert.previous_score,
                Alert.current_score,
                Alert.score_change,
                Alert.is_read,
                Alert.is_dismissed,
                Alert.created_at,
                Company.name.label('company_name'),
                Company.symbol.label('company_symbol')
            ).join(Company, Alert.company_id == Company.id)\
             .filter(Alert.created_at >= datetime.now() - timedelta(days=30))\
             .order_by(Alert.created_at.desc()).all()
            
            if not recent_alerts:
                return None
            
            # Convert to list of dictionaries
            alerts_list = []
            for alert in recent_alerts:
                alerts_list.append({
                    'id': alert.id,
                    'alert_type': alert.alert_type,
                    'severity': alert.severity,
                    'title': alert.title,
                    'message': alert.message,
                    'previous_score': alert.previous_score,
                    'current_score': alert.current_score,
                    'score_change': alert.score_change,
                    'is_read': alert.is_read,
                    'is_dismissed': alert.is_dismissed,
                    'created_at': alert.created_at,
                    'company_name': alert.company_name,
                    'company_symbol': alert.company_symbol
                })
            
            return alerts_list
            
    except Exception as e:
        st.error(f"Error loading alerts data: {str(e)}")
        return None

def render_alert_metrics(alerts_data):
    """Render alert metrics"""
    if not alerts_data:
        return
    
    # Calculate metrics
    total_alerts = len(alerts_data)
    active_alerts = len([a for a in alerts_data if not a['is_dismissed']])
    unread_alerts = len([a for a in alerts_data if not a['is_read']])
    
    critical_alerts = len([a for a in alerts_data if a['severity'] == 'critical'])
    high_alerts = len([a for a in alerts_data if a['severity'] == 'high'])
    
    # Display metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Alerts", total_alerts)
    
    with col2:
        st.metric("Active Alerts", active_alerts, 
                 delta=f"{active_alerts - (total_alerts - active_alerts)} vs dismissed")
    
    with col3:
        st.metric("Unread", unread_alerts)
    
    with col4:
        critical_color = "#dc3545"
        st.markdown(f"""
            <div style="text-align: center; padding: 10px; border-radius: 5px; background-color: {critical_color}15;">
                <h3 style="color: {critical_color}; margin: 0;">{critical_alerts}</h3>
                <p style="margin: 0; font-size: 14px;">Critical Alerts</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col5:
        high_color = "#fd7e14"
        st.markdown(f"""
            <div style="text-align: center; padding: 10px; border-radius: 5px; background-color: {high_color}15;">
                <h3 style="color: {high_color}; margin: 0;">{high_alerts}</h3>
                <p style="margin: 0; font-size: 14px;">High Priority</p>
            </div>
        """, unsafe_allow_html=True)

def render_alert_feed(alerts_data):
    """Render main alert feed"""
    st.subheader("📋 Alert Feed")
    
    if not alerts_data:
        st.info("No alerts to display.")
        return
    
    # Filter controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        severity_filter = st.selectbox(
            "Filter by Severity",
            ["All", "critical", "high", "medium", "low"]
        )
    
    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Active", "Dismissed", "Unread"]
        )
    
    with col3:
        type_filter = st.selectbox(
            "Filter by Type",
            ["All"] + list(set(a['alert_type'] for a in alerts_data))
        )
    
    # Apply filters
    filtered_alerts = alerts_data
    
    if severity_filter != "All":
        filtered_alerts = [a for a in filtered_alerts if a['severity'] == severity_filter]
    
    if status_filter == "Active":
        filtered_alerts = [a for a in filtered_alerts if not a['is_dismissed']]
    elif status_filter == "Dismissed":
        filtered_alerts = [a for a in filtered_alerts if a['is_dismissed']]
    elif status_filter == "Unread":
        filtered_alerts = [a for a in filtered_alerts if not a['is_read']]
    
    if type_filter != "All":
        filtered_alerts = [a for a in filtered_alerts if a['alert_type'] == type_filter]
    
    # Display alerts
    for alert in filtered_alerts[:20]:  # Limit to 20 most recent
        render_alert_card(alert)

def render_alert_card(alert):
    """Render individual alert card"""
    # Severity colors
    severity_colors = {
        'critical': '#dc3545',
        'high': '#fd7e14',
        'medium': '#ffc107',
        'low': '#28a745'
    }
    
    severity_color = severity_colors.get(alert['severity'], '#6c757d')
    
    # Status indicators
    status_badges = []
    if not alert['is_read']:
        status_badges.append('<span style="background: #007bff; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.8em;">NEW</span>')
    if alert['is_dismissed']:
        status_badges.append('<span style="background: #6c757d; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.8em;">DISMISSED</span>')
    
    status_html = " ".join(status_badges)
    
    # Score change formatting
    score_change_str = ""
    if alert['score_change'] is not None:
        change_color = "#28a745" if alert['score_change'] > 0 else "#dc3545"
        change_icon = "📈" if alert['score_change'] > 0 else "📉"
        score_change_str = f"""
            <div style="margin-top: 10px;">
                <strong>Score Change:</strong> 
                <span style="color: {change_color};">
                    {change_icon} {alert['previous_score']:.1f} → {alert['current_score']:.1f} 
                    ({alert['score_change']:+.1f} points)
                </span>
            </div>
        """
    
    # Format timestamp
    timestamp = alert['created_at'].strftime("%m/%d/%Y %H:%M")
    
    st.markdown(f"""
        <div style="padding: 15px; margin: 10px 0; border-left: 4px solid {severity_color}; 
                    background-color: {severity_color}15; border-radius: 5px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <div>
                    <strong style="color: {severity_color};">
                        🚨 {alert['severity'].upper()} - {alert['company_name']} ({alert['company_symbol']})
                    </strong>
                    {status_html}
                </div>
                <span style="color: gray; font-size: 0.9em;">{timestamp}</span>
            </div>
            <h4 style="margin: 5px 0;">{alert['title']}</h4>
            <p style="margin: 5px 0; color: #666;">{alert['message']}</p>
            {score_change_str}
            <div style="margin-top: 10px;">
                <small style="color: #6c757d;">Alert Type: {alert['alert_type']}</small>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_alert_summary(alerts_data):
    """Render alert summary statistics"""
    st.subheader("📊 Alert Summary")
    
    if not alerts_data:
        st.info("No alert data available.")
        return
    
    # Severity distribution
    severity_counts = {}
    for alert in alerts_data:
        severity = alert['severity']
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Create pie chart
    fig = px.pie(
        values=list(severity_counts.values()),
        names=list(severity_counts.keys()),
        title="Alerts by Severity",
        color_discrete_map={
            'critical': '#dc3545',
            'high': '#fd7e14',
            'medium': '#ffc107',
            'low': '#28a745'
        }
    )
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)
    
    # Alert types
    st.markdown("**Alert Types:**")
    type_counts = {}
    for alert in alerts_data:
        alert_type = alert['alert_type']
        type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
    
    for alert_type, count in type_counts.items():
        st.markdown(f"• {alert_type.replace('_', ' ').title()}: {count}")

def render_alert_controls():
    """Render alert management controls"""
    st.subheader("🔧 Alert Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Mark All as Read", use_container_width=True):
            mark_all_alerts_as_read()
            st.success("All alerts marked as read")
            st.rerun()
    
    with col2:
        if st.button("Clear Dismissed", use_container_width=True):
            clear_dismissed_alerts()
            st.success("Dismissed alerts cleared")
            st.rerun()
    
    st.markdown("---")
    
    # Alert settings
    st.markdown("**Alert Settings:**")
    
    score_threshold = st.slider(
        "Score Change Threshold", 
        min_value=1.0, 
        max_value=10.0, 
        value=3.0,
        help="Generate alerts when score changes by this amount"
    )
    
    alert_frequency = st.selectbox(
        "Alert Frequency",
        ["Immediate", "Hourly", "Daily"],
        help="How often to check for new alerts"
    )
    
    if st.button("Save Settings", use_container_width=True):
        save_alert_settings(score_threshold, alert_frequency)
        st.success("Alert settings saved")

def render_alert_analytics(alerts_data):
    """Render alert analytics and trends"""
    st.subheader("📈 Alert Analytics")
    
    if not alerts_data:
        st.info("No analytics data available.")
        return
    
    # Create DataFrame for analysis
    df_alerts = pd.DataFrame(alerts_data)
    df_alerts['date'] = pd.to_datetime(df_alerts['created_at']).dt.date
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily alert count
        daily_counts = df_alerts.groupby('date').size().reset_index(name='count')
        
        fig = px.line(
            daily_counts,
            x='date',
            y='count',
            title='Daily Alert Count',
            markers=True
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Alerts by company
        company_counts = df_alerts.groupby('company_name').size().reset_index(name='count')
        company_counts = company_counts.nlargest(10, 'count')
        
        fig = px.bar(
            company_counts,
            x='count',
            y='company_name',
            orientation='h',
            title='Top Companies by Alert Count'
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

def mark_all_alerts_as_read():
    """Mark all alerts as read"""
    try:
        with get_db_session() as session:
            session.query(Alert).update({'is_read': True})
            session.commit()
    except Exception as e:
        st.error(f"Error marking alerts as read: {str(e)}")

def clear_dismissed_alerts():
    """Clear dismissed alerts from database"""
    try:
        with get_db_session() as session:
            session.query(Alert).filter(Alert.is_dismissed == True).delete()
            session.commit()
    except Exception as e:
        st.error(f"Error clearing dismissed alerts: {str(e)}")

def save_alert_settings(threshold, frequency):
    """Save alert settings (placeholder - would integrate with backend)"""
    # In a real implementation, this would save to database or config
    st.session_state.alert_threshold = threshold
    st.session_state.alert_frequency = frequency
# Streamlit UI Components Module
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from config import *

def init_page_style():
    """Initialize custom CSS styling"""
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
    }}
    
    html, body, [class*="css"] {{
        background-color: {DARK_BG};
        color: {LIGHT_TEXT};
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, rgba(15,23,36,0.8), rgba(17,24,39,0.8));
        border: 1px solid rgba(0,255,170,0.2);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 8px 32px rgba(0,255,170,0.1);
    }}
    
    .alert-critical {{
        background-color: rgba(255,68,68,0.2);
        border-left: 4px solid {CRITICAL_COLOR};
    }}
    
    .alert-warning {{
        background-color: rgba(255,180,77,0.2);
        border-left: 4px solid {WARNING_COLOR};
    }}
    
    .alert-success {{
        background-color: rgba(0,255,170,0.2);
        border-left: 4px solid {PRIMARY_COLOR};
    }}
    
    .stButton>button {{
        background: linear-gradient(90deg, {PRIMARY_COLOR}, {SECONDARY_COLOR});
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 10px 20px;
    }}
    
    .stButton>button:hover {{
        opacity: 0.9;
    }}
    
    h1, h2, h3 {{
        color: {LIGHT_TEXT};
        font-weight: 700;
    }}
    
    .wellness-score {{
        font-size: 48px;
        font-weight: 800;
        background: linear-gradient(135deg, {PRIMARY_COLOR}, {SECONDARY_COLOR});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }}
    </style>
    """, unsafe_allow_html=True)

def metric_card(label, value, unit="", icon="", color=PRIMARY_COLOR, help_text=""):
    """Create a styled metric card"""
    st.markdown(f"""
    <div class="metric-card" style="border-color: {color};">
        <div style="color: {color}; font-size: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">
            {icon} {label}
        </div>
        <div style="font-size: 32px; font-weight: 700; margin: 10px 0; color: {LIGHT_TEXT};">
            {value} <span style="font-size: 20px; color: {color};">{unit}</span>
        </div>
        {f'<div style="font-size: 12px; color: #9AA7C7; margin-top: 5px;">{help_text}</div>' if help_text else ''}
    </div>
    """, unsafe_allow_html=True)

def wellness_gauge(score):
    """Create wellness score gauge"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Wellness Score"},
        delta={'reference': 75},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': PRIMARY_COLOR},
            'steps': [
                {'range': [0, 33], 'color': CRITICAL_COLOR},
                {'range': [33, 66], 'color': WARNING_COLOR},
                {'range': [66, 100], 'color': PRIMARY_COLOR}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor=DARK_BG,
        plot_bgcolor=DARK_BG,
        font={'color': LIGHT_TEXT},
        margin=dict(l=0, r=0, b=0, t=50)
    )
    return fig

def heart_rate_chart(times, beats):
    """Create heart rate time-series chart"""
    if not times or not beats:
        return None
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times, y=beats,
        mode='lines+markers',
        line=dict(color=PRIMARY_COLOR, width=3),
        marker=dict(size=6),
        fill='tozeroy',
        fillcolor=f'rgba(0,255,170,0.1)',
        name='BPM'
    ))
    
    fig.update_layout(
        title='Heart Rate Over Time',
        xaxis_title='Time',
        yaxis_title='BPM',
        paper_bgcolor=DARK_BG,
        plot_bgcolor=f'rgba(11,16,32,0.5)',
        font={'color': LIGHT_TEXT},
        hovermode='x unified',
        showlegend=False
    )
    
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(255,255,255,0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(255,255,255,0.1)')
    
    return fig

def emotion_distribution(emotions_dict):
    """Create emotion distribution pie chart"""
    if not emotions_dict:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=list(emotions_dict.keys()),
        values=list(emotions_dict.values()),
        marker=dict(colors=[PRIMARY_COLOR, SECONDARY_COLOR, WARNING_COLOR, CRITICAL_COLOR, '#6C5CE7', '#00B8A9'])
    )])
    
    fig.update_layout(
        title='Emotion Distribution',
        paper_bgcolor=DARK_BG,
        font={'color': LIGHT_TEXT},
        showlegend=True
    )
    
    return fig

def alert_box(message, severity="warning"):
    """Display an alert box"""
    icon_map = {
        "critical": "🚨",
        "warning": "⚠️",
        "info": "ℹ️",
        "success": "✅"
    }
    
    class_map = {
        "critical": "alert-critical",
        "warning": "alert-warning",
        "success": "alert-success"
    }
    
    icon = icon_map.get(severity, "ℹ️")
    css_class = class_map.get(severity, "alert-warning")
    
    st.markdown(f"""
    <div class="{css_class}" style="padding: 12px; border-radius: 6px; margin: 10px 0;">
        <strong>{icon} {message}</strong>
    </div>
    """, unsafe_allow_html=True)

def create_tabs(tab_names):
    """Create custom styled tabs"""
    return st.tabs(tab_names)

def stats_grid(stats_dict):
    """Display stats in a grid"""
    cols = st.columns(len(stats_dict))
    for col, (label, value) in zip(cols, stats_dict.items()):
        with col:
            metric_card(label, value)

def session_header():
    """Display session header with title and info"""
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title(f"❤️ {APP_NAME}")
    with col2:
        st.write(f"v{APP_VERSION}")
    with col3:
        st.write(f"Mode: Real-time")

def footer():
    """Display footer"""
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("📊 Advanced Health Monitoring")
    with col2:
        st.write("🔒 Privacy Protected")
    with col3:
        st.write("⚡ AI Powered")

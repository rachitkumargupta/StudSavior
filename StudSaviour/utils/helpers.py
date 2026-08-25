import streamlit as st

def inject_custom_css():
    """
    Injects custom CSS to style the Streamlit app to look premium.
    """
    st.markdown("""
        <style>
        /* Card Container */
        .metric-card {
            background-color: #f8fafc;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
            border: 1px solid #e2e8f0;
            margin-bottom: 15px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1);
        }
        .metric-card-title {
            font-size: 0.85rem;
            color: #64748b;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }
        .metric-card-val {
            font-size: 2rem;
            color: #0f172a;
            font-weight: 700;
        }
        
        /* Dark mode adjustments for metric cards (if streamlit default is dark) */
        @media (prefers-color-scheme: dark) {
            .metric-card {
                background-color: #1e293b;
                border-color: #334155;
            }
            .metric-card-title {
                color: #94a3b8;
            }
            .metric-card-val {
                color: #f8fafc;
            }
        }
        
        /* Custom Risk Level Badges */
        .badge {
            display: inline-block;
            padding: 0.25em 0.6em;
            font-size: 0.85rem;
            font-weight: 700;
            line-height: 1;
            text-align: center;
            white-space: nowrap;
            vertical-align: middle;
            border-radius: 6px;
            color: white;
        }
        .badge-high {
            background-color: #ef4444;
        }
        .badge-medium {
            background-color: #f59e0b;
        }
        .badge-low {
            background-color: #10b981;
        }
        
        /* Form inputs alignment */
        .stButton button {
            width: 100%;
            font-weight: 600;
        }
        </style>
    """, unsafe_allowed_html=True)

def render_metric_card(title, value):
    """
    Renders a custom metric card.
    """
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">{title}</div>
            <div class="metric-card-val">{value}</div>
        </div>
    """, unsafe_allowed_html=True)

def get_risk_badge_html(risk_level):
    """
    Returns HTML for a risk level badge with appropriate color styling.
    """
    clean_level = risk_level.strip().title()
    if "High" in clean_level:
        return f'<span class="badge badge-high">{risk_level}</span>'
    elif "Medium" in clean_level:
        return f'<span class="badge badge-medium">{risk_level}</span>'
    else:
        return f'<span class="badge badge-low">{risk_level}</span>'

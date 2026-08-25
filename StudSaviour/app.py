import os
import sys
import streamlit as st

# Add project root to path so we can resolve imports easily
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_operations import initialize_database
from utils.helpers import inject_custom_css

# Page Configuration
st.set_page_config(
    page_title="StudSavior - Counselor Support System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar Header
st.sidebar.title("🎓 StudSavior")
st.sidebar.caption("Counselor Support System & Early Risk Detection")

# Auto-Initialize Database
db_connected = False
try:
    if initialize_database():
        db_connected = True
        st.sidebar.success("🟢 MySQL Database Connected")
    else:
        st.sidebar.error("🔴 Schema Setup Failed")
except Exception as e:
    st.sidebar.error("🔴 MySQL Connection Offline")
    st.sidebar.info("Please make sure MySQL is running and credentials in `.env` are correct.")

st.session_state['db_connected'] = db_connected

# Inject Custom CSS styling
inject_custom_css()

# Define pages for multi-page routing
dashboard_page = st.Page("pages/dashboard.py", title="Dashboard Overview", icon="📊", default=True)
students_page = st.Page("pages/students.py", title="Student Management", icon="👥")
predictions_page = st.Page("pages/predictions.py", title="Early Risk Prediction", icon="🔮")

# Create standard navigation
pg = st.navigation({
    "System Pages": [dashboard_page, students_page, predictions_page]
})

# Run the page routing
pg.run()

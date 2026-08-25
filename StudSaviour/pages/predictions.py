import streamlit as st
import pandas as pd
from database.db_operations import (
    get_all_students, get_student_by_id, 
    save_prediction, get_predictions_for_student
)
from models.predictor import StudentPredictor
from utils.helpers import get_risk_badge_html, render_metric_card

st.title("🔮 Early Risk Prediction")
st.markdown("Select a student to run predictive analysis on academic performance and dropout risk.")

# Database connectivity check
if not st.session_state.get('db_connected', False):
    st.error("🔴 MySQL Database connection is offline. Please make sure MySQL is running and credentials in `.env` are correct.")
    st.stop()

# Initialize predictor
@st.cache_resource
def load_predictor():
    predictor = StudentPredictor()
    predictor.load_models()
    return predictor

predictor = load_predictor()

# Check if model files exist
if not predictor.loaded:
    st.error("⚠️ Machine Learning models are not trained yet!")
    st.info("Please open a terminal in the project root and run: **`python models/train_model.py`** to train the predictive models.")
else:
    # 1. Select student
    students = get_all_students()
    
    if not students:
        st.info("No student records found. Please navigate to the **Student Management** page and import student data first.")
    else:
        student_options = {f"{s['student_id']} - {s['name']}": s['student_id'] for s in students}
        
        # Keep selected student in session state to handle page changes gracefully
        selected_option = st.selectbox("Select Student for Analysis", list(student_options.keys()))
        selected_id = student_options[selected_option]
        
        # Load details
        student_info = get_student_by_id(selected_id)
        
        if student_info:
            # 2. View details
            st.subheader("Student Academic & Behavioral Profile")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Academic Background**")
                profile_acad = {
                    "Field": [
                        "Student ID", "Full Name", "Department", "Semester", 
                        "Previous Grade (%)", "Current Grade (%)", 
                        "Internal Marks (/50)", "Assignment Completion (%)"
                    ],
                    "Value": [
                        student_info['student_id'], student_info['name'], 
                        student_info['department'], student_info['semester'],
                        f"{student_info['previous_grade']}%", f"{student_info['current_grade']}%",
                        f"{student_info['internal_marks']}/50", f"{student_info['assignment_completion']}%"
                    ]
                }
                st.table(pd.DataFrame(profile_acad))
                
            with col2:
                st.markdown("**Behavioral & Socio-Economic Indicators**")
                profile_beh = {
                    "Indicator": [
                        "Attendance Percentage (%)", "Absenteeism (Days)", 
                        "Study Hours per Week", "Behavioral Score (1-100)",
                        "Family Support Level", "Financial Stress Level", "Last Assigned Risk"
                    ],
                    "Value": [
                        f"{student_info['attendance_percentage']}%", student_info['absenteeism_count'],
                        f"{student_info['study_hours_per_week']} hrs", f"{student_info['behavioral_score']}/100",
                        student_info['family_support'], student_info['financial_stress'],
                        student_info['risk_level']
                    ]
                }
                st.table(pd.DataFrame(profile_beh))
                
            # 3. Analyze Button
            st.markdown("---")
            analyze_col1, analyze_col2, analyze_col3 = st.columns([1, 2, 1])
            with analyze_col2:
                analyze_btn = st.button("🔍 Run Early Risk Analysis", type="primary", use_container_width=True)
                
            # Prediction handler
            if analyze_btn:
                # Prepare student dictionary for predictor
                pred_input = {
                    'attendance_percentage': float(student_info['attendance_percentage']),
                    'previous_grade': float(student_info['previous_grade']),
                    'study_hours_per_week': float(student_info['study_hours_per_week']),
                    'assignment_completion': float(student_info['assignment_completion']),
                    'internal_marks': float(student_info['internal_marks']),
                    'behavioral_score': int(student_info['behavioral_score']),
                    'absenteeism_count': int(student_info['absenteeism_count']),
                    'family_support': student_info['family_support'],
                    'financial_stress': student_info['financial_stress'],
                    'department': student_info['department'],
                    'semester': int(student_info['semester'])
                }
                
                with st.spinner("Generating predictive assessment..."):
                    results = predictor.predict(pred_input)
                    
                    # Add database logging parameters
                    results['student_id'] = selected_id
                    
                    # Save results to MySQL database
                    if save_prediction(results):
                        st.success("Analysis report successfully saved to prediction database!")
                    else:
                        st.error("Warning: Analysis completed, but failed to save report to database history.")
                        
                    # Stash results in session state to persist
                    st.session_state[f"last_analysis_{selected_id}"] = results
            
            # Retrieve last analysis result if exists
            stored_results = st.session_state.get(f"last_analysis_{selected_id}", None)
            
            if stored_results:
                st.subheader("Latest Analysis Assessment")
                
                # Metric display
                card_col1, card_col2, card_col3 = st.columns(3)
                with card_col1:
                    render_metric_card("Predicted Academic Grade", f"{stored_results['predicted_performance']}%")
                with card_col2:
                    # Render color risk card based on risk level
                    risk_badge_html = get_risk_badge_html(stored_results['risk_level'])
                    st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-card-title">Assessed Risk Level</div>
                            <div style="margin-top: 8px;">{risk_badge_html}</div>
                        </div>
                    """, unsafe_allowed_html=True)
                with card_col3:
                    render_metric_card("Calculated Risk Score", f"{stored_results['risk_score']} / 100")
                
                # Detailed analysis explanation
                col_exp1, col_exp2 = st.columns(2)
                
                with col_exp1:
                    st.info("⚠️ **Identified Contributing Risk Factors**")
                    factors_list = stored_results['identified_factors'].split("; ")
                    for f in factors_list:
                        st.markdown(f"- {f}")
                        
                with col_exp2:
                    st.success("📝 **Recommended Counselor Interventions**")
                    recs_list = stored_results['recommendation'].split("; ")
                    for r in recs_list:
                        st.markdown(f"- [ ] {r}")
                        
                st.markdown(f"<small><i>Model used: {stored_results['model_name']}</i></small>", unsafe_allowed_html=True)
                
            # 4. View prediction history
            st.markdown("---")
            st.subheader("Historical Risk Analysis Reports")
            
            history = get_predictions_for_student(selected_id)
            if history:
                df_history = pd.DataFrame(history)
                # Filter columns for history
                hist_cols = ['prediction_date', 'predicted_performance', 'risk_level', 'risk_score', 'identified_factors', 'recommendation', 'model_name']
                df_hist_display = df_history[hist_cols].copy()
                df_hist_display.columns = ['Analysis Date', 'Predicted Grade %', 'Risk Level', 'Risk Score', 'Contributing Factors', 'Recommendations', 'Model Used']
                st.dataframe(df_hist_display, use_container_width=True, hide_index=True)
            else:
                st.info("No past risk analysis records found for this student.")

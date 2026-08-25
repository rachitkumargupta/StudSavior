import os
import streamlit as st
import pandas as pd
from database.db_operations import (
    get_all_students, get_student_by_id, add_student, 
    update_student, delete_student, import_csv_to_db
)
from utils.helpers import get_risk_badge_html

# Title
st.title("👥 Student Management")
st.markdown("Monitor, search, update, or remove student profiles in the database.")

# Database connectivity check
if not st.session_state.get('db_connected', False):
    st.error("🔴 MySQL Database connection is offline. Please make sure MySQL is running and credentials in `.env` are correct.")
    st.stop()

# Standard selections
DEPARTMENTS = [
    'Computer Science', 
    'Electrical Engineering', 
    'Mechanical Engineering', 
    'Civil Engineering', 
    'Business Administration'
]
GENDERS = ['Male', 'Female', 'Other']
SEMESTERS = list(range(1, 9))
LEVELS = ['Low', 'Medium', 'High']

# Tabs for visual separation of functions
tab_dir, tab_profile, tab_add, tab_edit, tab_delete, tab_import = st.tabs([
    "📂 Student Directory", 
    "🔍 Student Profile",
    "➕ Add Student", 
    "📝 Edit Student", 
    "❌ Delete Student", 
    "⚙️ Database Utility"
])

# ----------------- TAB 1: STUDENT DIRECTORY -----------------
with tab_dir:
    st.subheader("Search and Filter Students")
    
    # Filter layout
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        search_q = st.text_input("Search Student by Name", value="")
    with col2:
        dept_filter = st.selectbox("Filter Department", ["All"] + DEPARTMENTS)
    with col3:
        sem_filter = st.selectbox("Filter Semester", ["All"] + [str(s) for s in SEMESTERS])
    with col4:
        risk_filter = st.selectbox("Filter Risk Level", ["All", "Low Risk", "Medium Risk", "High Risk"])
        
    # Retrieve students from database
    students_list = get_all_students(
        search_query=search_q if search_q else None,
        department=dept_filter if dept_filter != "All" else None,
        semester=sem_filter if sem_filter != "All" else None,
        risk_level=risk_filter if risk_filter != "All" else None
    )
    
    if students_list:
        df_students = pd.DataFrame(students_list)
        # Select columns to display nicely
        display_cols = [
            'student_id', 'name', 'age', 'gender', 'department', 'semester',
            'attendance_percentage', 'current_grade', 'behavioral_score', 
            'absenteeism_count', 'risk_level'
        ]
        
        # Display summary count
        st.write(f"Showing **{len(df_students)}** student records.")
        
        # Format for nicer view
        df_display = df_students[display_cols].copy()
        df_display.columns = [
            'Student ID', 'Name', 'Age', 'Gender', 'Department', 'Semester',
            'Attendance %', 'Current Grade %', 'Behavioral Score', 'Absences', 'Risk Level'
        ]
        
        # Render table
        st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.info("No student records found in the database. Go to the 'Database Utility' tab to import sample records.")


# ----------------- TAB 2: STUDENT PROFILE -----------------
with tab_profile:
    st.subheader("🔍 Consolidated Student Profile")
    
    # Reload student list for drop-down
    all_studs = get_all_students()
    if all_studs:
        profile_options = {f"{s['student_id']} - {s['name']}": s['student_id'] for s in all_studs}
        selected_prof_option = st.selectbox("Select Student to View Detail Profile", list(profile_options.keys()))
        selected_prof_id = profile_options[selected_prof_option]
        
        # Fetch profile info
        prof = get_student_by_id(selected_prof_id)
        
        if prof:
            col_p1, col_p2 = st.columns(2)
            
            with col_p1:
                st.markdown("##### 👤 Student Details")
                st.markdown(f"**Student ID:** `{prof['student_id']}`")
                st.markdown(f"**Name:** {prof['name']}")
                st.markdown(f"**Gender:** {prof['gender']}")
                st.markdown(f"**Age:** {prof['age']} years")
                st.markdown(f"**Department:** {prof['department']}")
                st.markdown(f"**Semester:** Semester {prof['semester']}")
                
                st.markdown("##### 🧠 Behavioral & Social Indicators")
                st.markdown(f"**Attendance Percentage:** `{prof['attendance_percentage']}%`")
                st.markdown(f"**Absenteeism Count:** {prof['absenteeism_count']} days absent")
                st.markdown(f"**Behavioral Score:** {prof['behavioral_score']} / 100")
                st.markdown(f"**Family Support:** {prof['family_support']}")
                st.markdown(f"**Financial Stress:** {prof['financial_stress']}")
                
            with col_p2:
                st.markdown("##### 📚 Academic Performance Indicators")
                st.markdown(f"**Previous Semester Grade:** `{prof['previous_grade']}%`")
                st.markdown(f"**Current Semester Grade:** `{prof['current_grade']}%`")
                st.markdown(f"**Internal Marks:** `{prof['internal_marks']} / 50`")
                st.markdown(f"**Assignment Completion:** `{prof['assignment_completion']}%`")
                st.markdown(f"**Weekly Study Hours:** {prof['study_hours_per_week']} hours/week")
                
                st.markdown("##### 🔮 Assessed Risk Status")
                risk_badge_html = get_risk_badge_html(prof['risk_level'])
                st.markdown(f"**Current Risk Level:** {risk_badge_html}", unsafe_allowed_html=True)
                
            # History and Latest predictions
            st.markdown("---")
            st.markdown("##### 📊 Early Risk Prediction Logs")
            
            prof_history = get_predictions_for_student(selected_prof_id)
            if prof_history:
                latest_pred = prof_history[0]
                
                pred_c1, pred_c2, pred_c3 = st.columns(3)
                with pred_c1:
                    st.metric("Latest Predicted Grade", f"{latest_pred['predicted_performance']}%")
                with pred_c2:
                    st.metric("Latest Risk Score", f"{latest_pred['risk_score']} / 100")
                with pred_c3:
                    st.metric("Report Date", str(latest_pred['prediction_date'])[:10])
                    
                st.markdown("**Identified Contributing Factors:**")
                st.info(latest_pred['identified_factors'])
                
                st.markdown("**Recommended Counselor Interventions:**")
                st.success(latest_pred['recommendation'])
                
                st.markdown("**Prediction Run History:**")
                df_phist = pd.DataFrame(prof_history)
                display_phist = df_phist[['prediction_date', 'predicted_performance', 'risk_level', 'risk_score', 'model_name']].copy()
                display_phist.columns = ['Analysis Date', 'Predicted Grade %', 'Risk Level', 'Risk Score', 'Model Used']
                st.dataframe(display_phist, use_container_width=True, hide_index=True)
            else:
                st.info("No risk predictions have been generated for this student yet. Navigate to the 'Early Risk Prediction' page to analyze this student.")
    else:
        st.info("No student records available. Go to the 'Database Utility' tab to import sample records.")


# ----------------- TAB 3: ADD STUDENT -----------------
with tab_add:
    st.subheader("Register a New Student")
    
    with st.form("add_student_form", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        
        with col_a:
            new_id = st.text_input("Student ID (e.g. STU1450)", placeholder="Unique Student ID")
            new_name = st.text_input("Full Name", placeholder="Full Name")
            new_age = st.number_input("Age", min_value=15, max_value=60, value=20)
            new_gender = st.selectbox("Gender", GENDERS)
            new_dept = st.selectbox("Department", DEPARTMENTS)
            new_sem = st.selectbox("Semester", SEMESTERS)
            new_attendance = st.slider("Attendance Percentage (%)", 0.0, 100.0, 85.0, step=0.5)
            new_absenteeism = st.number_input("Absenteeism Count (Days Absent)", min_value=0, max_value=50, value=2)
            
        with col_b:
            new_prev_grade = st.slider("Previous Academic Grade (%)", 0.0, 100.0, 75.0, step=0.5)
            new_curr_grade = st.slider("Current Semester Grade (%)", 0.0, 100.0, 75.0, step=0.5)
            new_study_hours = st.number_input("Study Hours per Week", min_value=0.0, max_value=50.0, value=12.0, step=0.5)
            new_assignments = st.slider("Assignment Completion (%)", 0.0, 100.0, 90.0, step=0.5)
            new_internal = st.slider("Internal Examination Marks (out of 50)", 0.0, 50.0, 35.0, step=0.5)
            new_behavioral = st.slider("Behavioral/Engagement Score (1-100)", 1, 100, 85)
            new_family = st.selectbox("Family Support Level", LEVELS, index=2) # Default High
            new_financial = st.selectbox("Financial Stress Level", LEVELS, index=0) # Default Low
            
        submit_btn = st.form_submit_button("Save Student Record")
        
        if submit_btn:
            if not new_id.strip() or not new_name.strip():
                st.error("Please fill in both Student ID and Full Name.")
            else:
                # Check if ID exists
                existing = get_student_by_id(new_id.strip())
                if existing:
                    st.error(f"A student with ID '{new_id.strip()}' already exists in the database.")
                else:
                    student_data = {
                        'student_id': new_id.strip(),
                        'name': new_name.strip(),
                        'age': new_age,
                        'gender': new_gender,
                        'department': new_dept,
                        'semester': new_sem,
                        'attendance_percentage': new_attendance,
                        'previous_grade': new_prev_grade,
                        'current_grade': new_curr_grade,
                        'study_hours_per_week': new_study_hours,
                        'assignment_completion': new_assignments,
                        'internal_marks': new_internal,
                        'behavioral_score': new_behavioral,
                        'absenteeism_count': new_absenteeism,
                        'family_support': new_family,
                        'financial_stress': new_financial,
                        'risk_level': 'Low Risk' # Default until analyzed
                    }
                    if add_student(student_data):
                        st.success(f"Successfully registered student: {new_name.strip()} ({new_id.strip()})")
                        st.rerun()
                    else:
                        st.error("Database error occurred while adding student.")


# ----------------- TAB 3: EDIT STUDENT -----------------
with tab_edit:
    st.subheader("Edit Student Details")
    
    # Reload student list for drop-downs
    all_studs = get_all_students()
    if all_studs:
        student_options = {f"{s['student_id']} - {s['name']}": s['student_id'] for s in all_studs}
        selected_option = st.selectbox("Select Student to Edit", list(student_options.keys()))
        selected_id = student_options[selected_option]
        
        # Load specific student data
        stud_details = get_student_by_id(selected_id)
        
        if stud_details:
            with st.form("edit_student_form"):
                col_e1, col_e2 = st.columns(2)
                
                with col_e1:
                    st.text_input("Student ID (Read-only)", value=stud_details['student_id'], disabled=True)
                    edit_name = st.text_input("Full Name", value=stud_details['name'])
                    edit_age = st.number_input("Age", min_value=15, max_value=60, value=int(stud_details['age']))
                    edit_gender = st.selectbox(
                        "Gender", GENDERS, 
                        index=GENDERS.index(stud_details['gender']) if stud_details['gender'] in GENDERS else 0
                    )
                    edit_dept = st.selectbox(
                        "Department", DEPARTMENTS,
                        index=DEPARTMENTS.index(stud_details['department']) if stud_details['department'] in DEPARTMENTS else 0
                    )
                    edit_sem = st.selectbox(
                        "Semester", SEMESTERS,
                        index=SEMESTERS.index(int(stud_details['semester'])) if int(stud_details['semester']) in SEMESTERS else 0
                    )
                    edit_attendance = st.slider(
                        "Attendance Percentage (%)", 0.0, 100.0, 
                        value=float(stud_details['attendance_percentage']), step=0.5
                    )
                    edit_absenteeism = st.number_input(
                        "Absenteeism Count (Days Absent)", min_value=0, max_value=50, 
                        value=int(stud_details['absenteeism_count'])
                    )
                    
                with col_e2:
                    edit_prev_grade = st.slider(
                        "Previous Academic Grade (%)", 0.0, 100.0, 
                        value=float(stud_details['previous_grade']), step=0.5
                    )
                    edit_curr_grade = st.slider(
                        "Current Semester Grade (%)", 0.0, 100.0, 
                        value=float(stud_details['current_grade']), step=0.5
                    )
                    edit_study_hours = st.number_input(
                        "Study Hours per Week", min_value=0.0, max_value=50.0, 
                        value=float(stud_details['study_hours_per_week']), step=0.5
                    )
                    edit_assignments = st.slider(
                        "Assignment Completion (%)", 0.0, 100.0, 
                        value=float(stud_details['assignment_completion']), step=0.5
                    )
                    edit_internal = st.slider(
                        "Internal Examination Marks (out of 50)", 0.0, 50.0, 
                        value=float(stud_details['internal_marks']), step=0.5
                    )
                    edit_behavioral = st.slider(
                        "Behavioral/Engagement Score (1-100)", 1, 100, 
                        value=int(stud_details['behavioral_score'])
                    )
                    edit_family = st.selectbox(
                        "Family Support Level", LEVELS,
                        index=LEVELS.index(stud_details['family_support']) if stud_details['family_support'] in LEVELS else 0
                    )
                    edit_financial = st.selectbox(
                        "Financial Stress Level", LEVELS,
                        index=LEVELS.index(stud_details['financial_stress']) if stud_details['financial_stress'] in LEVELS else 0
                    )
                    
                # Hidden/preserved fields
                risk_lvl = stud_details.get('risk_level', 'Low Risk')
                
                update_btn = st.form_submit_button("Update Student Record")
                
                if update_btn:
                    if not edit_name.strip():
                        st.error("Student name cannot be empty.")
                    else:
                        updated_data = {
                            'name': edit_name.strip(),
                            'age': edit_age,
                            'gender': edit_gender,
                            'department': edit_dept,
                            'semester': edit_sem,
                            'attendance_percentage': edit_attendance,
                            'previous_grade': edit_prev_grade,
                            'current_grade': edit_curr_grade,
                            'study_hours_per_week': edit_study_hours,
                            'assignment_completion': edit_assignments,
                            'internal_marks': edit_internal,
                            'behavioral_score': edit_behavioral,
                            'absenteeism_count': edit_absenteeism,
                            'family_support': edit_family,
                            'financial_stress': edit_financial,
                            'risk_level': risk_lvl
                        }
                        if update_student(selected_id, updated_data):
                            st.success(f"Successfully updated records for {edit_name.strip()}")
                            st.rerun()
                        else:
                            st.error("Failed to update database record.")
    else:
        st.info("No student records available to edit.")


# ----------------- TAB 4: DELETE STUDENT -----------------
with tab_delete:
    st.subheader("Remove a Student Profile")
    
    if all_studs:
        delete_options = {f"{s['student_id']} - {s['name']}": s['student_id'] for s in all_studs}
        del_option = st.selectbox("Select Student to Delete", list(delete_options.keys()), key="del_select")
        del_id = delete_options[del_option]
        
        st.warning(f"⚠️ Warning: This will permanently delete student record {del_option} and all of their risk prediction history.")
        
        confirm_check = st.checkbox("I confirm that I want to delete this student profile", value=False)
        delete_btn = st.button("Delete Student Profile", disabled=not confirm_check, type="primary")
        
        if delete_btn:
            if delete_student(del_id):
                st.success(f"Successfully deleted student profile {del_option}.")
                st.rerun()
            else:
                st.error("Failed to delete student from the database.")
    else:
        st.info("No student records available to delete.")


# ----------------- TAB 5: IMPORT UTILITY -----------------
with tab_import:
    st.subheader("Data Import Actions")
    st.markdown(
        "Use this utility to populate the database with the pre-generated sample student records "
        "(`data/student_data.csv`) that contains 400 realistic student entries with academic details."
    )
    
    csv_file = "data/student_data.csv"
    
    if not os.path.exists(csv_file):
        st.error(f"🔴 Sample CSV dataset was not found at `{csv_file}`. Please run model training to generate the dataset first.")
    else:
        st.success(f"🟢 Sample CSV dataset found at `{csv_file}`.")
        
        if st.button("Import Sample Dataset to MySQL Table", type="secondary"):
            with st.spinner("Importing records into MySQL..."):
                success, count = import_csv_to_db(csv_file)
                if success:
                    st.success(f"🎉 Successfully imported {count} student records from CSV into MySQL database!")
                    st.rerun()
                else:
                    st.error("Failed to import CSV dataset into MySQL.")

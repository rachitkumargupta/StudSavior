import os
import joblib
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff
from database.db_operations import get_all_students, get_priority_students
from utils.helpers import render_metric_card

st.title("📊 Counselor Dashboard")
st.markdown("Overview of student performance metrics, dropout risk distributions, and machine learning models.")

# Database connectivity check
if not st.session_state.get('db_connected', False):
    st.error("🔴 MySQL Database connection is offline. Please make sure MySQL is running and credentials in `.env` are correct.")
    st.stop()

# Fetch students
students = get_all_students()

# ----------------- SECTION 1: SYSTEM OVERVIEW METRICS & CHARTS -----------------
if students:
    df = pd.DataFrame(students)
    
    # Clean and convert types
    df['attendance_percentage'] = df['attendance_percentage'].astype(float)
    df['current_grade'] = df['current_grade'].astype(float)
    df['absenteeism_count'] = df['absenteeism_count'].astype(int)
    
    # 1. Metric Cards
    st.subheader("System Overview Statistics")
    
    # Row 1: Totals and Averages
    m_col1, m_col2, m_col3 = st.columns(3)
    total_studs = len(df)
    avg_attendance = df['attendance_percentage'].mean()
    avg_grade = df['current_grade'].mean()
    
    with m_col1:
        render_metric_card("Total Students", f"{total_studs}")
    with m_col2:
        render_metric_card("Average Attendance", f"{avg_attendance:.1f}%")
    with m_col3:
        render_metric_card("Average Academic Performance", f"{avg_grade:.1f}%")
        
    # Row 2: Risk distributions
    m_col4, m_col5, m_col6 = st.columns(3)
    high_risk_count = len(df[df['risk_level'] == 'High Risk'])
    med_risk_count = len(df[df['risk_level'] == 'Medium Risk'])
    low_risk_count = len(df[df['risk_level'] == 'Low Risk'])
    
    with m_col4:
        render_metric_card("High Risk Students", f"{high_risk_count} 🔴")
    with m_col5:
        render_metric_card("Medium Risk Students", f"{med_risk_count} 🟡")
    with m_col6:
        render_metric_card("Low Risk Students", f"{low_risk_count} 🟢")
        
    # 1.5. Counselor Priority Section
    st.subheader("⚠️ Students Requiring Immediate Attention")
    st.markdown("Immediate attention is recommended for students flagged as High Risk, having attendance below 75%, or showing low predicted performance.")
    
    priority_list = get_priority_students()
    if priority_list:
        df_pri = pd.DataFrame(priority_list)
        df_pri['attendance_percentage'] = df_pri['attendance_percentage'].astype(float)
        df_pri['predicted_performance'] = df_pri['predicted_performance'].astype(float)
        
        # Sort priority
        risk_map = {'High Risk': 3, 'Medium Risk': 2, 'Low Risk': 1}
        df_pri['risk_rank'] = df_pri['risk_level'].map(risk_map)
        df_pri = df_pri.sort_values(by=['risk_rank', 'attendance_percentage', 'predicted_performance'], ascending=[False, True, True])
        
        df_pri_display = df_pri[['student_id', 'name', 'department', 'attendance_percentage', 'predicted_performance', 'risk_level']].copy()
        df_pri_display.columns = ['Student ID', 'Student Name', 'Department', 'Attendance %', 'Predicted Performance %', 'Risk Level']
        
        st.dataframe(df_pri_display, use_container_width=True, hide_index=True)
    else:
        st.success("🟢 No students currently require immediate attention! All metrics meet standard academic thresholds.")
        
    # 2. Charts
    st.subheader("Academic & Risk Distributions")
    c_col1, c_col2 = st.columns(2)
    
    with c_col1:
        # Scatter correlation
        st.markdown("**Correlation: Attendance vs. Grade**")
        fig_scatter = px.scatter(
            df,
            x="attendance_percentage",
            y="current_grade",
            color="risk_level",
            size="absenteeism_count",
            hover_data=["name", "student_id", "department"],
            color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#10b981"},
            labels={
                "attendance_percentage": "Attendance Percentage (%)",
                "current_grade": "Current Grade (%)",
                "risk_level": "Risk Assessed",
                "absenteeism_count": "Absenteeism Days"
            }
        )
        fig_scatter.update_layout(margin=dict(l=20, r=20, t=20, b=20), height=350)
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    with c_col2:
        # Pie risk distribution
        st.markdown("**Risk Level Distribution**")
        risk_counts = df['risk_level'].value_counts().reset_index()
        risk_counts.columns = ['Risk Level', 'Count']
        fig_pie = px.pie(
            risk_counts,
            names="Risk Level",
            values="Count",
            color="Risk Level",
            color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#10b981"}
        )
        fig_pie.update_layout(margin=dict(l=20, r=20, t=20, b=20), height=350)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    # Bar Chart for Departments
    st.markdown("**Student Enrollment & Risk Profile by Department**")
    dept_risk = df.groupby(['department', 'risk_level']).size().reset_index(name='count')
    fig_dept = px.bar(
        dept_risk,
        x="department",
        y="count",
        color="risk_level",
        barmode="group",
        color_discrete_map={"High Risk": "#ef4444", "Medium Risk": "#f59e0b", "Low Risk": "#10b981"},
        labels={"department": "Academic Department", "count": "Student Count", "risk_level": "Risk Level"}
    )
    fig_dept.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=350)
    st.plotly_chart(fig_dept, use_container_width=True)
    
else:
    st.warning("⚠️ No student records are currently available in the database.")
    st.info("Please navigate to the **Student Management** page, click the **Database Utility** tab, and select **Import Sample Dataset** to get started.")

# ----------------- SECTION 2: MACHINE LEARNING MODEL EVALUATION -----------------
st.markdown("---")
st.subheader("🧠 Machine Learning Model Evaluation")

metrics_path = "models/metrics_summary.pkl"
if not os.path.exists(metrics_path):
    st.info("Model metrics are not available. Please make sure the models have been successfully trained.")
else:
    metrics = joblib.load(metrics_path)
    
    # 1. Performance Models Comparison
    st.markdown("#### 1. Performance Prediction (Regression)")
    st.write("Target Variable: `current_grade` (Numerical Grade %)")
    
    dt_perf = metrics['performance']['dt_reg']
    rf_perf = metrics['performance']['rf_reg']
    best_perf = metrics['performance']['best_name']
    
    perf_data = {
        "Model": ["Decision Tree Regressor", "Random Forest Regressor"],
        "MAE (Mean Absolute Error)": [f"{dt_perf['mae']:.2f}", f"{rf_perf['mae']:.2f}"],
        "RMSE (Root Mean Sq. Error)": [f"{dt_perf['rmse']:.2f}", f"{rf_perf['rmse']:.2f}"],
        "R² Score (Variance Explained)": [f"{dt_perf['r2']:.4f}", f"{rf_perf['r2']:.4f}"]
    }
    
    st.table(pd.DataFrame(perf_data))
    st.success(f"🏆 Selected Model: **{best_perf}** (highest R² score)")
    
    # 2. Risk Models Comparison
    st.markdown("#### 2. Dropout Risk Detection (Classification)")
    st.write("Target Variable: `risk_level` (Low Risk, Medium Risk, High Risk)")
    
    dt_risk = metrics['risk']['dt_clf']
    rf_risk = metrics['risk']['rf_clf']
    best_risk = metrics['risk']['best_name']
    
    risk_data = {
        "Model": ["Decision Tree Classifier", "Random Forest Classifier"],
        "Accuracy": [f"{dt_risk['acc'] * 100:.2f}%", f"{rf_risk['acc'] * 100:.2f}%"],
        "Precision (Weighted)": [f"{dt_risk['prec'] * 100:.2f}%", f"{rf_risk['prec'] * 100:.2f}%"],
        "Recall (Weighted)": [f"{dt_risk['rec'] * 100:.2f}%", f"{rf_risk['rec'] * 100:.2f}%"],
        "F1 Score (Weighted)": [f"{dt_risk['f1'] * 100:.2f}%", f"{rf_risk['f1'] * 100:.2f}%"]
    }
    
    st.table(pd.DataFrame(risk_data))
    st.success(f"🏆 Selected Model: **{best_risk}** (highest weighted F1 score)")
    
    # 3. Visualizations: Confusion Matrix & Feature Importances
    eval_col1, eval_col2 = st.columns(2)
    
    with eval_col1:
        st.markdown("**Confusion Matrix (Selected Risk Classifier)**")
        # Visual confusion matrix
        conf_matrix = np.array(metrics['risk']['confusion_matrix'])
        classes = metrics['risk']['classes']
        
        fig_cm = ff.create_annotated_heatmap(
            z=conf_matrix,
            x=classes,
            y=classes,
            colorscale='Blues',
            showscale=True
        )
        fig_cm.update_layout(
            xaxis_title="Predicted Risk Level",
            yaxis_title="True Risk Level",
            height=350,
            margin=dict(l=50, r=20, t=30, b=50)
        )
        st.plotly_chart(fig_cm, use_container_width=True)
        
    with eval_col2:
        st.markdown("**Top 10 Feature Importances (Selected Risk Classifier)**")
        # Feature importances
        risk_importances = metrics['risk']['feature_importances']
        df_imp = pd.DataFrame(list(risk_importances.items()), columns=['Feature', 'Importance'])
        df_imp = df_imp.sort_values(by="Importance", ascending=True).tail(10)
        
        fig_imp = px.bar(
            df_imp,
            x="Importance",
            y="Feature",
            orientation='h',
            color="Importance",
            color_continuous_scale="Viridis",
            labels={"Importance": "Gini Importance Score", "Feature": "Feature"}
        )
        fig_imp.update_layout(margin=dict(l=50, r=20, t=30, b=20), height=350)
        st.plotly_chart(fig_imp, use_container_width=True)

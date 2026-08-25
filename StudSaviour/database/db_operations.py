import os
import csv
import pandas as pd
import mysql.connector
from database.db_config import get_db_connection

def get_all_students(search_query=None, department=None, semester=None, gender=None, risk_level=None):
    """
    Fetch students from database with optional filters.
    """
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    query = "SELECT * FROM students WHERE 1=1"
    params = []
    
    if search_query:
        query += " AND name LIKE %s"
        params.append(f"%{search_query}%")
        
    if department and department != "All":
        query += " AND department = %s"
        params.append(department)
        
    if semester and semester != "All":
        query += " AND semester = %s"
        params.append(int(semester))
        
    if gender and gender != "All":
        query += " AND gender = %s"
        params.append(gender)
        
    if risk_level and risk_level != "All":
        query += " AND risk_level = %s"
        params.append(risk_level)
        
    query += " ORDER BY student_id ASC"
    
    cursor.execute(query, params)
    result = cursor.fetchall()
    cursor.close()
    connection.close()
    return result

def get_student_by_id(student_id):
    """
    Fetch a student by their ID.
    """
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    query = "SELECT * FROM students WHERE student_id = %s"
    cursor.execute(query, (student_id,))
    result = cursor.fetchone()
    
    cursor.close()
    connection.close()
    return result

def add_student(student_data):
    """
    Add a new student to the database.
    """
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """
    INSERT INTO students (
        student_id, name, age, gender, department, semester, 
        attendance_percentage, previous_grade, current_grade, 
        study_hours_per_week, assignment_completion, internal_marks, 
        behavioral_score, absenteeism_count, family_support, financial_stress, risk_level
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    
    params = (
        student_data['student_id'],
        student_data['name'],
        int(student_data['age']),
        student_data['gender'],
        student_data['department'],
        int(student_data['semester']),
        float(student_data['attendance_percentage']),
        float(student_data['previous_grade']),
        float(student_data['current_grade']),
        float(student_data['study_hours_per_week']),
        float(student_data['assignment_completion']),
        float(student_data['internal_marks']),
        int(student_data['behavioral_score']),
        int(student_data['absenteeism_count']),
        student_data['family_support'],
        student_data['financial_stress'],
        student_data.get('risk_level', 'Low Risk')
    )
    
    try:
        cursor.execute(query, params)
        connection.commit()
        success = True
    except mysql.connector.Error as err:
        print(f"Error adding student: {err}")
        connection.rollback()
        success = False
    finally:
        cursor.close()
        connection.close()
        
    return success

def update_student(student_id, student_data):
    """
    Update an existing student's data.
    """
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """
    UPDATE students SET 
        name = %s, age = %s, gender = %s, department = %s, semester = %s, 
        attendance_percentage = %s, previous_grade = %s, current_grade = %s, 
        study_hours_per_week = %s, assignment_completion = %s, internal_marks = %s, 
        behavioral_score = %s, absenteeism_count = %s, family_support = %s, 
        financial_stress = %s, risk_level = %s
    WHERE student_id = %s
    """
    
    params = (
        student_data['name'],
        int(student_data['age']),
        student_data['gender'],
        student_data['department'],
        int(student_data['semester']),
        float(student_data['attendance_percentage']),
        float(student_data['previous_grade']),
        float(student_data['current_grade']),
        float(student_data['study_hours_per_week']),
        float(student_data['assignment_completion']),
        float(student_data['internal_marks']),
        int(student_data['behavioral_score']),
        int(student_data['absenteeism_count']),
        student_data['family_support'],
        student_data['financial_stress'],
        student_data.get('risk_level', 'Low Risk'),
        student_id
    )
    
    try:
        cursor.execute(query, params)
        connection.commit()
        success = True
    except mysql.connector.Error as err:
        print(f"Error updating student: {err}")
        connection.rollback()
        success = False
    finally:
        cursor.close()
        connection.close()
        
    return success

def delete_student(student_id):
    """
    Delete a student from the database.
    """
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = "DELETE FROM students WHERE student_id = %s"
    
    try:
        cursor.execute(query, (student_id,))
        connection.commit()
        success = True
    except mysql.connector.Error as err:
        print(f"Error deleting student: {err}")
        connection.rollback()
        success = False
    finally:
        cursor.close()
        connection.close()
        
    return success

def save_prediction(pred_data):
    """
    Save risk prediction results to database and update student's risk level.
    """
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query_pred = """
    INSERT INTO predictions (
        student_id, predicted_performance, risk_level, risk_score, 
        identified_factors, recommendation, model_name
    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    
    params_pred = (
        pred_data['student_id'],
        float(pred_data['predicted_performance']),
        pred_data['risk_level'],
        float(pred_data['risk_score']),
        pred_data['identified_factors'],
        pred_data['recommendation'],
        pred_data['model_name']
    )
    
    query_student = """
    UPDATE students SET risk_level = %s WHERE student_id = %s
    """
    
    try:
        cursor.execute(query_pred, params_pred)
        cursor.execute(query_student, (pred_data['risk_level'], pred_data['student_id']))
        connection.commit()
        success = True
    except mysql.connector.Error as err:
        print(f"Error saving prediction: {err}")
        connection.rollback()
        success = False
    finally:
        cursor.close()
        connection.close()
        
    return success

def get_predictions_for_student(student_id):
    """
    Fetch prediction history for a specific student.
    """
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    query = """
    SELECT * FROM predictions 
    WHERE student_id = %s 
    ORDER BY prediction_date DESC
    """
    
    cursor.execute(query, (student_id,))
    result = cursor.fetchall()
    
    cursor.close()
    connection.close()
    return result

def import_csv_to_db(csv_path):
    """
    Imports students from a CSV file into the database.
    Checks if a student already exists and skips or updates.
    """
    if not os.path.exists(csv_path):
        print(f"CSV file not found at {csv_path}")
        return False, 0
        
    df = pd.read_csv(csv_path)
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """
    INSERT INTO students (
        student_id, name, age, gender, department, semester, 
        attendance_percentage, previous_grade, current_grade, 
        study_hours_per_week, assignment_completion, internal_marks, 
        behavioral_score, absenteeism_count, family_support, financial_stress, risk_level
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    ) ON DUPLICATE KEY UPDATE 
        name=VALUES(name), age=VALUES(age), gender=VALUES(gender), department=VALUES(department),
        semester=VALUES(semester), attendance_percentage=VALUES(attendance_percentage), 
        previous_grade=VALUES(previous_grade), current_grade=VALUES(current_grade),
        study_hours_per_week=VALUES(study_hours_per_week), assignment_completion=VALUES(assignment_completion),
        internal_marks=VALUES(internal_marks), behavioral_score=VALUES(behavioral_score),
        absenteeism_count=VALUES(absenteeism_count), family_support=VALUES(family_support),
        financial_stress=VALUES(financial_stress), risk_level=VALUES(risk_level)
    """
    
    inserted_count = 0
    try:
        for idx, row in df.iterrows():
            params = (
                row['student_id'],
                row['name'],
                int(row['age']),
                row['gender'],
                row['department'],
                int(row['semester']),
                float(row['attendance_percentage']),
                float(row['previous_grade']),
                float(row['current_grade']),
                float(row['study_hours_per_week']),
                float(row['assignment_completion']),
                float(row['internal_marks']),
                int(row['behavioral_score']),
                int(row['absenteeism_count']),
                row['family_support'],
                row['financial_stress'],
                row.get('risk_level', 'Low Risk')
            )
            cursor.execute(query, params)
            inserted_count += 1
        connection.commit()
        success = True
    except mysql.connector.Error as err:
        print(f"Error during bulk import: {err}")
        connection.rollback()
        success = False
        inserted_count = 0
    finally:
        cursor.close()
        connection.close()
        
    return success, inserted_count

def initialize_database():
    """
    Ensures database and tables are created.
    """
    from database.db_config import create_database_if_not_exists, get_db_connection
    # Create DB if not exists
    create_database_if_not_exists()
    
    # Run schema.sql to create tables
    connection = get_db_connection()
    cursor = connection.cursor()
    
    schema_path = "database/schema.sql"
    if os.path.exists(schema_path):
        with open(schema_path, 'r') as f:
            sql_script = f.read()
        
        # Split sql queries and run
        # Multi=True allows executing multiple SQL statements separated by semicolons
        try:
            results = cursor.execute(sql_script, multi=True)
            # We must iterate over results to execute all commands
            for result in results:
                pass
            connection.commit()
            print("Database initialized successfully.")
            success = True
        except mysql.connector.Error as err:
            print(f"Error executing schema.sql: {err}")
            success = False
        finally:
            cursor.close()
            connection.close()
    else:
        print("schema.sql not found at database/schema.sql")
        cursor.close()
        connection.close()
        success = False
        
    return success

def get_priority_students():
    """
    Retrieves students who require immediate attention:
    - High Risk (predicted or database baseline)
    - Poor attendance (< 75%)
    - Poor grades/predicted performance (< 50%)
    Sorted in Python later by risk level, then attendance.
    """
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    query = """
    SELECT s.student_id, s.name, s.department, s.attendance_percentage, 
           COALESCE(p.predicted_performance, s.current_grade) as predicted_performance,
           COALESCE(p.risk_level, s.risk_level) as risk_level
    FROM students s
    LEFT JOIN (
        SELECT student_id, predicted_performance, risk_level
        FROM predictions
        WHERE (student_id, prediction_date) IN (
            SELECT student_id, MAX(prediction_date)
            FROM predictions
            GROUP BY student_id
        )
    ) p ON s.student_id = p.student_id
    WHERE s.risk_level = 'High Risk' 
       OR p.risk_level = 'High Risk'
       OR s.attendance_percentage < 75.0 
       OR s.current_grade < 50.0
       OR p.predicted_performance < 50.0
    """
    
    try:
        cursor.execute(query)
        result = cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error fetching priority students: {err}")
        result = []
    finally:
        cursor.close()
        connection.close()
        
    return result



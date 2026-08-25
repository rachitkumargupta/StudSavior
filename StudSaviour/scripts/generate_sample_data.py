import os
import pandas as pd
import numpy as np

def generate_data(output_path="data/student_data.csv", num_records=400):
    # Set seed for reproducibility
    np.random.seed(42)
    
    # Categorical ranges
    departments = ['Computer Science', 'Electrical Engineering', 'Mechanical Engineering', 'Civil Engineering', 'Business Administration']
    genders = ['Male', 'Female', 'Other']
    levels = ['Low', 'Medium', 'High']
    
    # Generate basic fields
    student_ids = [f"STU{1000 + i}" for i in range(num_records)]
    
    # Simple list of realistic Indian/International names
    first_names = ["Rahul", "Priya", "Amit", "Sneha", "Vikram", "Anjali", "Rohan", "Divya", "Karan", "Pooja", 
                   "John", "Sarah", "Michael", "Emily", "David", "Jessica", "James", "Sophia", "Daniel", "Olivia"]
    last_names = ["Sharma", "Verma", "Gupta", "Singh", "Patel", "Kumar", "Smith", "Johnson", "Brown", "Davis",
                  "Mehta", "Reddy", "Nair", "Das", "Joshi", "Jones", "Miller", "Wilson", "Taylor", "Anderson"]
    
    names = []
    for i in range(num_records):
        fn = np.random.choice(first_names)
        ln = np.random.choice(last_names)
        names.append(f"{fn} {ln}")
        
    ages = np.random.randint(18, 25, size=num_records)
    genders_chosen = np.random.choice(genders, size=num_records, p=[0.48, 0.48, 0.04])
    departments_chosen = np.random.choice(departments, size=num_records)
    semesters = np.random.randint(1, 9, size=num_records)
    
    # Features with correlations
    # Attendance percentage: 40 to 100
    attendance_percentage = np.random.uniform(45, 100, size=num_records)
    
    # Absenteeism count: strongly negatively correlated with attendance
    absenteeism_count = np.round((100 - attendance_percentage) * 0.35 + np.random.normal(1.5, 1.0, size=num_records)).astype(int)
    absenteeism_count = np.clip(absenteeism_count, 0, 25)
    
    # Study hours per week: 2 to 24
    study_hours_per_week = np.random.uniform(3, 22, size=num_records)
    # Better students (more study hours) tend to attend more
    attendance_percentage = attendance_percentage + (study_hours_per_week * 0.5)
    attendance_percentage = np.clip(attendance_percentage, 30.0, 100.0)
    
    # Assignment completion percentage: 30 to 100, depends on attendance & study hours
    assignment_completion = 0.5 * attendance_percentage + 1.5 * study_hours_per_week + np.random.uniform(5, 25, size=num_records)
    assignment_completion = np.clip(assignment_completion, 30.0, 100.0)
    
    # Behavioral score: 40 to 100
    behavioral_score = np.random.uniform(55, 100, size=num_records)
    # absenteeism drags down behavioral score slightly
    behavioral_score = behavioral_score - (absenteeism_count * 0.7)
    behavioral_score = np.clip(behavioral_score, 25.0, 100.0)
    
    # Family support & Financial stress
    family_support = np.random.choice(levels, size=num_records, p=[0.20, 0.50, 0.30])
    financial_stress = np.random.choice(levels, size=num_records, p=[0.30, 0.45, 0.25])
    
    # Previous grade (marks %): 45 to 98
    # Depends on study hours and base intelligence
    previous_grade = 40 + (study_hours_per_week * 1.8) + np.random.uniform(5, 30, size=num_records)
    previous_grade = np.clip(previous_grade, 40.0, 100.0)
    
    # Internal marks (out of 50): depends on study hours, assignments, and previous grade
    internal_marks = 10 + 0.25 * previous_grade + 0.1 * assignment_completion + np.random.uniform(0, 10, size=num_records)
    internal_marks = np.clip(internal_marks, 10.0, 50.0)
    
    # Current grade (marks %): dependent on previous performance, study hours, internal marks, attendance
    current_grade = (0.2 * previous_grade + 
                     0.4 * internal_marks * 2.0 + # scale internal marks to 100
                     0.2 * attendance_percentage + 
                     0.8 * study_hours_per_week + 
                     np.random.normal(0, 4.0, size=num_records))
    current_grade = np.clip(current_grade, 35.0, 100.0)
    
    # Format and round floats
    attendance_percentage = np.round(attendance_percentage, 2)
    assignment_completion = np.round(assignment_completion, 2)
    previous_grade = np.round(previous_grade, 2)
    current_grade = np.round(current_grade, 2)
    internal_marks = np.round(internal_marks, 2)
    behavioral_score = np.round(behavioral_score, 0).astype(int)
    study_hours_per_week = np.round(study_hours_per_week, 1)
    
    # Create pandas dataframe
    df = pd.DataFrame({
        'student_id': student_ids,
        'name': names,
        'age': ages,
        'gender': genders_chosen,
        'department': departments_chosen,
        'semester': semesters,
        'attendance_percentage': attendance_percentage,
        'previous_grade': previous_grade,
        'current_grade': current_grade,
        'study_hours_per_week': study_hours_per_week,
        'assignment_completion': assignment_completion,
        'internal_marks': internal_marks,
        'behavioral_score': behavioral_score,
        'absenteeism_count': absenteeism_count,
        'family_support': family_support,
        'financial_stress': financial_stress
    })
    
    # Generate logical risk target using available parameters
    # High Risk: Low attendance (<75) AND poor grades (<50 or previous_grade <50) OR High Absenteeism (>12)
    # Medium Risk: Moderate attendance (75-85) OR moderate grades (50-65) OR High Financial Stress OR Low Family Support
    # Low Risk: Everyone else (satisfactory attendance & academic performance)
    risk_labels = []
    for idx, row in df.iterrows():
        att = row['attendance_percentage']
        g = row['current_grade']
        abs_cnt = row['absenteeism_count']
        beh = row['behavioral_score']
        f_stress = row['financial_stress']
        fam_sup = row['family_support']
        assign_comp = row['assignment_completion']
        
        # Risk factors count
        risk_score_points = 0
        if att < 70:
            risk_score_points += 30
        elif att < 80:
            risk_score_points += 15
            
        if g < 50:
            risk_score_points += 30
        elif g < 65:
            risk_score_points += 15
            
        if abs_cnt > 12:
            risk_score_points += 20
        elif abs_cnt > 6:
            risk_score_points += 10
            
        if assign_comp < 60:
            risk_score_points += 15
        elif assign_comp < 80:
            risk_score_points += 5
            
        if beh < 50:
            risk_score_points += 10
            
        if f_stress == 'High':
            risk_score_points += 8
        elif f_stress == 'Medium':
            risk_score_points += 3
            
        if fam_sup == 'Low':
            risk_score_points += 7
        elif fam_sup == 'Medium':
            risk_score_points += 3
            
        # Classify based on accumulated points
        if risk_score_points >= 40:
            risk_labels.append('High Risk')
        elif risk_score_points >= 15:
            risk_labels.append('Medium Risk')
        else:
            risk_labels.append('Low Risk')
            
    df['risk_level'] = risk_labels
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated {num_records} records and saved to {output_path}")

if __name__ == "__main__":
    generate_data()

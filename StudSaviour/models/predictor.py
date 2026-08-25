import os
import pandas as pd
import numpy as np
import joblib

class StudentPredictor:
    def __init__(self):
        # Paths to models
        self.preprocessor_path = "models/preprocessor.pkl"
        self.performance_model_path = "models/performance_model.pkl"
        self.risk_model_path = "models/risk_model.pkl"
        
        self.preprocessor = None
        self.performance_model = None
        self.risk_model = None
        self.loaded = False
        
    def load_models(self):
        """
        Attempts to load the preprocessor and models from the models/ directory.
        """
        if not self.loaded:
            try:
                self.preprocessor = joblib.load(self.preprocessor_path)
                self.performance_model = joblib.load(self.performance_model_path)
                self.risk_model = joblib.load(self.risk_model_path)
                self.loaded = True
            except Exception as e:
                print(f"Error loading models: {e}")
                self.loaded = False
        return self.loaded

    def predict(self, student_data):
        """
        Generates predictions for a single student's data dict.
        
        student_data: dict containing keys for all required model features.
        """
        if not self.loaded:
            self.load_models()
            
        if not self.loaded:
            raise FileNotFoundError(
                "Machine Learning models are not trained or could not be loaded. "
                "Please run 'python models/train_model.py' first."
            )
            
        # Convert dictionary to DataFrame
        df_row = pd.DataFrame([student_data])
        
        # Preprocess features
        X_processed = self.preprocessor.transform(df_row)
        
        # 1. Predict performance (grade percentage)
        pred_grade = self.performance_model.predict(X_processed)[0]
        pred_grade = np.clip(pred_grade, 0.0, 100.0)
        
        # 2. Predict risk level
        pred_risk_level = self.risk_model.predict(X_processed)[0]
        
        # 3. Compute probability-based risk score
        classes = self.risk_model.classes_
        probs = self.risk_model.predict_proba(X_processed)[0]
        prob_dict = dict(zip(classes, probs))
        
        # Define a numeric risk score (0 to 100)
        high_prob = prob_dict.get('High Risk', 0.0)
        med_prob = prob_dict.get('Medium Risk', 0.0)
        risk_score = (high_prob * 100) + (med_prob * 50)
        risk_score = np.clip(risk_score, 0.0, 100.0)
        
        # 4. Generate Explainable Key Contributing Factors & Recommendations
        factors = []
        recommendations = []
        
        if str(pred_risk_level) == 'Low Risk':
            # Positive indicators for Low Risk students
            if student_data['attendance_percentage'] >= 85.0:
                factors.append(f"Consistent class attendance ({student_data['attendance_percentage']}%)")
            if student_data['previous_grade'] >= 70.0:
                factors.append(f"Strong academic performance baseline (previous grade: {student_data['previous_grade']}%)")
            if student_data['assignment_completion'] >= 80.0:
                factors.append(f"Good assignment completion rate ({student_data['assignment_completion']}%)")
            if student_data['behavioral_score'] >= 80:
                factors.append(f"Excellent classroom behavioral and engagement score ({student_data['behavioral_score']}/100)")
            if student_data['study_hours_per_week'] >= 12.0:
                factors.append(f"Dedicated weekly self-study routine ({student_data['study_hours_per_week']} hours/week)")
                
            if not factors:
                factors.append("Consistent overall academic and behavioral performance")
                
            recommendations.append("Encourage student to maintain their current study routine and habits")
            recommendations.append("Recommend participation in peer tutoring programs as a mentor or student leader")
            recommendations.append("Guide toward advanced projects or college club activities to sustain engagement")
        else:
            # Risk factors for High/Medium Risk students
            if student_data['attendance_percentage'] < 75.0:
                factors.append(f"Class attendance is significantly below the recommended level ({student_data['attendance_percentage']}%)")
                recommendations.append("Enroll student in a structured attendance monitoring plan")
                
            if student_data['absenteeism_count'] > 8:
                factors.append(f"High absenteeism frequency ({student_data['absenteeism_count']} absences)")
                recommendations.append("Conduct a parent-counselor meeting to explore underlying reasons for absences")
                
            if student_data['assignment_completion'] < 70.0:
                factors.append(f"Assignment completion rate is below average ({student_data['assignment_completion']}%)")
                recommendations.append("Assign structured deadlines and schedule supervised study-hall time")
                
            if student_data['previous_grade'] < 60.0:
                factors.append(f"Previous academic baseline is below average (previous grade: {student_data['previous_grade']}%)")
                recommendations.append("Provide academic mentoring and remedial subject support classes")
                
            if student_data['internal_marks'] < 25.0:
                factors.append(f"Weak internal examination marks ({student_data['internal_marks']}/50)")
                recommendations.append("Schedule extra help sessions before the final examinations")
                
            if student_data['study_hours_per_week'] < 7.0:
                factors.append(f"Weekly study hours are below recommendations ({student_data['study_hours_per_week']} hours/week)")
                recommendations.append("Help the student draft a realistic weekly self-study calendar")
                
            if student_data['behavioral_score'] < 65:
                factors.append(f"Classroom engagement/behavioral score is low ({student_data['behavioral_score']}/100)")
                recommendations.append("Schedule a counselor check-in to discuss motivational or personal concerns")
                
            if student_data['financial_stress'] == 'High':
                factors.append("High financial stress reported")
                recommendations.append("Explore scholarships, financial aid, or installment options with the admin office")
                
            if student_data['family_support'] == 'Low':
                factors.append("Low family support system reported")
                recommendations.append("Pair with a dedicated faculty advisor to act as a campus mentor")
                
            if not factors:
                factors.append("Minor borderline performance metrics detected")
                recommendations.append("Schedule a basic progress review meeting in two weeks")
            
        # Combine list into strings
        identified_factors = "; ".join(factors)
        recommendation = "; ".join(recommendations)
        
        # Get model name dynamically
        model_name = type(self.risk_model).__name__
        
        return {
            'predicted_performance': round(float(pred_grade), 2),
            'risk_level': str(pred_risk_level),
            'risk_score': round(float(risk_score), 2),
            'identified_factors': identified_factors,
            'recommendation': recommendation,
            'model_name': model_name
        }

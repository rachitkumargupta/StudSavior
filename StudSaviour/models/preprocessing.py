import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

def get_preprocessor():
    """
    Returns a ColumnTransformer preprocessor for the student features.
    """
    # Define categorical and numerical columns based on requirements
    categorical_cols = ['department', 'family_support', 'financial_stress']
    numerical_cols = [
        'attendance_percentage', 
        'previous_grade', 
        'study_hours_per_week', 
        'assignment_completion', 
        'internal_marks', 
        'behavioral_score', 
        'absenteeism_count', 
        'semester'
    ]
    
    # Preprocessing pipelines for both types of columns
    numerical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])
    
    # Combine transformers into a preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numerical_transformer, numerical_cols),
            ('cat', categorical_transformer, categorical_cols)
        ],
        remainder='drop'
    )
    
    return preprocessor, numerical_cols, categorical_cols

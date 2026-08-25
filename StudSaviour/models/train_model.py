import os
import sys
import pandas as pd
import numpy as np
import joblib

# Add project root to path so we can run this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier

from scripts.generate_sample_data import generate_data
from models.preprocessing import get_preprocessor

def train_and_evaluate():
    # 1. Load or generate synthetic data
    data_path = "data/student_data.csv"
    if not os.path.exists(data_path):
        print(f"Dataset not found. Generating sample data at {data_path}...")
        generate_data(data_path)
        
    df = pd.read_csv(data_path)
    
    # 2. Extract features and targets
    features = [
        'attendance_percentage', 'previous_grade', 'study_hours_per_week', 
        'assignment_completion', 'internal_marks', 'behavioral_score', 
        'absenteeism_count', 'family_support', 'financial_stress', 
        'department', 'semester'
    ]
    
    X = df[features]
    y_perf = df['current_grade']  # Regression target
    y_risk = df['risk_level']     # Classification target
    
    # 3. Train/Test Split on raw features
    X_train_raw, X_test_raw, y_train_perf, y_test_perf, y_train_risk, y_test_risk = train_test_split(
        X, y_perf, y_risk, test_size=0.2, random_state=42
    )
    
    # 4. Initialize preprocessor and fit strictly on training features
    preprocessor, num_cols, cat_cols = get_preprocessor()
    X_train_perf = preprocessor.fit_transform(X_train_raw)
    X_test_perf = preprocessor.transform(X_test_raw)
    
    # Classification uses the same feature indices
    X_train_risk = X_train_perf
    X_test_risk = X_test_perf
    
    # Save the preprocessor fitted on training data
    os.makedirs("models", exist_ok=True)
    joblib.dump(preprocessor, "models/preprocessor.pkl")
    print("Preprocessor fitted on training data and saved to models/preprocessor.pkl")
    
    # --- PERFORMANCE MODEL (REGRESSION) ---
    print("\n--- Training Performance Prediction Models (Regression) ---")
    
    # Model A: Decision Tree Regressor
    dt_reg = DecisionTreeRegressor(max_depth=5, random_state=42)
    dt_reg.fit(X_train_perf, y_train_perf)
    dt_reg_preds = dt_reg.predict(X_test_perf)
    
    dt_reg_mae = mean_absolute_error(y_test_perf, dt_reg_preds)
    dt_reg_rmse = np.sqrt(mean_squared_error(y_test_perf, dt_reg_preds))
    dt_reg_r2 = r2_score(y_test_perf, dt_reg_preds)
    
    print(f"Decision Tree Regressor:")
    print(f"  MAE: {dt_reg_mae:.4f}")
    print(f"  RMSE: {dt_reg_rmse:.4f}")
    print(f"  R2 Score: {dt_reg_r2:.4f}")
    
    # Model B: Random Forest Regressor
    rf_reg = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=42)
    rf_reg.fit(X_train_perf, y_train_perf)
    rf_reg_preds = rf_reg.predict(X_test_perf)
    
    rf_reg_mae = mean_absolute_error(y_test_perf, rf_reg_preds)
    rf_reg_rmse = np.sqrt(mean_squared_error(y_test_perf, rf_reg_preds))
    rf_reg_r2 = r2_score(y_test_perf, rf_reg_preds)
    
    print(f"Random Forest Regressor:")
    print(f"  MAE: {rf_reg_mae:.4f}")
    print(f"  RMSE: {rf_reg_rmse:.4f}")
    print(f"  R2 Score: {rf_reg_r2:.4f}")
    
    # Choose best performance model
    best_perf_model = rf_reg if rf_reg_r2 > dt_reg_r2 else dt_reg
    best_perf_name = "Random Forest Regressor" if rf_reg_r2 > dt_reg_r2 else "Decision Tree Regressor"
    
    joblib.dump(best_perf_model, "models/performance_model.pkl")
    print(f"Saved best performance model ({best_perf_name}) to models/performance_model.pkl")
    
    # Save metrics metadata for display in the dashboard
    perf_metrics = {
        "dt_reg": {"mae": dt_reg_mae, "rmse": dt_reg_rmse, "r2": dt_reg_r2},
        "rf_reg": {"mae": rf_reg_mae, "rmse": rf_reg_rmse, "r2": rf_reg_r2},
        "best_name": best_perf_name
    }
    
    # --- RISK MODEL (CLASSIFICATION) ---
    print("\n--- Training Early Risk Detection Models (Classification) ---")
    
    # Model A: Decision Tree Classifier
    dt_clf = DecisionTreeClassifier(max_depth=4, random_state=42)
    dt_clf.fit(X_train_risk, y_train_risk)
    dt_clf_preds = dt_clf.predict(X_test_risk)
    
    dt_clf_acc = accuracy_score(y_test_risk, dt_clf_preds)
    dt_clf_prec = precision_score(y_test_risk, dt_clf_preds, average='weighted', zero_division=0)
    dt_clf_rec = recall_score(y_test_risk, dt_clf_preds, average='weighted')
    dt_clf_f1 = f1_score(y_test_risk, dt_clf_preds, average='weighted')
    
    print(f"Decision Tree Classifier:")
    print(f"  Accuracy: {dt_clf_acc:.4f}")
    print(f"  Precision: {dt_clf_prec:.4f}")
    print(f"  Recall: {dt_clf_rec:.4f}")
    print(f"  F1 Score: {dt_clf_f1:.4f}")
    
    # Model B: Random Forest Classifier
    rf_clf = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    rf_clf.fit(X_train_risk, y_train_risk)
    rf_clf_preds = rf_clf.predict(X_test_risk)
    
    rf_clf_acc = accuracy_score(y_test_risk, rf_clf_preds)
    rf_clf_prec = precision_score(y_test_risk, rf_clf_preds, average='weighted', zero_division=0)
    rf_clf_rec = recall_score(y_test_risk, rf_clf_preds, average='weighted')
    rf_clf_f1 = f1_score(y_test_risk, rf_clf_preds, average='weighted')
    
    print(f"Random Forest Classifier:")
    print(f"  Accuracy: {rf_clf_acc:.4f}")
    print(f"  Precision: {rf_clf_prec:.4f}")
    print(f"  Recall: {rf_clf_rec:.4f}")
    print(f"  F1 Score: {rf_clf_f1:.4f}")
    
    # Choose best risk model
    best_risk_model = rf_clf if rf_clf_f1 > dt_clf_f1 else dt_clf
    best_risk_name = "Random Forest Classifier" if rf_clf_f1 > dt_clf_f1 else "Decision Tree Classifier"
    
    joblib.dump(best_risk_model, "models/risk_model.pkl")
    print(f"Saved best risk model ({best_risk_name}) to models/risk_model.pkl")
    
    # Compute confusion matrix for best model
    best_preds = rf_clf_preds if rf_clf_f1 > dt_clf_f1 else dt_clf_preds
    conf_mat = confusion_matrix(y_test_risk, best_preds)
    
    # Extract feature names from preprocessor to map importances
    cat_encoder = preprocessor.named_transformers_['cat'].named_steps['onehot']
    cat_feature_names = cat_encoder.get_feature_names_out(cat_cols)
    feature_names = num_cols + list(cat_feature_names)
    
    # Map importances
    perf_importances = best_perf_model.feature_importances_
    perf_imp_dict = dict(zip(feature_names, [float(i) for i in perf_importances]))
    
    risk_importances = best_risk_model.feature_importances_
    risk_imp_dict = dict(zip(feature_names, [float(i) for i in risk_importances]))
    
    risk_metrics = {
        "dt_clf": {"acc": dt_clf_acc, "prec": dt_clf_prec, "rec": dt_clf_rec, "f1": dt_clf_f1},
        "rf_clf": {"acc": rf_clf_acc, "prec": rf_clf_prec, "rec": rf_clf_rec, "f1": rf_clf_f1},
        "best_name": best_risk_name,
        "classes": list(np.unique(y_risk)),
        "confusion_matrix": conf_mat.tolist(),
        "feature_importances": risk_imp_dict
    }
    
    # Update performance metrics with feature importances
    perf_metrics["feature_importances"] = perf_imp_dict
    
    # Dump metrics metadata
    metrics_summary = {
        "performance": perf_metrics,
        "risk": risk_metrics
    }
    joblib.dump(metrics_summary, "models/metrics_summary.pkl")
    print("Saved evaluation metrics metadata to models/metrics_summary.pkl")

if __name__ == "__main__":
    train_and_evaluate()

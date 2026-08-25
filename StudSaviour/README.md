# StudSavior – Counselor Support System for Student Performance & Early Risk Detection

StudSavior is an intelligent decision-support system designed for academic counselors to monitor student performance, identify early dropout risk indicators, and deliver explainable, data-driven counselor recommendations. Inspired by challenges highlighted in the Smart India Hackathon (SIH), this system acts as a proactive intervention tool for educational institutions.

---

## 1. Problem Statement

Educational institutions face challenges in identifying students who are at risk of academic failure or dropping out. Traditional intervention is often reactive, occurring after final exams or withdrawal. By the time grades are published, it is often too late to provide meaningful support. Early identification requires analyzing a complex web of academic baselines (e.g. grades, test scores) alongside behavioral indicators (e.g. class attendance, absenteeism, study hours) and socio-economic stress factors. There is a critical need for a centralized dashboard that flags at-risk students early and provides counselors with explainable, actionable recommendations to support student success.

---

## 2. Solution Overview

StudSavior addresses this problem by combining:
1. **Centralized Student Repository**: A centralized MySQL database storing demographic, academic performance, and behavioral records.
2. **Predictive Performance Analytics**: A machine learning regressor that estimates the student's expected semester performance.
3. **Early Risk Classification**: A machine learning classifier that labels students as **Low Risk**, **Medium Risk**, or **High Risk**.
4. **Explainable AI (XAI)**: A rules-based explainability layer that analyzes prediction outcomes and maps them directly to student indicators to generate specific warnings and counselor recommendation checklists.
5. **Counselor Dashboard**: An interactive web interface for filtering the student list, reviewing priority cases, managing records, and viewing predictions and historical analytics.

---

## 3. Technology Stack

- **Frontend/UI**: Streamlit (Python)
- **Database**: MySQL Server
- **Data Manipulation**: Pandas, NumPy
- **Machine Learning**: Scikit-learn, Joblib
- **Data Visualization**: Plotly, Plotly Express

---

## 4. Key Features

- **Counselor Analytics Dashboard**: Displays metrics (Total Students, Avg Attendance, Avg Grade, and counts by Risk Level) alongside interactive charts.
- **Priority Attention List**: Highlights and sorts students requiring immediate attention based on High Risk labels, poor attendance (<75%), or low grades (<50%).
- **Consolidated Student Profile (Detail View)**: A detail view that aggregates student demographics, academic metrics, behavioral scores, latest prediction outputs, and historical reports in a single interface.
- **Predictive Risk Analysis**: Generates predicted grades and risk levels, logging results in MySQL database.
- **Rules-Based Explainability**: Summarizes contributing factors and recommends counseling interventions.
- **CRUD Operations**: Support for adding, updating, and deleting student records with data validation boundaries.
- **CSV Data Import**: A utility to load sample records (`data/student_data.csv`) directly into MySQL.

---

## 5. Machine Learning Approach

### Data Preprocessing
To prevent data leakage, the train/test split is performed *before* fitting the preprocessing transformer:
- **Numerical Features** (`attendance_percentage`, `previous_grade`, `study_hours_per_week`, `assignment_completion`, `internal_marks`, `behavioral_score`, `absenteeism_count`, `semester`): Imputed using the median, then scaled using `StandardScaler`.
- **Categorical Features** (`department`, `family_support`, `financial_stress`): Imputed with the most frequent value, then encoded using `OneHotEncoder` with `handle_unknown='ignore'`.

### Models Evaluated
The training script trains, evaluates, and compares two models for each task:
1. **Performance Prediction (Regression on `current_grade`):**
   - *Models*: Decision Tree Regressor vs. Random Forest Regressor.
   - *Metrics*: Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and $R^2$ Score.
   - *Selection*: The Random Forest Regressor is chosen due to its higher $R^2$ score (~85.79%).
2. **Dropout Risk Detection (Classification on `risk_level`):**
   - *Models*: Decision Tree Classifier vs. Random Forest Classifier.
   - *Metrics*: Accuracy, Weighted Precision, Recall, and F1 Score.
   - *Selection*: The Decision Tree Classifier is chosen due to its higher weighted F1 score (~88.64%).

### Explainability Rules
- **Low Risk Students**: Displays positive indicators (e.g. consistent attendance, strong academic performance) and encouraging, developmental counselor recommendations.
- **Medium & High Risk Students**: Identifies specific factors (e.g., attendance <75%, high absenteeism, low assignment rates) and lists structured counselor checklist tasks (e.g. parent-counselor meeting, academic tutoring).

---

## 6. Project Architecture

```text
StudSavior/
├── app.py                      # Main Streamlit entrypoint and page router
├── requirements.txt            # Python dependencies
├── README.md                   # Setup guide and instructions
├── .env.example                # Template for database credentials
│
├── data/
│   └── student_data.csv        # Pre-generated sample dataset
│
├── database/
│   ├── db_config.py            # MySQL database connection manager
│   ├── db_operations.py        # MySQL CRUD operations and bulk importer
│   └── schema.sql              # MySQL DDL table creations
│
├── models/
│   ├── preprocessing.py        # ColumnTransformer pipeline configuration
│   ├── train_model.py          # Machine learning model training script
│   ├── predictor.py            # Predictor wrapper and explainability rules
│   ├── preprocessor.pkl        # Serialized preprocessor pipeline
│   ├── performance_model.pkl   # Serialized best regression model
│   ├── risk_model.pkl          # Serialized best classification model
│   └── metrics_summary.pkl     # Pre-calculated evaluation metrics for UI
│
├── pages/
│   ├── dashboard.py            # Statistics graphs and model evaluations
│   ├── students.py             # Student management and Detail View tab
│   └── predictions.py          # Analyzer screen logging predictions to MySQL
│
├── scripts/
│   └── generate_sample_data.py # Synthetic data generator
└── utils/
    └── helpers.py              # CSS styling and HTML badges helper
```

---

## 
7. Installation & Database Setup

### Step 1: Clone or Copy Project Files
Make sure all project files are placed in your working directory `d:/StudSaviour`.

### Step 2: Set Up Python Virtual Environment
Open a terminal in the project directory and run:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (CMD)
venv\Scripts\activate
# On Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# On macOS/Linux
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### Step 3: Configure MySQL Database

#### A. Check if MySQL Server is Running
- **Windows Services**: Press `Win + R`, type `services.msc`, press Enter, find `MySQL` (e.g. `MySQL80`) in the list, and verify its Status is **Running**.
- **PowerShell**: Run `Get-Service mysql*` to check the service status.
- **Command Prompt**: Run `sc query mysql80` (or check your installed MySQL service version).

#### B. Log in and Create Database in MySQL CLI
1. To avoid access denied errors, specify the root user and password prompt in your terminal:
   ```bash
   mysql -u root -p
   ```
   *(Press Enter if you do not have a root password set, or type your MySQL root password).*
2. Once successfully logged in (you will see the `mysql>` prompt), run the SQL command to create the database:
   ```sql
   CREATE DATABASE studsavior_db;
   ```
3. Exit the MySQL command-line prompt:
   ```sql
   exit;
   ```

#### C. Configure Environment variables
Copy `.env.example` to `.env` and fill in your connection credentials:
```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=studsavior_db
```

### Step 4: Run Machine Learning Model Training
Run the training script to generate the synthetic student dataset and save the trained models:
```bash
python models/train_model.py
```

### Step 5: Start the Streamlit Application
Start the Streamlit server:
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 8. Demo Script & Verification Flow

Use this 2-3 minute script to demonstrate the application to a college panel or evaluator:

1. **Database Connection (App Startup)**:
   - Point out the green status indicator **🟢 MySQL Database Connected** in the sidebar, demonstrating dynamic database connection checks.
2. **Student Directory & CSV Import**:
   - Navigate to the **Student Management** page -> **Database Utility** tab.
   - Click **Import Sample Dataset to MySQL Table** to bulk-import the 400 student profiles.
   - Go to the **Student Directory** tab and show how you can filter students by department (e.g. *Computer Science*) or risk level (e.g. *High Risk*).
3. **Counselor Priority (Dashboard)**:
   - Navigate to the **Dashboard Overview** page.
   - Point out the 6 system metrics (Total, Average Attendance, Academic Average, and Risk category breakdowns).
   - Point out the table under **⚠️ Students Requiring Immediate Attention**, highlighting that the system automatically identifies high-risk profiles and poor attendance cases, sorting them by risk level.
4. **Student Detail Profile**:
   - Navigate back to the **Student Management** page -> **Student Profile** tab.
   - Select a student from the dropdown. Review their detailed consolidated academic and behavioral metrics.
5. **Run Prediction & Explainability**:
   - Navigate to the **Early Risk Prediction** page and select a student (e.g., `STU1002`).
   - Click **Run Early Risk Analysis**.
   - Show the generated cards showing **Predicted Academic Grade**, **Risk Level**, and **Risk Score**.
   - Explain the **Key Contributing Factors** and **Recommended Counselor Interventions** derived from the student's metrics.
   - Scroll down to the **Historical Risk Analysis Reports** to show that this analysis has been logged in MySQL.

---

## 9. Known Limitations

- **Synthetic Data**: The system is trained on a synthetic dataset generated with mathematical correlations. Actual real-world factors might vary.
- **Risk Target Rules**: The risk labels used to train the classifier are derived using deterministic business rules, which might not capture the full complexity of real-world dropout behavior.
- **Decision-Support Tool**: All model predictions should be used as advisory flags to assist counselors, not as absolute predictions of student outcomes.

---

## 10. Future Enhancements

- **Real Institutional Data Integration**: Connect directly to college student information systems (SIS) or Learning Management Systems (LMS) for real-time tracking.
- **Automated Alerts**: Send automated SMS/Email alert notifications to parents or advisors when attendance falls below 75%.
- **Counselor Intervention Tracking**: Allow counselors to document meeting logs and track student progress over time directly in the dashboard.
- **Multi-user Authentication**: Implement secure login roles (Admin, Counselor, Teacher) to ensure student data privacy.

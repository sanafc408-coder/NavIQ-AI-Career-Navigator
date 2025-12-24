import pandas as pd
from io import StringIO
import streamlit as st

# ===============================
# 1. Page Config
# ===============================
st.set_page_config(page_title="NaviQ Career Recommendation", layout="centered")
st.title("🎯 NaviQ – Career Recommendation System")

# ===============================
# 2. Embedded Career Benchmark
# ===============================
benchmark_csv = """Career,Interest_Tech,Interest_Creativity,Interest_People,Interest_Business,Skill_Coding,Skill_Communication,Skill_Logic,Skill_Leadership,Confidence_Level
Software Engineer,5,2,2,2,5,2,5,2,4
Data Scientist,4,2,2,2,4,2,5,2,4
Cybersecurity Analyst,5,1,2,2,4,2,5,2,4
UI/UX Designer,2,5,3,2,2,3,2,3,4
Teacher,2,3,5,2,2,5,3,4,4
Business Analyst,3,2,3,5,3,4,4,4,4
Doctor,2,2,5,2,2,4,4,4,5
Chef,1,5,4,2,1,3,2,3,4
Artist,1,5,3,1,1,2,2,2,4
Manager,3,2,4,5,2,5,3,5,4
Civil Engineer,5,2,2,3,4,3,5,3,4
Marketing Specialist,2,4,4,5,2,5,3,4,4
Journalist,2,4,5,3,2,5,3,4,4
Entrepreneur,3,3,4,5,3,4,3,5,5
Lawyer,2,3,5,4,2,5,4,5,5
"""

benchmark_df = pd.read_csv(StringIO(benchmark_csv))

# ===============================
# 3. Load Google Form Responses
# ===============================
FORM_CSV_URL = "https://docs.google.com/spreadsheets/d/1NKUKVSV_u3G_646oAFAqv8y7zVpwnnRbfbu9iVLTxhU/export?format=csv&gid=1598292116"
responses_df = pd.read_csv(FORM_CSV_URL)

# ===============================
# 4. Map Form columns to benchmark columns
# ===============================
# Adjust this dictionary according to your actual Google Form column names
column_map = {
    "Interest (Tech)": "Interest_Tech",
    "Interest (Creativity)": "Interest_Creativity",
    "Interest (People)": "Interest_People",
    "Interest (Business)": "Interest_Business",
    "Skill (Coding)": "Skill_Coding",
    "Skill (Communication)": "Skill_Communication",
    "Skill (Logic)": "Skill_Logic",
    "Skill (Leadership)": "Skill_Leadership",
    "Confidence Level": "Confidence_Level"
}

# Detect the last student entry
student = responses_df.iloc[-1]
student_renamed = student.rename(column_map)

# Fill missing values with 0
for col in benchmark_df.columns[1:]:
    if col not in student_renamed:
        student_renamed[col] = 0
    else:
        student_renamed[col] = pd.to_numeric(student_renamed[col], errors='coerce').fillna(0)

# ===============================
# 5. Weighted scoring
# ===============================
weights = {
    "Interest_Tech": 1.5,
    "Interest_Creativity": 1.2,
    "Interest_People": 1.2,
    "Interest_Business": 1.0,
    "Skill_Coding": 2.0,
    "Skill_Communication": 1.5,
    "Skill_Logic": 1.5,
    "Skill_Leadership": 1.2,
    "Confidence_Level": 1.0
}

def calculate_weighted_match(student_series, career_row):
    score = 0
    for col in weights.keys():
        score += weights[col] * (5 - abs(student_series[col] - career_row[col]))
    return score

# Ensure benchmark missing columns are filled
for col in weights.keys():
    if col not in benchmark_df.columns:
        benchmark_df[col] = 0
    else:
        benchmark_df[col] = benchmark_df[col].fillna(0)

# ===============================
# 6. Optional: Courses / Extracurricular Bonus
# ===============================
def apply_bonus(student_row, benchmark_df):
    bonus = []
    courses_col = None
    extra_col = None
    for col in responses_df.columns:
        if "course" in col.lower(): courses_col = col
        if "extra" in col.lower() or "activity" in col.lower(): extra_col = col
    for career in benchmark_df["Career"]:
        b = 0
        if courses_col and pd.notna(student_row.get(courses_col,"")):
            if career.lower() in str(student_row[courses_col]).lower(): b += 0.1
        if extra_col and pd.notna(student_row.get(extra_col,"")):
            if career.lower() in str(student_row[extra_col]).lower(): b += 0.05
        bonus.append(b)
    benchmark_df["Bonus"] = bonus
    return benchmark_df

benchmark_df = apply_bonus(student_renamed, benchmark_df)

# ===============================
# 7. Calculate final score
# ===============================
benchmark_df["Match_Score"] = benchmark_df.apply(lambda row: calculate_weighted_match(student_renamed,row),axis=1)
benchmark_df["Final_Score"] = benchmark_df["Match_Score"] + benchmark_df["Bonus"]

# ===============================
# 8. Top 3 Career Recommendations
# ===============================
top_careers = benchmark_df.sort_values(by="Final_Score", ascending=False).head(3)

st.subheader("🏆 Top 3 Career Recommendations")
for i,row in top_careers.iterrows():
    st.markdown(f"**{row['Career']}**  –  Score: {row['Final_Score']:.2f}")

# ===============================
# 9. Bar chart for all careers
# ===============================
st.subheader("📊 All Career Scores")
st.bar_chart(benchmark_df.set_index("Career")["Final_Score"])

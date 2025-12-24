import pandas as pd
from io import StringIO
import streamlit as st

st.set_page_config(page_title="NaviQ Career Recommendation", layout="centered")
st.title("🎯 NaviQ – Career Recommendation System")

# Benchmark data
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
benchmark_template = pd.read_csv(StringIO(benchmark_csv))

# Load YOUR Google Form
FORM_CSV_URL = "https://docs.google.com/spreadsheets/d/1NKUKVSV_u3G_646oAFAqv8y7zVpwnnRbfbu9iVLTxhU/export?format=csv&gid=1598292116"
responses_df = pd.read_csv(FORM_CSV_URL)

# **SMART COLUMN MAPPING** - Finds columns automatically
def find_column(df, keywords):
    """Find column by keywords (case insensitive, partial match)"""
    for col in df.columns:
        if any(keyword.lower() in col.lower() for keyword in keywords):
            return col
    return None

# Auto-detect columns
interest_tech_col = find_column(responses_df, ["tech", "technology"])
interest_creativity_col = find_column(responses_df, ["creativity", "creative"])
interest_people_col = find_column(responses_df, ["people", "social"])
interest_business_col = find_column(responses_df, ["business"])
skill_coding_col = find_column(responses_df, ["coding", "code", "program"])
skill_comm_col = find_column(responses_df, ["communication", "communicate"])
skill_logic_col = find_column(responses_df, ["logic", "logical"])
skill_leadership_col = find_column(responses_df, ["leadership", "leader"])
confidence_col = find_column(responses_df, ["confidence", "confident"])

# Student Selection
st.sidebar.header("📋 Select Student")
selected_index = st.sidebar.selectbox("Choose entry:", range(len(responses_df)), index=len(responses_df)-1)
student = responses_df.iloc[selected_index]

# **SHOW WHAT COLUMNS WERE FOUND**
st.info("**🔍 Auto-detected columns:**")
col_mapping = {
    "Interest_Tech": interest_tech_col,
    "Interest_Creativity": interest_creativity_col,
    "Interest_People": interest_people_col,
    "Interest_Business": interest_business_col,
    "Skill_Coding": skill_coding_col,
    "Skill_Communication": skill_comm_col,
    "Skill_Logic": skill_logic_col,
    "Skill_Leadership": skill_leadership_col,
    "Confidence_Level": confidence_col
}
for target, found in col_mapping.items():
    status = "✅" if found else "❌"
    st.write(f"{status} {target}: `{found or 'NOT FOUND'}`")

# Extract student scores
student_scores = {}
profile_cols = ['Interest_Tech', 'Interest_Creativity', 'Interest_People', 'Interest_Business',
                'Skill_Coding', 'Skill_Communication', 'Skill_Logic', 'Skill_Leadership', 'Confidence_Level']

for target_col in profile_cols:
    form_col = col_mapping[target_col]
    if form_col and form_col in student:
        value = pd.to_numeric(student[form_col], errors='coerce')
        student_scores[target_col] = value if pd.notna(value) else 0
    else:
        student_scores[target_col] = 0

# **DEBUG: Show student scores**
st.subheader("👤 Student Scores")
st.json(student_scores)

# Weights
weights = {"Interest_Tech": 1.5, "Interest_Creativity": 1.2, "Interest_People": 1.2, 
           "Interest_Business": 1.0, "Skill_Coding": 2.0, "Skill_Communication": 1.5, 
           "Skill_Logic": 1.5, "Skill_Leadership": 1.2, "Confidence_Level": 1.0}

def calculate_weighted_match(student_scores, career_row):
    score = 0
    for col in weights.keys():
        score += weights[col] * (5 - abs(student_scores[col] - career_row[col]))
    return score

# Calculate results
working_df = benchmark_template.copy()
working_df["Match_Score"] = working_df.apply(lambda row: calculate_weighted_match(student_scores, row), axis=1)
working_df["Final_Score"] = working_df["Match_Score"]
results_df = working_df.sort_values(by="Final_Score", ascending=False)

# Results
st.subheader("🏆 Top 3 Careers")
for i, row in results_df.head(3).iterrows():
    st.markdown(f"**{row['Career']}** – **{row['Final_Score']:.1f}**")

st.subheader("📊 All Career Scores")
st.bar_chart(results_df.set_index("Career")["Final_Score"])

st.subheader("👤 Your Profile")
st.bar_chart(pd.Series(student_scores))

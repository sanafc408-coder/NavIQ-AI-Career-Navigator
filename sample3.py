import pandas as pd
from io import StringIO
import streamlit as st

st.set_page_config(page_title="NavIQ Career Recommendation", layout="centered")
st.title("🎯 NavIQ – Career Recommendation System")

# Benchmark data (unchanged)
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

# Load Google Form
FORM_CSV_URL = "https://docs.google.com/spreadsheets/d/1NKUKVSV_u3G_646oAFAqv8y7zVpwnnRbfbu9iVLTxhU/export?format=csv&gid=1598292116"
responses_df = pd.read_csv(FORM_CSV_URL)

# **SHOW ALL COLUMNS FIRST** - so you can see where Name is
st.sidebar.subheader("📋 All Columns Found:")
for i, col in enumerate(responses_df.columns):
    st.sidebar.write(f"{i}: {col}")

# **FIND NAME COLUMN - ANYWHERE IN SHEET**
name_col = None
for col in responses_df.columns:
    col_lower = col.lower()
    if any(word in col_lower for word in ["name", "student name", "your name", "full name"]):
        name_col = col
        break

# If no exact match, take LAST column (your new Name column!)
if not name_col:
    name_col = responses_df.columns[-1]  # LAST COLUMN = your new Name column
    st.sidebar.success(f"🆕 Using LAST column as Name: `{name_col}`")

# Student Selection - SHOW NAMES
st.sidebar.header("📋 Select Student")
student_options = []
for i in range(len(responses_df)):
    try:
        if name_col in responses_df.columns:
            name = str(responses_df.iloc[i][name_col]).strip()
            if name and name != 'nan':
                timestamp = responses_df['Timestamp'].iloc[i] if 'Timestamp' in responses_df.columns else ""
                student_options.append(f"{i+1}: **{name}**"[:50])
            else:
                student_options.append(f"Entry {i+1}")
        else:
            student_options.append(f"Entry {i+1}")
    except:
        student_options.append(f"Entry {i+1}")

selected_index = st.sidebar.selectbox("Choose entry:", range(len(responses_df)), index=len(responses_df)-1)
student = responses_df.iloc[selected_index]

# **BIG NAME DISPLAY**
st.markdown("---")
st.markdown("## 👤 **Student Analysis**")

# Show the ACTUAL name from LAST column
if name_col in student:
    student_name = str(student[name_col]).strip()
    if student_name and student_name.lower() != 'nan':
        st.markdown(f"### 🎓 **{student_name}**")
        st.success(f"**Entry #{selected_index + 1}**")
    else:
        st.warning(f"**Entry #{selected_index + 1}** (no name)")
else:
    st.info(f"**Entry #{selected_index + 1}**")

if 'Timestamp' in responses_df.columns:
    st.caption(f"**Submitted:** {pd.Timestamp(student['Timestamp']).strftime('%Y-%m-%d %H:%M')}")

st.markdown("---")

# **Quick score extraction (simplified)**
def find_column(df, keywords):
    for col in df.columns:
        if any(keyword.lower() in col.lower() for keyword in keywords):
            return col
    return None

# Auto-detect scores
score_cols = {}
keywords = {
    'tech': 'Interest_Tech', 'creativity': 'Interest_Creativity', 'people': 'Interest_People',
    'business': 'Interest_Business', 'coding': 'Skill_Coding', 'communication': 'Skill_Communication',
    'logic': 'Skill_Logic', 'leadership': 'Skill_Leadership', 'confidence': 'Confidence_Level'
}

for keyword, target in keywords.items():
    score_cols[target] = find_column(responses_df, [keyword])

# Extract student scores
student_scores = {col: 0 for col in keywords.values()}
for target, form_col in score_cols.items():
    if form_col and form_col in student:
        value = pd.to_numeric(student[form_col], errors='coerce')
        student_scores[target] = max(0, min(5, value)) if pd.notna(value) else 0

# Calculate & display results (same as before)
weights = {"Interest_Tech": 1.5, "Interest_Creativity": 1.2, "Interest_People": 1.2, 
           "Interest_Business": 1.0, "Skill_Coding": 2.0, "Skill_Communication": 1.5, 
           "Skill_Logic": 1.5, "Skill_Leadership": 1.2, "Confidence_Level": 1.0}

def calculate_weighted_match(student_scores, career_row):
    score = 0
    for col in weights.keys():
        score += weights[col] * (5 - abs(student_scores[col] - career_row[col]))
    return score

working_df = benchmark_template.copy()
working_df["Final_Score"] = working_df.apply(lambda row: calculate_weighted_match(student_scores, row), axis=1)
results_df = working_df.sort_values(by="Final_Score", ascending=False)

# Results
st.subheader("🏆 Top 3 Career Recommendations")
for i, row in results_df.head(3).iterrows():
    st.markdown(f"**{row['Career']}** – **{row['Final_Score']:.1f}**")

st.subheader("📊 All Career Scores")
st.bar_chart(results_df.set_index("Career")["Final_Score"])

st.subheader("👤 Profile Scores")
st.bar_chart(pd.Series(student_scores))

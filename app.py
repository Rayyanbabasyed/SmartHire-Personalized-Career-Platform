
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import json
import re
from urllib.parse import quote_plus

from src.database import (
    init_db, get_dashboard_stats, import_dataframe_to_sql,
    list_imported_tables, get_imported_dataset, save_profile,
    get_profile_by_email, get_profile, save_assessment, get_assessments,
    save_skill_progress, get_skill_progress, add_learning_task,
    get_learning_tasks, update_task_status
)

st.set_page_config(page_title="SmartHire", page_icon="🎓", layout="wide")
init_db()

# --- SMARTHIRE UI V2 ---
# Always use the light theme, even when the computer is in dark mode
if st.get_option("theme.base") != "light":
    for _key, _value in {"base": "light", "primaryColor": "#4f46e5", "backgroundColor": "#f5f7ff",
                         "secondaryBackgroundColor": "#ffffff", "textColor": "#172033"}.items():
        st._config.set_option("theme." + _key, _value)
    st.rerun()

st.markdown("""
<style>
/* Real-website background */
.stApp {
    color:#172033;
        background:
        radial-gradient(700px 420px at 8% 8%,  rgba(99,102,241,.55), transparent 65%),
        radial-gradient(650px 420px at 92% 12%, rgba(168,85,247,.50), transparent 65%),
        radial-gradient(800px 500px at 70% 95%, rgba(56,189,248,.45), transparent 65%),
        radial-gradient(600px 400px at 15% 90%, rgba(244,114,182,.35), transparent 65%),
        linear-gradient(180deg,#e0e7ff,#f5f3ff);
    background-attachment:fixed;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {background:transparent !important}
.block-container {
    background:transparent !important;
    border:0 !important;
    box-shadow:none !important;
    backdrop-filter:none !important;
}
/* faint dot-grid texture */
.stApp::before {
    content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
    background-image:radial-gradient(rgba(79,70,229,.10) 1px, transparent 1px);
    background-size:24px 24px;
    mask-image:linear-gradient(180deg,#000 0%,transparent 70%);
    -webkit-mask-image:linear-gradient(180deg,#000 0%,transparent 70%);
}
/* top bar like a website navbar */
header[data-testid="stHeader"] {
    background:rgba(255,255,255,.7) !important;
    backdrop-filter:blur(10px);
    border-bottom:1px solid #e0e7ff;
}
/* white content panel, like a real site's main section */
.block-container {
    position:relative;z-index:1;
    background:rgba(255,255,255,.55);;
    backdrop-filter:blur(10px);
    border:1px solid rgba(224,231,255,.9);
    border-radius:24px;
    box-shadow:0 20px 50px rgba(30,41,99,.08);
    margin-top:1.2rem;margin-bottom:1.2rem;
    padding:2.5rem 2.5rem 2rem !important;
    max-width:1300px;
}
h1,h2,h3 {color:#172554;letter-spacing:-.3px}

/* Sidebar */
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#0f172a,#1e1b4b 55%,#312e81)}
section[data-testid="stSidebar"] * {color:#fff}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    width:100%;padding:9px 12px;margin:3px 0;border-radius:10px;
    background:rgba(255,255,255,.06);transition:.2s}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background:rgba(255,255,255,.16);transform:translateX(4px)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);box-shadow:0 6px 16px rgba(124,58,237,.4)}
section[data-testid="stSidebar"] input {
    background:#fff !important;color:#172033 !important;-webkit-text-fill-color:#172033 !important}
section[data-testid="stSidebar"] details,
section[data-testid="stSidebar"] summary {background:transparent !important}
section[data-testid="stSidebar"] button {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);border:0}
section[data-testid="stSidebar"] div[data-testid="stAlert"] > div {background:rgba(34,197,94,.22)}

section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(div[role="radiogroup"]),
section[data-testid="stSidebar"] div[data-testid="stRadio"],
section[data-testid="stSidebar"] div[role="radiogroup"] {width:100% !important}

/* Page banner */
.hero {padding:28px 32px;border-radius:20px;margin-bottom:22px;
    background:linear-gradient(115deg,#172554,#3730a3 55%,#7c3aed);
    box-shadow:0 14px 32px rgba(55,48,163,.25);animation:rise .5s ease}
.hero h1 {color:#fff !important;margin:0;padding:0;font-size:2.2rem}
.hero p {color:#e0e7ff;margin:8px 0 0;font-size:1.05rem}
@keyframes rise {from {opacity:0;transform:translateY(12px)} to {opacity:1;transform:none}}

/* Cards */
div[data-testid="stMetric"], div[data-testid="stForm"], div[data-testid="stExpander"] details {
    background:#fff;border:1px solid #e0e7ff;border-radius:16px;
    box-shadow:0 6px 18px rgba(30,41,99,.07)}
div[data-testid="stMetric"] {padding:18px;border-top:4px solid #6366f1;transition:.2s}
div[data-testid="stMetric"]:hover {transform:translateY(-4px);box-shadow:0 12px 26px rgba(79,70,229,.18)}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] label p {color:#475569 !important}
div[data-testid="stMetricValue"] {color:#312e81 !important;font-weight:800}
div[data-testid="stForm"] {padding:24px}
.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin:8px 0 18px}
.card {background:#fff;border:1px solid #e0e7ff;border-radius:16px;padding:20px;
    box-shadow:0 6px 18px rgba(30,41,99,.07);transition:.2s}
.card:hover {transform:translateY(-5px);box-shadow:0 14px 28px rgba(79,70,229,.18)}
.card .icon {font-size:2rem}
.card b {display:block;margin:8px 0 4px;color:#172554;font-size:1.05rem}
.card span {color:#64748b;font-size:.92rem}

/* Buttons, progress, tables, inputs */
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);color:#fff;border:0;border-radius:10px;
    padding:.55rem 1.3rem;font-weight:600;box-shadow:0 6px 14px rgba(99,102,241,.3);transition:.2s}
.stButton button:hover, .stFormSubmitButton button:hover, .stDownloadButton button:hover {
    color:#fff;transform:translateY(-2px);filter:brightness(1.1)}
.stButton button p, .stFormSubmitButton button p, .stDownloadButton button p {color:#fff}
div[data-testid="stProgress"] div[role="progressbar"] > div > div {
    background:linear-gradient(90deg,#4f46e5,#a855f7)}
div[data-testid="stDataFrame"] {border-radius:14px;overflow:hidden;box-shadow:0 6px 18px rgba(30,41,99,.08)}
div[data-testid="stAlert"] {border-radius:12px}
div[data-baseweb="select"] > div, div[data-baseweb="input"] {border-radius:10px}
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


TABLES = {
    "Placement": "placement_dataset",
    "Indian Graduate": "indian_graduate_dataset",
    "Graduate": "graduate_dataset",
    "Career Skills": "career_skills_dataset"
}

def profile_now():
    email = st.session_state.get("student_email", "")
    if not email:
        return None
    return get_profile_by_email(email)

def require_profile():
    p = profile_now()
    if not p:
        st.warning("Please save your profile first in **My Profile**.")
        return None
    return p

def dataset(table):
    try:
        return get_imported_dataset(table)
    except Exception:
        return pd.DataFrame()

def skill_num(value):
    mapping = {"Beginner": 1, "Basic": 1, "Intermediate": 3, "Advanced": 5, "Expert": 5}
    return mapping.get(str(value).strip().title(), 3)


def role_skill_list(role, career_df):
    """Return the skills listed for a selected role, with a safe fallback catalog."""
    if not career_df.empty and {"career_role", "required_skill"}.issubset(career_df.columns):
        matched = career_df[career_df["career_role"].astype(str).str.casefold() == str(role).casefold()]
        skills = matched["required_skill"].dropna().astype(str).str.strip().tolist()
        skills = list(dict.fromkeys(x for x in skills if x))
        if skills:
            return skills
    fallback = {
        "Data Analyst": ["Excel", "SQL", "Python", "Statistics", "Power BI", "Data Visualization", "Communication"],
        "Data Scientist": ["Python", "Statistics", "SQL", "Machine Learning", "Deep Learning", "Data Visualization"],
        "Python Developer": ["Python", "OOP", "Git", "REST APIs", "SQL", "Testing"],
        "Software Developer": ["Programming", "Data Structures", "OOP", "SQL", "Git", "Testing"],
        "Web Developer": ["HTML", "CSS", "JavaScript", "React", "Git", "REST APIs"],
        "Business Analyst": ["Excel", "SQL", "Requirements Analysis", "Business Analysis", "Data Visualization", "Communication"],
    }
    return fallback.get(role, ["Communication", "Problem Solving", "Technical Fundamentals"])


def learning_site_links(skill, role):
    """Curated official/free learning destinations, selected by skill family."""
    s = skill.casefold()
    if any(x in s for x in ["python", "oop", "programming"]):
        return [("Python official tutorial", "https://docs.python.org/3/tutorial/"), ("W3Schools Python", "https://www.w3schools.com/python/"), ("freeCodeCamp", "https://www.freecodecamp.org/learn/")]
    if "sql" in s or "database" in s:
        return [("SQLBolt interactive lessons", "https://sqlbolt.com/"), ("W3Schools SQL", "https://www.w3schools.com/sql/"), ("Mode SQL tutorial", "https://mode.com/sql-tutorial/")]
    if "excel" in s:
        return [("Microsoft Excel help", "https://support.microsoft.com/excel"), ("ExcelJet", "https://exceljet.net/"), ("GCFGlobal Excel", "https://edu.gcfglobal.org/en/excel/")]
    if "power bi" in s or "visualization" in s or "data modeling" in s:
        return [("Microsoft Learn - Power BI", "https://learn.microsoft.com/training/powerplatform/power-bi/"), ("SQLBI", "https://www.sqlbi.com/"), ("Tableau free training", "https://www.tableau.com/learn/training")]
    if "statistic" in s or "math" in s:
        return [("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability"), ("StatQuest", "https://statquest.org/"), ("OpenIntro Statistics", "https://www.openintro.org/book/os/")]
    if "machine learning" in s or "deep learning" in s or "ai" in s:
        return [("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course"), ("Kaggle Learn", "https://www.kaggle.com/learn"), ("scikit-learn tutorials", "https://scikit-learn.org/stable/tutorial/index.html")]
    if "html" in s or "css" in s or "javascript" in s or "react" in s or "web" in s:
        return [("MDN Web Docs", "https://developer.mozilla.org/en-US/docs/Learn"), ("freeCodeCamp", "https://www.freecodecamp.org/learn/"), ("W3Schools", "https://www.w3schools.com/")]
    if "cloud" in s or "aws" in s:
        return [("AWS Skill Builder", "https://skillbuilder.aws/"), ("Microsoft Learn", "https://learn.microsoft.com/training/"), ("Google Cloud Skills Boost", "https://www.cloudskillsboost.google/")]
    if "cyber" in s or "security" in s:
        return [("Cisco Skills for All", "https://skillsforall.com/"), ("TryHackMe learning", "https://tryhackme.com/paths"), ("OWASP Web Security", "https://owasp.org/www-project-top-ten/")]
    if "marketing" in s or "seo" in s:
        return [("Google Skillshop", "https://skillshop.withgoogle.com/"), ("HubSpot Academy", "https://academy.hubspot.com/"), ("Semrush Academy", "https://www.semrush.com/academy/")]
    if "ui" in s or "ux" in s or "design" in s:
        return [("Figma Learn", "https://help.figma.com/hc/en-us/categories/360002042553-Learn-design"), ("Google UX Design resources", "https://grow.google/certificates/ux-design/"), ("Nielsen Norman Group articles", "https://www.nngroup.com/articles/")]
    if "business" in s or "requirement" in s or "analysis" in s:
        return [("Atlassian business analysis guides", "https://www.atlassian.com/agile/business-analysis"), ("Coursera business analysis courses", "https://www.coursera.org/courses?query=business%20analysis"), ("MindTools", "https://www.mindtools.com/")]
    if "git" in s or "version" in s:
        return [("Git official book", "https://git-scm.com/book/en/v2"), ("GitHub Skills", "https://skills.github.com/"), ("Atlassian Git tutorials", "https://www.atlassian.com/git/tutorials")]
    return [("freeCodeCamp", "https://www.freecodecamp.org/learn/"), ("Khan Academy", "https://www.khanacademy.org/"), ("Coursera free courses search", "https://www.coursera.org/courses")]


# Expanded, topic-wise practice bank. These are original practice questions, not copied from live hiring tests.
def Q(question, options, answer, topic, explanation):
    return {"q": question, "opts": options, "a": answer, "skill": topic, "explanation": explanation}

APTITUDE_BANK = {
    "Percentages and profit/loss": [
        Q("A product marked at ₹1,500 is sold at a 20% discount. What is the selling price?", ["₹1,100", "₹1,200", "₹1,250", "₹1,300"], 1, "Percentages and profit/loss", "Selling price = 1500 × 0.80 = ₹1,200."),
        Q("A salary rises from ₹20,000 to ₹23,000. What is the percentage increase?", ["10%", "12%", "15%", "18%"], 2, "Percentages and profit/loss", "Increase is ₹3,000; 3000/20000 × 100 = 15%."),
        Q("An item bought for ₹800 is sold for ₹920. Find the profit percentage.", ["12%", "15%", "18%", "20%"], 1, "Percentages and profit/loss", "Profit = ₹120; 120/800 × 100 = 15%."),
        Q("After a 10% discount, an item costs ₹720. What was its marked price?", ["₹780", "₹800", "₹820", "₹850"], 1, "Percentages and profit/loss", "720 is 90% of marked price; 720/0.9 = ₹800."),
    ],
    "Ratio and proportion": [
        Q("The ratio of boys to girls is 3:5. If there are 64 students, how many are girls?", ["24", "32", "40", "48"], 2, "Ratio and proportion", "Girls = 5/8 × 64 = 40."),
        Q("If 6 pens cost ₹90, what is the cost of 10 pens at the same rate?", ["₹120", "₹135", "₹150", "₹180"], 2, "Ratio and proportion", "One pen costs ₹15; ten cost ₹150."),
        Q("Divide ₹840 in the ratio 2:5. What is the larger share?", ["₹240", "₹480", "₹560", "₹600"], 2, "Ratio and proportion", "Larger share = 5/7 × 840 = ₹600."),
        Q("If A:B = 4:7 and B = 35, find A.", ["15", "20", "25", "28"], 1, "Ratio and proportion", "One ratio unit is 35/7 = 5; A = 4 × 5 = 20."),
    ],
    "Averages": [
        Q("Find the average of 14, 18, 22 and 26.", ["18", "19", "20", "21"], 2, "Averages", "Sum 80 divided by 4 is 20."),
        Q("The average of 5 numbers is 16. Their total is:", ["64", "70", "75", "80"], 3, "Averages", "Total = average × count = 16 × 5 = 80."),
        Q("A candidate scores 60, 70 and 80. What score is needed in the fourth test for an average of 75?", ["80", "85", "90", "95"], 2, "Averages", "Required total = 300; current total = 210; score = 90."),
        Q("The average age of 4 people is 24. A fifth person aged 34 joins. New average?", ["25", "26", "27", "28"], 1, "Averages", "Total becomes 96 + 34 = 130; 130/5 = 26."),
    ],
    "Time, speed and distance": [
        Q("A car travels 150 km in 3 hours. Its average speed is:", ["40 km/h", "45 km/h", "50 km/h", "60 km/h"], 2, "Time, speed and distance", "Speed = distance/time = 150/3 = 50 km/h."),
        Q("How long does a 240 km journey take at 60 km/h?", ["3 hours", "4 hours", "5 hours", "6 hours"], 1, "Time, speed and distance", "Time = 240/60 = 4 hours."),
        Q("A 120 m train crosses a pole in 6 seconds. Its speed is:", ["10 m/s", "15 m/s", "20 m/s", "25 m/s"], 2, "Time, speed and distance", "Speed = 120/6 = 20 m/s."),
        Q("A person walks at 5 km/h. How far will they walk in 30 minutes?", ["1.5 km", "2 km", "2.5 km", "3 km"], 2, "Time, speed and distance", "30 minutes is 0.5 hour; distance = 5 × 0.5 = 2.5 km."),
    ],
    "Time and work": [
        Q("A completes a task in 10 days. What fraction is completed in one day?", ["1/5", "1/10", "1/15", "1/20"], 1, "Time and work", "One-day work = 1/10."),
        Q("A can finish work in 6 days and B in 3 days. Together they finish in:", ["2 days", "3 days", "4 days", "4.5 days"], 0, "Time and work", "Combined rate = 1/6 + 1/3 = 1/2; time = 2 days."),
        Q("If 8 workers finish a job in 12 days, how many days for 16 workers at the same rate?", ["4", "6", "8", "10"], 1, "Time and work", "Workers × days is constant: 8×12/16 = 6 days."),
        Q("A pipe fills a tank in 4 hours. What part does it fill in 1 hour?", ["1/2", "1/3", "1/4", "1/5"], 2, "Time and work", "One-hour work = 1/4 of the tank."),
    ],
}

REASONING_BANK = {
    "Number and letter series": [
        Q("Find the next number: 2, 6, 18, 54, __", ["108", "144", "162", "216"], 2, "Number and letter series", "Each term is multiplied by 3."),
        Q("Find the next number: 5, 9, 17, 33, __", ["49", "57", "65", "67"], 2, "Number and letter series", "Differences are 4, 8, 16, then 32; next is 65."),
        Q("Find the next letter: A, C, F, J, O, __", ["S", "T", "U", "V"], 2, "Number and letter series", "Letter jumps are +2, +3, +4, +5, then +6 = U."),
        Q("Find the missing number: 4, 9, 16, 25, __", ["30", "32", "36", "49"], 2, "Number and letter series", "These are squares 2², 3², 4², 5²; next is 6² = 36."),
    ],
    "Coding and decoding": [
        Q("If CAT is coded as DBU (each letter moves one step forward), DOG becomes:", ["EPH", "EOG", "FPH", "DNG"], 0, "Coding and decoding", "D→E, O→P, G→H."),
        Q("If BOOK is coded as CPPL, how is LAMP coded?", ["MBNQ", "KZLO", "NCPR", "MZNO"], 0, "Coding and decoding", "Each letter moves one step forward: L→M, A→B, M→N, P→Q."),
        Q("In a code, 123 means 'red big ball' and 345 means 'big blue sky'. Which digit means big?", ["1", "2", "3", "4"], 2, "Coding and decoding", "The common word is big; common digit is 3."),
        Q("If EAST is written as FBTU, WEST is written as:", ["XFTU", "VDRS", "XFTV", "WFTU"], 0, "Coding and decoding", "Every letter advances by one."),
    ],
    "Logical deduction": [
        Q("All engineers are graduates. Riya is an engineer. Which must be true?", ["Riya is a graduate", "All graduates are engineers", "Riya is a manager", "No engineer is a graduate"], 0, "Logical deduction", "The first statement directly implies every engineer, including Riya, is a graduate."),
        Q("Some books are novels. All novels are fiction. Which follows?", ["All books are fiction", "Some books are fiction", "No books are fiction", "All fiction are novels"], 1, "Logical deduction", "The books that are novels must be fiction."),
        Q("No interns are managers. Arun is an intern. What follows?", ["Arun is a manager", "Arun is not a manager", "All managers are interns", "Cannot be determined"], 1, "Logical deduction", "An intern cannot belong to the manager group."),
        Q("All laptops are devices. Some devices are expensive. Can we conclude all laptops are expensive?", ["Yes", "No", "Only old laptops", "Only new laptops"], 1, "Logical deduction", "The statement about some devices does not establish that all laptops are expensive."),
    ],
    "Direction and distance": [
        Q("A person walks 4 km north, then 3 km east. How far are they from the start?", ["5 km", "6 km", "7 km", "8 km"], 0, "Direction and distance", "Pythagoras: √(4²+3²) = 5 km."),
        Q("Facing east, you turn left. Which direction are you facing?", ["North", "South", "West", "East"], 0, "Direction and distance", "A left turn from east points north."),
        Q("A person walks 5 km south and then 5 km north. Where are they relative to the start?", ["5 km north", "5 km south", "At the starting point", "10 km away"], 2, "Direction and distance", "The two movements cancel each other."),
        Q("Facing north, turn right, then right again. Which direction now?", ["East", "West", "South", "North"], 2, "Direction and distance", "Two right turns from north point south."),
    ],
    "Arrangement and classification": [
        Q("Choose the odd one out: Apple, Mango, Carrot, Banana.", ["Apple", "Mango", "Carrot", "Banana"], 2, "Arrangement and classification", "Carrot is commonly classified as a vegetable; the others are fruits."),
        Q("In a row, A is left of B and B is left of C. Who is in the middle?", ["A", "B", "C", "Cannot say"], 1, "Arrangement and classification", "The order is A-B-C."),
        Q("Which does not belong? 2, 3, 5, 9, 11", ["2", "5", "9", "11"], 2, "Arrangement and classification", "9 is not a prime number; the others are prime."),
        Q("If Monday is two days before Wednesday, what day is one day after Friday?", ["Thursday", "Friday", "Saturday", "Sunday"], 2, "Arrangement and classification", "One day after Friday is Saturday."),
    ],
}

TECH_BANK = {
    "data": {
        "SQL and databases": [
            Q("Which SQL clause filters groups after GROUP BY?", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], 1, "SQL and databases", "HAVING filters aggregated groups; WHERE filters rows before grouping."),
            Q("Which join returns every row from the left table and matching rows from the right?", ["INNER JOIN", "RIGHT JOIN", "LEFT JOIN", "CROSS JOIN"], 2, "SQL and databases", "LEFT JOIN preserves all left-table rows."),
            Q("Which constraint uniquely identifies each row and cannot be NULL?", ["CHECK", "PRIMARY KEY", "DEFAULT", "FOREIGN KEY"], 1, "SQL and databases", "A primary key uniquely identifies a record and cannot be NULL."),
            Q("Which query counts rows in Employees?", ["SELECT SUM(*) FROM Employees", "SELECT COUNT(*) FROM Employees", "SELECT TOTAL FROM Employees", "COUNT Employees"], 1, "SQL and databases", "COUNT(*) returns the number of rows."),
        ],
        "Python for data work": [
            Q("Which Python library is widely used for DataFrame operations?", ["Pandas", "Turtle", "Tkinter", "Pygame"], 0, "Python for data work", "Pandas provides Series and DataFrame structures."),
            Q("What does df.isna().sum() produce?", ["Column-wise missing-value counts", "Duplicate rows", "Column averages", "Sorted rows"], 0, "Python for data work", "isna marks missing values and sum counts them by column."),
            Q("Which data structure stores key-value pairs?", ["List", "Tuple", "Dictionary", "Set"], 2, "Python for data work", "A dictionary maps keys to values."),
            Q("What is the output of len([10, 20, 30])?", ["2", "3", "10", "30"], 1, "Python for data work", "The list contains three elements."),
        ],
        "Statistics and visualization": [
            Q("Which measure is less affected by extreme outliers?", ["Mean", "Median", "Range", "Sum"], 1, "Statistics and visualization", "The median depends on order and is robust to extreme values."),
            Q("Which chart is best for showing a trend over time?", ["Pie", "Line", "Treemap", "Donut"], 1, "Statistics and visualization", "Line charts show changes across an ordered time axis."),
            Q("A correlation near -1 indicates:", ["Strong positive association", "Strong negative association", "No linear association", "Perfect equality"], 1, "Statistics and visualization", "A value near -1 indicates a strong negative linear association."),
            Q("Why standardize features before some ML algorithms?", ["To make scales comparable", "To increase sample size", "To remove labels", "To guarantee accuracy"], 0, "Statistics and visualization", "Scaling prevents large-unit features from dominating distance or gradient calculations."),
        ],
        "Machine learning fundamentals": [
            Q("What is the purpose of a test dataset?", ["Train on it repeatedly", "Estimate performance on unseen data", "Increase features", "Fill null values"], 1, "Machine learning fundamentals", "A held-out test set estimates generalization to unseen examples."),
            Q("Which task predicts a continuous numeric value?", ["Classification", "Regression", "Clustering", "Association"], 1, "Machine learning fundamentals", "Regression predicts continuous quantities."),
            Q("What does overfitting mean?", ["Model performs well on training but poorly on new data", "Model has no features", "Dataset has no rows", "All predictions are identical"], 0, "Machine learning fundamentals", "Overfit models memorize training patterns and generalize poorly."),
            Q("K-Means is primarily used for:", ["Clustering", "Text translation", "Regression", "Database joins"], 0, "Machine learning fundamentals", "K-Means groups observations into K clusters."),
        ],
    },
    "python": {
        "Python fundamentals": [
            Q("Which Python type is mutable?", ["Tuple", "String", "List", "Integer"], 2, "Python fundamentals", "Lists can be modified after creation."),
            Q("Which keyword defines a function?", ["func", "def", "function", "lambda"], 1, "Python fundamentals", "The def keyword defines a named function."),
            Q("Which construct handles exceptions?", ["try/except", "for/while", "if/else", "with/open"], 0, "Python fundamentals", "try/except catches and handles exceptions."),
            Q("What does range(3) generate?", ["1,2,3", "0,1,2", "0,1,2,3", "3 only"], 1, "Python fundamentals", "range(3) generates 0, 1 and 2."),
        ],
        "OOP and programming": [
            Q("Which OOP concept bundles data and methods?", ["Encapsulation", "Iteration", "Compilation", "Indexing"], 0, "OOP and programming", "Encapsulation groups state and behavior behind an interface."),
            Q("What is inheritance?", ["A class deriving behavior from another class", "Deleting an object", "Repeating a loop", "Sorting a list"], 0, "OOP and programming", "Inheritance lets a child class reuse or extend a parent class."),
            Q("Which structure follows LIFO?", ["Queue", "Stack", "Tree", "Graph"], 1, "OOP and programming", "A stack removes the most recently added item first."),
            Q("What does a Python decorator generally do?", ["Wrap or modify a function's behavior", "Delete a class", "Create a database", "Sort a tuple"], 0, "OOP and programming", "Decorators wrap callables to add or alter behavior."),
        ],
        "APIs, testing and Git": [
            Q("Which HTTP method normally retrieves a resource?", ["POST", "GET", "PATCH", "DELETE"], 1, "APIs, testing and Git", "GET requests retrieve representations of resources."),
            Q("What is the purpose of a unit test?", ["Test a small unit of code", "Deploy a server", "Design a logo", "Create a database backup"], 0, "APIs, testing and Git", "Unit tests validate a small function or component in isolation."),
            Q("Which Git command records staged changes?", ["git push", "git commit", "git pull", "git status"], 1, "APIs, testing and Git", "git commit creates a commit from staged changes."),
            Q("What does HTTP status 404 mean?", ["Success", "Unauthorized", "Not found", "Server error"], 2, "APIs, testing and Git", "404 indicates the requested resource was not found."),
        ],
    },
    "software": {
        "Data structures and algorithms": [
            Q("Which data structure follows FIFO?", ["Stack", "Queue", "Tree", "Heap"], 1, "Data structures and algorithms", "A queue removes the oldest item first."),
            Q("Binary search on a sorted array has time complexity:", ["O(n)", "O(log n)", "O(n²)", "O(1) always"], 1, "Data structures and algorithms", "Each comparison halves the remaining search interval."),
            Q("Which traversal visits root, left, right?", ["Inorder", "Preorder", "Postorder", "Level order"], 1, "Data structures and algorithms", "Preorder traversal is root-left-right."),
            Q("Which structure is commonly used for BFS?", ["Queue", "Stack", "Hash only", "Array sort"], 0, "Data structures and algorithms", "BFS explores a frontier in first-in-first-out order."),
        ],
        "Programming and OOP": [
            Q("Which concept allows one interface with different implementations?", ["Polymorphism", "Normalization", "Indexing", "Serialization"], 0, "Programming and OOP", "Polymorphism supports different implementations through a shared interface."),
            Q("What is a constructor used for?", ["Initialize an object", "Delete a database", "Sort a queue", "Compile CSS"], 0, "Programming and OOP", "A constructor initializes a newly created object."),
            Q("Which principle recommends one reason to change per class?", ["Single Responsibility", "Open Redirect", "FIFO", "DRY only"], 0, "Programming and OOP", "Single Responsibility is one of the SOLID principles."),
            Q("What does recursion require to avoid infinite calls?", ["A base case", "A global variable", "A database", "A CSS file"], 0, "Programming and OOP", "A base case stops recursive calls."),
        ],
        "Web, APIs and databases": [
            Q("Which HTTP method is idempotent and commonly replaces a resource?", ["POST", "PUT", "CONNECT", "TRACE"], 1, "Web, APIs and databases", "PUT is defined as idempotent and commonly replaces resource state."),
            Q("What does a foreign key enforce?", ["Referential integrity", "Password strength", "Sorting", "Encryption"], 0, "Web, APIs and databases", "A foreign key links records and enforces referential integrity."),
            Q("Which language primarily styles web pages?", ["HTML", "CSS", "SQL", "Python"], 1, "Web, APIs and databases", "CSS controls presentation and layout."),
            Q("What is an API endpoint?", ["A network-accessible route for a resource or operation", "A CPU register", "A CSS selector", "A database index"], 0, "Web, APIs and databases", "An endpoint identifies where a client can access an API operation or resource."),
        ],
    },
    "business": {
        "Business analysis and requirements": [
            Q("What should an analyst do when a requirement is ambiguous?", ["Clarify it with stakeholders", "Assume silently", "Delete it", "Start coding immediately"], 0, "Business analysis and requirements", "Clarification prevents incorrect scope and rework."),
            Q("A user story commonly follows which format?", ["As a [user], I want [goal], so that [benefit]", "SELECT * FROM", "If/else/then", "Input/output only"], 0, "Business analysis and requirements", "This format captures user, need and value."),
            Q("What does a KPI measure?", ["Progress against an objective", "Only employee attendance", "Source-code length", "Database size"], 0, "Business analysis and requirements", "KPIs track performance against defined objectives."),
            Q("Which diagram maps a business process flow?", ["Flowchart", "Pie chart", "Scatter plot", "Word cloud"], 0, "Business analysis and requirements", "Flowcharts represent steps and decisions in a process."),
        ],
        "Excel, SQL and reporting": [
            Q("Which Excel function counts cells meeting a condition?", ["COUNTIF", "SUM", "LEFT", "CONCAT"], 0, "Excel, SQL and reporting", "COUNTIF counts cells that satisfy a criterion."),
            Q("Which SQL clause groups rows for aggregation?", ["GROUP BY", "ORDER BY", "WHERE", "DISTINCT"], 0, "Excel, SQL and reporting", "GROUP BY creates groups for aggregate calculations."),
            Q("Which chart is useful to compare categories?", ["Bar chart", "Line chart only", "Map only", "Gauge only"], 0, "Excel, SQL and reporting", "Bar charts compare values across categories."),
            Q("What is a dashboard mainly used for?", ["Monitoring key metrics", "Replacing all source data", "Writing application code", "Encrypting files"], 0, "Excel, SQL and reporting", "Dashboards present key metrics for monitoring and decisions."),
        ],
        "Communication and problem solving": [
            Q("A stakeholder disagrees with your analysis. What is the best first step?", ["Review evidence and understand their concern", "Ignore them", "Change numbers without checking", "End the meeting"], 0, "Communication and problem solving", "Evidence-based discussion and clarification help resolve disagreement."),
            Q("What is root-cause analysis intended to find?", ["Underlying cause of a problem", "Only visible symptom", "A presentation theme", "A random solution"], 0, "Communication and problem solving", "Root-cause analysis looks beyond symptoms to underlying causes."),
            Q("Which is the clearest way to present a finding?", ["State insight, evidence and implication", "Show unexplained numbers", "Use unexplained jargon", "Hide assumptions"], 0, "Communication and problem solving", "A clear finding links evidence to business meaning."),
            Q("When several tasks compete, what should guide prioritization?", ["Impact, urgency and effort", "Alphabetical order only", "Personal preference only", "Random choice"], 0, "Communication and problem solving", "Prioritization should consider value, deadlines and resources."),
        ],
    },
}

TOPIC_PRACTICE_LINKS = {
    "Percentages and profit/loss": [("IndiaBIX practice", "https://www.indiabix.com/aptitude/percentage/"), ("GeeksforGeeks aptitude", "https://www.geeksforgeeks.org/quantitative-aptitude-gq/")],
    "Ratio and proportion": [("IndiaBIX ratio practice", "https://www.indiabix.com/aptitude/ratio-and-proportion/"), ("GeeksforGeeks aptitude", "https://www.geeksforgeeks.org/quantitative-aptitude-gq/")],
    "Averages": [("IndiaBIX averages", "https://www.indiabix.com/aptitude/average/"), ("GeeksforGeeks aptitude", "https://www.geeksforgeeks.org/quantitative-aptitude-gq/")],
    "Time, speed and distance": [("IndiaBIX time and distance", "https://www.indiabix.com/aptitude/time-and-distance/"), ("GeeksforGeeks aptitude", "https://www.geeksforgeeks.org/quantitative-aptitude-gq/")],
    "Time and work": [("IndiaBIX time and work", "https://www.indiabix.com/aptitude/time-and-work/"), ("GeeksforGeeks aptitude", "https://www.geeksforgeeks.org/quantitative-aptitude-gq/")],
    "Number and letter series": [("IndiaBIX series", "https://www.indiabix.com/logical-reasoning/number-series/"), ("GeeksforGeeks reasoning", "https://www.geeksforgeeks.org/logical-reasoning/")],
    "Coding and decoding": [("IndiaBIX coding-decoding", "https://www.indiabix.com/logical-reasoning/coding-decoding/"), ("GeeksforGeeks reasoning", "https://www.geeksforgeeks.org/logical-reasoning/")],
    "Logical deduction": [("IndiaBIX logical reasoning", "https://www.indiabix.com/logical-reasoning/logical-deduction/"), ("GeeksforGeeks reasoning", "https://www.geeksforgeeks.org/logical-reasoning/")],
    "Direction and distance": [("IndiaBIX direction sense", "https://www.indiabix.com/logical-reasoning/direction-sense-test/"), ("GeeksforGeeks reasoning", "https://www.geeksforgeeks.org/logical-reasoning/")],
    "Arrangement and classification": [("IndiaBIX logical reasoning", "https://www.indiabix.com/logical-reasoning/"), ("GeeksforGeeks reasoning", "https://www.geeksforgeeks.org/logical-reasoning/")],
    "SQL and databases": [("HackerRank SQL practice", "https://www.hackerrank.com/domains/sql"), ("SQLBolt interactive lessons", "https://sqlbolt.com/"), ("LeetCode Database", "https://leetcode.com/problemset/database/")],
    "Python for data work": [("HackerRank Python", "https://www.hackerrank.com/domains/python"), ("Kaggle Learn Python", "https://www.kaggle.com/learn/python"), ("Python exercises", "https://www.practicepython.org/")],
    "Statistics and visualization": [("Khan Academy statistics", "https://www.khanacademy.org/math/statistics-probability"), ("Kaggle Learn data visualization", "https://www.kaggle.com/learn/data-visualization"), ("StatQuest", "https://statquest.org/")],
    "Machine learning fundamentals": [("Kaggle Learn ML", "https://www.kaggle.com/learn/intro-to-machine-learning"), ("Google ML Crash Course", "https://developers.google.com/machine-learning/crash-course"), ("scikit-learn tutorials", "https://scikit-learn.org/stable/tutorial/index.html")],
    "Python fundamentals": [("HackerRank Python", "https://www.hackerrank.com/domains/python"), ("Python official tutorial", "https://docs.python.org/3/tutorial/")],
    "OOP and programming": [("GeeksforGeeks OOP", "https://www.geeksforgeeks.org/object-oriented-programming-oops-concept-in-java/"), ("HackerRank problem solving", "https://www.hackerrank.com/domains/algorithms")],
    "APIs, testing and Git": [("Postman API learning", "https://learning.postman.com/"), ("GitHub Skills", "https://skills.github.com/"), ("Test Automation University", "https://testautomationu.applitools.com/")],
    "Data structures and algorithms": [("LeetCode", "https://leetcode.com/problemset/"), ("HackerRank algorithms", "https://www.hackerrank.com/domains/algorithms"), ("GeeksforGeeks DSA", "https://www.geeksforgeeks.org/learn-data-structures-and-algorithms-dsa-tutorial/")],
    "Programming and OOP": [("HackerRank problem solving", "https://www.hackerrank.com/domains/algorithms"), ("GeeksforGeeks programming", "https://www.geeksforgeeks.org/" )],
    "Web, APIs and databases": [("MDN Learn Web Development", "https://developer.mozilla.org/en-US/docs/Learn"), ("Postman API learning", "https://learning.postman.com/"), ("SQLBolt", "https://sqlbolt.com/")],
    "Business analysis and requirements": [("IIBA resources", "https://www.iiba.org/"), ("Atlassian business analysis", "https://www.atlassian.com/agile/business-analysis")],
    "Excel, SQL and reporting": [("Microsoft Excel help", "https://support.microsoft.com/excel"), ("HackerRank SQL", "https://www.hackerrank.com/domains/sql"), ("Microsoft Power BI learning", "https://learn.microsoft.com/training/powerplatform/power-bi/")],
    "Communication and problem solving": [("MindTools", "https://www.mindtools.com/"), ("Harvard Business Review", "https://hbr.org/")],
}

# Extra questions extend each topic pool so repeated practice is not limited to a tiny quiz.
APTITUDE_BANK["Percentages and profit/loss"] += [
    Q("A number is increased by 25% and becomes 500. Original number?", ["375", "400", "425", "450"], 1, "Percentages and profit/loss", "Original = 500/1.25 = 400."),
    Q("A shopkeeper gives 10% discount on ₹2,000 and then 5% cashback on discounted price. Discounted price?", ["₹1,700", "₹1,800", "₹1,850", "₹1,900"], 1, "Percentages and profit/loss", "The price after the 10% discount is ₹1,800; cashback is a separate benefit."),
]
APTITUDE_BANK["Ratio and proportion"] += [
    Q("If x:y = 5:8 and x = 25, what is y?", ["32", "35", "40", "45"], 2, "Ratio and proportion", "One unit is 25/5 = 5; y = 8×5 = 40."),
    Q("A mixture has milk and water in ratio 7:3. In 50 litres, how much water is present?", ["10 L", "15 L", "20 L", "35 L"], 1, "Ratio and proportion", "Water = 3/10 × 50 = 15 litres."),
]
APTITUDE_BANK["Averages"] += [
    Q("The average of 6 values is 12. If 18 is added, what is the new average?", ["12", "12.5", "12.86", "13"], 2, "Averages", "Old total 72; new total 90; 90/7 ≈ 12.86."),
    Q("The average of 10, 20, 30, 40 and x is 30. Find x.", ["40", "45", "50", "55"], 2, "Averages", "Required total is 150; known total is 100; x = 50."),
]
APTITUDE_BANK["Time, speed and distance"] += [
    Q("A bus covers 90 km at 30 km/h and another 90 km at 45 km/h. Total travel time?", ["4 hours", "5 hours", "6 hours", "7 hours"], 1, "Time, speed and distance", "First leg takes 3 hours; second takes 2 hours; total 5."),
    Q("Convert 72 km/h into m/s.", ["15", "18", "20", "24"], 2, "Time, speed and distance", "72 × 5/18 = 20 m/s."),
]
APTITUDE_BANK["Time and work"] += [
    Q("A finishes a task in 8 days. B finishes it in 12 days. Together they need:", ["4.8 days", "5 days", "6 days", "10 days"], 0, "Time and work", "Combined rate = 1/8 + 1/12 = 5/24; time = 24/5 = 4.8 days."),
    Q("15 workers complete a job in 8 days. How many workers are needed to finish in 5 days?", ["18", "20", "24", "30"], 2, "Time and work", "Required workers = 15×8/5 = 24."),
]
REASONING_BANK["Number and letter series"] += [
    Q("Find the next number: 1, 4, 9, 16, 25, __", ["30", "32", "36", "49"], 2, "Number and letter series", "Consecutive squares; next is 6² = 36."),
    Q("Find the next number: 81, 27, 9, 3, __", ["0", "1", "2", "6"], 1, "Number and letter series", "Each term is divided by 3."),
]
REASONING_BANK["Coding and decoding"] += [
    Q("If each letter is shifted two places forward, BOOK becomes:", ["DQQM", "CPPL", "DPPM", "CQQN"], 0, "Coding and decoding", "B→D, O→Q, O→Q, K→M."),
    Q("If TABLE is coded as UBCMF, CHAIR is coded as:", ["DIBJS", "DIBIR", "BGZHQ", "DHBJS"], 0, "Coding and decoding", "Each letter moves one place forward."),
]
REASONING_BANK["Logical deduction"] += [
    Q("All roses are flowers. Some flowers fade quickly. Does it follow that some roses fade quickly?", ["Yes, always", "No, not necessarily", "All roses fade", "No flowers are roses"], 1, "Logical deduction", "The flowers that fade may not include any roses."),
    Q("If P is taller than Q and Q is taller than R, who is shortest?", ["P", "Q", "R", "Cannot say"], 2, "Logical deduction", "The order is P > Q > R."),
]
REASONING_BANK["Direction and distance"] += [
    Q("A person faces west and turns 90° clockwise. Which direction now?", ["North", "South", "East", "West"], 0, "Direction and distance", "Clockwise from west points north."),
    Q("Walk 6 km east, then 8 km north. Straight-line distance from start?", ["8 km", "10 km", "12 km", "14 km"], 1, "Direction and distance", "√(6²+8²) = 10 km."),
]
REASONING_BANK["Arrangement and classification"] += [
    Q("Five people stand in a line. A is first and E is last. How many positions are between them?", ["2", "3", "4", "5"], 1, "Arrangement and classification", "Positions B, C and D are between A and E."),
    Q("Choose the odd one out: January, March, May, Tuesday.", ["January", "March", "May", "Tuesday"], 3, "Arrangement and classification", "Tuesday is a weekday; the others are months."),
]
for _role_key, _topics in TECH_BANK.items():
    for _topic, _questions in _topics.items():
        _questions.extend([
            Q(f"In {_topic}, why is it important to validate your result before sharing it?", ["To confirm correctness and assumptions", "To make the report longer", "To avoid documenting work", "To remove all feedback"], 0, _topic, "Validation checks correctness, assumptions and reliability before decisions are made."),
            Q(f"When you encounter an unfamiliar problem in {_topic}, what is the best first step?", ["Break it into smaller parts and inspect requirements", "Guess without checking", "Copy an answer blindly", "Ignore constraints"], 0, _topic, "Breaking down requirements makes the problem testable and easier to solve."),
        ])


def technical_topics_for_role(role):
    r = str(role).casefold()
    if any(x in r for x in ["data analyst", "business intelligence", "financial analyst", "data scientist", "data science"]):
        return TECH_BANK["data"]
    if "python" in r:
        return TECH_BANK["python"]
    if any(x in r for x in ["business", "hr", "marketing", "human resource"]):
        return TECH_BANK["business"]
    return TECH_BANK["software"]


# ---------------- ROLE-BASED ASSESSMENT QUESTION BANK ----------------
APTITUDE_QUESTIONS = [
    {"q":"A product costs ₹800 after a 20% discount. What was its original price?",
     "opts":["₹900","₹960","₹1,000","₹1,200"],"a":2,"skill":"Percentage and discounts"},
    {"q":"A train travels 180 km in 3 hours. What is its average speed?",
     "opts":["45 km/h","50 km/h","60 km/h","75 km/h"],"a":2,"skill":"Speed, time and distance"},
    {"q":"The average of 12, 18, 20 and 30 is:",
     "opts":["18","20","22","24"],"a":1,"skill":"Averages"},
    {"q":"If 5 notebooks cost ₹150, what is the cost of 8 notebooks at the same rate?",
     "opts":["₹200","₹220","₹240","₹250"],"a":2,"skill":"Ratio and proportion"},
]
REASONING_QUESTIONS = [
    {"q":"Find the next number: 3, 6, 12, 24, __",
     "opts":["30","36","42","48"],"a":3,"skill":"Number series"},
    {"q":"If all analysts are graduates and some graduates know Python, which statement must be true?",
     "opts":["All analysts know Python","Some analysts know Python","All analysts are graduates","No graduates are analysts"],"a":2,"skill":"Logical deduction"},
    {"q":"Choose the odd one out:",
     "opts":["Triangle","Square","Circle","Cube"],"a":3,"skill":"Classification"},
    {"q":"If DATA is coded as EBUB (each letter moves one step forward), CODE is:",
     "opts":["DPEF","BNCD","DPDF","EPEF"],"a":0,"skill":"Coding-decoding"},
]
ROLE_TECH_QUESTIONS = {
    "data": [
        {"q":"Which SQL clause filters grouped results after aggregation?","opts":["WHERE","ORDER BY","HAVING","DISTINCT"],"a":2,"skill":"SQL"},
        {"q":"Which Python library is commonly used for tabular data analysis?","opts":["Pandas","Turtle","Pygame","Tkinter"],"a":0,"skill":"Python"},
        {"q":"Which chart is generally suitable for showing a trend over time?","opts":["Pie chart","Line chart","Scatter chart","Treemap"],"a":1,"skill":"Data Visualization"},
        {"q":"What does a LEFT JOIN return?","opts":["Only matching rows","All rows from left table and matching right rows","Only right table rows","Only duplicate rows"],"a":1,"skill":"SQL"},
        {"q":"What is the main purpose of train-test split?","opts":["Increase row count","Evaluate performance on unseen data","Remove all missing values","Encode categories"],"a":1,"skill":"Machine Learning"},
    ],
    "python": [
        {"q":"Which Python data type is mutable?","opts":["Tuple","String","List","Integer"],"a":2,"skill":"Python"},
        {"q":"What does len([2, 4, 6]) return?","opts":["2","3","4","6"],"a":1,"skill":"Python"},
        {"q":"Which keyword defines a function in Python?","opts":["function","def","fun","define"],"a":1,"skill":"Python"},
        {"q":"Which structure stores key-value pairs?","opts":["List","Tuple","Dictionary","Set"],"a":2,"skill":"Python"},
        {"q":"Which statement handles an exception?","opts":["if/else","for/in","try/except","def/return"],"a":2,"skill":"Python"},
    ],
    "software": [
        {"q":"Which data structure follows FIFO order?","opts":["Stack","Queue","Tree","Graph"],"a":1,"skill":"Data Structures"},
        {"q":"What does OOP stand for?","opts":["Object-Oriented Programming","Open Operating Process","Order of Operations","Object Output Program"],"a":0,"skill":"OOP"},
        {"q":"Which HTTP method is commonly used to retrieve data?","opts":["POST","PUT","GET","DELETE"],"a":2,"skill":"Web Development"},
        {"q":"Which SQL command retrieves records?","opts":["FETCH","SELECT","INSERT","ALTER"],"a":1,"skill":"SQL"},
        {"q":"What is the purpose of version control?","opts":["Design UI","Track code changes","Run database queries","Compress images"],"a":1,"skill":"Git"},
    ],
    "business": [
        {"q":"What is the main purpose of a KPI?","opts":["Measure performance","Store passwords","Write code","Compress data"],"a":0,"skill":"Business Analysis"},
        {"q":"Which SQL clause sorts query results?","opts":["GROUP BY","ORDER BY","HAVING","WHERE"],"a":1,"skill":"SQL"},
        {"q":"A stakeholder requirement should first be:","opts":["Ignored","Clarified and documented","Coded immediately","Deleted"],"a":1,"skill":"Requirements Analysis"},
        {"q":"Which visual best compares values across categories?","opts":["Bar chart","Map only","Gauge only","Text paragraph"],"a":0,"skill":"Data Visualization"},
        {"q":"What does SWOT stand for?","opts":["Strengths, Weaknesses, Opportunities, Threats","Systems, Work, Output, Tasks","Sales, Workflow, Operations, Targets","Skills, Work, Objectives, Training"],"a":0,"skill":"Business Analysis"},
    ],
    "general": [
        {"q":"What is the purpose of a database primary key?","opts":["Allow duplicate rows","Uniquely identify a record","Sort all columns","Encrypt a table"],"a":1,"skill":"Database Fundamentals"},
        {"q":"Which is an example of a cloud platform?","opts":["AWS","MS Word","Notepad","Paint"],"a":0,"skill":"Cloud Fundamentals"},
        {"q":"What does API commonly allow?","opts":["Applications to communicate","Only image editing","Hardware cleaning","File printing only"],"a":0,"skill":"Technical Fundamentals"},
        {"q":"Which practice helps protect user accounts?","opts":["Reuse one password","Share passwords","Use multi-factor authentication","Disable updates"],"a":2,"skill":"Cybersecurity"},
        {"q":"What is the purpose of testing software?","opts":["Find defects and verify behavior","Increase file size","Remove documentation","Avoid user feedback"],"a":0,"skill":"Software Testing"},
    ]
}

def technical_bank(role):
    r = str(role).lower()
    if any(x in r for x in ["data analyst", "business intelligence", "financial analyst", "data science"]):
        return ROLE_TECH_QUESTIONS["data"]
    if "python" in r:
        return ROLE_TECH_QUESTIONS["python"]
    if any(x in r for x in ["software", "developer", "ui/ux", "cybersecurity", "cloud"]):
        return ROLE_TECH_QUESTIONS["software"] if not any(x in r for x in ["cloud", "cybersecurity"]) else ROLE_TECH_QUESTIONS["general"]
    if any(x in r for x in ["business", "hr", "marketing"]):
        return ROLE_TECH_QUESTIONS["business"]
    return ROLE_TECH_QUESTIONS["general"]

def latest_role_assessment(student_id):
    rows = get_assessments(student_id)
    for row in rows:
        try:
            details = json.loads(row.get("predicted_label", "{}"))
            if details.get("assessment_type") == "role_assessment":
                return details
        except Exception:
            continue
    return None

with st.sidebar:
    st.markdown("# 🎓 SmartHire")
    st.caption("Know your skills. Discover your potential.")
    page = st.radio("NAVIGATION", [
        "Dashboard", "My Profile",
        "Employability Assessment", "Skill Gap Analysis",
        "Career Path Finder", "Learning Resources",
        "My Action Plan", "Progress Tracker"
    ])
    st.divider()
    st.caption("Python • Streamlit • SQLite • Scikit-learn")
    with st.expander("Load an existing profile"):
        login_email = st.text_input("Saved profile email", key="login_email")
        if st.button("Load profile", key="load_profile"):
            found = get_profile_by_email(login_email.strip())
            if found:
                st.session_state["student_email"] = login_email.strip()
                st.success("Profile loaded.")
                st.rerun()
            else:
                st.error("No saved profile found for that email.")
    pside = profile_now()
    if pside:
        st.success(f"Signed in as {pside.get('display_name','Student')}")

if page == "Dashboard":
    hero("Welcome to SmartHire 🎓", "Your student employability and career-preparation workspace.")
    students, assessments, tasks, completed = get_dashboard_stats()
    a, b, c, d = st.columns(4)
    a.metric("👥 Registered Students", students)
    b.metric("📝 Saved Assessments", assessments)
    c.metric("📚 Learning Tasks", tasks)
    d.metric("✅ Tasks Completed", completed)
    p = profile_now()
    if p:
        st.subheader(f"Welcome back, {p.get('display_name','Student')}!")
        st.write(f"**Career interest:** {p.get('career_interest') or 'Not specified'}  |  **Degree:** {p.get('degree') or 'Not specified'}")
        tasks_df = pd.DataFrame(get_learning_tasks(p["student_id"]))
        if not tasks_df.empty:
            st.subheader("Your current learning tasks")
            st.dataframe(tasks_df[["skill","task_title","status","due_date"]], use_container_width=True, hide_index=True)
    else:
        st.info("👉 Start by saving your details in **My Profile**.")
    st.subheader("Your journey")
    steps = [("👤", "1. Build profile", "Save your details and rate your skills."),
             ("🎯", "2. Find skill gaps", "Compare your skills with a career role."),
             ("📚", "3. Plan learning", "Create tasks from your gaps."),
             ("📈", "4. Track progress", "Update tasks and watch yourself improve.")]
    st.markdown('<div class="cards">' + "".join(
        f'<div class="card"><div class="icon">{i}</div><b>{t}</b><span>{s}</span></div>'
        for i, t, s in steps) + '</div>', unsafe_allow_html=True)
    st.caption("Any readiness score shown in SmartHire is a transparent profile-based indicator, not a guarantee of employment.")

elif page == "My Profile":
    hero("👤 My Profile", "Tell us your goal and rate your current skills.")
    st.write("Choose your target career first. SmartHire will show only the skills relevant to that role and let you rate your current level.")
    saved_profile = profile_now()
    career_df = dataset("career_skills_dataset")
    roles = sorted(career_df["career_role"].dropna().astype(str).unique().tolist()) if not career_df.empty and "career_role" in career_df else []
    fallback_roles = ["Junior Data Analyst", "Business Intelligence Analyst", "Data Science Intern", "Python Developer", "Software Developer", "Business Analyst", "Digital Marketing Executive", "HR Executive", "Financial Analyst", "Cloud Support Associate", "Cybersecurity Analyst", "UI/UX Designer"]
    roles = roles or fallback_roles
    old_role = (saved_profile or {}).get("career_interest") or "Junior Data Analyst"
    default_role_index = next((i for i, r in enumerate(roles) if r.casefold() == old_role.casefold()), 0)
    role = st.selectbox("1. Choose your target career role", roles, index=default_role_index, key="profile_target_role")
    role_skills = role_skill_list(role, career_df)
    previous_levels = {x["skill"].casefold(): int(x["current_level"]) for x in get_skill_progress(saved_profile["student_id"])} if saved_profile else {}
    with st.form("profile_form"):
        name = st.text_input("Full Name *", value=(saved_profile or {}).get("display_name", ""))
        email = st.text_input("Email address *", value=(saved_profile or {}).get("email", st.session_state.get("student_email", "")))
        x, y, z = st.columns(3)
        degree = x.selectbox("Degree", ["B.Tech", "B.Sc", "BCA", "MCA", "B.Com", "BA", "Other"], index=(["B.Tech", "B.Sc", "BCA", "MCA", "B.Com", "BA", "Other"].index((saved_profile or {}).get("degree")) if (saved_profile or {}).get("degree") in ["B.Tech", "B.Sc", "BCA", "MCA", "B.Com", "BA", "Other"] else 0))
        year = y.number_input("Graduation Year", 2000, 2100, int((saved_profile or {}).get("graduation_year") or 2026))
        cgpa = z.number_input("CGPA", 0.0, 10.0, float((saved_profile or {}).get("cgpa") or 0.0), step=0.1)
        st.markdown(f"**2. Rate your current skills for {role}**")
        st.caption("1 = Beginner · 2 = Basic · 3 = Intermediate · 4 = Strong · 5 = Advanced")
        skill_levels = {}
        columns = st.columns(2)
        for idx, skill_name in enumerate(role_skills):
            default_level = previous_levels.get(skill_name.casefold(), 1)
            skill_levels[skill_name] = columns[idx % 2].slider(skill_name, 1, 5, default_level, key="profile_skill_" + re.sub(r"[^a-zA-Z0-9]", "_", skill_name))
        x, y = st.columns(2)
        projects = x.number_input("Completed Projects", 0, 100, int((saved_profile or {}).get("projects_completed") or 0))
        internships = y.number_input("Internship Count", 0, 50, int((saved_profile or {}).get("internship_count") or 0))
        language_options = ["English", "Hindi", "Telugu"]
        old_lang = (saved_profile or {}).get("learning_language") or "English"
        language = st.selectbox("Preferred Learning Language", language_options, index=language_options.index(old_lang) if old_lang in language_options else 0)
        submitted = st.form_submit_button("💾 Save Profile", type="primary")
    if submitted:
        if not name.strip() or not email.strip():
            st.error("Please enter both your name and email. Email is used to load your saved profile.")
        else:
            legacy = {k.casefold(): v for k, v in skill_levels.items()}
            sid = save_profile({"display_name": name, "email": email, "degree": degree,
                "graduation_year": int(year), "cgpa": cgpa,
                "python_level": legacy.get("python", 0), "sql_level": legacy.get("sql", 0), "excel_level": legacy.get("excel", 0),
                "projects_completed": int(projects), "internship_count": int(internships),
                "career_interest": role, "learning_language": language})
            for skill_name, level in skill_levels.items():
                save_skill_progress(sid, skill_name, level)
            st.session_state["student_email"] = email.strip()
            st.success("Profile and role-specific skill levels saved successfully.")
            st.rerun()
    p = profile_now()
    if p:
        st.divider()
        st.subheader("Saved profile")
        st.write(f"**{p.get('display_name')}** · {p.get('degree')} · Target role: **{p.get('career_interest') or 'Not selected'}**")
        saved = get_skill_progress(p["student_id"])
        if saved:
            st.dataframe(pd.DataFrame(saved)[["skill", "current_level", "updated_at"]], use_container_width=True, hide_index=True)

elif page == "Employability Assessment":
    hero("📝 Employability Practice & Diagnostic Centre", "Practise aptitude, reasoning and technical questions with explanations.")
    p = require_profile()
    if p:
        career = dataset("career_skills_dataset")
        available_roles = sorted(career["career_role"].dropna().astype(str).unique()) if not career.empty and "career_role" in career else []
        preferred = (p.get("career_interest") or "").strip()
        if available_roles:
            default = next((i for i, r in enumerate(available_roles) if preferred.casefold() in r.casefold() or r.casefold() in preferred.casefold()), 0)
            role = st.selectbox("Target career role", available_roles, index=default, key="assessment_role")
        else:
            role = st.text_input("Target career role", value=preferred or "Data Analyst")

        technical_topics = technical_topics_for_role(role)
        test_mode = st.radio("Choose your practice", ["Full mock assessment", "Topic-wise practice test"], horizontal=True)
        if test_mode == "Full mock assessment":
            selected_section = "All sections"
            selected_topic = "All topics"
            question_groups = [("Aptitude", topic, qs) for topic, qs in APTITUDE_BANK.items()]
            question_groups += [("Reasoning", topic, qs) for topic, qs in REASONING_BANK.items()]
            question_groups += [("Technical", topic, qs) for topic, qs in technical_topics.items()]
        else:
            selected_section = st.selectbox("Select assessment area", ["Aptitude", "Logical Reasoning", "Technical – role based"])
            if selected_section == "Aptitude":
                bank = APTITUDE_BANK
                section_name = "Aptitude"
            elif selected_section == "Logical Reasoning":
                bank = REASONING_BANK
                section_name = "Reasoning"
            else:
                bank = technical_topics
                section_name = "Technical"
            selected_topic = st.selectbox("Select topic", list(bank.keys()))
            question_groups = [(section_name, selected_topic, bank[selected_topic])]

        total_available = sum(len(qs) for _, _, qs in question_groups)
        st.info(f"This practice contains **{total_available} questions**. Full mock mode covers aptitude, logical reasoning and {role}-specific technical topics. Topic mode focuses on one topic at a time.")
        with st.expander("Practice links for every topic", expanded=True):
            for section_name, topic, _ in question_groups:
                links = TOPIC_PRACTICE_LINKS.get(topic, [("Search practice questions", "https://www.google.com/search?q=" + quote_plus(topic + " practice questions"))])
                st.markdown(f"**{section_name} · {topic}**")
                st.markdown(" · ".join(f"[{label}]({url})" for label, url in links))

        with st.form("expanded_career_assessment_form"):
            st.caption("Choose one answer for every question. Submit to receive your score, topic-wise diagnosis and a complete answer sheet with explanations.")
            submitted_answers = []
            for group_index, (section_name, topic, questions) in enumerate(question_groups):
                st.markdown(f"### {section_name} — {topic}")
                for question_index, question in enumerate(questions):
                    answer = st.radio(
                        f"{section_name[0]}{group_index+1}.{question_index+1}. {question['q']}",
                        question["opts"], index=None,
                        key=f"exam_{section_name}_{topic}_{group_index}_{question_index}"
                    )
                    submitted_answers.append((section_name, topic, question, answer))
                st.divider()
            submit_test = st.form_submit_button("Submit test and generate answer sheet", type="primary")

        if submit_test:
            unanswered = sum(1 for _, _, _, answer in submitted_answers if answer is None)
            if unanswered:
                st.warning(f"You left {unanswered} question(s) unanswered. Submit again after answering all questions, or select an option for each.")
            else:
                section_results = {}
                topic_results = {}
                answer_sheet = []
                correct_total = 0
                for section_name, topic, question, answer in submitted_answers:
                    is_correct = answer == question["opts"][question["a"]]
                    correct_total += int(is_correct)
                    section_results.setdefault(section_name, {"correct": 0, "total": 0, "skills_to_review": []})
                    section_results[section_name]["total"] += 1
                    section_results[section_name]["correct"] += int(is_correct)
                    topic_results.setdefault(topic, {"correct": 0, "total": 0})
                    topic_results[topic]["total"] += 1
                    topic_results[topic]["correct"] += int(is_correct)
                    if not is_correct:
                        section_results[section_name]["skills_to_review"].append(topic)
                    answer_sheet.append({"section": section_name, "topic": topic, "question": question["q"],
                        "your_answer": answer, "correct_answer": question["opts"][question["a"]],
                        "is_correct": is_correct, "explanation": question.get("explanation", "Review the concept and try a similar question.")})
                for name, values in section_results.items():
                    values["score"] = round(100 * values["correct"] / values["total"]) if values["total"] else 0
                    values["skills_to_review"] = list(dict.fromkeys(values["skills_to_review"]))
                for name, values in topic_results.items():
                    values["score"] = round(100 * values["correct"] / values["total"]) if values["total"] else 0
                overall = round(100 * correct_total / len(submitted_answers)) if submitted_answers else 0
                weak_topics = [name for name, values in topic_results.items() if values["score"] < 70]
                weak_sections = [name for name, values in section_results.items() if values["score"] < 70]
                details = {"assessment_type": "role_assessment", "role": role, "mode": test_mode,
                    "sections": section_results, "topics": topic_results, "answer_sheet": answer_sheet,
                    "overall": overall, "weak_sections": weak_sections, "weak_topics": weak_topics,
                    "total_correct": correct_total, "total_questions": len(submitted_answers)}
                save_assessment(p["student_id"], role, "Expanded role-based employability diagnostic", json.dumps(details))
                st.session_state["last_assessment_result"] = details
                st.success("Test submitted. Your answer sheet and topic-wise diagnostic are ready below.")
                st.rerun()

        result = latest_role_assessment(p["student_id"])
        if result:
            st.divider()
            st.subheader(f"Latest result — {result.get('role', '')}")
            a, b, c = st.columns(3)
            a.metric("Overall score", f"{result.get('overall', 0)}%")
            b.metric("Correct answers", f"{result.get('total_correct', 0)}/{result.get('total_questions', 0)}")
            c.metric("Practice mode", result.get("mode", "Previous test"))
            for section_name, values in result.get("sections", {}).items():
                st.write(f"**{section_name}: {values.get('score', 0)}%** — {values.get('correct', 0)}/{values.get('total', 0)} correct")
                st.progress(values.get("score", 0) / 100)
            if result.get("topics"):
                st.subheader("Topic-wise performance")
                topic_frame = pd.DataFrame([{"Topic": name, "Score": f"{v.get('score', 0)}%", "Correct": f"{v.get('correct', 0)}/{v.get('total', 0)}", "Status": "Needs practice" if v.get("score", 0) < 70 else "On track"} for name, v in result["topics"].items()])
                st.dataframe(topic_frame, use_container_width=True, hide_index=True)
            if result.get("weak_topics"):
                st.warning("Priority topics to improve: " + ", ".join(result["weak_topics"]))
            if result.get("answer_sheet"):
                answer_df = pd.DataFrame(result["answer_sheet"])
                st.download_button(
                    "⬇️ Download answer sheet (CSV)",
                    data=answer_df.to_csv(index=False).encode("utf-8-sig"),
                    file_name="SmartHire_Assessment_Answer_Sheet.csv",
                    mime="text/csv"
                )
                with st.expander("📄 View complete answer sheet with explanations", expanded=True):
                    for i, item in enumerate(result["answer_sheet"], 1):
                        status = "✅ Correct" if item["is_correct"] else "❌ Review this answer"
                        st.markdown(f"**Q{i}. {item['question']}**  \n{status}")
                        st.write(f"Your answer: {item['your_answer']}")
                        st.write(f"Correct answer: **{item['correct_answer']}**")
                        st.caption(item["explanation"])
                        st.divider()
            st.caption("This is a practice-based diagnostic, not a hiring decision or guarantee of employment. Use it to identify learning priorities and prepare for real recruitment tests.")

elif page == "Skill Gap Analysis":
    hero("🎯 Skill Gap Analysis", "See what your target role needs and where to improve.")
    p=require_profile()
    career=dataset("career_skills_dataset")
    if p and not career.empty:
        roles=sorted(career["career_role"].dropna().astype(str).unique())
        assessment_result=latest_role_assessment(p["student_id"])
        preferred=(assessment_result or {}).get("role") or p.get("career_interest") or ""
        default=next((i for i,r in enumerate(roles) if preferred.lower() in r.lower() or r.lower() in preferred.lower()),0)
        role=st.selectbox("Target career role (from your latest assessment)",roles,index=default)
        if assessment_result:
            st.caption(f"Assessment score for {assessment_result.get('role')}: {assessment_result.get('overall')}%")
            if assessment_result.get("weak_sections"):
                st.info("Assessment areas to improve: "+", ".join(assessment_result["weak_sections"]))
            review_topics=[]
            for section in assessment_result.get("sections",{}).values():
                review_topics.extend(section.get("skills_to_review",[]))
            if review_topics:
                st.caption("Topics missed in your test: "+", ".join(dict.fromkeys(review_topics)))
        req=career[career["career_role"].astype(str)==role].copy()
        current={"Python":int(p.get("python_level") or 0),"SQL":int(p.get("sql_level") or 0),"Excel":int(p.get("excel_level") or 0)}
        saved={x["skill"].lower():int(x["current_level"]) for x in get_skill_progress(p["student_id"])}
        rows=[]
        for _,r in req.iterrows():
            sk=str(r["required_skill"]); have=saved.get(sk.lower(),current.get(sk,0))
            need=skill_num(r.get("required_skill_level"))
            rows.append({"Skill":sk,"Your level (1-5)":have,"Required level (1-5)":need,
                         "Gap":max(need-have,0),"Importance":r.get("importance",""),"Learning evidence":r.get("example_learning_evidence","")})
        result=pd.DataFrame(rows).drop_duplicates(subset=["Skill"])
        st.subheader(f"Skill gaps for {role}")
        st.dataframe(result,use_container_width=True,hide_index=True)
        gaps=result[result["Gap"]>0]
        if gaps.empty: st.success("Your recorded skill levels meet the listed requirements.")
        else: st.warning(f"{len(gaps)} skill(s) need improvement.")
        st.subheader("Update your skill levels")
        with st.form("skill_update"):
            sk=st.selectbox("Skill",sorted(result["Skill"].tolist()))
            lvl=st.slider("Current level",1,5,3)
            save=st.form_submit_button("Save skill level")
        if save:
            save_skill_progress(p["student_id"],sk,lvl); st.success("Skill level saved."); st.rerun()
    elif p: st.warning("The Career Skills dataset is not available in the database. Please restore the original project database.")

elif page == "Career Path Finder":
    hero("🧭 Career Path Finder", "Discover the roles that best match your skills.")
    p=require_profile(); career=dataset("career_skills_dataset")
    if p and not career.empty:
        saved={x["skill"].lower():int(x["current_level"]) for x in get_skill_progress(p["student_id"])}
        current={"python":int(p.get("python_level") or 0),"sql":int(p.get("sql_level") or 0),
                 "excel":int(p.get("excel_level") or 0),**saved}
        ranked=[]
        for role, group in career.groupby("career_role"):
            comparisons=[]
            for _, row in group.iterrows():
                skill=str(row["required_skill"]).strip().lower()
                have=current.get(skill,0)
                need=skill_num(row["required_skill_level"])
                comparisons.append(min(have/need,1.0) if need else 0)
            match=round(100*sum(comparisons)/len(comparisons)) if comparisons else 0
            ranked.append({"Career Role":role,"Profile Skill Match":match,"Skills Listed":len(group)})
        ranking=pd.DataFrame(ranked).sort_values("Profile Skill Match",ascending=False)
        assessment_result=latest_role_assessment(p["student_id"])
        if assessment_result:
            assessed_role=assessment_result.get("role")
            st.info(f"Your assessment target role is **{assessed_role}**. The ranking below compares it with other roles using your saved skill levels.")
        st.write("Roles are ranked by comparing your saved skill levels with the Career Skills dataset. This is a transparent matching score, not an ML cluster prediction.")
        st.subheader("Career roles that match your profile")
        st.dataframe(ranking,use_container_width=True,hide_index=True)
        selected=st.selectbox("Explore a career role",ranking["Career Role"].tolist())
        req=career[career["career_role"].astype(str)==selected]
        st.subheader(selected)
        st.dataframe(req[["required_skill","required_skill_level","skill_category","importance","example_learning_evidence"]],use_container_width=True,hide_index=True)
        if st.button("Set this as my career interest"):
            save_profile({"display_name":p["display_name"],"email":p["email"],"degree":p.get("degree"),
                "graduation_year":p.get("graduation_year"),"cgpa":p.get("cgpa"),
                "python_level":p.get("python_level"),"sql_level":p.get("sql_level"),"excel_level":p.get("excel_level"),
                "projects_completed":p.get("projects_completed",0),"internship_count":p.get("internship_count",0),
                "career_interest":selected,"learning_language":p.get("learning_language","English")})
            st.success("Career interest updated in your profile.")
    elif p: st.warning("The Career Skills dataset is not available in the database. Please restore the original project database.")

elif page == "Learning Resources":
    hero("🎓 Personalized Learning Resources", "Videos and websites matched to your role, skill and language.")
    p = require_profile()
    if p:
        career = dataset("career_skills_dataset")
        roles = sorted(career["career_role"].dropna().astype(str).unique().tolist()) if not career.empty and "career_role" in career else [p.get("career_interest") or "Data Analyst"]
        assessment_result = latest_role_assessment(p["student_id"])
        preferred_role = (assessment_result or {}).get("role") or p.get("career_interest") or roles[0]
        role_index = next((i for i, r in enumerate(roles) if r.casefold() == str(preferred_role).casefold()), 0)
        st.markdown("Select a career role, then a technical skill, and finally your preferred language. SmartHire will show matching videos and learning websites.")
        selected_role = st.selectbox("1. Select career role", roles, index=role_index)
        role_skills = role_skill_list(selected_role, career)
        skill = st.selectbox("2. Select technical skill", role_skills)
        languages = ["English", "Hindi", "Telugu"]
        old_lang = p.get("learning_language") or "English"
        language = st.selectbox("3. Preferred learning language", languages, index=languages.index(old_lang) if old_lang in languages else 0)
        st.divider()
        st.subheader(f"Learning plan: {skill} · {selected_role}")
        youtube_url = "https://www.youtube.com/results?search_query=" + quote_plus(f"{skill} {selected_role} tutorial {language}")
        st.markdown(f"**YouTube lessons ({language})**")
        st.markdown(f"[▶ Search {skill} tutorials in {language} on YouTube]({youtube_url})")
        st.markdown("**Recommended learning websites**")
        for label, url in learning_site_links(skill, selected_role):
            st.markdown(f"- [{label}]({url})")
        st.caption("Links open learning platforms or targeted search results. Check course language, level and current availability before starting.")
        if st.button("Add this skill to My Action Plan", type="primary"):
            add_learning_task(p["student_id"], skill, f"Study {skill} for {selected_role} using the recommended learning resources", youtube_url, None)
            st.success(f"{skill} added to your Action Plan.")
            st.rerun()

elif page == "My Action Plan":
    hero("📚 My Action Plan", "Turn your skill gaps into clear next steps.")
    p=require_profile()
    if p:
        st.write("Your learning plan is based on your saved profile, assessment results and role requirements.")
        career=dataset("career_skills_dataset")
        assessment_result=latest_role_assessment(p["student_id"])
        if assessment_result:
            st.subheader(f"Recommended next steps for {assessment_result.get('role')}")
            st.metric("Latest assessment score",f"{assessment_result.get('overall',0)}%")
            if assessment_result.get("weak_sections"):
                st.write("Focus areas from your test: "+", ".join(assessment_result["weak_sections"]))
            role_rows=career[career["career_role"].astype(str)==assessment_result.get("role")] if not career.empty and "career_role" in career else pd.DataFrame()
            current={"python":int(p.get("python_level") or 0),"sql":int(p.get("sql_level") or 0),"excel":int(p.get("excel_level") or 0)}
            saved_levels={x["skill"].lower():int(x["current_level"]) for x in get_skill_progress(p["student_id"])}
            recs=[]
            for _,rr in role_rows.iterrows():
                skill_name=str(rr.get("required_skill","")).strip()
                have=saved_levels.get(skill_name.lower(),current.get(skill_name.lower(),0))
                need=skill_num(rr.get("required_skill_level"))
                if need>have:
                    recs.append((skill_name,rr.get("example_learning_evidence","Practice this skill"),rr.get("required_skill_level","Intermediate")))
            missed_topics=[]
            for section in assessment_result.get("sections",{}).values():
                missed_topics.extend(section.get("skills_to_review",[]))
            already={x[0].lower() for x in recs}
            for missed in dict.fromkeys(missed_topics):
                if missed.lower() not in already:
                    recs.insert(0,(missed,"Review the questions you missed and practise similar problems","Practice"))
                    already.add(missed.lower())
            if recs:
                st.write("Suggested skills to work on first (from assessment and role requirements):")
                for skname,evidence,level in recs[:6]:
                    st.markdown(f"- **{skname}** ({level}): {evidence}")
                    if st.button(f"Add {skname} to my plan",key="auto_"+re.sub(r'\W+','_',skname)):
                        add_learning_task(p["student_id"],skname,str(evidence),None,None)
                        st.success(f"{skname} added to your plan.")
                        st.rerun()
            else:
                st.success("Your saved skill levels meet the role requirements listed in the Career Skills dataset.")
        else:
            st.info("Take the Employability Assessment first to receive recommendations linked to your test results.")
        with st.form("task_form"):
            skill=st.text_input("Skill to learn",placeholder="e.g. Power BI")
            task=st.text_input("Learning task",placeholder="e.g. Complete beginner dashboard tutorial")
            due=st.date_input("Target date")
            submitted=st.form_submit_button("Add task")
        if submitted:
            if skill.strip() and task.strip():
                add_learning_task(p["student_id"],skill.strip(),task.strip(),None,str(due))
                st.success("Task added to your action plan."); st.rerun()
            else: st.error("Enter both a skill and a task.")
        lang={"English":"English","Hindi":"Hindi","Telugu":"Telugu"}.get(p.get("learning_language"),"English")
        st.subheader(f"Learning resources ({lang})")
        for sk in ["Python","SQL","Excel","Power BI","Communication Skills","Resume Preparation"]:
            url="https://www.youtube.com/results?search_query="+quote_plus(f"{sk} tutorial {lang}")
            st.markdown(f"- [{sk} — YouTube {lang} resources]({url})")
        tasks=get_learning_tasks(p["student_id"])
        if tasks:
            st.subheader("Your saved tasks")
            st.dataframe(pd.DataFrame(tasks),use_container_width=True,hide_index=True)

elif page == "Progress Tracker":
    hero("📈 Progress Tracker", "Watch your learning move forward, one task at a time.")
    p=require_profile()
    if p:
        tasks=get_learning_tasks(p["student_id"])
        if tasks:
            df=pd.DataFrame(tasks)
            total=len(df); done=int((df["status"]=="Completed").sum()); active=int((df["status"]=="In progress").sum())
            a,b,c=st.columns(3); a.metric("Total tasks",total); b.metric("Completed",done); c.metric("In progress",active)
            st.progress(done/total if total else 0)
            st.dataframe(df[["task_id","skill","task_title","due_date","status"]],use_container_width=True,hide_index=True)
            st.subheader("Update task status")
            choices={f"#{r.task_id} — {r.task_title}":int(r.task_id) for r in df.itertuples()}
            selected=st.selectbox("Select task",list(choices))
            status=st.selectbox("New status",["Not started","In progress","Completed"])
            if st.button("Update progress"):
                update_task_status(choices[selected],status); st.success("Progress updated."); st.rerun()
        else: st.info("No learning tasks yet. Add your first task in My Action Plan.")
        skills=get_skill_progress(p["student_id"])
        if skills:
            st.subheader("Saved skill levels")
            st.dataframe(pd.DataFrame(skills)[["skill","current_level","updated_at"]],use_container_width=True,hide_index=True)

st.divider()
st.markdown("<div style='text-align:center;color:#64748b;padding:18px;margin-top:20px;border-top:1px solid #e0e7ff'><b>SmartHire</b> • Python • Streamlit • SQLite</div>",unsafe_allow_html=True)

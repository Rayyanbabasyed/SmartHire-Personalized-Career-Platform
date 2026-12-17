
# 🚀 SmartHire – Personalized Career Development Platform

<p align="center">
  <a href="https://smarthire-personalized-career-platform-co3azbrbnmehhevqy8mzw6.streamlit.app/">
    <strong>🚀 OPEN LIVE APPLICATION</strong>
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" />
</p>

**SmartHire** is a personalized career development and employability preparation platform designed to help students and graduates understand their skills, identify career gaps, prepare for job opportunities, and track their learning progress.

---

## 🔗 Quick Navigation

| Resource | Link |
|---|---|
| 🚀 Live Application | [Open SmartHire](https://smarthire-personalized-career-platform-co3azbrbnmehhevqy8mzw6.streamlit.app/) |
| 💻 Source Code | [GitHub Repository](https://github.com/Rayyanbabasyed/SmartHire-Personalized-Career-Platform) |
| 📸 Application Screenshots | [View Screenshots](screenshots/) |
| 📖 Documentation | [Project README](README.md) |

---

## 🎯 Problem Statement

Students and recent graduates often face difficulties identifying their skill gaps, evaluating their employability, and selecting suitable career paths.

Many students lack access to a centralized platform that combines career assessment, skill gap identification, personalized learning resources, and progress tracking.

Without proper career guidance and structured preparation, students may struggle to understand industry requirements and identify the skills they need to improve.

SmartHire addresses these challenges through an integrated career development platform.

## 💡 Proposed Solution

SmartHire provides an integrated career development platform that helps students and graduates prepare for employment through:

- **Student Profile Management:** Maintain personal and career-related information.
- **Employability Assessment:** Practice aptitude, logical reasoning, and role-specific technical questions.
- **Skill Gap Analysis:** Identify skills that require improvement.
- **Career Path Finder:** Explore career roles and their required skills.
- **Personalized Learning Resources:** Access relevant learning materials in English, Hindi, and Telugu.
- **Progress Tracking:** Maintain learning tasks and monitor preparation progress.
- **My Action Plan:** Organize career preparation activities and learning priorities.

---

## 🎯 Project Objectives

- Assess students' career readiness and employability skills.
- Help graduates explore suitable career roles.
- Identify technical skill gaps.
- Provide personalized learning recommendations.
- Support aptitude, logical reasoning, and technical interview preparation.
- Track learning activities and preparation progress.

---

## ✨ Key Features

### 1. Student Profile Management

- Create and save student profiles.
- Select a preferred career role.
- Record individual technical skill levels.
- Maintain profile information using SQLite.

### 2. Employability Assessment

- Career readiness assessment.
- Aptitude practice.
- Logical reasoning questions.
- Role-specific technical practice.
- Assessment results and weak-topic identification.

### 3. Skill Gap Analysis

- Compare existing skills with career requirements.
- Identify skills that need improvement.
- Explore role-specific skill expectations.

### 4. Career Path Finder

- Explore career opportunities based on selected roles.
- Understand required technical skills.
- Identify areas for professional development.

### 5. Personalized Learning Resources

- Role-based learning recommendations.
- Technical skill-based resources.
- English, Hindi, and Telugu learning options.
- External learning platforms and YouTube resources.

### 6. Progress Tracker

- Save learning tasks.
- Update task completion status.
- Monitor preparation progress.

### 7. My Action Plan

- Organize career preparation activities.
- Identify learning priorities.
- Follow structured preparation tasks.

---

## 📸 Application Screenshots

### 1. Dashboard

![SmartHire Dashboard](screenshots/dashboard.png)

### 2. Student Profile

![Student Profile](screenshots/profile.png)

### 3. Employability Assessment

![Employability Assessment](screenshots/assessment.png)

### 4. Skill Gap Analysis

![Skill Gap Analysis](screenshots/Skill%20Gap%20Analysis.png)

### 5. Career Path Finder

![Career Path Finder](screenshots/career-path.png%20%282%29.png)

### 6. Personalized Learning Resources

![Personalized Learning Resources](screenshots/Personalized%20Learning%20Resources.png)

### 7. Progress Tracker

![Progress Tracker](screenshots/Screenshot%202026-12-17%20180302.png)

### 8. My Action Plan

![My Action Plan](screenshots/Action%20plan.png)

---

## 📊 Machine Learning Projects

The project includes four separate Jupyter Notebook analyses.

| Module | Dataset | Analysis |
|---|---|---|
| Placement Analysis | Placement Dataset | Academic performance and placement analysis |
| Graduate Analysis | Graduate Dataset | Graduate employability and career competitiveness |
| Indian Graduate Analysis | Indian Graduate Dataset | Skills, internships, employment status and graduate outcomes |
| Career Skills Analysis | Career Skills Dataset | Required skills, career roles and skill categories |

### Machine Learning Techniques

- Logistic Regression
- Decision Tree
- Random Forest
- Support Vector Machine (SVM)
- K-Means Clustering
- StandardScaler
- One-Hot Encoding
- Model Evaluation and Classification Metrics
- Principal Component Analysis (PCA)

*The notebook experiments and exported model artifacts are maintained separately from the currently documented application readiness calculation. The deployed application should not be described as using these models for predictions unless that integration is verified.*

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming Language |
| Streamlit | Web Application Development |
| Pandas | Data Processing |
| NumPy | Numerical Computing |
| Matplotlib | Data Visualization |
| Seaborn | Statistical Visualization |
| Scikit-learn | Machine Learning |
| SQLite | Database Management |
| Jupyter Notebook | Data Science Experiments |
| Git & GitHub | Version Control |

---

## 📁 Project Structure

```text
SmartHire-Personalized-Career-Platform/
│
├── app.py
├── requirements.txt
├── README.md
│
├── src/
├── models/
├── datasets/
├── notebooks/
├── data/
│
├── screenshots/
│   ├── dashboard.png
│   ├── profile.png
│   ├── assessment.png
│   ├── Skill Gap Analysis.png
│   ├── career-path.png (2).png
│   ├── Personalized Learning Resources.png
│   ├── Screenshot 2026-12-17 180302.png
│   └── Action plan.png
│
└── .streamlit/
```

---

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/Rayyanbabasyed/SmartHire-Personalized-Career-Platform.git
```

### Step 2: Open the Project Folder

```bash
cd SmartHire-Personalized-Career-Platform
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

**Windows:**

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

---

## 💾 Database

SmartHire uses SQLite to maintain student profiles, assessment history, skill progress, and learning tasks.

The project database includes the following dataset tables:

- placement_dataset
- indian_graduate_dataset
- graduate_dataset
- career_skills_dataset

---

## 🚀 Deployment

The application is deployed using **Streamlit Community Cloud**.

**Live Application:**

[🚀 Open SmartHire](https://smarthire-personalized-career-platform-co3azbrbnmehhevqy8mzw6.streamlit.app/)

**GitHub Repository:**

[💻 View Source Code](https://github.com/Rayyanbabasyed/SmartHire-Personalized-Career-Platform)

---

## 🎓 Project Purpose

SmartHire aims to support students, fresh graduates, and early-career job seekers by bringing career exploration, skill development, employability practice, and learning progress tracking into one platform.

**Built as a Data Science and Machine Learning project.**

---

## 👨‍💻 Author

**Rayyan Baba Syed**

Data Science and Machine Learning Project Developer

- **GitHub Profile:** [Rayyanbabasyed](https://github.com/Rayyanbabasyed)
- **Project Repository:** [SmartHire – Personalized Career Development Platform](https://github.com/Rayyanbabasyed/SmartHire-Personalized-Career-Platform)
- **Live Application:** [Open SmartHire](https://smarthire-personalized-career-platform-co3azbrbnmehhevqy8mzw6.streamlit.app/)

---

⭐ If you find this project useful, consider giving it a star!

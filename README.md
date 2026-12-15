# SmartHire — Personalized Career Development Platform

A Streamlit + SQLite student employability and career-preparation application.

## Run on Windows

Open PowerShell in this folder and run:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Open the Local URL shown in the terminal.

## Connected features

- Student profile saved in SQLite and loaded again using the email address.
- Role-first student profile: skill controls change according to the selected career role.
- Profile readiness indicator (transparent rule-based calculation; not an ML prediction).
- Career Skills based role exploration and skill gap comparison.
- Student-specific learning tasks stored in SQLite.
- Progress tracking and task status updates.
- Learning Resources: select career role → technical skill → English/Hindi/Telugu, then open targeted YouTube searches and curated learning websites.

## Important note about trained ML models

The uploaded ZIP contained the SQLite database and source files, but the `models/` folders were empty and there were no `.pkl` model artifacts in the ZIP. Therefore this version does not claim to run the four trained ML models. The Employability Assessment currently shows a clearly labelled profile-readiness indicator, not a placement prediction.

To connect genuine trained-model predictions, the exported model files and the exact preprocessing artifacts from the Colab notebooks must be included. No models have been fabricated or retrained here.

## Database

The existing `data/smarthire.db` is preserved. It already contains the four dataset tables:
- `placement_dataset`
- `indian_graduate_dataset`
- `graduate_dataset`
- `career_skills_dataset`

Your profile, assessment history, skill levels and learning tasks are stored in this same SQLite database.

## Notes

- No Joblib or Plotly is used.
- Keep your original database backed up before making major changes.
- Model predictions, once connected, are estimates and not guarantees of employment.


## Updated role-based assessment workflow

The Dataset Manager page has been removed from the sidebar; the four datasets remain in SQLite.
Students choose a target role and complete aptitude, logical-reasoning, and role-family technical
practice questions. Results and missed-topic tags are saved in the existing assessments table.
They inform Skill Gap Analysis, Career Path Finder context, and recommended learning tasks in
My Action Plan. These are practice-test scores and transparent skill matches, not predictions of
placement or hiring outcomes. The question bank is a starter set and can be expanded for more
role-specific coverage.

## Personalized role and learning workflow

1. In **My Profile**, select a target career role before rating skills. The skills are loaded from the Career Skills dataset for that role; each skill is rated from 1 (beginner) to 5 (advanced).
2. Save the profile. Role-specific skill levels are stored in SQLite in `skill_progress`.
3. Complete the Employability Assessment.
4. Review Skill Gap Analysis and Career Path Finder using the saved role-specific skill levels.
5. In **Learning Resources**, choose a role, then a skill, then English, Hindi or Telugu. SmartHire provides a targeted YouTube search and curated learning websites. You can add the selected skill to My Action Plan.
6. Track task status in Progress Tracker.

The downloaded ZIP places `app.py`, `requirements.txt`, `data/`, `models/`, and `src/` directly at the extracted project-folder level.

## Expanded Employability Practice Centre

The Employability Assessment page now offers:

- A full mock assessment across aptitude, logical reasoning and role-specific technical topics.
- Topic-wise practice tests so a learner can focus on one concept at a time.
- Expanded question pools (six questions per topic in the current practice bank), with technical topics selected by career-role family.
- External practice links for each topic (for example IndiaBIX, HackerRank, LeetCode, SQLBolt, Kaggle Learn, Microsoft Learn and MDN).
- A saved answer sheet after submission, including the learner's response, correct answer and explanation.
- Topic-level scores and weak-topic diagnostics to inform the Skill Gap Analysis and learning plan.

The question bank is an educational practice resource, not a live employer test or a hiring decision. External platforms may change their content or access requirements. SmartHire should be used to help unemployed and early-career job seekers identify preparation gaps, practise consistently and build evidence through projects and learning.

## Run

Open this folder in PowerShell and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

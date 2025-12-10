# Hospital Recommendation System

A small hospital recommendation prototype that suggests hospitals based on a user's location, medical condition (disease symptoms), and hospital ratings.

This repository contains two ways to interact with the system:
- `streamlit_app.py` — a Streamlit-based web UI (recommended).
- `main.py` — a simple CLI script that can be used from the terminal.

Required data files (place these in the project root):
- `updated_hospital_data.csv` — hospital dataset used for recommendations.
- `user_data.csv` — user dataset (the app will create or update this file when new users register).

**Files of interest**
- `streamlit_app.py` — Streamlit UI. Loads data, shows forms for new/existing users and displays recommendations.
- `main.py` — Command-line interface (interactive). Uses the same recommendation logic (currently duplicated).
- `requirements.txt` — minimal dependency list for running the app.

**Quick start (PowerShell)**

1) (Optional) Create and activate a virtual environment:

```powershell
# create venv (optional)
python -m venv .venv
& ".\.venv\Scripts\Activate.ps1"
```

2) Install dependencies:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
# OR, without activating, use the full venv python path (example):
& "C:/Users/Administrator/Desktop/attendence_prediction_system/.venv/Scripts/python.exe" -m pip install -r "c:/Users/Administrator/Desktop/attendence_prediction_system/requirements.txt"
```

3) Run the Streamlit UI (recommended):

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run "streamlit_app.py"
# or using the explicit venv python path (if not activated):
& "C:/Users/Administrator/Desktop/attendence_prediction_system/.venv/Scripts/python.exe" -m streamlit run "c:/Users/Administrator/Desktop/attendence_prediction_system/streamlit_app.py"
```

Open `http://localhost:8501` in your browser (Streamlit prints the URL in the terminal).

4) Run the CLI script (non-web):

```powershell
& "C:/Users/Administrator/Desktop/attendence_prediction_system/.venv/Scripts/python.exe" "c:/Users/Administrator/Desktop/attendence_prediction_system/main.py"

# Example non-interactive run (answer `no` then `1` for existing user id 1):
@"
no
1
"@ | & "C:/Users/Administrator/Desktop/attendence_prediction_system/.venv/Scripts/python.exe" "c:/Users/Administrator/Desktop/attendence_prediction_system/main.py"
```

Notes
- `streamlit_app.py` is self-contained and will run without `main.py`. If you plan to keep both, consider refactoring shared code into a `recommender.py` module to avoid duplication.
- The Streamlit app writes updates to `user_data.csv` when a new user registers.

Pushing this project to GitHub

Option A — Using GitHub CLI (recommended):

```powershell
# Authenticate first (follow prompts):
gh auth login

# Create repo under your account (replace repo-name as needed) and push the current directory:
gh repo create suhas-uiux/attendence-prediction-system --public --source=. --remote=origin --push
```

Option B — Using git + PAT (manual):

```powershell
# Create a repo on GitHub first under your account, then run:
git init
git add -A
git commit -m "Initial commit: hospital recommendation system"
git branch -M main
git remote add origin https://github.com/<your-username>/attendence-prediction-system.git
git push -u origin main

# If using a Personal Access Token, you can push with:
# git push https://<TOKEN>@github.com/<your-username>/attendence-prediction-system.git main
```

Security / maintenance
- Avoid committing large CSVs or sensitive data. If hospital data is large, consider using a data storage service or `.gitignore` the raw data and provide a small sample for development.
- Consider adding `recommender.py` to centralize shared logic used by both `main.py` and `streamlit_app.py`.

License
- This repository does not include a license file. Add one if you plan to publish or share the project publicly.

If you'd like, I can:
- extract shared functions into `recommender.py` and update both apps to import from it, or
- push this repository to your GitHub account (I can run the `gh` commands if you authenticate), or
- create a `requirements-locked.txt` with exact versions via `pip freeze`.

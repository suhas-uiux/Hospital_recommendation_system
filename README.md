# Hospital Recommendation System

This README documents the application contents, architecture, dependencies, data expectations and how recommendations are produced.

**Repository purpose**

The project is a small prototype that recommends hospitals for users based on three signals: location, medical condition (disease symptoms text), and hospital ratings. It provides a Streamlit-based web UI (`streamlit_app.py`) and a simple CLI (`main.py`).

**Tech stack & runtime**

- Language: Python 3.12+
- Main libraries:
  - `pandas` — data loading and manipulation
  - `scikit-learn` — TF-IDF vectorization and cosine similarity
  - `streamlit` — web UI
  - `numpy` — numeric operations (dependency of pandas/scikit-learn)

See `requirements.txt` for the minimal list; use `pip freeze` for an exact snapshot.

**Files and structure**

- `streamlit_app.py` — Streamlit web application (recommended for interactive use).
- `main.py` — Command-line interface (interactive). Contains similar logic — currently duplicated.
- `updated_hospital_data.csv` — Hospital dataset (must be present in project root).
- `user_data.csv` — User dataset. The app will read and append to this file when new users register.
- `requirements.txt` — minimal dependency list.
- `README.md` — this file.

Data file expectations

- `updated_hospital_data.csv` should include (at minimum) the following columns (column names are normalized to lowercase by the code):
  - `name` — hospital name
  - `address` — hospital address or location text
  - `disease symptoms` — a text field describing conditions, specialties, or common symptoms treated
  - `ratings` — numeric rating (string or numeric; will be coerced to numeric)
  - `hospital id` (optional) — unique id
  - `specializations` (optional) — comma-separated specialties

- `user_data.csv` should include (at minimum):
  - `user_id` — numeric id
  - `name` — user name
  - `location` — user location (text)
  - `medical_condition` — user medical condition or symptom text
  - `gender` — user gender (`M`, `F`, `OTHERS`)
  - `age` — numeric

If columns are missing the scripts add empty columns and continue, but recommendation quality depends on meaningful content in `disease symptoms` and `location`.

Recommendation algorithm (overview)

1. Data preprocessing
	- Column names are stripped and lower-cased.
	- Text columns are converted to lower-case and stripped.
	- Missing columns are added as empty strings (the code warns when required columns are missing).

2. TF-IDF vectorization
	- A `TfidfVectorizer(stop_words='english')` is fit on the hospitals' `disease symptoms` column to build a vocabulary and produce hospital feature vectors.

3. Disease similarity
	- The user-provided medical condition text is vectorized with the trained TF-IDF vectorizer.
	- Cosine similarity between the user vector and each hospital vector is computed.

4. Location signal
	- A simple binary match: if the user's `location` string is found in the hospital `address` string, that hospital gets a location score of 1, otherwise 0.
	- This is a fuzzy/simple approach; for better results consider geocoding and distance-based scoring.

5. Ratings normalization
	- Hospital `ratings` are coerced to numeric and NaNs are replaced with 0.
	- Ratings are normalized by dividing by 5 to map them to a 0–1 scale.

6. Combined similarity score
	- The final score is a weighted sum:

	  final_score = weight_location * location_score + weight_disease * disease_similarity + weight_rating * normalized_rating

	- Default weights in the code: `weight_location=0.4`, `weight_disease=0.4`, `weight_rating=0.2`.
	- Top-N hospitals are selected by sorting on this combined score.

Notes on quality and improvements

- The current implementation uses a very simple binary location match. For production use, replace with geocoded latitude/longitude and compute distance-based decay.
- The TF-IDF approach is effective for short-text matching but can be improved with domain-specific medical embeddings or an ontology mapping.
- Ratings are treated as a linear 0–1 signal. Consider using log-scaling or Bayesian averages for sparse rating data.
- There is duplicated logic between `main.py` and `streamlit_app.py`; refactoring into a `recommender.py` module will reduce maintenance burden.

Running the app (PowerShell)

1) Create & activate a virtual environment (recommended):

```powershell
python -m venv .venv
& ".\.venv\Scripts\Activate.ps1"
```

2) Install dependencies:

```powershell
pip install -r requirements.txt
```

3) Run the Streamlit UI:

```powershell
streamlit run streamlit_app.py
```

4) Or run the CLI:

```powershell
python main.py
```

Development & refactor suggestions

- Extract shared code into `recommender.py` exposing functions:
  - `load_data(path_hospitals, path_users)`
  - `preprocess_data(df, required_columns)`
  - `prepare_vectorizer(hospitals)`
  - `recommend_hospitals(hospitals, vectorizer, features, user_location, user_disease, top_n, weights)`

- Add unit tests for the recommendation scoring (simple fixtures for hospital/user rows).
- Add sample CSV files with a small dataset for development and add a `.gitignore` to avoid committing large data.

Security and privacy

- Do not commit `user_data.csv` if it contains real user PII. Use a sample or mock dataset for development.
- If deploying publicly, secure any endpoints and sanitize any user inputs that could end up in logs.

License

- No license file is present. Add a license (e.g., MIT) if you plan to publish this code.

Contact / next steps

If you want, I can:
- refactor shared logic into `recommender.py` and update both entrypoints, or
- create a small sample dataset and add tests, or
- push this repository to your GitHub account.

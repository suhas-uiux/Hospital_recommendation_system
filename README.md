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

- --------------------------------------------------------------------------------------------------------------------------------

# Location Helper — README

This `location` folder contains helpers and a demo to obtain browser geolocation for the Hospital Recommendation System.

Purpose
-------
- Provide a small, reusable helper to get the user's latitude/longitude in Streamlit apps.
- Offer a demo that shows how browser geolocation can be requested and displayed.
- Document the limitations of passing browser-side JS data back into Streamlit/Python and recommend practical alternatives.

Files
-----
- `__init__.py`
  - Re-exports the helper from `get_location.py` so you can `from location import get_user_location`.

- `get_location.py`
  - Contains `get_user_location()` which attempts to use `streamlit-js-eval` (if installed) to request the browser geolocation and return `(lat, lon)`.
  - The function wraps `streamlit-js-eval.get_geolocation()` and returns `(None, None)` gracefully if the dependency is missing or geolocation fails.
  - Intended for simple integration where `streamlit-js-eval` works in your environment.

- `location_demo.py`
  - A Streamlit demo app that illustrates two approaches for obtaining browser geolocation:
    1. A `streamlit-js-eval` approach (previously included) for quick JS↔Python bridging.
    2. A pure HTML/JS `components.html()` approach that injects JS into the browser and displays coordinates in the browser UI.
  - The current `location_demo.py` uses an HTML/JS component to fetch location and show it in the browser. It includes a "Refresh Location" button and helpful debug/status messages.

Dependencies
------------
These dependencies are either used by the `location` helpers or helpful when running the demo:

- `streamlit` — required to run Streamlit apps and demos.
- `streamlit-js-eval` — optional. Offers a wrapper (`get_geolocation()`) that executes JS and returns structured results to Python. It is convenient but depends on the environment and Streamlit internals.
  - Install with: `pip install streamlit-js-eval`
- `pandas`, `scikit-learn`, etc. — part of the broader project and not required specifically for the location helpers, but included in the top-level `requirements.txt`.

How it works (short)
--------------------
- Browser Geolocation API (JS): `navigator.geolocation.getCurrentPosition(success, error)` runs in the browser and returns latitude/longitude.
- Streamlit cannot directly execute arbitrary JS and receive return values synchronously. There are two common approaches:
  1. Use a small 3rd-party helper like `streamlit-js-eval` which injects JS and returns the result (may break with Streamlit updates).
  2. Use `streamlit.components.v1.html()` to embed JS/HTML; this is reliable for displaying JS results in the browser but it does not easily pass JavaScript variables back to Python without a dedicated custom component (a more advanced setup).

How to run the demo
-------------------
1. Activate your venv and install dependencies (project root):

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

2. Run the demo from the project root:

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run "location/location_demo.py"
```

3. Open the printed URL (usually `http://localhost:8501`) in a browser, allow location access when prompted, and inspect the page. The demo will show the coordinates in the browser and a small map if available.

Limitations & Notes
-------------------
- Passing JS variables from `components.html()` back to Python is limited. The demo shows the coordinates in the browser UI but the values are not automatically available inside Python variables unless you use a custom component or a bridge like `streamlit-js-eval`.
- `streamlit-js-eval` may stop working after Streamlit updates because it relies on an internal bridging technique. Use it if it works for you, but expect to update or replace it if Streamlit changes.
- For reliable production use, consider a server-side geocoding approach:
  - Geocode hospital addresses once (e.g., with Google Maps Geocoding or Nominatim) to produce lat/lon for each hospital.
  - When you obtain the user's coordinates (via JS), compute distances server-side (Haversine) and rank hospitals by distance.

Use cases
---------
- Improve recommendation accuracy by using geographic distance instead of substring matching of addresses.
- Show the user's location on a map and display nearby hospitals with distance information.
- Allow users to select "Use my location" in the Streamlit UI as an optional convenience for faster recommendations.

Troubleshooting
---------------
- If the browser shows "Permission denied", instruct users to enable location in browser/site settings and refresh.
- If nothing appears:
  - Confirm you opened the app in a browser (Streamlit in non-browser modes won't provide geolocation).
  - Check browser console (F12) for errors about blocked features or mixed content.
  - Try another browser (Chrome/Edge/Firefox on desktop; mobile browsers often require HTTPS for geolocation).
- If `streamlit-js-eval` is not behaving, uninstall and rely on the HTML/JS approach or implement a custom component.

Next steps / Recommendations
----------------------------
1. For production readiness: geocode hospitals server-side and add a distance-based scoring function in the recommender.
2. If you prefer to read browser geolocation into Python directly, create a small custom Streamlit component (React-based) that exposes coordinates to Python via Streamlit's component API.
3. Add a UI toggle in `streamlit_app.py` labeled "Use my location" which:
   - Activates the demo component to fetch coordinates in the browser, and
   - Falls back to manual text input if coordinates are not available.

Contact
-------
If you want, I can:
- integrate the location capture into `streamlit_app.py`, including an optional "Use my location" flow, or
- add a geocoding script to convert `updated_hospital_data.csv` addresses into lat/lon and then change the recommendation scoring to use distances.


import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def preprocess_data(df, required_columns):
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    for col in required_columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.lower().str.strip()
        else:
            df[col] = ""
    return df


def prepare_vectorizer(hospitals, text_col='disease symptoms'):
    vectorizer = TfidfVectorizer(stop_words='english')
    features = vectorizer.fit_transform(hospitals[text_col].fillna(''))
    return vectorizer, features


def recommend_hospitals(hospitals, vectorizer, hospital_features, user_location, user_disease, top_n=5,
                        weight_location=0.4, weight_disease=0.4, weight_rating=0.2):
    hospitals = hospitals.copy()

    # Location similarity (binary)
    hospitals['location_sim'] = hospitals['address'].apply(lambda x: 1 if user_location in x else 0)

    # Disease similarity
    user_vec = vectorizer.transform([user_disease])
    disease_sim = cosine_similarity(user_vec, hospital_features).flatten()

    # Ratings normalization
    hospitals['ratings'] = pd.to_numeric(hospitals['ratings'], errors='coerce').fillna(0)
    hospitals['norm_rating'] = hospitals['ratings'] / 5.0

    combined = (weight_location * hospitals['location_sim'] +
                weight_disease * disease_sim +
                weight_rating * hospitals['norm_rating'])

    hospitals['similarity'] = combined
    top = hospitals.sort_values(by='similarity', ascending=False).head(top_n)
    return top[['name', 'address', 'ratings', 'similarity']]


def load_data():
    hospitals = pd.read_csv('updated_hospital_data.csv')
    users = pd.read_csv('user_data.csv')
    return hospitals, users


def main():
    st.title('Hospital Recommendation System')

    # Load and preprocess
    required_hospital_columns = ['address', 'specializations', 'hospital id', 'name', 'disease symptoms', 'ratings']
    required_user_columns = ['user_id', 'name', 'location', 'medical_condition', 'gender', 'age']

    hospitals, users = load_data()
    hospitals = preprocess_data(hospitals, required_hospital_columns)
    users = preprocess_data(users, required_user_columns)

    vectorizer, hospital_features = prepare_vectorizer(hospitals, text_col='disease symptoms')

    st.sidebar.header('User Mode')
    mode = st.sidebar.radio('Are you a new or existing user?', ('Existing', 'New'))

    top_n = st.sidebar.slider('Number of recommendations', 1, 10, 5)

    if mode == 'Existing':
        user_opts = users['user_id'].astype(str).tolist()
        if not user_opts:
            st.info('No users found. Please register as a new user.')
        else:
            selected = st.selectbox('Select your user ID', user_opts)
            if st.button('Get Recommendations'):
                user_row = users[users['user_id'].astype(str) == selected].iloc[0]
                location = user_row['location']
                med = user_row['medical_condition']
                recs = recommend_hospitals(hospitals, vectorizer, hospital_features, location, med, top_n)
                st.subheader('Recommended Hospitals')
                st.dataframe(recs.reset_index(drop=True))

    else:
        with st.form('new_user'):
            name = st.text_input('Name')
            location = st.text_input('Location')
            medical_condition = st.text_input('Medical condition')
            gender = st.selectbox('Gender', ['M', 'F', 'OTHERS'])
            age = st.number_input('Age', min_value=0, value=25)
            submitted = st.form_submit_button('Register & Get Recommendations')

        if submitted:
            # create new user id
            try:
                new_id = int(users['user_id'].astype(int).max()) + 1 if not users.empty else 1
            except Exception:
                new_id = len(users) + 1

            new_user = {'user_id': new_id, 'name': name, 'location': location.lower(),
                        'medical_condition': medical_condition.lower(), 'gender': gender, 'age': int(age)}
            users.loc[len(users)] = new_user
            users.to_csv('user_data.csv', index=False)
            st.success(f'Registered user {name} with ID {new_id}')

            recs = recommend_hospitals(hospitals, vectorizer, hospital_features, location.lower(), medical_condition.lower(), top_n)
            st.subheader('Recommended Hospitals')
            st.dataframe(recs.reset_index(drop=True))


if __name__ == '__main__':
    main()

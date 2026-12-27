from concurrent.futures.thread import ThreadPoolExecutor

import streamlit as st
import pickle
import pandas as pd
import requests

def fetch_poster(movie_id):
    response = requests.get('https://api.themoviedb.org/3/movie/{}?api_key=8e4724abb7cfc636ad905d3fcbe6ab4c&language=en-US'.format(movie_id))
    data = response.json()
    return 'https://image.tmdb.org/t/p/w500/' + data['poster_path']

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []

    movie_ids = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id

        recommended_movies.append(movies.iloc[i[0]].title)
        movie_ids.append(movie_id)

    with ThreadPoolExecutor(max_workers=5) as executor:
        recommended_movies_posters = list(
            executor.map(fetch_poster, movie_ids)
        )

    return recommended_movies, recommended_movies_posters

movies_list = pickle.load(open('movies.pkl', 'rb'))

movies = pd.DataFrame(movies_list)

similarity = pickle.load(open('similarity.pkl', 'rb'))

st.title('Movie Recommender System')

selected_movies_name = st.selectbox(
'', movies['title'].values
)

if st.button('Recommend'):
    names, posters = recommend(selected_movies_name)

    cols = st.columns(5)

    for col, name, poster in zip(cols, names, posters):
        with col:
            st.text(name)

            if poster:
                st.image(poster)
            else:
                st.write('Poster Unavailable')


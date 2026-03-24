import sqlite3
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import os
os.environ["LOKY_MAX_CPU_COUNT"] = "1"
from sklearn.metrics.pairwise import cosine_similarity


# Load movies AND ratings for personalization
def load_movies_with_ratings():

    conn = sqlite3.connect("database.db")

    query = """
        SELECT m.movie_name, m.genre,
               IFNULL(AVG(r.rating),0) as avg_rating
        FROM movies m
        LEFT JOIN reviews r
        ON m.movie_name = r.movie_name
        GROUP BY m.movie_name, m.genre
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df


# Build recommendation model
def build_model():

    df = load_movies_with_ratings()

    if df.empty:
        return None, None

    # Combine genre + rating for personalization
    df["content"] = df["genre"] + " rating_" + df["avg_rating"].astype(str)

    vectorizer = TfidfVectorizer()

    tfidf_matrix = vectorizer.fit_transform(df["content"])

    similarity_matrix = cosine_similarity(tfidf_matrix)

    return df, similarity_matrix

# Personalized recommendation function

def recommend_movies(movie_name=None, top_n=5):

    try:

        df, similarity_matrix = build_model()

        if df is None or len(df) == 0:
            return []

        # If movie_name not given or not found → return top movies
        if movie_name is None or movie_name not in df["movie_name"].values:

            recommendations = []

            for i in range(min(top_n, len(df))):

                row = df.iloc[i]

                recommendations.append({
                    "movie": str(row["movie_name"]),
                    "genre": str(row["genre"]),
                    "rating": float(row["avg_rating"])
                })

            return recommendations


        # Normal recommendation logic
        index = df[df["movie_name"] == movie_name].index[0]

        similarity_scores = list(enumerate(similarity_matrix[index]))

        sorted_scores = sorted(
            similarity_scores,
            key=lambda x: x[1],
            reverse=True
        )

        recommendations = []

        for i in sorted_scores[1:top_n+1]:

            row = df.iloc[i[0]]

            recommendations.append({
                "movie": str(row["movie_name"]),
                "genre": str(row["genre"]),
                "rating": float(row["avg_rating"])
            })

        return recommendations

    except Exception as e:

        print("Recommendation error:", e)

        return []


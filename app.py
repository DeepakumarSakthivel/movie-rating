from flask import Flask, render_template, request, redirect, jsonify
from recommendation.engine import recommend_movies
import sqlite3

app = Flask(__name__)


# ================= DATABASE CONNECTION =================

def connect_db():
    return sqlite3.connect("database.db")


# ================= CREATE TABLES =================

conn = connect_db()

# USERS TABLE
conn.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT,
    name TEXT,
    email TEXT,
    phone TEXT,
    password TEXT
)
""")

# MOVIES TABLE
conn.execute("""
CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_name TEXT UNIQUE,
    genre TEXT,
    image TEXT
)
""")

# REVIEWS TABLE
conn.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_name TEXT,
    rating INTEGER,
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()


# ================= INSERT DEFAULT MOVIES =================

conn = connect_db()

conn.execute("""
INSERT OR IGNORE INTO movies (movie_name, genre, image)
VALUES
('Vikram','Action','vikram.webp'),
('Master','Action','master.webp'),
('RRR','Action','RRR.webp'),
('Avatar','Sci-Fi','Avatar.webp'),
('Inception','Sci-Fi','Inception.webp')
""")

conn.commit()
conn.close()


# ================= INSERT DEFAULT REVIEWS =================

conn = connect_db()

conn.execute("""
INSERT OR IGNORE INTO reviews (movie_name, rating, review_text)
VALUES
('Vikram',5,'Excellent movie'),
('Master',4,'Super movie'),
('RRR',5,'Blockbuster movie'),
('Inception',5,'Mind blowing'),
('Titanic',4,'Classic movie')
""")

conn.commit()
conn.close()


# ================= HOME =================

@app.route("/")
def home():
    return render_template("index.html")


# ================= REGISTER =================

@app.route("/register_user_page")
def register_user_page():
    return render_template("register.html")


@app.route("/register_user", methods=["POST"])
def register_user():

    name = request.form["name"]
    email = request.form["email"]
    phone = request.form["phone"]
    password = request.form["password"]

    conn = connect_db()

    conn.execute(
        "INSERT INTO users (role,name,email,phone,password) VALUES (?,?,?,?,?)",
        ("user", name, email, phone, password)
    )

    conn.commit()
    conn.close()

    return redirect("/user_dashboard")


# ================= ADMIN LOGIN =================

@app.route("/login.page")
def admin_login_page():
    return render_template("login.html")


@app.route("/admin_login", methods=["POST"])
def admin_login():

    username = request.form["username"]
    password = request.form["password"]

    if username == "admin" and password == "admin123":
        return redirect("/admin_dashboard")

    return "Invalid Admin Credentials"


# ================= SAVE REVIEW =================

@app.route("/submit_review", methods=["POST"])
def submit_review():

    movie_name = request.form["movie_name"]
    genre = request.form["genre"]
    review_text = request.form["review_text"]
    rating = request.form["rating"]

    conn = connect_db()

    # FIX: insert movie with image automatically
    conn.execute(
        "INSERT OR IGNORE INTO movies (movie_name, genre, image) VALUES (?,?,?)",
        (movie_name, genre, movie_name + ".webp")
    )

    conn.execute(
        "INSERT INTO reviews (movie_name, rating, review_text) VALUES (?,?,?)",
        (movie_name, rating, review_text)
    )

    conn.commit()
    conn.close()

    return "success"


# ================= USER DASHBOARD =================

@app.route("/user_dashboard")
def user_dashboard():
    return render_template("userdashboard.html")


# ================= ADMIN DASHBOARD =================

@app.route("/admin_dashboard")
def admin_dashboard():

    conn = connect_db()

    movies = conn.execute(
        "SELECT movie_name, genre, IFNULL(image,'default.webp') FROM movies"
    ).fetchall()

    conn.close()

    return render_template("admindashboard.html", movies=movies)

# ================= GET MOVIES =================

@app.route("/get_movies")
def get_movies():

    conn = connect_db()

    data = conn.execute(
        "SELECT movie_name, genre, IFNULL(image,'default.webp')"
    ).fetchall()

    conn.close()

    return jsonify(data)


# ================= VIEW REVIEWS =================

@app.route("/reviews")
def reviews():

    conn = connect_db()

    reviews = conn.execute(
        "SELECT * FROM reviews ORDER BY created_at DESC"
    ).fetchall()

    conn.close()

    return render_template("reviews.html", reviews=reviews)
# ================= RECOMMENDATION =================

@app.route("/recommend/<movie_name>")
def recommend(movie_name):

    try:
        recommendations = recommend_movies(movie_name)
        return jsonify(recommendations)

    except Exception as e:
        print("Recommendation error:", e)
        return jsonify([])


# ================= PERSONALIZED =================

@app.route("/personalized/<movie_name>")
def personalized(movie_name):

    try:
        personalized_list = recommend_movies(movie_name)
        return jsonify(personalized_list)

    except Exception as e:
        print("Personalized error:", e)
        return jsonify([])


@app.route("/edit_movie", methods=["POST"])
def edit_movie():

    data = request.get_json()

    old_name = data["old_name"]
    new_name = data["new_name"]
    genre = data["genre"]

    conn = connect_db()

    conn.execute(
        "UPDATE movies SET movie_name=?, genre=? WHERE movie_name=?",
        (new_name, genre, old_name)
    )

    conn.commit()
    conn.close()

    return "Movie Updated Successfully"
# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)

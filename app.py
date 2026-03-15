from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# MySQL Configuration — update these with your credentials
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Parvathy@2004'
app.config['MYSQL_DB'] = 'communix'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

# ─────────────────────────────────────────────
# CONTEXT PROCESSOR — inject communities into every template
# ─────────────────────────────────────────────

@app.context_processor
def inject_globals():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT name, slug FROM communities ORDER BY name")
        g_communities = cur.fetchall()
        cur.close()
    except Exception:
        g_communities = []
    return dict(g_communities=g_communities)

# ─────────────────────────────────────────────
# AUTH ROUTES
# ─────────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE username=%s OR email=%s", (username, email))
        if cur.fetchone():
            flash('Username or email already taken.', 'danger')
            return redirect(url_for('register'))
        hashed = generate_password_hash(password)
        cur.execute("INSERT INTO users (username, email, password_hash) VALUES (%s,%s,%s)",
                    (username, email, hashed))
        mysql.connection.commit()
        cur.close()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id']  = user['id']
            session['username'] = user['username']
            flash(f"Welcome back, {user['username']}!", 'success')
            return redirect(url_for('home'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('home'))

# ─────────────────────────────────────────────
# HOME  /  COMMUNITY ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def home():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, u.username, c.name AS community_name, c.slug AS community_slug,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=1)  AS upvotes,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=-1) AS downvotes,
               (SELECT COUNT(*) FROM comments WHERE post_id=p.id)           AS comment_count
        FROM posts p
        JOIN users u ON p.user_id=u.id
        JOIN communities c ON p.community_id=c.id
        ORDER BY p.created_at DESC
    """)
    posts = cur.fetchall()
    cur.execute("SELECT * FROM communities ORDER BY name")
    communities = cur.fetchall()
    cur.close()
    return render_template('index.html', posts=posts, communities=communities)

@app.route('/c/<slug>')
def community(slug):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM communities WHERE slug=%s", (slug,))
    community = cur.fetchone()
    if not community:
        flash('Community not found.', 'danger')
        return redirect(url_for('home'))
    cur.execute("""
        SELECT p.*, u.username,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=1)  AS upvotes,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=-1) AS downvotes,
               (SELECT COUNT(*) FROM comments WHERE post_id=p.id)           AS comment_count
        FROM posts p
        JOIN users u ON p.user_id=u.id
        WHERE p.community_id=%s
        ORDER BY p.created_at DESC
    """, (community['id'],))
    posts = cur.fetchall()
    cur.execute("SELECT * FROM communities ORDER BY name")
    communities = cur.fetchall()
    cur.close()
    return render_template('community.html', community=community, posts=posts, communities=communities)

# ─────────────────────────────────────────────
# POST ROUTES
# ─────────────────────────────────────────────

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if 'user_id' not in session:
        flash('Please log in to post.', 'warning')
        return redirect(url_for('login'))
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        title        = request.form['title'].strip()
        body         = request.form['body'].strip()
        community_id = request.form['community_id']
        if not title or not community_id:
            flash('Title and community are required.', 'danger')
        else:
            cur.execute(
                "INSERT INTO posts (title, body, user_id, community_id) VALUES (%s,%s,%s,%s)",
                (title, body, session['user_id'], community_id)
            )
            mysql.connection.commit()
            cur.execute("SELECT slug FROM communities WHERE id=%s", (community_id,))
            slug = cur.fetchone()['slug']
            cur.close()
            flash('Post created!', 'success')
            return redirect(url_for('community', slug=slug))
    cur.execute("SELECT * FROM communities ORDER BY name")
    communities = cur.fetchall()
    cur.close()
    return render_template('submit.html', communities=communities)

@app.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post(post_id):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, u.username, c.name AS community_name, c.slug AS community_slug,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=1)  AS upvotes,
               (SELECT COUNT(*) FROM votes WHERE post_id=p.id AND value=-1) AS downvotes
        FROM posts p
        JOIN users u ON p.user_id=u.id
        JOIN communities c ON p.community_id=c.id
        WHERE p.id=%s
    """, (post_id,))
    post = cur.fetchone()
    if not post:
        flash('Post not found.', 'danger')
        return redirect(url_for('home'))
    if request.method == 'POST':
        if 'user_id' not in session:
            flash('Please log in to comment.', 'warning')
            return redirect(url_for('login'))
        body = request.form['body'].strip()
        if body:
            cur.execute(
                "INSERT INTO comments (body, user_id, post_id) VALUES (%s,%s,%s)",
                (body, session['user_id'], post_id)
            )
            mysql.connection.commit()
            flash('Comment added!', 'success')
        else:
            flash('Comment cannot be empty.', 'danger')
    cur.execute("""
        SELECT c.*, u.username FROM comments c
        JOIN users u ON c.user_id=u.id
        WHERE c.post_id=%s ORDER BY c.created_at ASC
    """, (post_id,))
    comments = cur.fetchall()
    user_vote = None
    if 'user_id' in session:
        cur.execute("SELECT value FROM votes WHERE post_id=%s AND user_id=%s",
                    (post_id, session['user_id']))
        v = cur.fetchone()
        if v:
            user_vote = v['value']
    cur.close()
    return render_template('post.html', post=post, comments=comments, user_vote=user_vote)

# ─────────────────────────────────────────────
# VOTE ROUTE
# ─────────────────────────────────────────────

@app.route('/vote/<int:post_id>/<int:value>')
def vote(post_id, value):
    if 'user_id' not in session:
        flash('Please log in to vote.', 'warning')
        return redirect(url_for('login'))
    if value not in (1, -1):
        return redirect(url_for('home'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, value FROM votes WHERE post_id=%s AND user_id=%s",
                (post_id, session['user_id']))
    existing = cur.fetchone()
    if existing:
        if existing['value'] == value:
            cur.execute("DELETE FROM votes WHERE id=%s", (existing['id'],))
        else:
            cur.execute("UPDATE votes SET value=%s WHERE id=%s", (value, existing['id']))
    else:
        cur.execute("INSERT INTO votes (post_id, user_id, value) VALUES (%s,%s,%s)",
                    (post_id, session['user_id'], value))
    mysql.connection.commit()
    cur.close()
    return redirect(request.referrer or url_for('home'))

# ─────────────────────────────────────────────
# SUCCESS / ERROR PAGES
# ─────────────────────────────────────────────

@app.route('/success')
def success():
    return render_template('success.html')

if __name__ == '__main__':
    app.run(debug=True)

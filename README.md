# 🔥 Communix — Community Discussion Platform

A Reddit-inspired community discussion platform built as a Full Stack Development (FSD) project using **Flask**, **MySQL**, **Bootstrap 5**, and **jQuery**.

---

## Features

| Feature | Description |
|---|---|
| 🔐 Auth | Register, login, logout with hashed passwords |
| 🏘️ Communities | Topic-based subreddit-style communities |
| 📝 Posts | Create, read, and browse posts by community |
| 👍 Votes | Upvote / downvote posts (toggle & switch) |
| 💬 Comments | Add and read threaded comments on posts |
| ✅ Validation | Client-side (jQuery) + server-side (Flask) validation |

---

## Tech Stack

- **Backend** — Python 3, Flask, Flask-MySQLdb, Werkzeug
- **Frontend** — HTML5, Bootstrap 5, Bootstrap Icons, jQuery 3
- **Database** — MySQL
- **Templating** — Jinja2

---

## Project Structure

```
communix/
├── app.py                 # Flask routes & app config
├── schema.sql             # Database schema + seed data
├── requirements.txt       # Python dependencies
├── static/
│   ├── css/style.css      # Custom styles (dark theme)
│   └── js/main.js         # jQuery validations & UI effects
└── templates/
    ├── base.html          # Base layout with navbar
    ├── index.html         # Home / all posts feed
    ├── community.html     # Community-specific feed
    ├── post.html          # Post detail + comments
    ├── submit.html        # Create post form
    ├── login.html         # Login form
    ├── register.html      # Registration form
    ├── success.html       # Success page
    └── _sidebar.html      # Reusable sidebar partial
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/communix.git
cd communix
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `Flask-MySQLdb` requires `mysqlclient`. On Ubuntu/Debian:
> `sudo apt-get install libmysqlclient-dev`

### 4. Set up the MySQL database

```bash
mysql -u root -p < schema.sql
```

### 5. Configure database credentials

Open `app.py` and update:

```python
app.config['MYSQL_USER']     = 'your_mysql_user'
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
```

### 6. Run the app

```bash
python app.py
```

Visit **http://127.0.0.1:5000** in your browser.

---

## Git Workflow

```bash
git init
git add .
git commit -m "Initial commit: Communix FSD project"
git remote add origin https://github.com/your-username/communix.git
git push -u origin main
```

---

## Screenshots

> Add screenshots here after running the project locally.

---

## Optional: Deploy to Render

1. Push your code to GitHub.
2. Create a new **Web Service** on [Render](https://render.com).
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn app:app`
5. Add environment variables for DB credentials.

---

*Built for the Full Stack Development course project.*

# app.py  -- educational intentionally-vulnerable app 
from flask import Flask, request, session, redirect, url_for, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(16))

# --- In-memory 'database' for demo ---
USERS = {
    1: {"username": "alice", "password_hash": generate_password_hash("alicepw")},
    2: {"username": "bob",   "password_hash": generate_password_hash("bobpw")},
}

NOTES = {
    # note_id: {owner_id, title, body}
    1: {"owner_id": 1, "title": "Alice note 1", "body": "Hello from Alice"},
    2: {"owner_id": 2, "title": "Bob's note",    "body": "Hi, I'm Bob"},
    3: {"owner_id": 2, "title": "Bob secret",    "body": "FLAGHUNTERS{ctf_flag_12345}"},
}

# --- templates ---
BASE_TPL = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}SecureNotes{% endblock %}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .container {
            background: white;
            border-radius: 10px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
            padding: 40px;
            min-width: 400px;
            max-width: 600px;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .logo {
            color: #667eea;
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #666;
            font-size: 1.1em;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 500;
        }
        
        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #e1e5e9;
            border-radius: 6px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        input[type="text"]:focus, input[type="password"]:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 500;
            transition: transform 0.2s;
            width: 100%;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .alert {
            padding: 15px;
            margin: 20px 0;
            border-radius: 6px;
            font-weight: 500;
        }
        
        .alert-danger {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .nav-links {
            text-align: center;
            margin: 20px 0;
        }
        
        .nav-links a {
            color: #667eea;
            text-decoration: none;
            margin: 0 15px;
            font-weight: 500;
        }
        
        .nav-links a:hover {
            text-decoration: underline;
        }
        
        .note-card {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            margin: 15px 0;
        }
        
        .note-title {
            color: #333;
            font-size: 1.3em;
            margin-bottom: 10px;
            font-weight: 600;
        }
        
        .note-body {
            color: #666;
            line-height: 1.6;
            margin-bottom: 15px;
        }
        
        .note-list {
            list-style: none;
        }
        
        .note-list li {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 15px;
            margin: 10px 0;
            transition: background-color 0.3s;
        }
        
        .note-list li:hover {
            background: #e9ecef;
        }
        
        .note-list a {
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }
        
        .note-list a:hover {
            text-decoration: underline;
        }
        
        .hint {
            background: #d1ecf1;
            color: #0c5460;
            padding: 15px;
            border-radius: 6px;
            margin: 20px 0;
            border-left: 4px solid #bee5eb;
        }
        
        .flag-container {
            background: #d4edda;
            color: #155724;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border: 2px solid #c3e6cb;
            font-family: 'Courier New', monospace;
            font-weight: bold;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
"""

LOGIN_TPL = BASE_TPL.replace("{% block content %}{% endblock %}", """
<div class="header">
    <div class="logo">🔐 SecureNotes</div>
    <div class="subtitle">Secure note-taking platform</div>
</div>

<form method="post">
    <div class="form-group">
        <label for="username">Username</label>
        <input type="text" id="username" name="username" required>
    </div>
    
    <div class="form-group">
        <label for="password">Password</label>
        <input type="password" id="password" name="password" required>
    </div>
    
    <button type="submit" class="btn">Login</button>
</form>

{% if msg %}
<div class="alert alert-danger">
    {{ msg }}
</div>
{% endif %}

<div class="hint">
    <strong>Username:</strong> alice   <strong>Password:</strong> alicepw<br>
</div>
""")

INDEX_TPL = BASE_TPL.replace("{% block content %}{% endblock %}", """
<div class="header">
    <div class="logo">🔐 SecureNotes</div>
    <div class="subtitle">Welcome back, {{ user }}!</div>
</div>

<div class="nav-links">
    <a href="{{ url_for('my_notes') }}">📝 My Notes</a>
    <a href="{{ url_for('logout') }}">🚪 Logout</a>
</div>

<div class="hint">
    <strong>🎯 CTF Challenge:</strong><br>
    Can you find the hidden flag? Try visiting different notes using the URL pattern: <code>/note/&lt;id&gt;</code><br>
    <em>Hint: Not all notes might be visible in your notes list...</em>
</div>
""")

NOTE_TPL = BASE_TPL.replace("{% block content %}{% endblock %}", """
<div class="header">
    <div class="logo">🔐 SecureNotes</div>
</div>

<div class="note-card">
    <div class="note-title">{{ note.title }}</div>
    <div class="note-body">{{ note.body }}</div>
</div>

{% if "FLAGHUNTERS{" in note.body %}
<div class="flag-container">
    🎉 CONGRATULATIONS! 🎉<br>
    You found the CTF flag!
</div>
{% endif %}

<div class="nav-links">
    <a href="{{ url_for('index') }}">🏠 Home</a>
    <a href="{{ url_for('my_notes') }}">📝 My Notes</a>
</div>
""")

MY_NOTES_TPL = BASE_TPL.replace("{% block content %}{% endblock %}", """
<div class="header">
    <div class="logo">🔐 SecureNotes</div>
    <div class="subtitle">Notes for {{ user }}</div>
</div>

<ul class="note-list">
{% for nid, note in notes %}
    <li>
        <a href="{{ url_for('view_note', note_id=nid) }}">
            📄 Note {{ nid }} - {{ note.title }}
        </a>
    </li>
{% endfor %}
</ul>

{% if not notes %}
<div class="hint">
    <strong>📝 No notes found!</strong><br>
    You don't have any notes yet. But maybe there are some notes you can access directly...
</div>
{% endif %}

<div class="nav-links">
    <a href="{{ url_for('index') }}">🏠 Home</a>
    <a href="{{ url_for('logout') }}">🚪 Logout</a>
</div>
""")

# --- routes ---
@app.route("/", methods=["GET"])
def index():
    if "user_id" in session:
        return render_template_string(INDEX_TPL, user=USERS[session["user_id"]]["username"])
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    msg = ""
    if request.method == "POST":
        uname = request.form.get("username","").strip()
        pw = request.form.get("password","")
        # naive auth: find first match
        for uid,u in USERS.items():
            if u["username"] == uname and check_password_hash(u["password_hash"], pw):
                session["user_id"] = uid
                return redirect(url_for("index"))
        msg = "Bad credentials"
    return render_template_string(LOGIN_TPL, msg=msg)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---- VULNERABLE endpoint: ID used directly, no ownership check ----
@app.route("/note/<int:note_id>")
def view_note(note_id):
    note = NOTES.get(note_id)
    if not note:
        return "Not found", 404
    # IMPORTANT: this intentionally does NOT check note['owner_id'] vs session['user_id']
    return render_template_string(NOTE_TPL, note=note)

@app.route("/my_notes")
def my_notes():
    if "user_id" not in session:
        return redirect(url_for("login"))
    uid = session["user_id"]
    # show only user's notes
    user_notes = [(nid,n) for nid,n in NOTES.items() if n["owner_id"]==uid]
    return render_template_string(MY_NOTES_TPL, user=USERS[uid]["username"], notes=user_notes)

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

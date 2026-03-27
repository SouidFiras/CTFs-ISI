from flask import Flask, request, render_template_string, send_from_directory, abort, session, redirect, url_for
import os
import tarfile
import tempfile
import secrets
from datetime import datetime

# Import the vulnerable database module
import database

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
EXTRACT_DIR = os.path.join(BASE_DIR, "extracted")
WEBROOT = os.path.join(BASE_DIR, "webroot")
FLAG_DIR = "/flag"  # place where the real flag is stored (outside webroot)
ALLOWED_EXT = {'.tar.gz', '.tgz'}

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(EXTRACT_DIR, exist_ok=True)
os.makedirs(WEBROOT, exist_ok=True)

# CSS and Base Template
BASE_STYLE = """
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Comic Sans MS', cursive, sans-serif;
        background: linear-gradient(180deg, #87CEEB 0%, #4A90E2 50%, #F4E4C1 100%);
        min-height: 100vh;
        padding: 20px;
    }
    
    .bubbles {
        position: fixed;
        width: 100%;
        height: 100%;
        top: 0;
        left: 0;
        pointer-events: none;
        overflow: hidden;
        z-index: 1;
    }
    
    .bubble {
        position: absolute;
        bottom: -100px;
        background: rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        animation: rise 10s infinite ease-in;
    }
    
    @keyframes rise {
        to {
            bottom: 110%;
            transform: translateX(100px);
        }
    }
    
    .container {
        max-width: 900px;
        margin: 0 auto;
        position: relative;
        z-index: 2;
    }
    
    .header {
        background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
        border: 5px solid #8B4513;
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    .header h1 {
        color: #fff;
        font-size: 3em;
        text-shadow: 4px 4px 0 #FF1493,
                     -2px -2px 0 #00CED1,
                     2px -2px 0 #00CED1,
                     -2px 2px 0 #00CED1;
        margin-bottom: 10px;
    }
    
    .header p {
        color: #8B4513;
        font-size: 1.2em;
        font-weight: bold;
    }
    
    .card {
        background: rgba(255, 255, 255, 0.95);
        border: 4px solid #FF6347;
        border-radius: 15px;
        padding: 30px;
        margin-bottom: 20px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.2);
    }
    
    .button-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 20px;
        margin-top: 20px;
    }
    
    .nav-button {
        background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
        border: 4px solid #FF1493;
        border-radius: 15px;
        padding: 30px 20px;
        font-size: 1.3em;
        font-weight: bold;
        color: #fff;
        cursor: pointer;
        transition: all 0.3s;
        text-decoration: none;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 10px;
        text-shadow: 2px 2px 0 rgba(0,0,0,0.3);
    }
    
    .nav-button:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 25px rgba(255, 20, 147, 0.4);
    }
    
    .emoji {
        font-size: 2em;
    }
    
    input[type="text"],
    input[type="password"],
    input[type="file"],
    textarea {
        width: 100%;
        padding: 15px;
        border: 3px solid #00CED1;
        border-radius: 10px;
        font-size: 1.1em;
        font-family: 'Comic Sans MS', cursive;
        margin: 10px 0;
    }
    
    button[type="submit"],
    .btn {
        background: linear-gradient(135deg, #FF1493 0%, #FF69B4 100%);
        border: 3px solid #FFD700;
        border-radius: 10px;
        padding: 15px 30px;
        font-size: 1.2em;
        font-weight: bold;
        color: #fff;
        cursor: pointer;
        transition: all 0.3s;
        text-shadow: 2px 2px 0 rgba(0,0,0,0.3);
    }
    
    button[type="submit"]:hover,
    .btn:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(255, 20, 147, 0.4);
    }
    
    .file-list {
        background: #FFF8DC;
        border: 3px solid #FF6347;
        border-radius: 10px;
        padding: 15px;
        margin-top: 20px;
    }
    
    .file-item {
        padding: 10px;
        margin: 5px 0;
        background: #FFE4B5;
        border-radius: 5px;
        border: 2px solid #FFA500;
    }
    
    .file-item a {
        color: #0066CC;
        text-decoration: none;
        font-weight: bold;
    }
    
    .logout-btn {
        position: absolute;
        top: 20px;
        right: 20px;
        background: #FF6347;
        border: 3px solid #FFD700;
        border-radius: 10px;
        padding: 10px 20px;
        color: #fff;
        text-decoration: none;
        font-weight: bold;
    }
    
    .message {
        padding: 15px;
        border-radius: 10px;
        margin: 15px 0;
        font-weight: bold;
        text-align: center;
    }
    
    .success {
        background: #90EE90;
        border: 3px solid #228B22;
        color: #006400;
    }
    
    .error {
        background: #FFB6C1;
        border: 3px solid #DC143C;
        color: #8B0000;
    }
    
    .sql-error {
        background: #FFF8DC;
        border: 3px solid #FFA500;
        color: #8B4513;
        font-family: 'Courier New', monospace;
        text-align: left;
        font-size: 0.9em;
    }
    
    .receipt-log {
        background: #FFF8DC;
        border: 3px solid #FFD700;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        font-family: 'Courier New', monospace;
    }
    
    .receipt-item {
        padding: 10px;
        margin: 5px 0;
        background: #FFFACD;
        border-left: 4px solid #32CD32;
    }
    
    iframe {
        width: 100%;
        height: 500px;
        border: 5px solid #FF1493;
        border-radius: 15px;
    }
</style>
"""

LOGIN_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
    <div class="bubble" style="width: 30px; height: 30px; left: 50%; animation-delay: 1s;"></div>
    <div class="bubble" style="width: 45px; height: 45px; left: 65%; animation-delay: 3s;"></div>
    <div class="bubble" style="width: 25px; height: 25px; left: 80%; animation-delay: 5s;"></div>
</div>

<div class="container">
    <div class="header">
        <h1>🍍 Bikini Bottom Security System 🍍</h1>
        <p>Mar7be bik fi Krusty Krab!</p>
    </div>
    
    <div class="card">
        <h2 style="text-align: center; color: #FF6347; margin-bottom: 20px;">🔐 Manager Login</h2>
        {% if error %}
        <div class="message error">{{ error }}</div>
        {% endif %}
        {% if sql_error %}
        <div class="message sql-error">
            <strong>🐛 Database Error:</strong><br>
            {{ sql_error }}
        </div>
        {% endif %}
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login to Krusty Krab</button>
        </form>
    </div>
</div>
"""

DASHBOARD_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
    <div class="bubble" style="width: 30px; height: 30px; left: 50%; animation-delay: 1s;"></div>
    <div class="bubble" style="width: 45px; height: 45px; left: 65%; animation-delay: 3s;"></div>
    <div class="bubble" style="width: 25px; height: 25px; left: 80%; animation-delay: 5s;"></div>
</div>

<div class="container">
    <a href="/logout" class="logout-btn">🚪 Logout</a>
    
    <div class="header">
        <h1>🍔 Krusty Krab Manager Dashboard 🍔</h1>
        <p>I'm ready! I'm ready! I'm ready!</p>
    </div>
    
    <div class="button-grid">
        <a href="/squidward" class="nav-button">
            <span class="emoji">🦑</span>
            <span>Send Message to Squidward</span>
        </a>
        
        <a href="/krabs" class="nav-button">
            <span class="emoji">🦀</span>
            <span>Review Mr. Krabs Receipts</span>
        </a>
        
        <a href="/spongebob" class="nav-button">
            <span class="emoji">🧽</span>
            <span>Send SpongeBob a Mail</span>
        </a>
        
        <a href="/patrick" class="nav-button">
            <span class="emoji">⭐</span>
            <span>Watch Patrick Sleep</span>
        </a>
    </div>
</div>
"""

SQUIDWARD_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
</div>

<div class="container">
    <a href="/dashboard" class="logout-btn">🏠 Back</a>
    
    <div class="header">
        <h1>🦑 abaath message l  Squidward 🦑</h1>
        <p>belkchi ya9rah...</p>
    </div>
    
    <div class="card">
        {% if success %}
        <div class="message success">✅ Message sent successfully! yablagh</div>
        {% endif %}
        
        <form method="POST" id="squidwardForm">
            <textarea name="message" id="messageBox" rows="8" placeholder="Type your message to Squidward here..."></textarea>
            <button type="button" onclick="sendMessage()">Send Message</button>
        </form>
    </div>
</div>

<script>
function sendMessage() {
    document.getElementById('messageBox').value = '';
    window.location.href = '/squidward?sent=1';
}
</script>
"""

KRABS_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
</div>

<div class="container">
    <a href="/dashboard" class="logout-btn">🏠 Back</a>
    
    <div class="header">
        <h1>🦀 Mr. Krabs' Financial Logs 🦀</h1>
        <p>Argh argh argh argh argh! Me money!</p>
    </div>
    
    <div class="card">
        <h3 style="color: #228B22; margin-bottom: 15px;">💰 Today's Receipts</h3>
        <div class="receipt-log">
            {% for log in logs %}
            <div class="receipt-item">{{ log }}</div>
            {% endfor %}
        </div>
    </div>
</div>
"""

SPONGEBOB_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
</div>

<div class="container">
    <a href="/dashboard" class="logout-btn">🏠 Back</a>
    
    <div class="header">
        <h1>🧽 File Processor 🧽</h1>
        <p>Upload a file for processing!</p>
    </div>
    
    <div class="card">
        <h3 style="color: #FF6347; margin-bottom: 15px;">📦 Upload Archive</h3>
        <form action="/upload" method="POST" enctype="multipart/form-data">
            <input type="file" name="archive" accept=".tar.gz,.tgz" required>
            <button type="submit">Uploadi file</button>
        </form>
        
        <div class="file-list">
            <h4 style="color: #0066CC; margin-bottom: 10px;">📂 Files in ??:</h4>
            {% if files %}
                {% for f in files %}
                <div class="file-item">
                    <a href="/web/{{ f }}" target="_blank">{{ f }}</a>
                </div>
                {% endfor %}
            {% else %}
                <p style="color: #666;">No files yet!</p>
            {% endif %}
        </div>
    </div>
</div>
"""

PATRICK_TMPL = BASE_STYLE + """
<div class="bubbles">
    <div class="bubble" style="width: 40px; height: 40px; left: 10%; animation-delay: 0s;"></div>
    <div class="bubble" style="width: 20px; height: 20px; left: 20%; animation-delay: 2s;"></div>
    <div class="bubble" style="width: 50px; height: 50px; left: 35%; animation-delay: 4s;"></div>
</div>

<div class="container">
    <a href="/dashboard" class="logout-btn">🏠 Back</a>
    
    <div class="header">
        <h1>⭐ Watch Patrick Sleep ⭐</h1>
        <p>Zzzzz... Is mayonnaise an instrument?</p>
    </div>
    
    <div class="card">
        <iframe width="560" height="315" src="https://www.youtube.com/embed/4fgLj-ICjw4?si=GK6RHCqs3BcLcAx2" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
        <p style="text-align: center; margin-top: 10px; color: #666;">
            Belkchi fama hint fl video??
        </p>
    </div>
</div>
"""

def login_required(f):
    def wrapper(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get('logged_in'):
        return redirect(url_for('dashboard'))
    
    error = None
    sql_error = None
    
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        
        # Use the vulnerable authentication function
        result = database.authenticate_user(username, password)
        
        if result.get('success'):
            session['logged_in'] = True
            session['username'] = result.get('username', 'admin')
            return redirect(url_for('dashboard'))
        else:
            # Show SQL error if present (helps CTF players)
            if 'error' in result:
                sql_error = result['error']
            else:
                error = "❌ Invalid credentials! Try again, barnacle head!"
    
    return render_template_string(LOGIN_TMPL, error=error, sql_error=sql_error)

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template_string(DASHBOARD_TMPL)

@app.route("/squidward")
@login_required
def squidward():
    success = request.args.get('sent') == '1'
    return render_template_string(SQUIDWARD_TMPL, success=success)

@app.route("/krabs")
@login_required
def krabs():
    import random
    from datetime import datetime, timedelta
    
    # Generate realistic timestamps
    now = datetime.now()
    times = [(now - timedelta(hours=random.randint(0, 8), minutes=random.randint(0, 59))).strftime("%H:%M:%S") for _ in range(15)]
    
    receipts = [
        # Fun/obvious ones
        f"🍔 {random.randint(10, 50)} Krabby Patties sold - ${random.randint(20, 100)}.{random.randint(10, 99)}",
        f"🍟 {random.randint(5, 30)} Kelp Fries sold - ${random.randint(10, 50)}.{random.randint(10, 99)}",
        f"🥤 {random.randint(5, 25)} Kelp Shakes sold - ${random.randint(15, 60)}.{random.randint(10, 99)}",
        f"💰 Total revenue: ${random.randint(200, 800)}.{random.randint(10, 99)}",
        f"💸 Squidward's hourly wage: ${random.randint(5, 10)}.{random.randint(10, 99)} (too much!)",
        f"🧽 SpongeBob's enthusiasm: PRICELESS",
        f"🔧 Spatula maintenance cost: ${random.randint(1, 5)}.{random.randint(10, 99)}",
        f"📋 Health inspection bribe: ${random.randint(50, 150)}.{random.randint(10, 99)}",
        
        # Realistic looking system logs to confuse players
        f"[{times[0]}] INFO: Database backup completed successfully - 2.3GB archived to /backup/krabs_finances_dec04.tar.gz",
        f"[{times[1]}] WARN: High CPU usage detected on web server (78%) - process 'archive_processor' consuming resources",
        f"[{times[2]}] INFO: File upload processed - archive_{random.randint(1000, 9999)}.tar.gz extracted to /app/webroot",
        f"[{times[3]}] INFO: Session started for user 'admin' from IP 10.0.{random.randint(1, 255)}.{random.randint(1, 255)}",
        f"[{times[4]}] DEBUG: Archive extraction completed - {random.randint(5, 45)} files written to webroot directory",
        f"[{times[5]}] INFO: Cleanup job executed - removed {random.randint(10, 50)} temporary files from /tmp/uploads",
        f"[{times[6]}] WARN: Disk space usage at {random.randint(65, 85)}% - /flag partition mounted read-only for protection",
        f"[{times[7]}] INFO: Nginx access log: GET /web/secret_recipe.txt - 404 Not Found",
        f"[{times[8]}] INFO: Flask application restarted - All routes initialized successfully",
        f"[{times[9]}] DEBUG: Template rendering: spongebob_upload.html rendered in {random.randint(10, 99)}ms",
        f"[{times[10]}] INFO: Security scan completed - 0 critical vulnerabilities detected (haha, sure...)",
        f"[{times[11]}] WARN: Failed login attempt detected - username: 'plankton' - IP: 192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
        f"[{times[12]}] INFO: Daily log rotation completed - archived to /var/log/krabs/access.log.{random.randint(1, 30)}",
        f"[{times[13]}] DEBUG: Path traversal check: PASSED - No suspicious patterns in filename 'krabby_patty_orders.csv'",
        f"[{times[14]}] INFO: SSL certificate valid until 2026-03-15 - Auto-renewal configured via Let's Encrypt",
    ]
    
    logs = random.sample(receipts, random.randint(10, 18))
    logs.sort(key=lambda x: x.startswith('['))  # Mix system logs with receipt logs
    return render_template_string(KRABS_TMPL, logs=logs)

@app.route("/spongebob")
@login_required
def spongebob():
    files = sorted(os.listdir(WEBROOT))
    return render_template_string(SPONGEBOB_TMPL, files=files)

@app.route("/patrick")
@login_required
def patrick():
    return render_template_string(PATRICK_TMPL)

@app.route("/web/<path:filename>")
@login_required
def webfile(filename):
    # serve files from webroot
    safe_path = os.path.join(WEBROOT, filename)
    if not os.path.isfile(safe_path):
        abort(404)
    return send_from_directory(WEBROOT, filename)

@app.route("/upload", methods=["POST"])
@login_required
def upload():
    f = request.files.get("archive")
    if not f:
        return "No file", 400
    # naive extension check
    name = f.filename or "upload"
    ext = os.path.splitext(name)[1]
    if not any(name.endswith(x) for x in ALLOWED_EXT):
        return "wrong file format , zid jarreb", 400
    # save
    tmp_path = os.path.join(UPLOAD_DIR, name)
    f.save(tmp_path)
    # naive gzip magic check (just checks first two bytes)
    with open(tmp_path, "rb") as fh:
        magic = fh.read(2)
        if magic != b'\x1f\x8b':
            return "bdit to9reb , edheka howa", 400
    # --- VULNERABLE PART ---
    # We extract archive into the webroot WITHOUT sanitizing archive member paths.
    # This is intentionally insecure for the CTF.
    try:
        with tarfile.open(tmp_path, "r:gz") as tar:
            tar.extractall(path=WEBROOT)  # vulnerable extraction
    except Exception as e:
        return f"Extraction error: {e}", 500
    return "jawk behi !!! ", 200

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

from flask import Flask, render_template, request, jsonify
import re, hashlib, sqlite3, secrets, string, math

app = Flask(__name__)
DB_PATH = "password_history.db"

# ── Database ───────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS password_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hash TEXT UNIQUE NOT NULL,
            analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit(); conn.close()

def sha256(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

def is_reused(h: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    r = conn.execute("SELECT 1 FROM password_history WHERE hash=?", (h,)).fetchone()
    conn.close(); return bool(r)

def save_hash(h: str):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("INSERT INTO password_history (hash) VALUES (?)", (h,))
        conn.commit()
    except sqlite3.IntegrityError: pass
    conn.close()

# ── Constants ──────────────────────────────────────────────
COMMON = {
    "password","123456","password123","admin","qwerty","letmein",
    "welcome","monkey","dragon","master","123456789","abc123",
    "111111","pass","root","test","guest","user","login","1234"
}

LEET = str.maketrans("aoiessAOIESS", "@01e$$@01E$$")

SUFFIXES = ["Secure","Cyber","Protect","Shield","Safe","Guard","Lock","Vault"]
SPECIALS = ["@","#","$","!","&","*"]
YEAR     = "2026"

# ── Smart Suggestions ──────────────────────────────────────
def smart_suggestions(pw: str) -> list[str]:
    """Generate 5 memorable strong suggestions derived from the original password."""
    base  = pw[:8] if len(pw) > 8 else pw
    leet  = base.translate(LEET)
    cap   = base.capitalize()
    upper = base.upper()[:3]

    def ensure_strong(s: str) -> str:
        """Guarantee the suggestion meets all 5 criteria."""
        if not re.search(r"[A-Z]", s): s = s.capitalize()
        if not re.search(r"[a-z]", s): s = s + "x"
        if not re.search(r"\d",    s): s = s + "25"
        if not re.search(r"[^a-zA-Z0-9]", s): s = s + "!"
        return s

    pool = [
        f"{leet}{SPECIALS[0]}{YEAR}",
        f"{cap}{SPECIALS[1]}{SUFFIXES[0]}",
        f"{upper}{leet}{SPECIALS[2]}{YEAR[-2:]}",
        f"{cap}{SPECIALS[3]}{SUFFIXES[1]}{YEAR}",
        f"{leet}{SPECIALS[4]}{SUFFIXES[2]}",
        f"{cap}{YEAR}{SPECIALS[5]}{SUFFIXES[3]}",
    ]

    seen = set()
    result = []
    for s in pool:
        s = ensure_strong(s)
        if s not in seen and s.lower() != pw.lower():
            seen.add(s)
            result.append(s)
        if len(result) == 5:
            break

    return result

# ── Crack Time Estimate ────────────────────────────────────
def crack_time(pw: str) -> dict:
    """Estimate crack time based on charset size and length."""
    charset = 0
    if re.search(r"[a-z]", pw): charset += 26
    if re.search(r"[A-Z]", pw): charset += 26
    if re.search(r"\d",    pw): charset += 10
    if re.search(r"[^a-zA-Z0-9]", pw): charset += 32

    if charset == 0: charset = 26
    combinations = charset ** len(pw)
    # Assume 10 billion guesses/sec (modern GPU cluster)
    guesses_per_sec = 10_000_000_000
    seconds = combinations / guesses_per_sec

    if seconds < 1:
        label, level = "Instantly", 0
    elif seconds < 60:
        label, level = "Seconds", 1
    elif seconds < 3600:
        label, level = "Minutes", 2
    elif seconds < 86400:
        label, level = "Hours", 3
    elif seconds < 2_592_000:
        label, level = "Days", 4
    elif seconds < 31_536_000:
        label, level = "Months", 5
    elif seconds < 3_153_600_000:
        label, level = "Years", 6
    else:
        label, level = "Millions of Years", 7

    return {"label": label, "level": level}   # level 0-7

# ── Password Analysis ──────────────────────────────────────
def analyze_password(pw: str) -> dict:
    checks = {
        "length":    len(pw) >= 8,
        "uppercase": bool(re.search(r"[A-Z]", pw)),
        "lowercase": bool(re.search(r"[a-z]", pw)),
        "digit":     bool(re.search(r"\d", pw)),
        "special":   bool(re.search(r"[^a-zA-Z0-9]", pw)),
    }
    score = sum(checks.values())
    if len(pw) >= 12: score += 1
    if len(pw) >= 16: score += 1

    is_common = pw.lower() in COMMON

    if is_common or score <= 2:
        strength, percent = "Weak",   25
    elif score <= 4:
        strength, percent = "Medium", 60
    else:
        strength, percent = "Strong", 100

    pw_hash = sha256(pw)
    reused  = is_reused(pw_hash)
    if not reused: save_hash(pw_hash)

    suggestions = smart_suggestions(pw) if strength != "Strong" else []

    return {
        "strength":    strength,
        "percent":     percent,
        "score":       score,
        "checks":      checks,
        "suggestions": suggestions,
        "hash":        pw_hash,
        "is_common":   is_common,
        "reused":      reused,
        "crack":       crack_time(pw),
    }

# ── Password Generator ─────────────────────────────────────
def generate_password(length: int = 16) -> str:
    alpha = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]|;:,.<>?"
    while True:
        pw = "".join(secrets.choice(alpha) for _ in range(length))
        if (re.search(r"[A-Z]", pw) and re.search(r"[a-z]", pw)
                and re.search(r"\d", pw) and re.search(r"[^a-zA-Z0-9]", pw)):
            return pw

# ── Routes ─────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    if not data or "password" not in data:
        return jsonify({"error": "No password"}), 400
    pw = data["password"]
    if len(pw) > 256:
        return jsonify({"error": "Too long"}), 400
    return jsonify(analyze_password(pw))

@app.route("/generate")
def generate():
    length = max(12, min(request.args.get("length", 16, type=int), 32))
    return jsonify({"password": generate_password(length)})

if __name__ == "__main__":
    init_db()
    print("✅  CyberGuard v2 →  http://localhost:5000")
    app.run(debug=True, port=5000)
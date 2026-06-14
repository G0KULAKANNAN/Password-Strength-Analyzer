# 🔐 CyberGuard – Password Strength Analyzer

A cybersecurity internship project that educates users about strong password practices through real-time analysis, visual feedback, and password generation.

---

## Objective

Build a web application that helps users understand password security by evaluating strength, detecting weak/common passwords, demonstrating SHA-256 hashing, and generating secure passwords.

---

## Features

- ✅ Real-time password strength analysis (Weak / Medium / Strong)
- ✅ Visual strength meter / progress bar
- ✅ Requirement checklist with pass/fail icons
- ✅ Personalized improvement suggestions
- ✅ Detection of commonly used passwords
- ✅ SHA-256 hash display (educational)
- ✅ Password reuse detection via SQLite
- ✅ Secure password generator (12–32 characters)
- ✅ One-click clipboard copy
- ✅ Show/Hide password toggle
- ✅ Mobile-responsive design
- ✅ Cybersecurity-themed dark UI

---

## Technologies Used

| Layer      | Technology          |
|------------|---------------------|
| Backend    | Python, Flask       |
| Frontend   | HTML, CSS, JavaScript (Vanilla) |
| Hashing    | hashlib (SHA-256)   |
| Validation | re (RegEx)          |
| Database   | SQLite3             |
| Security   | secrets module      |

---

## Project Structure

```
password_analyzer/
├── app.py                  # Flask backend
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── password_history.db     # Auto-generated SQLite database
├── templates/
│   └── index.html          # Main HTML page
└── static/
    ├── style.css           # Cybersecurity-themed styles
    └── script.js           # Real-time frontend logic
```

---

## Installation & Setup

```bash
# 1.the project path
cd password-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python app.py

# 4. Open in browser
# http://localhost:5000
```

---

## Usage

1. Type any password in the input field
2. Strength updates in real-time
3. Green checkmarks appear as requirements are met
4. SHA-256 hash is shown for educational purposes
5. Click **Generate Password** to create a secure random password
6. Use the slider to adjust length (12–32 characters)
7. Click **Copy** to copy to clipboard

---

## Screenshots

> Add screenshots of the app here after running it locally.

- `screenshots/main-ui.png`
- `screenshots/strong-password.png`
- `screenshots/weak-password.png`
- `screenshots/generator.png`

---

## Learning Outcomes

- Understanding password security requirements
- How SHA-256 hashing works (one-way function)
- Why common passwords are dangerous
- Flask REST API design
- SQLite for lightweight data storage
- Vanilla JS for real-time UI updates
- Responsive CSS design for security tools

---

## Future Enhancements

- [ ] Have I Been Pwned API integration (check breach databases)
- [ ] Password entropy calculation
- [ ] Export password list (encrypted)
- [ ] User login with session-based history
- [ ] Dark/Light mode toggle
- [ ] Password expiry reminder

---

## Disclaimer

This application does **not** permanently store any plaintext passwords. Only SHA-256 hashes are stored locally in SQLite for reuse detection. This project is intended for educational purposes only.

---

**Author:** GokulaKannan  
**Purpose:** Cybersecurity Internship Project – 2025

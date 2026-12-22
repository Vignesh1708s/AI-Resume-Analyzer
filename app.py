
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PyPDF2 import PdfReader
from dotenv import load_dotenv
import re
import psycopg2
import os
import traceback

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

print("DATABASE_URL loaded:", bool(os.getenv("DATABASE_URL")))

# ==========================================
# 2. DATABASE CONNECTION
# ==========================================


def get_db_connection():

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL not found in .env")

    database_url = database_url.strip()

    # Remove accidental duplicate variable prefix
    if database_url.startswith("DATABASE_URL="):
        database_url = database_url.replace(
            "DATABASE_URL=", "", 1
        )

    if not database_url.startswith(
        ("postgresql://", "postgres://")
    ):
        raise ValueError("Invalid PostgreSQL connection URL")

    return psycopg2.connect(
        dsn=database_url,
        sslmode="require",
        connect_timeout=15
    )

# ==========================================
# 3. FLASK APPLICATION
# ==========================================

app = Flask(__name__)
CORS(app)

# ==========================================
# 4. LOAD TECHNICAL SKILLS
# ==========================================

SKILLS_FILE = os.path.join(BASE_DIR, "skills.txt")

with open(SKILLS_FILE, "r", encoding="utf-8") as file:
    SKILLS = [
        line.strip()
        for line in file
        if line.strip()
    ]


# ==========================================
# 5. JOB ROLES
# ==========================================

JOB_ROLES = {

    "Java Developer": [
        "Java", "Spring Boot", "MySQL"
    ],

    "Frontend Developer": [
        "HTML", "CSS", "JavaScript"
    ],

    "Python Developer": [
        "Python", "Flask"
    ],

    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "Java", "MySQL"
    ],

    "C Programmer": [
        "c"
    ],

    "Software Developer": [
        "C", "C++", "Java"
    ]

}


# ==========================================
# 6. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return send_from_directory(
        os.path.join(BASE_DIR, "frontend"),
        "front.html"
    )


# ==========================================
# 7. CSS FILE
# ==========================================

@app.route("/style.css")
def style():

    return send_from_directory(
        os.path.join(BASE_DIR, "frontend"),
        "style.css"
    )


# ==========================================
# 8. JAVASCRIPT FILE
# ==========================================

@app.route("/script.js")
def script():

    return send_from_directory(
        os.path.join(BASE_DIR, "frontend"),
        "script.js"
    )


# ==========================================
# 9. RESUME ANALYSIS
# ==========================================

@app.route("/analyze", methods=["POST"])
def analyze_resume():

    try:

        # Check uploaded file
        if "file" not in request.files:

            return jsonify({
                "error": "No file uploaded"
            }), 400

        file = request.files["file"]

        if file.filename == "":

            return jsonify({
                "error": "No file selected"
            }), 400

        if not file.filename.lower().endswith(".pdf"):

            return jsonify({
                "error": "Please upload a PDF file"
            }), 400

        # ==================================
        # 10. EXTRACT PDF TEXT
        # ==================================

        reader = PdfReader(file)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        if not text.strip():

            return jsonify({
                "error": "Could not extract text from PDF"
            }), 400

        # ==================================
        # 11. NAME EXTRACTION
        # ==================================

        lines = text.split("\n")

        name = "Not Found"

        for line in lines:

            line = line.strip()

            if 2 < len(line) < 30:

                name = line
                break

        # ==================================
        # 12. EMAIL EXTRACTION
        # ==================================

        email = "Not Found"

        email_match = re.search(
            r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
            text
        )

        if email_match:
            email = email_match.group()

        # ==================================
        # 13. PHONE EXTRACTION
        # ==================================

        phone = "Not Found"

        phone_match = re.search(
            r"\b\d{10}\b",
            text
        )

        if phone_match:
            phone = phone_match.group()

        # ==================================
        # 14. SKILL DETECTION
        # ==================================

        detected_skills = []

        resume_text = text.lower().replace(" ", "")

        for skill in SKILLS:

            if skill.lower().replace(" ", "") in resume_text:

                detected_skills.append(skill)

        # ==================================
        # 15. RESUME SCORE
        # ==================================

        score = len(detected_skills) * 10

        if score > 100:
            score = 100

        # ==================================
        # 16. MISSING SKILLS
        # ==================================

        missing_skills = [

            skill for skill in SKILLS

            if skill not in detected_skills

        ]

        # ==================================
        # 17. JOB RECOMMENDATIONS
        # ==================================

        recommended_jobs = []

        detected_lower = {

            skill.lower()

            for skill in detected_skills

        }

        for role, required_skills in JOB_ROLES.items():

            match_count = 0

            for skill in required_skills:

                if skill.lower() in detected_lower:

                    match_count += 1

            if match_count >= 2:

                recommended_jobs.append(role)

        # ==================================
        # 18. FEEDBACK GENERATION
        # ==================================

        feedback = []

        if score >= 80:

            strength = "Excellent 🟢"

            feedback.append("Excellent Resume")

        elif score >= 50:

            strength = "Good 🟡"

            feedback.append("Good Resume")

        elif score >= 40:

            strength = "Average 🟠"

            feedback.append("Add more technical skills")

        else:

            strength = "Needs Improvement 🔴"

            feedback.append("Improve your technical skills")

        if len(missing_skills) > 0:

            feedback.append(
                "Learn more in-demand skills"
            )

        # ==================================
        # 19. SAVE DATA TO SUPABASE
        # ==================================

        conn = None
        cursor = None

        try:

            conn = get_db_connection()

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO resumes
                (name, email, phone, score, strength, skills)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,

                (
                    name,
                    email,
                    phone,
                    score,
                    strength,
                    ",".join(detected_skills)
                )

            )

            conn.commit()

            print("Resume saved successfully!")

        finally:

            if cursor is not None:
                cursor.close()

            if conn is not None:
                conn.close()

        # ==================================
        # 20. RETURN JSON RESPONSE
        # ==================================

        return jsonify({

            "name": name,

            "email": email,

            "phone": phone,

            "strength": strength,

            "score": score,

            "skills": detected_skills,

            "missing_skills": missing_skills[:5],

            "jobs": recommended_jobs,

            "feedback": feedback

        }), 200

    # ==================================
    # 21. ERROR HANDLING
    # ==================================

    except Exception as e:

        print("\n========== BACKEND ERROR ==========")

        traceback.print_exc()

        print("===================================\n")

        return jsonify({

            "error": str(e)

        }), 500


# ==========================================
# 22. RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True

    )


@app.route("/resumes", methods=["GET"])
def get_resumes():

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name, email, phone, score, strength, skills
            FROM resumes
            ORDER BY id DESC
        """)

        rows = cursor.fetchall()

        resumes = []

        for row in rows:
            resumes.append({
                "name": row[0],
                "email": row[1],
                "phone": row[2],
                "score": row[3],
                "strength": row[4],
                "skills": row[5]
            })

        return jsonify(resumes)

    except Exception as e:
        print("FETCH ERROR:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
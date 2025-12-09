import os
from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import PyPDF2

from google import genai  # Gemini SDK

# Load .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  # <-- FIXED

if not GEMINI_API_KEY:
    raise Exception("❌ API KEY NOT FOUND! Add GEMINI_API_KEY in .env file")

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text


def build_prompt(pdf_text: str, num_questions: int = 20) -> str:
    return f"""
You are an expert exam question selector.
From the given question bank, choose the TOP {num_questions} MOST IMPORTANT questions.

Rules:
- Questions must be meaningful and complete
- Avoid duplicate or similar questions
- Return only the questions as a numbered list
- No explanations

Question Bank:
--------------
{pdf_text}
"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result_page():
    # Save form data to session via POST forwarding
    request_data = request.form.to_dict(flat=True)
    request.files["pdf"].save("uploads/temp.pdf")

    # Store details in hidden global var
    global form_data
    form_data = request_data

    return render_template("result.html")


@app.route("/api/important-questions", methods=["POST"])
def get_important_questions():
    filepath = "uploads/temp.pdf"
    if not os.path.exists(filepath):
        return jsonify({"error": "No PDF saved"}), 400

    num_q = form_data.get("num_questions", "50")
    try:
        num_q = int(num_q)
    except:
        num_q = 50

    pdf_text = extract_text_from_pdf(filepath)

    if len(pdf_text) > 15000:
        pdf_text = pdf_text[:15000]

    prompt = build_prompt(pdf_text, num_questions=num_q)

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        result = response.text
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"important_questions": result})


if __name__ == "__main__":
    app.run(debug=True)

import os
import re
from difflib import SequenceMatcher

import PyPDF2
import pytesseract
from flask import Flask, jsonify, request
from pdf2image import convert_from_path

app = Flask(__name__)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ------------------ PDF PARSER ------------------
def pdf_parse(filePath):
    text = ""

    # Step-1 Try PyPDF2
    with open(filePath, "rb") as f:
        pdfReader = PyPDF2.PdfReader(f)
        for page in pdfReader.pages:
            textExtracted = page.extract_text()
            if textExtracted:
                text += textExtracted

    # Step-2 If no text found, try OCR
    if not text.strip():
        images = convert_from_path(filePath)
        for img in images:
            text += pytesseract.image_to_string(img)

    return text

# ------------------ ANALYZER ------------------
def analyze_resume(resume_text, job_post):
    # Example required skills from job post
    # In real case → extract using NLP, but abhi simple lowercase keyword matching karenge
    required_skills = {"python", "flask", "machine learning", "sql", "react", "django", "javascript"}

    # Resume skills detection
    resume_skills = set()
    for skill in required_skills:
        if skill.lower() in resume_text.lower():
            resume_skills.add(skill)

    missing_skills = required_skills - resume_skills

    # Experience check
    exp_pattern = re.findall(r'(\d+)\+?\s*years?', resume_text.lower())
    resume_exp = int(exp_pattern[0]) if exp_pattern else 0

    job_exp_pattern = re.findall(r'(\d+)\+?\s*years?', job_post.lower())
    required_exp = int(job_exp_pattern[0]) if job_exp_pattern else 0

    # Simple match score (based on skills)
    match_score = int((len(resume_skills) / len(required_skills)) * 100)

    return {
        "matched_skills": list(resume_skills),
        "missing_skills": list(missing_skills),
        "resume_experience": resume_exp,
        "required_experience": required_exp,
        "match_score": match_score,
        "suggestions": generate_suggestions(missing_skills, resume_exp, required_exp)
    }

# ------------------ Suggestions Generator ------------------
def generate_suggestions(missing_skills, resume_exp, required_exp):
    suggestions = []

    if missing_skills:
        suggestions.append(f"Add these missing skills to your resume: {', '.join(missing_skills)}")

    if resume_exp < required_exp:
        suggestions.append(f"You have {resume_exp} years of experience, but the job requires {required_exp}+ years.")

    if not suggestions:
        suggestions.append("Your resume looks strong! Tailor it to the job description for even better results.")

    return suggestions

# ------------------ Flask Route ------------------
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    file_path = data.get("path")
    job_post = data.get("post")

    resume_text = pdf_parse(file_path)
    analysis = analyze_resume(resume_text, job_post)

    return jsonify({
        "extracted_text": resume_text,
        "analysis": analysis
    })

if __name__ == "__main__":
    app.run(port=8000, debug=True)

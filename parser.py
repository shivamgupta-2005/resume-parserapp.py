import spacy
import pdfplumber
import docx
import re

nlp = spacy.load("en_core_web_sm")

def extract_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def extract_from_docx(path):
    doc = docx.Document(path)
    return "\n".join([p.text for p in doc.paragraphs])

def extract_info(text):
    doc = nlp(text)

    # Extract email
    email = None
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    if match:
        email = match.group(0)

    # Extract name (first proper noun chunk)
    name = None
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text
            break

    # Extract skills (simple keywords check)
    skills = []
    skill_keywords = ["Python", "Java", "SQL", "C++", "HTML", "CSS", "JavaScript", "Machine Learning", "Data Science"]
    for word in skill_keywords:
        if word.lower() in text.lower():
            skills.append(word)

    # Extract education (simple keyword search)
    education = []
    edu_keywords = ["B.Tech", "B.Sc", "M.Tech", "M.Sc", "Bachelor", "Master", "PhD"]
    for word in edu_keywords:
        if word.lower() in text.lower():
            education.append(word)

    return {
        "name": name,
        "email": email,
        "skills": ", ".join(skills),
        "education": ", ".join(education)
    }

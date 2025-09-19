import os
from flask import Flask, render_template, request
from db import db, Candidate
from parser import extract_from_pdf, extract_from_docx, extract_info

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///candidates.db"
app.config["UPLOAD_FOLDER"] = "uploads"
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        file = request.files["resume"]
        if file:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)

            # Extract text
            if filepath.endswith(".pdf"):
                text = extract_from_pdf(filepath)
            elif filepath.endswith(".docx"):
                text = extract_from_docx(filepath)
            else:
                return "Unsupported file format"

            # Extract info
            data = extract_info(text)

            new_candidate = Candidate(
                name=data["name"],
                email=data["email"],
                skills=data["skills"],
                education=data["education"]
            )
            db.session.add(new_candidate)
            db.session.commit()

            return render_template("index.html", candidate=data)

    return render_template("index.html", candidate=None)

if __name__ == "__main__":
    app.run(debug=True)

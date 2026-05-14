from flask import Flask, request, render_template_string, send_file
from pypdf import PdfReader, PdfWriter
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
MERGED_FOLDER = "merged"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MERGED_FOLDER, exist_ok=True)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>PDF Merger</title>

    <style>
        body{
            font-family: Arial;
            background-color: #f4f4f4;
            text-align: center;
            padding-top: 50px;
        }

        .container{
            background: white;
            width: 400px;
            margin: auto;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0px 0px 10px rgba(0,0,0,0.2);
        }

        button{
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        button:hover{
            background-color: #0056b3;
        }
    </style>
</head>

<body>

<div class="container">

    <h1>PDF Merger</h1>

    <form method="POST" enctype="multipart/form-data">

        <input type="file" name="pdfs" multiple required>

        <br><br>

        <button type="submit">Merge PDFs</button>

    </form>

</div>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        files = request.files.getlist("pdfs")

        writer = PdfWriter()

        added = 0

        for file in files:
            if not file or not file.filename:
                continue

            if file.filename.lower().endswith(".pdf"):
                try:
                    reader = PdfReader(file.stream)
                except Exception:
                    # fallback: save to disk and read from file
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(UPLOAD_FOLDER, filename)
                    file.save(filepath)
                    reader = PdfReader(filepath)

                for page in reader.pages:
                    writer.add_page(page)

                added += 1

        if added == 0:
            return "No valid PDF files uploaded.", 400

        merged_pdf_path = os.path.join(MERGED_FOLDER, "merged.pdf")

        with open(merged_pdf_path, "wb") as out_f:
            writer.write(out_f)

        return send_file(merged_pdf_path, as_attachment=True, mimetype="application/pdf")

    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(debug=True)
import json
import os
import time

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models import Document
from app.services.pdf_service import extract_text
from app.services.ai_service import analyze


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    return redirect(url_for("auth.login"))


@dashboard_bp.route("/dashboard")
@login_required
def index():

    documents = (
        Document.query
        .filter_by(user_id=current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )

    return render_template(
        "dashboard.html",
        documents=documents
    )


@dashboard_bp.route("/upload", methods=["POST"])
@login_required
def upload():

    # -----------------------------
    # 1. Get uploaded file
    # -----------------------------

    f = request.files.get("file")

    if not f or not f.filename:
        flash("Please select a PDF.")
        return redirect(url_for("dashboard.index"))

    # -----------------------------
    # 2. Check PDF
    # -----------------------------

    if not f.filename.lower().endswith(".pdf"):
        flash("Only PDF files are allowed.")
        return redirect(url_for("dashboard.index"))

    # -----------------------------
    # 3. Create user upload folder
    # -----------------------------

    folder = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        str(current_user.id)
    )

    os.makedirs(folder, exist_ok=True)

    # -----------------------------
    # 4. Secure filename
    # -----------------------------

    safe_filename = secure_filename(f.filename)

    filename = f"{int(time.time())}_{safe_filename}"

    path = os.path.join(
        folder,
        filename
    )

    # -----------------------------
    # 5. Save PDF
    # -----------------------------

    f.save(path)

    try:

        # -----------------------------
        # 6. Extract text from PDF
        # -----------------------------

        text = extract_text(path)

        if not text.strip():
            raise ValueError(
                "No readable text was found in this PDF."
            )

        # -----------------------------
        # 7. Analyze PDF
        # -----------------------------

        result = analyze(text)

        # -----------------------------
        # 8. Convert AI result
        #    Lists -> JSON strings
        # -----------------------------

        summary_json = json.dumps(
            result.get("summary", []),
            ensure_ascii=False
        )

        topics_json = json.dumps(
            result.get("topics", []),
            ensure_ascii=False
        )

        questions_json = json.dumps(
            result.get("questions", []),
            ensure_ascii=False
        )

        mcqs_json = json.dumps(
            result.get("mcqs", []),
            ensure_ascii=False
        )

        # -----------------------------
        # 9. Create database document
        # -----------------------------

        document = Document(
            filename=safe_filename,

            # IMPORTANT:
            # summary is stored as JSON string
            summary=summary_json,

            topics_json=topics_json,

            questions_json=questions_json,

            mcqs_json=mcqs_json,

            word_count=len(text.split()),

            user_id=current_user.id
        )

        # -----------------------------
        # 10. Save to database
        # -----------------------------

        db.session.add(document)

        db.session.commit()

        # -----------------------------
        # 11. Open result page
        # -----------------------------

        return redirect(
            url_for(
                "dashboard.document",
                document_id=document.id
            )
        )

    except Exception as e:

        # -----------------------------
        # Delete uploaded file
        # if analysis fails
        # -----------------------------

        if os.path.exists(path):
            os.remove(path)

        # -----------------------------
        # Rollback database
        # -----------------------------

        db.session.rollback()

        flash(f"Analysis failed: {e}")

        return redirect(
            url_for("dashboard.index")
        )


@dashboard_bp.route("/document/<int:document_id>")
@login_required
def document(document_id):

    # -----------------------------
    # Find user's document
    # -----------------------------

    d = (
        Document.query
        .filter_by(
            id=document_id,
            user_id=current_user.id
        )
        .first_or_404()
    )

    # -----------------------------
    # Convert JSON strings
    # back into Python lists
    # -----------------------------

    try:

        summary_points = json.loads(d.summary)

    except (json.JSONDecodeError, TypeError):

        # Compatibility with old documents
        summary_points = [d.summary] if d.summary else []


    try:

        topics = json.loads(d.topics_json)

    except (json.JSONDecodeError, TypeError):

        topics = []


    try:

        questions = json.loads(d.questions_json)

    except (json.JSONDecodeError, TypeError):

        questions = []


    try:

        mcqs = json.loads(d.mcqs_json)

    except (json.JSONDecodeError, TypeError):

        mcqs = []


    # -----------------------------
    # Send everything to HTML
    # -----------------------------

    return render_template(
        "document.html",

        doc=d,

        summary_points=summary_points,

        topics=topics,

        questions=questions,

        mcqs=mcqs
    )


@dashboard_bp.route(
    "/delete/<int:document_id>",
    methods=["POST"]
)
@login_required
def delete(document_id):

    # -----------------------------
    # Find document
    # -----------------------------

    d = (
        Document.query
        .filter_by(
            id=document_id,
            user_id=current_user.id
        )
        .first_or_404()
    )

    # -----------------------------
    # Delete from database
    # -----------------------------

    db.session.delete(d)

    db.session.commit()

    flash("Document deleted.")

    return redirect(
        url_for("dashboard.index")
    )
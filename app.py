import os
import uuid
import json
import secrets
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SMARTCIVIC_SECRET", "smartcivic-temp-secret")

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

USERS = {
    "citizen1": {"password": "citizen123", "role": "user", "name": "Citizen Reporter"},
    "citizen2": {"password": "user123", "role": "user", "name": "Urban Resident"},
    "road_officer": {"password": "road123", "role": "department", "name": "Road Works Officer", "department": "Road Works"},
    "waste_officer": {"password": "waste123", "role": "department", "name": "Waste Management Officer", "department": "Waste Management"},
    "drain_officer": {"password": "drain123", "role": "department", "name": "Drainage Officer", "department": "Drainage"},
    "water_officer": {"password": "water123", "role": "department", "name": "Water Services Officer", "department": "Water Services"},
    "lighting_officer": {"password": "light123", "role": "department", "name": "Lighting Officer", "department": "Lighting"},
    "host_admin": {"password": "host123", "role": "host", "name": "Host Administrator", "region": "Central Region"},
    "north_officer": {"password": "north123", "role": "officer", "name": "North Sector Officer", "region": "North Sector"},
    "south_officer": {"password": "south123", "role": "officer", "name": "South Sector Officer", "region": "South Sector"},
}

ROLE_LABELS = {
    "user": "Citizen",
    "department": "Department Official",
    "host": "Host Administrator",
    "officer": "Regional Officer",
}

DEPARTMENTS = {
    "Road Works": "Road Maintenance Department",
    "Waste Management": "Sanitation Department",
    "Drainage": "Public Works Department",
    "Water Services": "Water Supply Department",
    "Lighting": "Electrical Services Department",
    "General Services": "Citizen Care Department",
}

APP_NAME = "SmartCivic"
PORTAL_TAGLINE = "Modern civic reporting portal"

ISSUE_SUGGESTIONS = [
    {
        "type": "Road Works",
        "title": "Pothole / Road Damage",
        "description": "Large pothole on the main road causing vehicle damage.",
        "image": "images/issue_road.svg",
    },
    {
        "type": "Waste Management",
        "title": "Garbage Overflow",
        "description": "Trash bins overflowing and litter spread across the street.",
        "image": "images/issue_waste.svg",
    },
    {
        "type": "Drainage",
        "title": "Blocked Drainage",
        "description": "Stormwater drain blocked, causing standing water and flooding.",
        "image": "images/issue_drainage.svg",
    },
    {
        "type": "Water Services",
        "title": "Water Leakage",
        "description": "Burst pipe leaking water near the sidewalk.",
        "image": "images/issue_water.svg",
    },
    {
        "type": "Lighting",
        "title": "Street Light Failure",
        "description": "Street lamp not working at night, creating a dark area.",
        "image": "images/issue_lighting.svg",
    },
]

STATUS_OPTIONS = ["Received", "In Progress", "Resolved", "Needs Review"]
COMPLAINTS = []

KEYWORDS = {
    "Road Works": ["pothole", "road", "asphalt", "crack", "damage", "surface"],
    "Waste Management": ["garbage", "trash", "litter", "dump", "bin", "waste"],
    "Drainage": ["drain", "sewer", "blockage", "waterlogging", "overflow"],
    "Water Services": ["leak", "pipe", "water", "faucet", "seepage"],
    "Lighting": ["light", "lamp", "streetlight", "bulb", "darkness"],
}

REGIONS = ["North Sector", "South Sector", "East Sector", "West Sector", "Central Region"]


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def classify_issue(description: str, filename: str):
    text = " ".join([description or "", filename or ""]).lower()
    for category, keywords in KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category, keyword
    return "General Services", "auto"


def build_location(data):
    try:
        return {
            "latitude": float(data.get("latitude")),
            "longitude": float(data.get("longitude")),
        }
    except (TypeError, ValueError):
        return None


def region_for_location(location):
    lat = location["latitude"]
    lng = location["longitude"]
    if lat >= 22.5:
        return "North Sector"
    if lat <= 15.5:
        return "South Sector"
    if lng >= 82:
        return "East Sector"
    if lng <= 75:
        return "West Sector"
    return "Central Region"


def get_active_user():
    username = session.get("username")
    if not username:
        return None
    user = USERS.get(username)
    if not user:
        return None
    return {"username": username, **user}


@app.context_processor
def inject_user():
    user = get_active_user()
    return {
        "app_name": APP_NAME,
        "portal_tagline": PORTAL_TAGLINE,
        "current_user": user,
        "role_labels": ROLE_LABELS,
        "issue_suggestions": ISSUE_SUGGESTIONS,
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    if get_active_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = USERS.get(username)
        if user and user["password"] == password:
            session["username"] = username
            flash(f"Welcome back, {user['name']}.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials. Please enter a valid temporary login account.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit_complaint():
    user = get_active_user()
    description = request.form.get("description", "").strip()
    reporter_name = request.form.get("reporter_name", "").strip()
    if not reporter_name:
        reporter_name = user["name"] if user else "Guest Reporter"
    issue_type = request.form.get("issue_type", "")
    location = build_location(request.form)
    if not description:
        flash("Please describe the issue before submitting.", "danger")
        return redirect(url_for("index"))
    if not location:
        flash("Please capture your live coordinates before submitting.", "danger")
        return redirect(url_for("index"))

    complaint_id = str(uuid.uuid4())
    image_filename = None
    photo = request.files.get("photo")
    if photo and allowed_file(photo.filename):
        safe_name = secure_filename(photo.filename)
        image_filename = f"{complaint_id}_{safe_name}"
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))

    predicted_category, matched_keyword = classify_issue(description, image_filename or "")
    final_category = issue_type or predicted_category
    assigned_department = DEPARTMENTS.get(final_category, DEPARTMENTS["General Services"])
    region = region_for_location(location)

    complaint = {
        "id": complaint_id,
        "share_token": secrets.token_urlsafe(16),
        "description": description,
        "issue_type": final_category,
        "department": assigned_department,
        "confidence": f"keyword match: {matched_keyword}",
        "location": location,
        "region": region,
        "photo": image_filename,
        "reported_by": user["username"] if user else "anonymous",
        "reported_name": reporter_name,
        "status": "Received",
        "assigned_at": datetime.utcnow().isoformat() + "Z",
        "submitted_at": datetime.utcnow().isoformat() + "Z",
    }
    COMPLAINTS.insert(0, complaint)
    flash("Complaint submitted successfully. It has been routed to the correct department.", "success")
    return redirect(url_for("index"))


@app.route("/referral")
def referral():
    try:
        with open(os.path.join(app.root_path, "data", "referral_images.json")) as f:
            referral_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        referral_data = []
    return render_template("referral.html", referral_images=referral_data)


@app.route("/share/<share_token>")
def view_shared_complaint(share_token):
    complaint = next((c for c in COMPLAINTS if c.get("share_token") == share_token), None)
    if not complaint:
        flash("Shared complaint not found.", "danger")
        return redirect(url_for("index"))
    return render_template("shared_complaint.html", complaint=complaint)


@app.route("/gallery")
def gallery():
    return render_template("gallery.html")


@app.route("/dashboard")
def dashboard():
    user = get_active_user()
    if not user:
        return redirect(url_for("login"))

    if user["role"] == "user":
        user_complaints = [c for c in COMPLAINTS if c["reported_by"] == user["username"]]
        summary = {
            "total": len(user_complaints),
            "pending": sum(1 for c in user_complaints if c["status"] != "Resolved"),
            "resolved": sum(1 for c in user_complaints if c["status"] == "Resolved"),
            "current": len(user_complaints),
        }
        return render_template("dashboard_user.html", complaints=user_complaints, summary=summary)

    if user["role"] == "department":
        dept_name = user.get("department", "Unknown Department")
        dept_complaints = [c for c in COMPLAINTS if c["department"] == DEPARTMENTS.get(dept_name, dept_name)]
        summary = {
            "total": len(dept_complaints),
            "received": sum(1 for c in dept_complaints if c["status"] == "Received"),
            "in_progress": sum(1 for c in dept_complaints if c["status"] == "In Progress"),
            "resolved": sum(1 for c in dept_complaints if c["status"] == "Resolved"),
            "department": dept_name,
        }
        return render_template("dashboard_department.html", complaints=dept_complaints, summary=summary)

    region_complaints = [c for c in COMPLAINTS if c["region"] == user.get("region")]
    summary = {
        "total": len(region_complaints),
        "region": user.get("region"),
        "by_department": {dept_name: sum(1 for c in region_complaints if c["department"] == dept_name) for dept_name in DEPARTMENTS.values()},
        "by_status": {status: sum(1 for c in region_complaints if c["status"] == status) for status in STATUS_OPTIONS},
    }
    if user["role"] == "host":
        return render_template("dashboard_host.html", complaints=region_complaints, summary=summary)
    return render_template("dashboard_officer.html", complaints=region_complaints, summary=summary)


@app.route("/complaint/<complaint_id>/update", methods=["POST"])
def update_complaint_status(complaint_id):
    user = get_active_user()
    if not user or user["role"] not in {"department", "host", "officer"}:
        flash("You are not authorized to update complaint status.", "danger")
        return redirect(url_for("dashboard"))

    new_status = request.form.get("new_status")
    if new_status not in STATUS_OPTIONS:
        flash("Invalid status selected.", "danger")
        return redirect(url_for("dashboard"))

    complaint = next((c for c in COMPLAINTS if c["id"] == complaint_id), None)
    if complaint:
        complaint["status"] = new_status
        flash("Complaint status updated.", "success")
    else:
        flash("Complaint not found.", "danger")

    return redirect(url_for("dashboard"))


@app.route("/complaints")
def list_complaints():
    return jsonify({"complaints": COMPLAINTS})


@app.route("/demo-complaint")
def create_demo_complaint():
    """Demo endpoint to create a test complaint with shareable link"""
    complaint = {
        "id": str(uuid.uuid4()),
        "share_token": secrets.token_urlsafe(16),
        "description": "Major pothole on Main Street causing vehicle damage and safety hazards",
        "issue_type": "Road Works",
        "department": DEPARTMENTS.get("Road Works", DEPARTMENTS["General Services"]),
        "confidence": "keyword match: pothole",
        "location": {
            "latitude": 28.6139,
            "longitude": 77.2090,
        },
        "region": "North Sector",
        "photo": None,
        "reported_by": "anonymous",
        "reported_name": "Demo Reporter",
        "status": "Received",
        "assigned_at": datetime.utcnow().isoformat() + "Z",
        "submitted_at": datetime.utcnow().isoformat() + "Z",
    }
    COMPLAINTS.insert(0, complaint)
    return jsonify({
        "success": True,
        "share_token": complaint["share_token"],
        "share_url": f"/share/{complaint['share_token']}",
        "complaint_id": complaint["id"]
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

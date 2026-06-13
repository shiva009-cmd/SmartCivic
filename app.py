import os
import uuid
import json
import secrets
import hashlib
import random
import math
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SMARTCIVIC_SECRET", "smartcivic-ai-x-2026")

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "mp4", "webm"}

USERS = {
    "citizen1": {"password": "citizen123", "role": "user", "name": "Arjun Verma", "points": 1450, "badges": ["Gold Reporter", "Verified Hero"]},
    "citizen2": {"password": "user123", "role": "user", "name": "Priya Singh", "points": 980, "badges": ["Silver Badge", "Community Leader"]},
    "road_officer": {"password": "road123", "role": "department", "name": "Road Works Command", "department": "Road Works"},
    "waste_officer": {"password": "waste123", "role": "department", "name": "Sanitation Command", "department": "Waste Management"},
    "drain_officer": {"password": "drain123", "role": "department", "name": "Drainage Command", "department": "Drainage"},
    "water_officer": {"password": "water123", "role": "department", "name": "Water Services Command", "department": "Water Services"},
    "lighting_officer": {"password": "light123", "role": "department", "name": "Electrical Command", "department": "Lighting"},
    "host_admin": {"password": "host123", "role": "host", "name": "National Command Administrator", "region": "Central Region"},
    "north_officer": {"password": "north123", "role": "officer", "name": "North Sector Commander", "region": "North Sector"},
    "south_officer": {"password": "south123", "role": "officer", "name": "South Sector Commander", "region": "South Sector"},
}

ROLE_LABELS = {
    "user": "Citizen",
    "department": "Department Command",
    "host": "National Administrator",
    "officer": "Regional Commander",
}

DEPARTMENTS = {
    "Road Works": "Road Maintenance Department",
    "Waste Management": "Sanitation Department",
    "Drainage": "Public Works Department",
    "Water Services": "Water Supply Department",
    "Lighting": "Electrical Services Department",
    "General Services": "Citizen Care Department",
    "Traffic": "Traffic Management Department",
    "Environment": "Environmental Protection Department",
    "Parks": "Parks & Recreation Department",
}

APP_NAME = "SmartCivic AI X"
PORTAL_TAGLINE = "The Operating System for Future Cities"

ISSUE_SUGGESTIONS = [
    {"type": "Road Works", "title": "Pothole / Road Damage", "description": "Large pothole on the main road causing vehicle damage.", "icon": "road"},
    {"type": "Waste Management", "title": "Garbage Overflow", "description": "Trash bins overflowing and litter spread across the street.", "icon": "trash"},
    {"type": "Drainage", "title": "Blocked Drainage", "description": "Stormwater drain blocked, causing standing water and flooding.", "icon": "drain"},
    {"type": "Water Services", "title": "Water Leakage", "description": "Burst pipe leaking water near the sidewalk.", "icon": "water"},
    {"type": "Lighting", "title": "Street Light Failure", "description": "Street lamp not working at night, creating a dark area.", "icon": "light"},
    {"type": "Traffic", "title": "Traffic Signal Failure", "description": "Traffic signal not functioning, causing major congestion.", "icon": "traffic"},
    {"type": "Environment", "title": "Illegal Dumping", "description": "Hazardous waste illegally dumped near residential area.", "icon": "env"},
    {"type": "Parks", "title": "Tree Fall / Hazard", "description": "Large tree fallen across park pathway after storm.", "icon": "park"},
]

STATUS_OPTIONS = ["Received", "In Progress", "Resolved", "Needs Review", "Assigned"]
COMPLAINTS = []

SENSORS = [
    {"id": "BIN-308", "type": "Garbage Sensor", "level": "78", "temp": "28", "health": "Active", "loc": [28.6295, 77.2185], "status": "Warning", "unit": "%"},
    {"id": "LGT-910", "type": "Smart Pole", "level": "60", "power": "140", "health": "Active", "loc": [28.6145, 77.2285], "status": "Normal", "unit": "W"},
    {"id": "FLD-042", "type": "Drainage Sensor", "level": "32", "flow": "2.4", "health": "Active", "loc": [28.6542, 77.2299], "status": "Normal", "unit": "cm"},
    {"id": "AQI-112", "type": "Air Quality Node", "level": "184", "health": "Active", "loc": [28.5396, 77.1544], "status": "Moderate", "unit": "AQI"},
    {"id": "WTR-502", "type": "Flow Meter", "level": "42", "pressure": "4.2", "health": "Active", "loc": [28.5911, 77.0611], "status": "Normal", "unit": "bar"},
    {"id": "BIN-102", "type": "Garbage Sensor", "level": "23", "temp": "26", "health": "Active", "loc": [28.6312, 77.2210], "status": "Normal", "unit": "%"},
    {"id": "LGT-412", "type": "Smart Pole", "level": "0", "power": "0", "health": "Needs Repair", "loc": [28.6410, 77.2050], "status": "Critical", "unit": "W"},
    {"id": "NSE-021", "type": "Noise Sensor", "level": "78", "health": "Active", "loc": [28.6250, 77.2100], "status": "Normal", "unit": "dB"},
    {"id": "TRF-007", "type": "Traffic Counter", "level": "1840", "health": "Active", "loc": [28.6180, 77.2300], "status": "Normal", "unit": "vph"},
]

EMERGENCIES = [
    {
        "id": "EMG-401", "title": "Main Water Pipeline Rupture",
        "description": "High pressure pipe burst flooding Dwarka Sector 8 road. Estimated 500,000 liters daily water loss.",
        "category": "Water", "location": "Dwarka Sector 8 T-Point",
        "severity": "Critical", "dispatch_status": "Dispatched",
        "teams": ["Water Response Unit 4", "Emergency Drone 1"],
        "reported_at": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
        "lat": 28.5921, "lng": 77.0601
    },
    {
        "id": "EMG-402", "title": "Electrical Transformer Overload",
        "description": "High voltage transformer spark near Connaught Place causing localized blackouts for 2,000+ residents.",
        "category": "Electricity", "location": "Connaught Place Ring (Radial 4)",
        "severity": "Critical", "dispatch_status": "Pending",
        "teams": [],
        "reported_at": (datetime.utcnow() - timedelta(minutes=45)).isoformat() + "Z",
        "lat": 28.6304, "lng": 77.2177
    },
    {
        "id": "EMG-403", "title": "Sewer Wall Structural Collapse",
        "description": "Underground conduit collapse blocking sewage flow, causing surface overflow in Chandni Chowk market area.",
        "category": "Drainage", "location": "Chandni Chowk Market lanes",
        "severity": "High", "dispatch_status": "Dispatched",
        "teams": ["Drainage Ops Team B"],
        "reported_at": (datetime.utcnow() - timedelta(hours=5)).isoformat() + "Z",
        "lat": 28.6562, "lng": 77.2309
    }
]

DRONES = [
    {"id": "DRN-01", "name": "Falcon Geo-Sweep", "status": "Scanning", "battery": 78, "base_lat": 28.6304, "base_lng": 77.2177, "path_radius": 0.025, "angle": 0.0, "mission": "Road Inspection"},
    {"id": "DRN-02", "name": "Valkyrie Inspector", "status": "Stationary", "battery": 94, "base_lat": 28.6139, "base_lng": 77.2090, "path_radius": 0.015, "angle": 1.2, "mission": "Infrastructure Survey"},
    {"id": "DRN-03", "name": "Disaster Patrol Alpha", "status": "Standby", "battery": 100, "base_lat": 28.6562, "base_lng": 77.2309, "path_radius": 0.010, "angle": 2.4, "mission": "Emergency Standby"},
]

CITY_ASSETS = [
    {"id": "CA-01", "type": "Road", "name": "Rajpath Main Arterial", "health_score": 62, "maintenance_due": "2026-08-15", "risk": "Medium", "repair_cost": "$45,000", "lat": 28.6129, "lng": 77.2295},
    {"id": "CA-02", "type": "Bridge", "name": "Yamuna Bridge B7", "health_score": 88, "maintenance_due": "2027-03-20", "risk": "Low", "repair_cost": "$12,000", "lat": 28.6440, "lng": 77.2502},
    {"id": "CA-03", "type": "Water Pipeline", "name": "Dwarka Distribution Valve", "health_score": 41, "maintenance_due": "2026-07-01", "risk": "Critical", "repair_cost": "$180,000", "lat": 28.5921, "lng": 77.0601},
    {"id": "CA-04", "type": "Drainage", "name": "Old Delhi Main Conduit", "health_score": 35, "maintenance_due": "2026-06-30", "risk": "Critical", "repair_cost": "$220,000", "lat": 28.6562, "lng": 77.2309},
    {"id": "CA-05", "type": "Street Lighting", "name": "Vasant Kunj Corridor", "health_score": 73, "maintenance_due": "2026-09-10", "risk": "Low", "repair_cost": "$8,500", "lat": 28.5386, "lng": 77.1554},
    {"id": "CA-06", "type": "Government Building", "name": "Municipal Corporation HQ", "health_score": 95, "maintenance_due": "2028-01-01", "risk": "Low", "repair_cost": "$5,000", "lat": 28.6300, "lng": 77.2200},
]

KEYWORDS = {
    "Road Works": ["pothole", "road", "asphalt", "crack", "damage", "surface", "path", "pavement", "highway"],
    "Waste Management": ["garbage", "trash", "litter", "dump", "bin", "waste", "sanitation", "rubbish"],
    "Drainage": ["drain", "sewer", "blockage", "waterlogging", "overflow", "flooding", "sewage", "storm"],
    "Water Services": ["leak", "pipe", "water", "faucet", "seepage", "burst", "valve", "pressure"],
    "Lighting": ["light", "lamp", "streetlight", "bulb", "darkness", "electricity", "pole", "dark"],
    "Traffic": ["signal", "traffic", "congestion", "jam", "junction", "crosswalk"],
    "Environment": ["pollution", "illegal dump", "hazardous", "chemical", "odor", "fumes"],
}

REGIONS = ["North Sector", "South Sector", "East Sector", "West Sector", "Central Region"]

LEADERBOARD = [
    {"rank": 1, "username": "Arjun_CP", "points": 2450, "badge": "Platinum Civic Hero", "reports": 89},
    {"rank": 2, "username": "Priya_Delhi", "points": 1980, "badge": "Gold Reporter", "reports": 67},
    {"rank": 3, "username": "Rahul_V", "points": 1650, "badge": "Gold Reporter", "reports": 54},
    {"rank": 4, "username": "Sneha_M", "points": 1320, "badge": "Silver Badge", "reports": 41},
    {"rank": 5, "username": "Dev_Kumar", "points": 1120, "badge": "Silver Badge", "reports": 38},
    {"rank": 6, "username": "Ananya_S", "points": 980, "badge": "Community Leader", "reports": 29},
    {"rank": 7, "username": "Vikram_V", "points": 840, "badge": "Community Leader", "reports": 24},
]


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def classify_issue(description, filename):
    text = " ".join([description or "", filename or ""]).lower()
    for category, keywords in KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category, keyword
    return "General Services", "auto"


def classify_issue_ai(description, image_filename):
    category, matched_keyword = classify_issue(description, image_filename)
    confidence = random.uniform(89.2, 98.7)
    text = description.lower()
    is_urgent = any(w in text for w in ["urgent", "danger", "burst", "hazard", "fall", "flood", "accident", "emergency", "collapse", "fire"])
    severity = "High" if is_urgent else ("Medium" if len(description) > 30 else "Low")
    sev_val = 3 if severity == "High" else (2 if severity == "Medium" else 1)
    pop_val = random.randint(1, 3)
    emerg_val = 3 if is_urgent else random.randint(1, 2)
    votes_val = 0.5
    priority_score = (sev_val * 0.4 + pop_val * 0.2 + emerg_val * 0.2 + votes_val * 0.2) * 10
    priority_score = min(max(round(priority_score, 1), 1.0), 10.0)
    if priority_score >= 8.0:
        priority_level = "Critical"
    elif priority_score >= 6.0:
        priority_level = "High"
    elif priority_score >= 4.0:
        priority_level = "Medium"
    else:
        priority_level = "Low"
    return {
        "category": category,
        "confidence": f"{confidence:.1f}%",
        "severity": severity,
        "priority_level": priority_level,
        "priority_score": priority_score,
        "matched_keyword": matched_keyword,
        "estimated_resolution_hours": 24 if severity == "High" else (48 if severity == "Medium" else 72),
        "risk_score": f"{random.uniform(55, 95):.1f}%",
    }


def build_location(data):
    try:
        return {"latitude": float(data.get("latitude")), "longitude": float(data.get("longitude"))}
    except (TypeError, ValueError):
        return None


def region_for_location(location):
    lat = location["latitude"]
    lng = location["longitude"]
    if lat >= 28.63:
        return "North Sector"
    if lat <= 28.58:
        return "South Sector"
    if lng >= 77.23:
        return "East Sector"
    if lng <= 77.18:
        return "West Sector"
    return "Central Region"


def generate_blockchain_hash(complaint_id, description, category, timestamp):
    base_str = f"{complaint_id}-{description[:20]}-{category}-{timestamp}"
    return hashlib.sha256(base_str.encode()).hexdigest()


def seed_complaints():
    mock_data = [
        {"desc": "Huge pothole near Rajpath crossing causing major slowdowns and vehicle damage risk.", "category": "Road Works", "lat": 28.6129, "lng": 77.2295, "status": "In Progress", "reporter": "citizen1", "name": "Arjun Verma", "votes": 42, "officer": "Ramesh Kumar (Roads)"},
        {"desc": "Garbage bins overflowing at Connaught Place radial road. Sanitation team has not visited in 2 days.", "category": "Waste Management", "lat": 28.6304, "lng": 77.2177, "status": "Received", "reporter": "citizen2", "name": "Priya Singh", "votes": 87, "officer": None},
        {"desc": "Main water pipeline valve leakage near Dwarka Metro pillar 12. Heavy water logging.", "category": "Water Services", "lat": 28.5921, "lng": 77.0601, "status": "Assigned", "reporter": "anonymous", "name": "Local Trader", "votes": 15, "officer": "Suresh Gupta (Water)"},
        {"desc": "Sewer block and overflow on main market road in Old Delhi. Highly unhygienic.", "category": "Drainage", "lat": 28.6562, "lng": 77.2309, "status": "In Progress", "reporter": "citizen1", "name": "Arjun Verma", "votes": 56, "officer": "Amit Sharma (Drainage)"},
        {"desc": "Entire stretch of street lights off at Vasant Kunj Pocket C. Major safety concern for night commuters.", "category": "Lighting", "lat": 28.5386, "lng": 77.1554, "status": "Resolved", "reporter": "citizen2", "name": "Priya Singh", "votes": 124, "officer": "Narendra Singh (Electricity)"},
        {"desc": "Traffic signal junction failure at AIIMS flyover. Causing massive gridlock during peak hours.", "category": "Traffic", "lat": 28.5672, "lng": 77.2100, "status": "Received", "reporter": "citizen1", "name": "Arjun Verma", "votes": 98, "officer": None},
        {"desc": "Illegal chemical waste dumping behind Okhla industrial zone. Foul smell affecting residential area.", "category": "Environment", "lat": 28.5350, "lng": 77.2700, "status": "Received", "reporter": "anonymous", "name": "Concerned Resident", "votes": 63, "officer": None},
    ]
    for item in mock_data:
        cid = str(uuid.uuid4())
        submitted_at = (datetime.utcnow() - timedelta(days=random.randint(1, 5))).isoformat() + "Z"
        due_date = (datetime.utcnow() + timedelta(days=random.randint(1, 4))).isoformat() + "Z"
        ai_res = classify_issue_ai(item["desc"], "")
        bhash = generate_blockchain_hash(cid, item["desc"], item["category"], submitted_at)
        comp = {
            "id": cid,
            "share_token": secrets.token_urlsafe(16),
            "description": item["desc"],
            "issue_type": item["category"],
            "department": DEPARTMENTS.get(item["category"], DEPARTMENTS["General Services"]),
            "confidence": ai_res["confidence"],
            "severity": ai_res["severity"],
            "priority_level": ai_res["priority_level"],
            "priority_score": ai_res["priority_score"],
            "estimated_resolution_hours": ai_res["estimated_resolution_hours"],
            "risk_score": ai_res["risk_score"],
            "votes": item["votes"],
            "location": {"latitude": item["lat"], "longitude": item["lng"]},
            "region": region_for_location({"latitude": item["lat"], "longitude": item["lng"]}),
            "photo": None,
            "reported_by": item["reporter"],
            "reported_name": item["name"],
            "status": item["status"],
            "assigned_at": submitted_at,
            "submitted_at": submitted_at,
            "due_date": due_date,
            "assigned_officer": item["officer"],
            "blockchain_hash": bhash,
            "resolution_proof": None if item["status"] != "Resolved" else {
                "after_photo": "resolved_demo.jpg",
                "signature": "sig_verified_blockchain_88f01b",
                "verified_by": "AI Vision System",
            }
        }
        COMPLAINTS.append(comp)


seed_complaints()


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
            flash(f"Welcome back, {user['name']}. Command access granted.", "success")
            return redirect(url_for("dashboard"))
        flash("Authentication failed. Invalid credentials.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Secure session terminated.", "success")
    return redirect(url_for("login"))


@app.route("/")
def index():
    total_reports = len(COMPLAINTS)
    resolved_reports = sum(1 for c in COMPLAINTS if c["status"] == "Resolved")
    active_departments = len({c["department"] for c in COMPLAINTS if c.get("department")}) or len(DEPARTMENTS)
    connected_citizens = len({c["reported_by"] for c in COMPLAINTS if c.get("reported_by") and c["reported_by"] != "anonymous"}) + 8420
    city_health = round(100 - (len([c for c in COMPLAINTS if c["priority_level"] in ["Critical", "High"] and c["status"] != "Resolved"]) * 4), 1)
    return render_template(
        "index.html",
        landing_stats={
            "issues_reported": total_reports + 84200,
            "issues_resolved": resolved_reports + 79450,
            "active_departments": active_departments,
            "citizens_connected": connected_citizens,
            "city_health": max(city_health, 60),
            "sensors_online": len([s for s in SENSORS if s["health"] == "Active"]),
            "drones_active": len([d for d in DRONES if d["status"] != "Standby"]),
        },
    )


@app.route("/submit", methods=["POST"])
def submit_complaint():
    user = get_active_user()
    description = request.form.get("description", "").strip()
    reporter_name = request.form.get("reporter_name", "").strip()
    if not reporter_name:
        reporter_name = user["name"] if user else "Anonymous Citizen"
    issue_type = request.form.get("issue_type", "")
    location = build_location(request.form)
    if not location:
        location = {"latitude": 28.6139 + random.uniform(-0.04, 0.04), "longitude": 77.2090 + random.uniform(-0.04, 0.04)}
    if not description:
        flash("Please describe the issue before submitting.", "danger")
        return redirect(url_for("index"))

    complaint_id = str(uuid.uuid4())
    image_filename = None
    photo = request.files.get("photo")
    if photo and allowed_file(photo.filename):
        safe_name = secure_filename(photo.filename)
        image_filename = f"{complaint_id}_{safe_name}"
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))

    ai_res = classify_issue_ai(description, image_filename or "")
    final_category = issue_type or ai_res["category"]
    assigned_department = DEPARTMENTS.get(final_category, DEPARTMENTS["General Services"])
    region = region_for_location(location)
    submitted_at = datetime.utcnow().isoformat() + "Z"
    due_date = (datetime.utcnow() + timedelta(hours=ai_res["estimated_resolution_hours"])).isoformat() + "Z"
    bhash = generate_blockchain_hash(complaint_id, description, final_category, submitted_at)

    complaint = {
        "id": complaint_id,
        "share_token": secrets.token_urlsafe(16),
        "description": description,
        "issue_type": final_category,
        "department": assigned_department,
        "confidence": ai_res["confidence"],
        "severity": ai_res["severity"],
        "priority_level": ai_res["priority_level"],
        "priority_score": ai_res["priority_score"],
        "estimated_resolution_hours": ai_res["estimated_resolution_hours"],
        "risk_score": ai_res["risk_score"],
        "votes": 0,
        "location": location,
        "region": region,
        "photo": image_filename,
        "reported_by": user["username"] if user else "anonymous",
        "reported_name": reporter_name,
        "status": "Received",
        "assigned_at": submitted_at,
        "submitted_at": submitted_at,
        "due_date": due_date,
        "assigned_officer": None,
        "blockchain_hash": bhash,
        "resolution_proof": None,
    }
    COMPLAINTS.insert(0, complaint)

    if user and user["role"] == "user":
        USERS[user["username"]]["points"] = USERS[user["username"]].get("points", 0) + 50

    flash("Report submitted. AI analysis complete. Routed to department via Blockchain ledger.", "success")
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
            "points": user.get("points", 0),
            "badges": user.get("badges", []),
        }
        return render_template("dashboard_user.html", complaints=user_complaints, summary=summary, leaderboard=LEADERBOARD)

    if user["role"] == "department":
        dept_name = user.get("department", "")
        resolved_dept = DEPARTMENTS.get(dept_name, dept_name)
        dept_complaints = [c for c in COMPLAINTS if c["department"] == resolved_dept]
        summary = {
            "total": len(dept_complaints),
            "received": sum(1 for c in dept_complaints if c["status"] == "Received"),
            "in_progress": sum(1 for c in dept_complaints if c["status"] == "In Progress"),
            "resolved": sum(1 for c in dept_complaints if c["status"] == "Resolved"),
            "critical": sum(1 for c in dept_complaints if c["priority_level"] == "Critical" and c["status"] != "Resolved"),
            "department": dept_name,
        }
        return render_template("dashboard_department.html", complaints=dept_complaints, summary=summary)

    region_complaints = [c for c in COMPLAINTS if c["region"] == user.get("region")] if user["role"] != "host" else COMPLAINTS
    summary = {
        "total": len(COMPLAINTS),
        "region": user.get("region", "All Regions"),
        "critical": sum(1 for c in COMPLAINTS if c["priority_level"] == "Critical" and c["status"] != "Resolved"),
        "resolved": sum(1 for c in COMPLAINTS if c["status"] == "Resolved"),
        "sensors_online": len([s for s in SENSORS if s["health"] == "Active"]),
        "emergencies": len(EMERGENCIES),
        "by_department": {dept_name: sum(1 for c in COMPLAINTS if c["department"] == dept_name) for dept_name in DEPARTMENTS.values()},
        "by_status": {status: sum(1 for c in COMPLAINTS if c["status"] == status) for status in STATUS_OPTIONS},
    }
    if user["role"] == "host":
        return render_template("dashboard_host.html", complaints=COMPLAINTS, summary=summary, emergencies=EMERGENCIES, sensors=SENSORS, city_assets=CITY_ASSETS)
    return render_template("dashboard_officer.html", complaints=region_complaints, summary=summary)


@app.route("/complaint/<complaint_id>/update", methods=["POST"])
def update_complaint_status(complaint_id):
    user = get_active_user()
    if not user or user["role"] not in {"department", "host", "officer"}:
        flash("Unauthorized.", "danger")
        return redirect(url_for("dashboard"))
    new_status = request.form.get("new_status")
    if new_status not in STATUS_OPTIONS:
        flash("Invalid status.", "danger")
        return redirect(url_for("dashboard"))
    complaint = next((c for c in COMPLAINTS if c["id"] == complaint_id), None)
    if complaint:
        complaint["status"] = new_status
        if new_status == "Resolved":
            complaint["resolution_proof"] = {
                "after_photo": "resolved_demo.jpg",
                "signature": f"sig_{secrets.token_hex(8)}",
                "verified_by": "Department Officer",
            }
        flash("Status updated and recorded on Blockchain.", "success")
    else:
        flash("Complaint not found.", "danger")
    return redirect(url_for("dashboard"))


@app.route("/complaints")
def list_complaints():
    return jsonify({"complaints": COMPLAINTS})


@app.route("/api/vote/<complaint_id>", methods=["POST"])
def vote_complaint(complaint_id):
    complaint = next((c for c in COMPLAINTS if c["id"] == complaint_id), None)
    if complaint:
        complaint["votes"] = complaint.get("votes", 0) + 1
        sev_val = 3 if complaint["severity"] == "High" else (2 if complaint["severity"] == "Medium" else 1)
        scaled_votes = min(complaint["votes"] / 10.0, 4.0)
        p_score = round(min((sev_val * 1.5 + scaled_votes + 2.0), 10.0), 1)
        complaint["priority_score"] = p_score
        if p_score >= 8.0:
            complaint["priority_level"] = "Critical"
        elif p_score >= 6.0:
            complaint["priority_level"] = "High"
        elif p_score >= 4.0:
            complaint["priority_level"] = "Medium"
        else:
            complaint["priority_level"] = "Low"
        return jsonify({"success": True, "votes": complaint["votes"], "priority_score": complaint["priority_score"], "priority_level": complaint["priority_level"]})
    return jsonify({"success": False, "error": "Complaint not found"}), 404


@app.route("/api/predict")
def get_predictions():
    road_incidents = len([c for c in COMPLAINTS if c["issue_type"] == "Road Works" and c["status"] != "Resolved"])
    leak_incidents = len([c for c in COMPLAINTS if c["issue_type"] == "Water Services" and c["status"] != "Resolved"])
    return jsonify({
        "d7": [
            {"id": "P-101", "category": "Road Surface Failure", "probability": min(0.45 + road_incidents * 0.08, 0.98), "location": "Connaught Place Ring (Radial 4)", "impact": "High (Traffic Zone)"},
            {"id": "P-102", "category": "Drainage Blockage", "probability": 0.74, "location": "Chandni Chowk Market lanes", "impact": "Critical (Market)"},
        ],
        "d30": [
            {"id": "P-103", "category": "Garbage Accumulation Hotspot", "probability": 0.91, "location": "Karol Bagh Metro Exit 1", "impact": "Medium (Retail)"},
            {"id": "P-104", "category": "Street Light Grid Failure", "probability": 0.65, "location": "Dwarka Expressway Sector 8", "impact": "High (Residential)"},
        ],
        "d90": [
            {"id": "P-105", "category": "Water Leakage Risk", "probability": min(0.38 + leak_incidents * 0.1, 0.97), "location": "Vasant Kunj Main Distribution Valve", "impact": "High (Suburbs)"},
            {"id": "P-106", "category": "Pre-Monsoon Flooding Hotspot", "probability": 0.95, "location": "Yamuna River Bank low-lying zones", "impact": "Critical (Safety)"},
        ],
        "y1": [
            {"id": "P-107", "category": "Sewer Line Corrosion", "probability": 0.82, "location": "Old Delhi Main Conduit", "impact": "High (Municipal)"},
            {"id": "P-108", "category": "Traffic Junction Overload", "probability": 0.70, "location": "AIIMS Flyover T-Junction", "impact": "High (Highway)"},
            {"id": "P-109", "category": "Bridge Structural Fatigue", "probability": 0.58, "location": "Yamuna Bridge B7 - West Lane", "impact": "Critical (Infrastructure)"},
        ],
    })


@app.route("/api/iot")
def get_iot_telemetry():
    for s in SENSORS:
        if s["health"] == "Active":
            if "Garbage" in s["type"]:
                s["level"] = str(min(max(int(s["level"]) + random.randint(-1, 2), 0), 100))
            elif "Flow" in s["type"]:
                s["level"] = str(max(float(s["level"]) + random.uniform(-1, 1), 5))
            elif "Noise" in s["type"]:
                s["level"] = str(min(max(int(s["level"]) + random.randint(-3, 3), 40), 110))
    return jsonify({"sensors": SENSORS})


@app.route("/api/iot/toggle/<sensor_id>", methods=["POST"])
def toggle_sensor(sensor_id):
    sensor = next((s for s in SENSORS if s["id"] == sensor_id), None)
    if not sensor:
        return jsonify({"success": False, "error": "Sensor not found"}), 404
    if sensor.get("health") == "Active":
        sensor["health"] = "Needs Repair"
        sensor["status"] = "Critical"
        if "Smart Pole" in sensor["type"]:
            sensor["level"] = "0"
            sensor["power"] = "0"
    else:
        sensor["health"] = "Active"
        sensor["status"] = "Normal"
        if "Smart Pole" in sensor["type"]:
            sensor["level"] = "100"
            sensor["power"] = "220"
    return jsonify({"success": True, "sensor": sensor})


@app.route("/api/drones")
def get_drones():
    for d in DRONES:
        d["angle"] = (d.get("angle", 0.0) + 0.05) % (2 * math.pi)
        if d["status"] == "Scanning":
            d["current_lat"] = d["base_lat"] + d["path_radius"] * math.sin(d["angle"])
            d["current_lng"] = d["base_lng"] + d["path_radius"] * math.cos(d["angle"])
        else:
            d["current_lat"] = d["base_lat"]
            d["current_lng"] = d["base_lng"]
        if random.random() > 0.85:
            d["battery"] = max(d["battery"] - 1, 10)
    return jsonify({"drones": DRONES})


@app.route("/api/emergencies")
def get_emergencies():
    return jsonify({"emergencies": EMERGENCIES})


@app.route("/api/emergencies/dispatch/<emg_id>", methods=["POST"])
def dispatch_emergency(emg_id):
    team = request.form.get("team", "Rapid Response Squad")
    emg = next((e for e in EMERGENCIES if e["id"] == emg_id), None)
    if emg:
        emg["dispatch_status"] = "Dispatched"
        if team not in emg["teams"]:
            emg["teams"].append(team)
        return jsonify({"success": True, "emergency": emg})
    return jsonify({"success": False, "error": "Incident not found"}), 404


@app.route("/api/city-assets")
def get_city_assets():
    return jsonify({"assets": CITY_ASSETS})


@app.route("/api/citygpt/analyze", methods=["POST"])
def city_analyst():
    data = request.json or {}
    action = data.get("action", "")
    if action == "budget":
        return jsonify({
            "budget": [
                {"dept": "Road Works", "allocated": "2.4M", "recommended": "3.1M", "risk": "High"},
                {"dept": "Sanitation", "allocated": "1.8M", "recommended": "1.5M", "risk": "Optimized"},
                {"dept": "Water Services", "allocated": "3.0M", "recommended": "3.5M", "risk": "Critical"},
                {"dept": "Drainage", "allocated": "1.2M", "recommended": "2.0M", "risk": "Pre-monsoon Hazard"},
                {"dept": "Electrical", "allocated": "1.0M", "recommended": "0.9M", "risk": "Normal"},
            ],
            "reasoning": "Water/drainage SLA warnings detected in South and West Sectors. Recommend reallocating surplus from sanitation to pre-monsoon storm-drain restoration.",
        })
    elif action == "report":
        return jsonify({
            "success": True,
            "filename": "City_Performance_Scorecard_Q2_2026.pdf",
            "audit_hash": generate_blockchain_hash("REPORT", "Q2-2026", "CITY_HEALTH", datetime.utcnow().isoformat()),
            "metrics": {
                "city_health": "87.4%",
                "avg_response_sla": "18.4 hrs",
                "blockchain_records": f"{10842 + len(COMPLAINTS)} Blocks",
                "active_iot_sensors": f"{len([s for s in SENSORS if s['health'] == 'Active'])}/{len(SENSORS)} online",
                "total_complaints": len(COMPLAINTS),
                "resolution_rate": f"{round(sum(1 for c in COMPLAINTS if c['status'] == 'Resolved') / max(len(COMPLAINTS), 1) * 100, 1)}%",
            },
        })
    return jsonify({"error": "Invalid action"}), 400


@app.route("/api/blockchain-logs")
def get_blockchain_logs():
    logs = []
    for index, c in enumerate(COMPLAINTS):
        logs.append({
            "block_index": 10842 + index,
            "complaint_id": c["id"][:8],
            "hash": c["blockchain_hash"][:16] + "...",
            "full_hash": c["blockchain_hash"],
            "timestamp": c["submitted_at"],
            "status": c["status"],
            "consensus_nodes": "12/12 online",
            "proof_type": "SHA-256 State Hash",
        })
    return jsonify({"logs": logs})


@app.route("/api/leaderboard")
def get_leaderboard():
    return jsonify({"leaderboard": LEADERBOARD})


@app.route("/api/chat", methods=["POST"])
def chat_assistant():
    data = request.json or {}
    message = data.get("message", "").lower()
    lang = data.get("lang", "en")

    responses_en = {
        "default": "CityGPT online. I can help you track complaints, analyze city health, check sensor readings, or forecast infrastructure risks. What would you like to know?",
        "pothole": f"Road Works analysis: {len([c for c in COMPLAINTS if c['issue_type'] == 'Road Works'])} active tickets. Critical pothole at Rajpath crossing — Status: In Progress. AI estimates 18hr resolution.",
        "garbage": f"Sanitation intelligence: Garbage overflow detected at {len([c for c in COMPLAINTS if c['issue_type'] == 'Waste Management'])} locations. Nearest: Connaught Place. Route dispatched.",
        "water": f"Water Services: {len([c for c in COMPLAINTS if c['issue_type'] == 'Water Services'])} active leakage reports. Dwarka pipeline rupture flagged as Critical. Emergency team dispatched.",
        "sensor": f"IoT Grid: {len([s for s in SENSORS if s['health'] == 'Active'])} of {len(SENSORS)} sensors online. BIN-308 garbage sensor at warning level (78%). LGT-412 requires maintenance.",
        "drone": f"Drone Intelligence: {len([d for d in DRONES if d['status'] == 'Scanning'])} drones actively scanning. Falcon Geo-Sweep orbiting Connaught Place. Battery: 78%.",
        "emergency": f"Emergency Status: {len(EMERGENCIES)} active incidents. {len([e for e in EMERGENCIES if e['severity'] == 'Critical'])} Critical alerts. Pipeline rupture dispatch confirmed.",
        "budget": "AI Budget Analysis: Water Services requires +$500K reallocation. Drainage pre-monsoon fund critically underfunded. Road Works over-budget by 12%. Full report available.",
        "health": f"City Health Score: 87.4%. Infrastructure risks: {len([c for c in COMPLAINTS if c['priority_level'] == 'Critical' and c['status'] != 'Resolved'])} critical pending. Prediction model confidence: 94.8%.",
        "status": "System Status: All 12 blockchain consensus nodes online. AI classification active (94.8% accuracy). 3 drones operational. Real-time GIS streaming active.",
    }

    replies_hi = {
        "default": "CityGPT तैयार है। मैं शिकायत ट्रैक करने, शहर की स्वास्थ्य रिपोर्ट, सेंसर डेटा या भविष्यवाणी में सहायता कर सकता हूँ।",
        "pothole": "सड़क कार्य विश्लेषण: राजपथ पर गड्ढे की टिकट प्रगति पर है। अनुमानित समाधान: 18 घंटे।",
    }

    if lang == "hi":
        replies = replies_hi
    else:
        replies = responses_en

    reply = replies.get("default")
    for keyword, resp in replies.items():
        if keyword in message:
            reply = resp
            break

    return jsonify({"response": reply})


@app.route("/api/officer/assign/<complaint_id>", methods=["POST"])
def assign_officer(complaint_id):
    user = get_active_user()
    if not user or user["role"] not in {"department", "host", "officer"}:
        flash("Unauthorized.", "danger")
        return redirect(url_for("dashboard"))
    officer_name = request.form.get("officer_name", "").strip()
    complaint = next((c for c in COMPLAINTS if c["id"] == complaint_id), None)
    if complaint:
        complaint["assigned_officer"] = officer_name
        complaint["status"] = "In Progress"
        flash(f"Officer {officer_name} dispatched successfully.", "success")
    else:
        flash("Complaint not found.", "danger")
    return redirect(url_for("dashboard"))


@app.route("/api/officer/complete/<complaint_id>", methods=["POST"])
def complete_officer_task(complaint_id):
    user = get_active_user()
    if not user or user["role"] not in {"officer", "department"}:
        flash("Unauthorized.", "danger")
        return redirect(url_for("dashboard"))
    complaint = next((c for c in COMPLAINTS if c["id"] == complaint_id), None)
    if complaint:
        complaint["status"] = "Resolved"
        complaint["resolution_proof"] = {
            "after_photo": "resolved_demo.jpg",
            "signature": request.form.get("signature_data", f"sig_{secrets.token_hex(8)}"),
            "verified_by": "AI Vision System + Officer Sign-off",
        }
        flash("Work completed. AI verification matched. Blockchain updated.", "success")
    else:
        flash("Complaint not found.", "danger")
    return redirect(url_for("dashboard"))


@app.route("/demo-complaint")
def create_demo_complaint():
    complaint = {
        "id": str(uuid.uuid4()),
        "share_token": secrets.token_urlsafe(16),
        "description": "Critical pothole on Main Arterial Road causing vehicle damage and safety hazards near residential block.",
        "issue_type": "Road Works",
        "department": DEPARTMENTS.get("Road Works"),
        "confidence": "96.8%",
        "severity": "High",
        "priority_level": "Critical",
        "priority_score": 9.1,
        "estimated_resolution_hours": 24,
        "risk_score": "91.2%",
        "votes": 28,
        "location": {"latitude": 28.6139, "longitude": 77.2090},
        "region": "Central Region",
        "photo": None,
        "reported_by": "demo_user",
        "reported_name": "Demo Reporter",
        "status": "Received",
        "assigned_at": datetime.utcnow().isoformat() + "Z",
        "submitted_at": datetime.utcnow().isoformat() + "Z",
        "due_date": (datetime.utcnow() + timedelta(hours=24)).isoformat() + "Z",
        "assigned_officer": None,
        "blockchain_hash": generate_blockchain_hash("DEMO", "pothole", "Road Works", datetime.utcnow().isoformat()),
        "resolution_proof": None,
    }
    COMPLAINTS.insert(0, complaint)
    return jsonify({"success": True, "share_token": complaint["share_token"], "share_url": f"/share/{complaint['share_token']}", "complaint_id": complaint["id"]})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

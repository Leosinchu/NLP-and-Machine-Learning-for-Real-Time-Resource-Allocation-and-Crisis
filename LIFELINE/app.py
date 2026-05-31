# app.py - Lifeline Disaster Management Dashboard
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from database import db
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ── Database config ────────────────────────────────────────────────────────────
POSTGRES_URL = "postgresql://postgres:1234@localhost:5432/lifeline"
app.config["SQLALCHEMY_DATABASE_URI"] = POSTGRES_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# ── Create tables ──────────────────────────────────────────────────────────────
with app.app_context():
    from models import DisasterEvent, RawReport, Resource
    db.create_all()
    print("✅ Database tables created / verified.")

print("🚀 Lifeline backend starting on http://localhost:5000")

# ── NLP helper (inline so no import issues) ────────────────────────────────────
CATEGORY_KEYWORDS = {
    "Medical":  ["injured","hurt","bleeding","hospital","doctor","medicine",
                 "ambulance","sick","wound","unconscious","dead","body","pain"],
    "Rescue":   ["trapped","stuck","stranded","missing","help","save",
                 "rescue","buried","collapsed","roof","building","collapse"],
    "Water":    ["water","flood","drowning","submerged","river","drain",
                 "overflow","drinking water","dehydrated"],
    "Food":     ["food","hungry","starving","eat","meal","rice","bread",
                 "ration","supplies","nutrition","infant formula"],
    "Shelter":  ["shelter","homeless","house","roof","cold","sleep",
                 "displaced","camp","tent","accommodation"],
}

URGENT_KEYWORDS = ["dying","dead","critical","trapped","infant","child",
                   "baby","unconscious","bleeding","stranded","collapse",
                   "buried","urgent","immediately","sos","please help"]

def classify_category(text):
    text_lower = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in text_lower)
              for cat, kws in CATEGORY_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"

def score_priority(text):
    text_lower = text.lower()
    hits = sum(1 for kw in URGENT_KEYWORDS if kw in text_lower)
    if hits >= 4: return 5
    if hits == 3: return 4
    if hits == 2: return 3
    if hits == 1: return 2
    return 1

def run_nlp(report):
    report.category       = classify_category(report.raw_text)
    report.priority_score = score_priority(report.raw_text)
    report.is_processed   = True
    return report

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# ── Events ──────────────────────────────────────────────────────────────────────
@app.route('/api/events', methods=['GET'])
def get_events():
    from models import DisasterEvent
    events = DisasterEvent.query.all()
    return jsonify([{
        "id":         e.id,
        "name":       e.name,
        "event_type": e.event_type,
        "location":   e.location,
        "status":     e.status,
        "start_date": str(e.start_date) if e.start_date else None,
    } for e in events])

# ── Reports ──────────────────────────────────────────────────────────────────────
@app.route('/api/reports', methods=['GET'])
def get_reports():
    from models import RawReport
    reports = RawReport.query.order_by(RawReport.priority_score.desc()).all()
    return jsonify([{
        "id":                 r.id,
        "raw_text":           r.raw_text,
        "source":             r.source,
        "category":           r.category,
        "priority_score":     r.priority_score,
        "extracted_location": r.extracted_location,
        "is_processed":       r.is_processed,
        "is_resolved":        r.is_resolved,
        "event_id":           r.event_id,
        "created_at":         r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else None,
    } for r in reports])

@app.route('/api/reports', methods=['POST'])
def submit_report():
    from models import RawReport
    try:
        data = request.get_json()
        if not data or not data.get('raw_text'):
            return jsonify({"error": "raw_text is required"}), 400

        report = RawReport(
            raw_text  = data['raw_text'],
            source    = data.get('source', 'Manual'),
            event_id  = data.get('event_id', 1) or 1,
            created_at= datetime.utcnow(),
        )
        run_nlp(report)
        db.session.add(report)
        db.session.commit()

        return jsonify({
            "id":             report.id,
            "category":       report.category,
            "priority_score": report.priority_score,
            "message":        "Report submitted and classified successfully"
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# ── Stats ──────────────────────────────────────────────────────────────────────
@app.route('/api/stats', methods=['GET'])
def get_stats():
    from models import RawReport, DisasterEvent
    from sqlalchemy import func

    total    = RawReport.query.count()
    resolved = RawReport.query.filter_by(is_resolved=True).count()
    active   = DisasterEvent.query.filter_by(status='Active').count()

    cats = db.session.query(
        RawReport.category, func.count(RawReport.id)
    ).group_by(RawReport.category).all()

    by_cat = {"Rescue":0,"Medical":0,"Water":0,"Food":0,"Shelter":0,"Other":0}
    for cat, cnt in cats:
        if cat in by_cat:
            by_cat[cat] = cnt

    top_urgent = RawReport.query.filter_by(is_resolved=False)\
        .order_by(RawReport.priority_score.desc()).limit(5).all()

    return jsonify({
        "total_reports": total,
        "resolved":      resolved,
        "unresolved":    total - resolved,
        "active_events": active,
        "by_category":   by_cat,
        "top_urgent": [{
            "id":                 r.id,
            "raw_text":           r.raw_text,
            "category":           r.category,
            "priority_score":     r.priority_score,
            "extracted_location": r.extracted_location,
            "event_id":           r.event_id,
            "is_processed":       r.is_processed,
            "is_resolved":        r.is_resolved,
            "latitude":           r.latitude,
            "longitude":          r.longitude,
            "source":             r.source,
            "created_at":         r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else None,
        } for r in top_urgent],
    })

# ── Resources ──────────────────────────────────────────────────────────────────
@app.route('/api/resources', methods=['GET'])
def get_resources():
    from models import Resource
    resources = Resource.query.all()
    return jsonify([{
        "id":               r.id,
        "item_name":        r.item_name,
        "quantity":         r.quantity,
        "current_location": r.current_location,
    } for r in resources])

@app.route('/api/reports/<int:report_id>/resolve', methods=['POST'])
def resolve_report(report_id):
    from models import RawReport
    report = RawReport.query.get(report_id)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    report.is_resolved = True
    db.session.commit()
    return jsonify({"message": f"Report #{report_id} marked as resolved"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
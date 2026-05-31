# nlp.py - NLP Engine for Lifeline Disaster Management Dashboard
import spacy
from app import app
from database import db
from models import RawReport

# ── Load spaCy model ──────────────────────────────────────────────────────────
nlp = spacy.load("en_core_web_sm")

# ── Keyword dictionaries for classification ───────────────────────────────────
CATEGORY_KEYWORDS = {
    "Medical":  ["injured", "hurt", "bleeding", "hospital", "doctor", "medicine",
                 "ambulance", "sick", "wound", "unconscious", "dead", "body", "pain"],
    "Rescue":   ["trapped", "stuck", "stranded", "missing", "help", "save",
                 "rescue", "buried", "collapsed", "roof", "building", "collapse"],
    "Water":    ["water", "flood", "drowning", "submerged", "river", "drain",
                 "overflow", "drinking water", "dehydrated"],
    "Food":     ["food", "hungry", "starving", "eat", "meal", "rice", "bread",
                 "ration", "supplies", "nutrition", "infant formula"],
    "Shelter":  ["shelter", "homeless", "house", "roof", "cold", "sleep",
                 "displaced", "camp", "tent", "accommodation"],
}

URGENT_KEYWORDS = ["dying", "dead", "critical", "trapped", "infant", "child",
                   "baby", "unconscious", "bleeding", "stranded", "collapse",
                   "buried", "urgent", "immediately", "sos", "please help"]

# ── Core NLP functions ────────────────────────────────────────────────────────

def classify_category(text: str) -> str:
    """Return the best-matching category for a report."""
    text_lower = text.lower()
    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        scores[category] = sum(1 for kw in keywords if kw in text_lower)
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"


def score_priority(text: str) -> int:
    """Return a priority score 1-5 based on urgency keywords."""
    text_lower = text.lower()
    hits = sum(1 for kw in URGENT_KEYWORDS if kw in text_lower)
    if hits >= 4:
        return 5
    elif hits == 3:
        return 4
    elif hits == 2:
        return 3
    elif hits == 1:
        return 2
    else:
        return 1


def extract_location(text: str) -> str:
    """Use spaCy NER to pull location names from text."""
    doc = nlp(text)
    locations = [ent.text for ent in doc.ents if ent.label_ in ("GPE", "LOC", "FAC")]
    return ", ".join(locations) if locations else "Unknown"


def process_report(report: RawReport) -> None:
    """Run NLP on a single report and save results to the database."""
    text = report.raw_text

    report.category      = classify_category(text)
    report.priority_score = score_priority(text)
    report.extracted_location = extract_location(text)
    report.is_processed  = True


# ── Batch processor ───────────────────────────────────────────────────────────

def run_nlp_on_all():
    """Process every unprocessed report in the database."""
    with app.app_context():
        pending = RawReport.query.filter_by(is_processed=False).all()
        if not pending:
            print("✅ No pending reports to process.")
            return

        print(f"🔍 Processing {len(pending)} reports...")
        for report in pending:
            process_report(report)

        db.session.commit()
        print(f"✅ NLP complete! {len(pending)} reports classified.")
        print()

        # Print a summary table
        print(f"{'ID':<5} {'Category':<10} {'Priority':<10} {'Location':<25} {'Text Preview'}")
        print("-" * 80)
        for r in pending:
            preview = r.raw_text[:45] + "..." if len(r.raw_text) > 45 else r.raw_text
            print(f"{r.id:<5} {r.category:<10} {r.priority_score:<10} {r.extracted_location:<25} {preview}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    run_nlp_on_all()
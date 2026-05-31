# models.py
# SQLAlchemy database models for Lifeline Disaster Dashboard
# Tables: DisasterEvent, RawReport, Resource

from database import db
from datetime import datetime


class DisasterEvent(db.Model):
    """
    Represents a declared disaster (flood, earthquake, etc.)
    Each RawReport is linked to one DisasterEvent.
    """
    __tablename__ = "disaster_events"

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    type        = db.Column(db.String(50), nullable=False)   # Flood, Earthquake, Cyclone, Fire, Landslide
    location    = db.Column(db.String(200))
    latitude    = db.Column(db.Float)
    longitude   = db.Column(db.Float)
    severity    = db.Column(db.Integer, default=3)           # 1 (low) to 5 (critical)
    status      = db.Column(db.String(20), default="Active") # Active, Contained, Closed
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    # One event has many reports
    reports = db.relationship("RawReport", backref="event", lazy=True)

    def to_dict(self):
        return {
            "id":         self.id,
            "title":      self.title,
            "type":       self.type,
            "location":   self.location,
            "latitude":   self.latitude,
            "longitude":  self.longitude,
            "severity":   self.severity,
            "status":     self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class RawReport(db.Model):
    """
    A single disaster report — either pasted manually or loaded from CSV.
    After NLP processing, category / priority / lat / lon are filled in.
    """
    __tablename__ = "raw_reports"

    id                = db.Column(db.Integer, primary_key=True)
    raw_text          = db.Column(db.Text, nullable=False)
    source            = db.Column(db.String(30), default="Manual") # Manual, CSV, Twitter
    raw_location      = db.Column(db.String(200))   # text before geocoding

    # --- Filled in by NLP pipeline ---
    category          = db.Column(db.String(50))    # Medical, Food, Rescue, Water, Shelter, Other
    priority_score    = db.Column(db.Float)         # 0.0 – 5.0
    extracted_location= db.Column(db.String(200))   # NER-extracted place name
    latitude          = db.Column(db.Float)
    longitude         = db.Column(db.Float)
    is_processed      = db.Column(db.Boolean, default=False)

    # --- Status ---
    is_resolved       = db.Column(db.Boolean, default=False)
    created_at        = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign key — which disaster does this report belong to?
    event_id          = db.Column(db.Integer, db.ForeignKey("disaster_events.id"))

    def to_dict(self):
        return {
            "id":                 self.id,
            "raw_text":           self.raw_text,
            "source":             self.source,
            "category":           self.category or "Unprocessed",
            "priority_score":     round(self.priority_score, 2) if self.priority_score else None,
            "extracted_location": self.extracted_location,
            "latitude":           self.latitude,
            "longitude":          self.longitude,
            "is_processed":       self.is_processed,
            "is_resolved":        self.is_resolved,
            "event_id":           self.event_id,
            "created_at":         self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class Resource(db.Model):
    """
    Warehouse inventory — food packs, medicines, tents, etc.
    Used by the allocation logic to suggest nearest dispatch point.
    """
    __tablename__ = "resources"

    id                 = db.Column(db.Integer, primary_key=True)
    item_name          = db.Column(db.String(100), nullable=False)
    category           = db.Column(db.String(50))   # Medical, Food, Shelter, Water
    quantity_available = db.Column(db.Integer, default=0)
    unit               = db.Column(db.String(20))   # packets, litres, units, tents
    warehouse_name     = db.Column(db.String(200))
    warehouse_lat      = db.Column(db.Float)
    warehouse_lon      = db.Column(db.Float)
    last_updated       = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":                 self.id,
            "item_name":          self.item_name,
            "category":           self.category,
            "quantity_available": self.quantity_available,
            "unit":               self.unit,
            "warehouse_name":     self.warehouse_name,
            "warehouse_lat":      self.warehouse_lat,
            "warehouse_lon":      self.warehouse_lon,
            "last_updated":       self.last_updated.strftime("%Y-%m-%d %H:%M"),
        }

# seed.py
# Run this ONCE after app.py to populate the database with sample data.
# Usage: python seed.py
#
# This gives you realistic data to work with during development and demos.

from app import app
from database import db
from models import DisasterEvent, RawReport, Resource

SAMPLE_EVENTS = [
    {
        "title": "Assam Floods 2025",
        "type": "Flood",
        "location": "Guwahati, Assam",
        "latitude": 26.1445,
        "longitude": 91.7362,
        "severity": 5,
        "status": "Active",
    },
    {
        "title": "Manipur Landslide",
        "type": "Landslide",
        "location": "Imphal, Manipur",
        "latitude": 24.8170,
        "longitude": 93.9368,
        "severity": 4,
        "status": "Active",
    },
    {
        "title": "Odisha Cyclone Alert",
        "type": "Cyclone",
        "location": "Bhubaneswar, Odisha",
        "latitude": 20.2961,
        "longitude": 85.8245,
        "severity": 3,
        "status": "Contained",
    },
]

SAMPLE_REPORTS = [
    # Assam Floods — event_id will be set to 1
    ("People trapped on rooftop near Sindhi Camp bridge, water level rising fast! SOS!", 1),
    ("Elderly woman needs urgent medical help in Bharalumukh area, cannot move", 1),
    ("300 families stranded in Basistha without food or clean water for 2 days", 1),
    ("Hospital in Dispur running out of medicines, need immediate supply", 1),
    ("Children crying, no food since yesterday in Rehabari colony flood zone", 1),
    ("Rescue boat needed near Uzanbazar ghat, 5 people stuck including infant", 1),
    ("Dead body spotted floating near Khanapara bridge, inform authorities", 1),
    ("Road to Jalukbari completely blocked by flood water, ambulance cannot pass", 1),
    ("Need tents urgently at Maligaon relief camp, 200 people sleeping in open", 1),
    ("Power cut in entire Bhangagarh area, generator needed for hospital", 1),

    # Manipur Landslide — event_id will be set to 2
    ("Massive landslide blocked NH-2 near Kangpokpi, vehicle buried under debris", 2),
    ("Family of 6 missing after house collapsed in Senapati district landslide", 2),
    ("Injured workers at NHPC site need medical evacuation, no road access", 2),
    ("Village Phungmual completely cut off, no food supplies for 3 days", 2),
    ("Two children rescued from debris in Noney, need blood type O+ urgently", 2),

    # Odisha Cyclone
    ("Fishermen stranded at sea near Puri coast, no contact for 12 hours", 3),
    ("Roof blown off in Jagatsinghpur, elderly couple needs shelter", 3),
    ("Power lines down in Kendrapara, fallen on road causing danger", 3),
]

SAMPLE_RESOURCES = [
    # Medical
    {"item_name": "First Aid Kits", "category": "Medical", "quantity_available": 500,
     "unit": "kits", "warehouse_name": "NDRF Depot Guwahati",
     "warehouse_lat": 26.1158, "warehouse_lon": 91.7086},
    {"item_name": "ORS Packets", "category": "Medical", "quantity_available": 2000,
     "unit": "packets", "warehouse_name": "NDRF Depot Guwahati",
     "warehouse_lat": 26.1158, "warehouse_lon": 91.7086},
    {"item_name": "Paracetamol Strips", "category": "Medical", "quantity_available": 1000,
     "unit": "strips", "warehouse_name": "Civil Hospital Imphal",
     "warehouse_lat": 24.8104, "warehouse_lon": 93.9234},

    # Food
    {"item_name": "Food Packets (cooked)", "category": "Food", "quantity_available": 5000,
     "unit": "packets", "warehouse_name": "State Relief Warehouse Guwahati",
     "warehouse_lat": 26.1445, "warehouse_lon": 91.7362},
    {"item_name": "Dry Ration Bags", "category": "Food", "quantity_available": 3000,
     "unit": "bags", "warehouse_name": "State Relief Warehouse Guwahati",
     "warehouse_lat": 26.1445, "warehouse_lon": 91.7362},
    {"item_name": "Drinking Water (1L)", "category": "Water", "quantity_available": 10000,
     "unit": "bottles", "warehouse_name": "NDRF Depot Bhubaneswar",
     "warehouse_lat": 20.2961, "warehouse_lon": 85.8245},

    # Shelter
    {"item_name": "Relief Tents", "category": "Shelter", "quantity_available": 800,
     "unit": "tents", "warehouse_name": "State Relief Warehouse Guwahati",
     "warehouse_lat": 26.1445, "warehouse_lon": 91.7362},
    {"item_name": "Blankets", "category": "Shelter", "quantity_available": 4000,
     "unit": "pieces", "warehouse_name": "Civil Hospital Imphal",
     "warehouse_lat": 24.8104, "warehouse_lon": 93.9234},
    {"item_name": "Tarpaulin Sheets", "category": "Shelter", "quantity_available": 1500,
     "unit": "sheets", "warehouse_name": "NDRF Depot Bhubaneswar",
     "warehouse_lat": 20.2961, "warehouse_lon": 85.8245},
]

def seed():
    with app.app_context():
        # Clear existing data (safe for development only)
        print("Clearing old seed data...")
        RawReport.query.delete()
        Resource.query.delete()
        DisasterEvent.query.delete()
        db.session.commit()

        # Insert events
        print("Inserting disaster events...")
        event_objects = []
        for e in SAMPLE_EVENTS:
            event = DisasterEvent(**e)
            db.session.add(event)
            event_objects.append(event)
        db.session.commit()

        # Insert reports linked to events
        print("Inserting sample reports...")
        for text, event_index in SAMPLE_REPORTS:
            report = RawReport(
                raw_text = text,
                source   = "CSV",
                event_id = event_objects[event_index - 1].id,
            )
            db.session.add(report)
        db.session.commit()

        # Insert resources
        print("Inserting resources...")
        for r in SAMPLE_RESOURCES:
            resource = Resource(**r)
            db.session.add(resource)
        db.session.commit()

        print(f"\n✅ Seed complete!")
        print(f"   {len(SAMPLE_EVENTS)} disaster events")
        print(f"   {len(SAMPLE_REPORTS)} raw reports")
        print(f"   {len(SAMPLE_RESOURCES)} resources")
        print("\nNow run: python app.py")

if __name__ == "__main__":
    seed()

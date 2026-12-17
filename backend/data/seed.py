import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "backend"))
from database import supabase

if supabase is None:
    raise SystemExit("Supabase not configured. Check backend/.env")

supabase.table("suppliers").upsert([
    {"supplier_id": "S01", "supplier_name": "Dunder Direct", "total_orders": 100, "delayed_orders": 5, "avg_delay_days": 0.4, "reliability_score": 95.0},
    {"supplier_id": "S02", "supplier_name": "Northeast Pulp", "total_orders": 80, "delayed_orders": 20, "avg_delay_days": 1.8, "reliability_score": 75.0},
    {"supplier_id": "S03", "supplier_name": "ShadyPaper Co.", "total_orders": 50, "delayed_orders": 30, "avg_delay_days": 3.5, "reliability_score": 40.0},
]).execute()

supabase.table("inventory").insert([
    {"product_id": "P01", "product_name": "A4 Paper", "branch": "Scranton", "current_stock": 250, "daily_demand": 100, "reorder_level": 300},
    {"product_id": "P01", "product_name": "A4 Paper", "branch": "Nashua", "current_stock": 1800, "daily_demand": 80, "reorder_level": 300},
    {"product_id": "P01", "product_name": "A4 Paper", "branch": "Stamford", "current_stock": 900, "daily_demand": 90, "reorder_level": 250},
]).execute()

supabase.table("shipments").upsert([
    {"shipment_id": "DM1042", "supplier_id": "S03", "product_id": "P01", "quantity": 1000, "origin": "Utica", "destination": "Scranton", "status": "OK", "expected_date": "2026-12-18", "current_node": "Utica"},
    {"shipment_id": "DM1043", "supplier_id": "S01", "product_id": "P01", "quantity": 500, "origin": "Stamford", "destination": "Nashua", "status": "OK", "expected_date": "2026-12-19", "current_node": "Stamford"},
]).execute()

supabase.table("shipment_events").insert([
    {"shipment_id": "DM1042", "node": "Utica", "status": "OK", "timestamp": "2026-12-17T08:00:00Z"},
]).execute()

print("Seed data inserted into Supabase successfully!")
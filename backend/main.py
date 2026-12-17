from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

from database import supabase
from schemas import EventIn, RouteRequest, StockoutRequest, SupplierScoreRequest, InvestigationRequest
from services import (
    find_last_known_good_node,
    filter_dead_zone_events,
    calculate_supplier_reliability,
    calculate_stockout_days,
)
from routing import find_shortest_route

app = FastAPI(title="EchoGuard Supply Chain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def require_db():
    if supabase is None:
        raise HTTPException(status_code=500, detail="Supabase is not configured. Check your .env file.")


@app.get("/")
def health_check():
    return {
        "status": "EchoGuard backend is running",
        "supabase_connected": supabase is not None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# --- Pure Logic Endpoints ---

@app.post("/route/optimize")
def optimize_route(body: RouteRequest):
    return find_shortest_route(body.origin, body.destination)


@app.post("/metrics/supplier")
def supplier_score(body: SupplierScoreRequest):
    return calculate_supplier_reliability(body.total_orders, body.delayed_orders)


@app.post("/metrics/stockout")
def stockout_check(body: StockoutRequest):
    return calculate_stockout_days(body.current_stock, body.daily_demand)


@app.post("/events/analyze")
def analyze_events(events: list[dict]):
    return {
        "last_known_good_node": find_last_known_good_node(events),
        "dead_zone_check": filter_dead_zone_events(events),
    }


# --- Supabase Endpoints ---

@app.post("/events/ingest")
def ingest_event(event: EventIn):
    require_db()
    ts = event.timestamp or datetime.now(timezone.utc).isoformat()
    status = event.status.upper()

    # 1. Insert into append-only shipment_events
    supabase.table("shipment_events").insert({
        "shipment_id": event.shipment_id,
        "node": event.node,
        "status": status,
        "timestamp": ts,
    }).execute()

    # 2. Update shipments table
    supabase.table("shipments").update({
        "current_node": event.node,
        "status": status,
    }).eq("shipment_id", event.shipment_id).execute()

    # 3. Create internal alert automatically if MISSING or DELAYED
    alert = None
    if status in ("MISSING", "DELAYED"):
        alert_res = supabase.table("alerts").insert({
            "shipment_id": event.shipment_id,
            "title": f"Shipment {event.shipment_id} — {status}",
            "message": f"Last known good node: {event.node}",
            "timestamp": ts,
        }).execute()
        alert = alert_res.data[0] if alert_res.data else None

    return {"saved": True, "shipment_id": event.shipment_id, "status": status, "alert": alert}


@app.get("/shipments")
def list_shipments():
    require_db()
    return supabase.table("shipments").select("*").execute().data


@app.get("/shipments/missing")
def get_missing_shipments():
    require_db()
    rows = supabase.table("shipments").select("*").in_("status", ["MISSING", "DELAYED"]).execute().data

    for s in rows:
        events = (
            supabase.table("shipment_events")
            .select("*")
            .eq("shipment_id", s["shipment_id"])
            .order("event_id")
            .execute()
            .data
        )
        last_good = find_last_known_good_node(events)
        s["last_known_good_node"] = last_good["node"] if last_good else s["current_node"]
        s["last_good_time"] = last_good["timestamp"] if last_good else None
        s["dead_zone_check"] = filter_dead_zone_events(events)

    return rows


@app.get("/shipments/{shipment_id}/events")
def get_shipment_events(shipment_id: str):
    require_db()
    return (
        supabase.table("shipment_events")
        .select("*")
        .eq("shipment_id", shipment_id)
        .order("event_id")
        .execute()
        .data
    )


@app.get("/inventory")
def list_inventory():
    require_db()
    return supabase.table("inventory").select("*").execute().data


@app.get("/suppliers")
def list_suppliers():
    require_db()
    return supabase.table("suppliers").select("*").order("reliability_score").execute().data


@app.get("/alerts")
def list_alerts():
    require_db()
    return supabase.table("alerts").select("*").order("alert_id", desc=True).limit(20).execute().data


@app.post("/agent/investigate")
def investigate(body: InvestigationRequest):
    require_db()
    events = (
        supabase.table("shipment_events")
        .select("*")
        .eq("shipment_id", body.shipment_id)
        .order("event_id")
        .execute()
        .data
    )
    last_good = find_last_known_good_node(events)
    route = find_shortest_route("Nashua", "Scranton")
    return {
        "shipment_id": body.shipment_id,
        "last_known_good_node": last_good["node"] if last_good else "Unknown",
        "dead_zone_check": filter_dead_zone_events(events),
        "recommended_backup_route": route,
        "summary": f"Shipment {body.shipment_id} stopped reporting after {last_good['node'] if last_good else 'an unknown node'}. Recommend emergency A4 transfer from Nashua to Scranton.",
    }
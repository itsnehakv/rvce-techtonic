from typing import List, Dict, Optional


def find_last_known_good_node(events: List[Dict]) -> Optional[Dict]:
    ok_events = [e for e in events if str(e.get("status", "")).upper() == "OK"]
    if not ok_events:
        return None
    return ok_events[-1]


def filter_dead_zone_events(events: List[Dict]) -> Dict:
    buffered = [e for e in events if str(e.get("status", "")).upper() == "BUFFERED"]
    is_recovered = bool(buffered) and str(events[-1].get("status", "")).upper() == "OK"
    last_status = str(events[-1].get("status", "")).upper() if events else ""
    return {
        "buffered_count": len(buffered),
        "is_dead_zone_recovered": is_recovered,
        "should_trigger_alarm": (not is_recovered) and last_status in ("MISSING", "DELAYED"),
    }


def calculate_supplier_reliability(total_orders: int, delayed_orders: int) -> Dict:
    if total_orders <= 0:
        return {"reliability_score": 100.0, "risk_level": "LOW"}
    on_time = max(total_orders - delayed_orders, 0)
    score = round((on_time / total_orders) * 100, 1)
    if score >= 85:
        risk = "LOW"
    elif score >= 65:
        risk = "MEDIUM"
    else:
        risk = "HIGH"
    return {"reliability_score": score, "risk_level": risk}


def calculate_stockout_days(current_stock: int, daily_demand: float) -> Dict:
    if daily_demand <= 0:
        return {"days_left": 999, "critical": False}
    days_left = round(current_stock / daily_demand, 1)
    return {"days_left": days_left, "critical": days_left <= 3.0}
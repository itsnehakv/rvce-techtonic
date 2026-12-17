from pydantic import BaseModel
from typing import Optional


class EventIn(BaseModel):
    shipment_id: str
    node: str
    status: str = "OK"  # OK, DELAYED, BUFFERED, MISSING
    timestamp: Optional[str] = None


class RouteRequest(BaseModel):
    origin: str
    destination: str


class StockoutRequest(BaseModel):
    current_stock: int
    daily_demand: float


class SupplierScoreRequest(BaseModel):
    total_orders: int
    delayed_orders: int


class InvestigationRequest(BaseModel):
    shipment_id: str
    reason: Optional[str] = "No heartbeat received"
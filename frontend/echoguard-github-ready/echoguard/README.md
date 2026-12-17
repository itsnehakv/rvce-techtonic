# EchoGuard — Dunder Mifflin Forensic Supply Chain

A dark React + Tailwind supply-chain control tower demo with Leaflet mapping, shipment event timelines, an investigator workflow, stockout/supplier views, and a mock-data mode.

## Run locally

```bash
npm install
npm run dev
```

Open http://localhost:5173.

## Backend

Default API base URL: `http://127.0.0.1:8000`. To override it, create `.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The **Demo data** checkbox in the header is enabled by default. Turn it off to call the backend. Backend errors are shown in the UI; enable Demo data again to continue without the server.

## API contract used

| Method | Endpoint | Request |
|---|---|---|
| GET | `/shipments` | — |
| GET | `/shipments/missing` | — |
| GET | `/alerts` | — |
| POST | `/events/ingest` | `{ "shipment_id":"DM1042", "node":"Utica Hub", "status":"MISSING" }` |
| POST | `/agent/investigate` | `{ "shipment_id":"DM1042", "reason":"No heartbeat received" }` |
| POST | `/route/optimize` | `{ "origin":"Nashua", "destination":"Scranton" }` |
| POST | `/metrics/stockout` | `{}` |
| POST | `/metrics/supplier` | `{}` |

Responses are expected as JSON. For list endpoints, return arrays or objects with `shipments`, `alerts`, `stock`/`data`, or `suppliers`/`data` keys. Shipment objects can include `events: [{node,status,timestamp}]`.

## Project structure

```text
src/
  api.js                    # All fetch calls + mock fallback data
  App.jsx                   # App state, navigation, API orchestration
  main.jsx
  index.css
  components/
    Navbar.jsx
    KpiCards.jsx
    BranchMap.jsx
    ShipmentsTable.jsx
    AlertsFeed.jsx
    InvestigatorPanel.jsx
    InventorySuppliers.jsx
    ui.jsx
```

## Notes for integration

- The backend must enable CORS for the Vite dev origin (`http://localhost:5173`).
- API response property names should match the contract above; adjust only `src/api.js` if your backend uses different names.
- Approve Transfer is intentionally a local demo state until a transfer-approval endpoint exists.
- The recovery button posts an `OK` event for demo shipment `DM1029`; adjust the sample payload to match your recovery workflow.

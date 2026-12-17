export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

const mock = {
  shipments: [
    {shipment_id:'DM1042',product:'Premium A4 Copy Paper',qty:240,origin:'Buffalo',destination:'Scranton',current_node:'Utica Hub',last_known_good_node:'Utica Hub',status:'MISSING',updated_at:'2026-12-17T12:42:00+05:30',events:[{node:'Buffalo Dispatch',status:'OK',timestamp:'2026-12-17T08:10:00+05:30'},{node:'Utica Hub',status:'OK',timestamp:'2026-12-17T10:25:00+05:30'},{node:'Utica Hub',status:'BUFFERED',timestamp:'2026-12-17T11:02:00+05:30'},{node:'Utica Hub',status:'MISSING',timestamp:'2026-12-17T12:42:00+05:30'}]},
    {shipment_id:'DM1038',product:'Legal-size Paper',qty:120,origin:'Stamford',destination:'Scranton',current_node:'Binghamton',last_known_good_node:'Binghamton',status:'DELAYED',updated_at:'2026-12-17T12:15:00+05:30',events:[{node:'Stamford',status:'OK',timestamp:'2026-12-17T08:00:00+05:30'},{node:'Binghamton',status:'DELAYED',timestamp:'2026-12-17T12:15:00+05:30'}]},
    {shipment_id:'DM1035',product:'Toner Cartridge 78A',qty:36,origin:'Nashua',destination:'Utica',current_node:'Utica',last_known_good_node:'Utica',status:'OK',updated_at:'2026-12-17T12:51:00+05:30',events:[{node:'Nashua',status:'OK',timestamp:'2026-12-17T09:00:00+05:30'},{node:'Utica',status:'OK',timestamp:'2026-12-17T12:51:00+05:30'}]},
    {shipment_id:'DM1029',product:'Desktop Organizer',qty:54,origin:'Scranton',destination:'Stamford',current_node:'Allentown',last_known_good_node:'Allentown',status:'BUFFERED',updated_at:'2026-12-17T11:48:00+05:30',events:[{node:'Scranton',status:'OK',timestamp:'2026-12-17T08:20:00+05:30'},{node:'Allentown',status:'BUFFERED',timestamp:'2026-12-17T11:48:00+05:30'}]}
  ],
  alerts:[{id:1,title:'Shipment heartbeat lost',shipment_id:'DM1042',message:'No telemetry received from Utica Hub. Last confirmed scan is available.',timestamp:'2026-12-17T12:42:00+05:30',level:'critical'},{id:2,title:'Transit delay detected',shipment_id:'DM1038',message:'Shipment has exceeded its expected dwell time at Binghamton.',timestamp:'2026-12-17T12:15:00+05:30',level:'warning'},{id:3,title:'Dead-zone buffer engaged',shipment_id:'DM1029',message:'Offline event buffer retained 3 scans pending reconnection.',timestamp:'2026-12-17T11:48:00+05:30',level:'warning'}],
  stock:[{branch:'Scranton',sku:'A4 Paper',on_hand:420,days_left:2.1},{branch:'Utica',sku:'Toner 78A',on_hand:188,days_left:8.4},{branch:'Stamford',sku:'A4 Paper',on_hand:310,days_left:5.2},{branch:'Nashua',sku:'A4 Paper',on_hand:690,days_left:12.6},{branch:'Buffalo',sku:'Legal Paper',on_hand:95,days_left:2.8}],
  suppliers:[{name:'Northeast Paper Co.',reliability:96,risk_level:'LOW',lead_time_days:2},{name:'Metro Office Supply',reliability:82,risk_level:'MEDIUM',lead_time_days:4},{name:'Rapid Toner Logistics',reliability:61,risk_level:'HIGH',lead_time_days:7}],
};

let mockMode = true;
export const setMockMode = value => { mockMode = value; };
export const getMockMode = () => mockMode;
const delay = ms => new Promise(r => setTimeout(r,ms));
async function request(path, options={}, fallback) {
  if (mockMode) { await delay(220); return structuredClone(typeof fallback === 'function' ? fallback() : fallback); }
  try {
    const res = await fetch(`${API_BASE}${path}`, {headers:{'Content-Type':'application/json',...(options.headers||{})},...options});
    if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
    return await res.json();
  } catch (err) { console.warn(`EchoGuard API ${path}:`,err); throw err; }
}
export const api = {
  shipments: () => request('/shipments',{},mock.shipments),
  missingShipments: () => request('/shipments/missing',{},mock.shipments.filter(s=>['MISSING','DELAYED','BUFFERED'].includes(s.status))),
  alerts: () => request('/alerts',{},mock.alerts),
  stockout: () => request('/metrics/stockout',{method:'POST',body:JSON.stringify({})},mock.stock),
  suppliers: () => request('/metrics/supplier',{method:'POST',body:JSON.stringify({})},mock.suppliers),
  ingestEvent: async payload => {
    const result = await request('/events/ingest',{method:'POST',body:JSON.stringify(payload)}, {ok:true,message:'Event ingested'});
    if (mockMode) { const s=mock.shipments.find(x=>x.shipment_id===payload.shipment_id); if(s){s.status=payload.status;s.current_node=payload.node;s.last_known_good_node=payload.node;s.events.push({node:payload.node,status:payload.status,timestamp:new Date().toISOString()});} mock.alerts.unshift({id:Date.now(),title:'Missing shipment reported',shipment_id:payload.shipment_id,message:`${payload.status} event received at ${payload.node}.`,timestamp:new Date().toISOString(),level:'critical'}); }
    return result;
  },
  investigate: (payload) => request('/agent/investigate',{method:'POST',body:JSON.stringify(payload)}, {shipment_id:payload.shipment_id,last_known_good_node:'Utica Hub',last_known_good_timestamp:'2026-12-17T10:25:00+05:30',dead_zone_check:'Likely signal drop — buffered telemetry confirms a temporary connectivity gap.',root_cause_summary:'The vehicle entered a low-coverage corridor after its last confirmed scan. Buffered events indicate the shipment may still be in transit; physical verification is recommended.',recommended_action:'Dispatch a local runner to verify the Utica Hub handoff. Transfer 120 reams of A4 paper from Nashua to Scranton to protect branch availability.'}),
  optimizeRoute: payload => request('/route/optimize',{method:'POST',body:JSON.stringify(payload)}, {path:[payload.origin,'Utica','Binghamton',payload.destination],distance_miles:176,estimated_co2_kg:42.8}),
};
export const getMockData = () => mock;

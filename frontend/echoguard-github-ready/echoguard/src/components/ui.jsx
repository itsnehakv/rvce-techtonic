import React from 'react';
export function Card({children,className=''}){return <section className={`rounded-2xl border border-line bg-panel/90 ${className}`}>{children}</section>}
export function SectionTitle({eyebrow,title,action}){return <div className="mb-4 flex items-end justify-between gap-3"><div><p className="mb-1 text-[10px] font-bold uppercase tracking-[.2em] text-lime">{eyebrow}</p><h2 className="text-base font-semibold tracking-tight text-slate-100">{title}</h2></div>{action}</div>}
export function Status({value}){const c=value==='OK'?'bg-lime/10 text-lime border-lime/20':value==='MISSING'?'bg-danger/10 text-red-300 border-danger/30':'bg-amber/10 text-amber border-amber/20';return <span className={`rounded-md border px-2 py-1 text-[9px] font-extrabold tracking-wider ${c}`}>{value}</span>}
export function SmallLabel({children}){return <span className="text-[10px] font-semibold uppercase tracking-widest text-muted">{children}</span>}

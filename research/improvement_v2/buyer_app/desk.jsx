import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';

const units = n => Math.round(n).toLocaleString('en-IN');
const tabs = {
  'Priority review': p => Boolean(p.rank),
  'All products': () => true,
  'Warnings': p => p.warnings.length > 0,
  'Blocked': p => p.errors.length > 0
};
const fields = {sku_id:'Product ID',category:'Category',sub_category:'Subcategory',material:'Material',colour:'Colour',brand_tier:'Brand tier',price_band:'Price band',price_inr:'Retail price (INR)',launch_date:'Launch date',marketing_spend_flag:'Launch campaign'};

function Detail({p}) {
  return <aside aria-label="Selected product">
    <div className="eyebrow">PRODUCT READINESS</div><h2>{p.sku_name}</h2>
    <span className={'pill '+(p.errors.length?'bad':p.warnings.length?'warn':'ok')}>{p.status}</span>
    <h3>Input checks</h3>
    {p.errors.map(x=><p className="issue bad" key={x}>{x} Resolve before forecasting.</p>)}
    {p.warnings.map(x=><p className="issue warn" key={x}>{x} Verify with the supplier.</p>)}
    {!p.errors.length && !p.warnings.length && <p>Required values are valid and the categories are familiar from training.</p>}
    <dl>{Object.entries(fields).map(([key,label])=><React.Fragment key={key}><dt>{label}</dt><dd>{key==='marketing_spend_flag'?({'1':'Yes','0':'No'}[p[key]]??'Unknown'):p[key]?.replaceAll('_',' ')||'Missing'}</dd></React.Fragment>)}</dl>
    <h3>Why review this product?</h3>
    <p>{p.rank?'Rank '+p.rank+' of 10 by demand range. ':''}The middle 80% of simulated national eight-week totals span <strong>{units(p.low)}–{units(p.high)} units</strong>. A wider range exposes the buyer to a larger difference in possible unit demand.</p>
  </aside>;
}

function Desk({data}) {
  const [tab,setTab]=useState('Priority review'), [query,setQuery]=useState(''), [id,setId]=useState(null);
  const all=data.items, counts=Object.fromEntries(Object.entries(tabs).map(([k,test])=>[k,all.filter(test).length]));
  const rows=all.filter(tabs[tab]).filter(p=>[p.sku_name,p.sku_id,p.category,p.material].join(' ').toLowerCase().includes(query.trim().toLowerCase()));
  const selected=rows.find(p=>p.sku_id===id)??rows[0];
  return <><header><b>Saffron Retail</b><span>Buying desk</span></header><main>
    <div className="eyebrow">{data.snapshot} · NATIONAL CATALOGUE</div><h1>Launch review</h1>
    <p>Check product details and review the widest eight-week demand ranges before planning an order.</p>
    <nav aria-label="Catalogue views">{Object.keys(tabs).map(k=><button key={k} aria-pressed={k===tab} onClick={()=>{setTab(k);setId(null)}}>{k} <b>{counts[k]}</b></button>)}</nav>
    <div className="layout"><section><label htmlFor="search">Search this view</label><input id="search" type="search" placeholder="Product, SKU, category or material" value={query} onChange={e=>setQuery(e.target.value)}/>
    <div className="caption">{tab==='Priority review'?'Ranked by total-demand P90 minus P10, in units. Larger launches can rank higher.':rows.length+' matching products'}</div>
    {rows.length?<div className="scroll"><table><thead><tr><th>Product</th><th>Readiness</th><th>Range width</th></tr></thead><tbody>{rows.map(p=><tr key={p.sku_id} className={selected?.sku_id===p.sku_id?'selected':''}><td><button aria-pressed={selected?.sku_id===p.sku_id} onClick={()=>setId(p.sku_id)}>{p.rank&&<small>#{p.rank} </small>}{p.sku_name}</button><small>{p.sku_id}</small></td><td>{p.status}</td><td>{units(p.width)}</td></tr>)}</tbody></table></div>:<p role="status">{query?'No matches in this view. Clear the search or choose All products.':'No products in this view.'}</p>}</section>
    {selected&&<Detail p={selected}/>}</div></main></>;
}

function App(){
 const [data,setData]=useState(null),[error,setError]=useState(false),[attempt,retry]=useState(0);
 useEffect(()=>{const ctrl=new AbortController();setError(false);fetch('/api/catalogue',{signal:ctrl.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(setData).catch(e=>{if(e.name!=='AbortError')setError(true)});return ()=>ctrl.abort()},[attempt]);
 if(error)return <main role="alert"><h1>Catalogue unavailable</h1><p>Check the catalogue service and its verified source files.</p><button onClick={()=>retry(attempt+1)}>Retry</button></main>;
 return data?<Desk data={data}/>:<main role="status">Loading launch catalogue…</main>;
}
createRoot(document.getElementById('root')).render(<App/>);

import { useState } from "react";
import { num } from "./domain";
import type { Order } from "./Planner";

function money(value: string) {
  if (!/^\d{1,6}(\.\d{1,2})?$/.test(value.trim())) return null;
  const [whole, fractional = ""] = value.trim().split(".");
  return Number(whole) * 100 + Number(fractional.padEnd(2, "0"));
}

function quantity(value: string, minimum: number) {
  if (!/^\d{1,8}$/.test(value.trim())) return null;
  const n = Number(value);
  return n >= minimum && n <= 10_000_000 ? n : null;
}

function quote(order: Order, units: number) {
  const short = order.totals.reduce((sum, demand) => sum + Math.max(0, demand - units), 0) / order.totals.length;
  const left = order.totals.reduce((sum, demand) => sum + Math.max(0, units - demand), 0) / order.totals.length;
  return { short, left, loss: short * order.shortage + left * order.leftover };
}

const inr = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

export function SupplierCheck({ order }: { order: Order }) {
  const [budget, setBudget] = useState("");
  const [price, setPrice] = useState("");
  const [pack, setPack] = useState("");
  const [minimum, setMinimum] = useState("");
  const cash = money(budget);
  const unitCost = money(price);
  const packSize = quantity(pack, 1);
  const minimumOrder = quantity(minimum, 0);
  const supplied = [budget, price, pack, minimum].every((value) => value.trim() !== "");
  const valid = cash !== null && unitCost !== null && unitCost > 0 && packSize !== null && minimumOrder !== null;
  const rows: { label: string; units: number; fits: boolean }[] = [];
  let empty = false;
  if (valid) {
    const firstPack = Math.max(1, Math.ceil(minimumOrder / packSize));
    const lastPack = Math.floor(Math.min(10_000_000, Math.floor(cash / unitCost)) / packSize);
    const fits = (units: number) => units === 0 || !(units % packSize) && units >= firstPack * packSize && units <= lastPack * packSize;
    rows.push({ label: "Model recommendation", units: order.recommended, fits: fits(order.recommended) });
    if (order.units !== order.recommended) rows.push({ label: "Your current plan", units: order.units, fits: fits(order.units) });
    empty = firstPack > lastPack;
    if (!empty && !fits(order.recommended)) {
      const nearest = Math.max(firstPack, Math.min(lastPack, Math.round(order.recommended / packSize))) * packSize;
      rows.push({ label: "Closest order that fits", units: nearest, fits: true });
    }
    if (order.recommended !== 0 && order.units !== 0) rows.push({ label: "Defer the order", units: 0, fits: true });
  }
  return <details className="panel supplierCheck">
    <summary>Check your budget and supplier terms</summary>
    <p>Enter the terms for this product. Use a minimum of 0 or a pack of 1 if your supplier confirms those terms. These checks update here as you type.</p>
    <div className="supplierFields">
      <label>Available budget (₹)<input inputMode="decimal" value={budget} onChange={(e) => setBudget(e.target.value)} /></label>
      <label>Supplier cost per unit (₹)<input inputMode="decimal" value={price} onChange={(e) => setPrice(e.target.value)} /></label>
      <label>Units per pack<input inputMode="numeric" value={pack} onChange={(e) => setPack(e.target.value)} /></label>
      <label>Minimum order (units)<input inputMode="numeric" value={minimum} onChange={(e) => setMinimum(e.target.value)} /></label>
    </div>
    <p aria-live="polite">{!supplied ? "Enter all four terms to check whether the order fits." : !valid ?
      "Use rupee amounts below ₹10 lakh with up to two decimal places, a positive unit cost, and whole units for the pack and minimum." :
      empty ? "No positive order fits. Consider deferring or confirming the terms with your supplier." :
      rows[0].fits ? "The model recommendation fits the terms you entered." : "The model recommendation does not fit the terms you entered."}</p>
    {valid && <><div className="supplierResults" role="region" aria-label="Budget and supplier comparison" tabIndex={0}>
      <table>
        <thead><tr><th scope="col">Option</th><th scope="col">Units</th><th scope="col">Spend</th><th scope="col">Expected short</th><th scope="col">Expected left</th><th scope="col">Loss (cost units)</th><th scope="col">Check</th></tr></thead>
        <tbody>{rows.map((row) => {
          const result = quote(order, row.units);
          return <tr key={row.label}><th scope="row">{row.label}</th><td>{num(row.units)}</td><td>{inr.format(row.units * unitCost / 100)}</td><td>{num(result.short, 1)}</td><td>{num(result.left, 1)}</td><td>{num(result.loss, 2)}</td><td>{row.fits ? "Fits" : "Over budget or supplier limit"}</td></tr>;
        })}</tbody>
      </table>
    </div><p>All rows use the active {order.shortage}:{order.leftover} shortage and leftover penalties. To choose another quantity, enter it in Override units above and calculate the plan.</p></>}
  </details>;
}

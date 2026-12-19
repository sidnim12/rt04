import { useRef, useState } from "react";
import { type Workspace, label, distinct } from "./domain";
import { download } from "./Planner";
import { ScrollRegion } from "./shared";

const fields = [
  "sku_id",
  "sku_name",
  "category",
  "sub_category",
  "colour",
  "material",
  "price_inr",
  "price_band",
  "brand_tier",
  "launch_date",
  "launch_month",
  "marketing_spend_flag",
] as const;

const FIELD_META: Record<
  (typeof fields)[number],
  { title: string; placeholder?: string }
> = {
  sku_id: { title: "SKU ID", placeholder: "SKU-NEW-001" },
  sku_name: {
    title: "Product name",
    placeholder: "Kavyora Cotton Kurta - Indigo",
  },
  category: { title: "Category" },
  sub_category: { title: "Subcategory" },
  colour: { title: "Colour", placeholder: "Indigo" },
  material: { title: "Material", placeholder: "Cotton" },
  price_inr: { title: "Selling price (INR)", placeholder: "1299" },
  price_band: { title: "Price tier" },
  brand_tier: { title: "Brand tier" },
  launch_date: { title: "Launch Monday (Jul–Sep 2026)" },
  launch_month: { title: "Launch month (7, 8, or 9)", placeholder: "7" },
  marketing_spend_flag: { title: "Campaign (weeks 1–4)" },
};

type Forecast = { sku_id: string; buy: number; weeks: number[][]; allocation: Record<string,number>; expected_shortage: number; expected_leftover: number; base: number[]; calibration_delta: number[]; catboost: number[]; lightgbm: number[]; comparables: string[] };

type Preview = {
  row: number;
  sku: string;
  name: string;
  errors: string[];
  warnings: string[];
};

export function Intake({ d }: { d: Workspace }) {
  const [rows, set] = useState<Preview[]>([]);
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const [category, choose] = useState("");
  const [input, saveInput] = useState<string | File>("");
  const [forecasts, showForecasts] = useState<Forecast[]>([]);
  const [shortage, setShortage] = useState(1);
  const [leftover, setLeftover] = useState(1);
  const monthRef = useRef<HTMLInputElement>(null);

  function clear() {
    showForecasts([]);
    saveInput("");
    fail("");
    set([]);
  }

  async function preview(body: string | File) {
    clear();
    wait(true);
    try {
      if (body instanceof File && body.size > 262144)
        throw Error("Maximum size is 256 KiB.");
      const res = await fetch("/api/preview?snapshot=" + d.snapshot, {
        method: "POST",
        body,
        headers: { "Content-Type": "text/csv" },
      });
      const json = await res.json();
      if (!res.ok) throw Error(json.detail);
      if (json.snapshot !== d.snapshot) throw Error("Refresh the workspace.");
      set(json.rows);
      saveInput(body);
    } catch (e) {
      fail(e instanceof Error ? e.message : "Preview failed.");
    } finally {
      wait(false);
    }
  }

  async function forecast() {
    wait(true);
    fail("");
    showForecasts([]);
    try {
      const response = await fetch(`/api/v1/forecast?snapshot=${d.snapshot}&shortage=${shortage}&leftover=${leftover}`, {method: "POST", body: input});
      const json = await response.json();
      if (!response.ok) throw Error(typeof json.detail === "string" ? json.detail : "Check product attributes and positive costs.");
      showForecasts(json.products);
    } catch (err) { fail(err instanceof Error ? err.message : "Forecast unavailable"); }
    finally { wait(false); }
  }
  return (
    <>
      <div>
        <h1>New product input</h1>
        <p>
          Validate your launch, then forecast with the separately fitted Phase 6 research model. The Phase 7 submission catalogue contains{" "}
          {d.products.length} verified catalogue launches.
        </p>
        <a href="#catalogue">Choose an existing launch for a forecast</a>
      </div>

      <div className="panel">
        <div className="row wrap">
          <div>
            <h2>CSV batch screening</h2>
            <p>
              UTF-8 CSV · up to 150 rows and 256 KiB · keep the template column
              order.
            </p>
          </div>
          <div className="actions">
            <button
              type="button"
              onClick={() => download("launch-template", [[...fields]])}
            >
              Download template
            </button>
            <button
              type="button"
              onClick={() =>
                download("launch-template-example", [
                  [...fields],
                  [
                    "SKU-NEW-001",
                    "Kavyora Cotton Straight Kurta - Indigo",
                    "apparel",
                    "kurtas",
                    "Indigo",
                    "Cotton",
                    1299,
                    "mid",
                    "national_brand",
                    "2026-07-06",
                    7,
                    1,
                  ],
                ])
              }
            >
              Download example CSV
            </button>
          </div>
        </div>
        <input
          aria-label="Upload CSV"
          disabled={busy}
          className="region"
          type="file"
          accept=".csv,text/csv"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) preview(file);
            e.target.value = "";
          }}
        />
      </div>

      <form
        className="panel"
        onChange={clear}
        onSubmit={(e) => {
          e.preventDefault();
          const form = new FormData(e.currentTarget);
          preview(
            fields.join(",") +
              "\n" +
              fields
                .map(
                  (k) => '"' + String(form.get(k)).replaceAll('"', '""') + '"',
                )
                .join(","),
          );
        }}
      >
        <h2>Manual product check</h2>
        <p>
          Pick a launch Monday from 6 July to 28 September 2026. Launch month
          syncs automatically (7, 8, or 9).
        </p>
        <div className="grid region">
          {fields.map((k) => (
            <label key={k}>
              {FIELD_META[k].title}
              {[
                "category",
                "sub_category",
                "brand_tier",
                "price_band",
                "marketing_spend_flag",
              ].includes(k) ? (
                <select
                  name={k}
                  required
                  defaultValue=""
                  onChange={(e) => {
                    if (k === "category") choose(e.target.value);
                  }}
                >
                  <option value="">Choose…</option>
                  {distinct(
                    d.products.filter(
                      (p) =>
                        k !== "sub_category" ||
                        !category ||
                        category === p.category,
                    ),
                    k,
                  ).map((v) => (
                    <option key={v} value={v}>
                      {k === "marketing_spend_flag"
                        ? v === "1"
                          ? "Active (weeks 1–4)"
                          : "No campaign"
                        : label(v)}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  name={k}
                  ref={k === "launch_month" ? monthRef : undefined}
                  autoComplete="off"
                  spellCheck={k === "sku_id" ? false : undefined}
                  placeholder={FIELD_META[k].placeholder}
                  required
                  maxLength={180}
                  type={
                    k === "launch_date"
                      ? "date"
                      : k === "price_inr" || k === "launch_month"
                        ? "number"
                        : "text"
                  }
                  min={k === "launch_date" ? "2026-07-06" : undefined}
                  max={k === "launch_date" ? "2026-09-28" : undefined}
                  step="any"
                  onChange={(e) => {
                    if (k === "launch_date" && monthRef.current) {
                      const val = e.target.value;
                      if (/^\d{4}-\d{2}-\d{2}$/.test(val)) {
                        const m = Number(val.slice(5, 7));
                        if ([7, 8, 9].includes(m)) {
                          monthRef.current.value = String(m);
                        }
                      }
                    }
                  }}
                />
              )}
            </label>
          ))}
        </div>
        <button disabled={busy} className="primary">
          Validate product
        </button>
      </form>

      <div role="status">
        {busy ? (
          <div className="panel">Checking inputs…</div>
        ) : error ? (
          <div className="panel fieldError" role="alert">
            {error}
          </div>
        ) : (
          !!rows.length && (
            <div className="panel flush">
              <div className="inset">
                <h2>
                  {rows.filter((r) => !r.errors.length).length} of {rows.length}{" "}
                  valid
                </h2>
                <p>
                  The forecast uses 123 eight-week demand scenarios and your unit costs.
                </p>
              </div>
              <label>Shortage penalty <input type="number" min="0.01" value={shortage} onChange={e=>{setShortage(Number(e.target.value)); showForecasts([]);}} /></label>
              <label>Leftover penalty <input type="number" min="0.01" value={leftover} onChange={e=>{setLeftover(Number(e.target.value)); showForecasts([]);}} /></label>
              <button disabled={busy || rows.some(r=>r.errors.length>0) || shortage<=0 || leftover<=0} onClick={forecast}>Generate candidate forecast</button>
              {forecasts.map(f=><section key={f.sku_id}><h3>{f.sku_id} · Buy {f.buy} units</h3>
                <p>Expected shortage {f.expected_shortage.toFixed(1)} units · expected leftovers {f.expected_leftover.toFixed(1)} units.</p>
                <p>Week one combines CatBoost ({f.catboost[0].toFixed(1)} units) and LightGBM ({f.lightgbm[0].toFixed(1)} units) equally. X3 changes the base of {f.base[0].toFixed(1)} by {f.calibration_delta[0].toFixed(1)} units to give the weekly median.</p>
                <p>Cluster buys: {Object.entries(f.allocation).map(([k,v])=>k+" "+v).join(", ")}.</p>
                <p>Closest historical launches: {f.comparables.slice(0,3).join(", ")}.</p>
                <table><thead><tr><th>Week</th><th>P10</th><th>P50</th><th>P90</th></tr></thead><tbody>{f.weeks.map((w,i)=><tr key={i}><td>{i+1}</td>{w.map((v,j)=><td key={j}>{v.toFixed(1)}</td>)}</tr>)}</tbody></table>
                <button onClick={()=>download(f.sku_id+"-forecast",[["sku_id","week_number","p10","p50","p90"],...f.weeks.map((w,i)=>[f.sku_id,i+1,...w])])}>Export forecast CSV</button></section>)}
              <ScrollRegion label="Product validation results">
                <table>
                  <thead>
                    <tr>
                      <th>Row</th>
                      <th>SKU & Name</th>
                      <th>Status</th>
                      <th>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((r) => {
                      const ok = !r.errors.length;
                      return (
                        <tr key={r.row}>
                          <td>{r.row}</td>
                          <td>
                            <b>{r.sku || "—"}</b>
                            <small>{r.name || "Unnamed"}</small>
                          </td>
                          <td>
                            <span
                              className={
                                ok
                                  ? r.warnings.length
                                    ? "statusPill warn"
                                    : "statusPill ok"
                                  : "statusPill err"
                              }
                            >
                              {ok
                                ? r.warnings.length
                                  ? "Valid (warnings)"
                                  : "Valid"
                                : "Invalid"}
                            </span>
                          </td>
                          <td className="reasonCell">
                            {[
                              ...r.errors,
                              ...r.warnings.map((w) => `Warning: ${w}`),
                            ].join(" · ") || "Passed all attribute checks"}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </ScrollRegion>
            </div>
          )
        )}
      </div>
    </>
  );
}


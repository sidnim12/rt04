import { useState } from "react";
import { type Workspace, label, distinct } from "./domain";
import { download } from "./Planner";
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
  function clear() {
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
    } catch (e) {
      fail(e instanceof Error ? e.message : "Preview failed.");
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <div>
        <h1>New product input</h1>
        <p>
          Check launch attributes before handing them to the modelling team.
          Preview only. No fitted model is available for new SKUs. Nothing is
          saved or added to the 150 launches.
        </p>
        <a href="#catalogue">Choose an existing launch for a forecast →</a>
      </div>
      <div className="panel">
        <div className="row wrap">
          <h2>CSV batch</h2>
          <button onClick={() => download("launch-template", [[...fields]])}>
            Download template
          </button>
        </div>
        <p>
          UTF-8 · up to 150 rows and 256 KiB · use the template column order.
        </p>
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
        <h2>Manual entry</h2>
        <p>
          Use a Monday from 6 July to 28 September 2026. Enter the launch month
          as 7, 8 or 9. Campaign 1 means active in weeks 1–4.
        </p>
        <div className="grid region">
          {fields.map((k) => (
            <label key={k}>
              {label(k)}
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
                      {label(v)}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  name={k}
                  autoComplete="off"
                  required
                  maxLength={180}
                  type={
                    k === "launch_date"
                      ? "date"
                      : k === "price_inr" || k === "launch_month"
                        ? "number"
                        : "text"
                  }
                  step="any"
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
        {busy
          ? "Checking inputs…"
          : error ||
            (!!rows.length && (
              <div className="panel">
                <h2>
                  {rows.filter((r) => !r.errors.length).length} of {rows.length}{" "}
                  valid
                </h2>
                {rows.map((r) => (
                  <p key={r.row}>
                    Row {r.row} · {r.sku} {r.name} ·{" "}
                    {r.errors.join(", ") || "Valid"} {r.warnings.join(", ")}
                  </p>
                ))}
              </div>
            ))}
      </div>
    </>
  );
}

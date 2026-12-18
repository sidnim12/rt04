import { useState } from "react";
import { type Workspace, type Product, label, num, distinct } from "./domain";
import { Policy } from "./Planner";
import { ProductLink, ScrollRegion } from "./shared";

function ReviewNote({ storageKey }: { storageKey: string }) {
  const [note, edit] = useState<{ done: boolean; text: string }>(() => {
    try {
      return (
        JSON.parse(localStorage.getItem(storageKey) || "null") || {
          done: false,
          text: "",
        }
      );
    } catch {
      return { done: false, text: "" };
    }
  });
  const [error, fail] = useState(false);
  function save(value: typeof note) {
    edit(value);
    try {
      localStorage.setItem(storageKey, JSON.stringify(value));
      fail(false);
    } catch {
      fail(true);
    }
  }
  return (
    <div>
      <label>
        Buyer note
        <textarea
          rows={2}
          maxLength={800}
          placeholder="Record stock check, pricing note, or sign-off decision…"
          value={note.text}
          onChange={(e) => save({ ...note, text: e.target.value })}
        />
      </label>
      <div className="row">
        <label className="actions">
          <input
            type="checkbox"
            checked={note.done}
            onChange={(e) => save({ ...note, done: e.target.checked })}
          />
          Reviewed
        </label>
        <button
          type="button"
          onClick={() => save({ done: false, text: "" })}
        >
          Clear
        </button>
      </div>
      {error && (
        <p role="alert">
          Local storage unavailable. Changes will be lost on reload.
        </p>
      )}
    </div>
  );
}

export function Review({ d }: { d: Workspace }) {
  const queue = d.products
    .filter((p) => p.rank)
    .sort((a, b) => a.rank! - b.rank!);
  return (
    <>
      <div>
        <h1>Risk review</h1>
        <p>
          Ten products with the widest estimated 8-week ranges — review before
          ordering. Range width favors higher-volume launches and measures
          uncertainty exposure, not probability of failure.
        </p>
      </div>
      <div className="calloutBand">
        <b>What to challenge before committing stock</b>
        <p>
          Check high-volume launches for underforecasting (especially week 1 and
          winterwear). Nine incoming launches introduce an unfamiliar material or
          colour. Historical benchmarks reused cohorts and incoming actual sales
          are unavailable. Buyer notes stay in this browser and never alter
          model rank.
        </p>
      </div>
      {queue.map((p) => (
        <div key={p.sku_id} className="panel split">
          <div>
            <div className="crumbMeta">
              <b>
                Review #{p.rank} · {num(p.width)} units wide
              </b>
              {p.unseen && (
                <span className="statusPill warn">Unseen material or colour</span>
              )}
            </div>
            <div className="regionTight">
              <ProductLink
                p={p}
                subtitle={`${label(p.category)} · ${label(p.sub_category)}`}
              />
            </div>
            <p>
              Estimated range: <b>{num(p.low)} – {num(p.high)} units</b> (central{" "}
              {num(p.median)}) · Recommended 1:1 order: <b>{num(p.buy)} units</b>
            </p>
            <p>
              Order sensitivity: {num(p.lowBuy)} units (at 1:3) to{" "}
              {num(p.highBuy)} units (at 3:1)
            </p>
            <a href={"#product/" + p.sku_id + "/plan"}>Challenge buy</a>
          </div>
          <ReviewNote storageKey={"launchiq.v1." + d.snapshot + p.sku_id} />
        </div>
      ))}
    </>
  );
}

export function Portfolio({ d }: { d: Workspace }) {
  const [category, set] = useState("");
  const [priorityOnly, setPriorityOnly] = useState(false);
  const [excluded, exclude] = useState<string[]>([]);
  const visible = d.products.filter(
    (p) => (!category || p.category === category) && (!priorityOnly || p.rank),
  );
  const selected = visible.filter((p) => !excluded.includes(p.sku_id));
  const byId = new Map<string, Product>(visible.map((p) => [p.sku_id, p]));
  return (
    <>
      <div>
        <h1>Portfolio planner</h1>
        <p>
          Apply one cost policy across selected launches. Planned units sum
          each product’s recommended national initial buy under those costs.
        </p>
      </div>
      <div className="panel">
        <div className="actions">
          <select
            aria-label="Portfolio category"
            value={category}
            onChange={(e) => {
              set(e.target.value);
              exclude([]);
            }}
          >
            <option value="">All categories</option>
            {distinct(d.products, "category").map((k) => (
              <option key={k} value={k}>
                {label(k)}
              </option>
            ))}
          </select>
          <button
            type="button"
            aria-pressed={priorityOnly}
            onClick={() => {
              setPriorityOnly((v) => !v);
              exclude([]);
            }}
          >
            {priorityOnly ? "✓ " : ""}Priority 10 only
          </button>
          <button type="button" onClick={() => exclude([])}>
            Select all
          </button>
          <button
            type="button"
            onClick={() => exclude(visible.map((p) => p.sku_id))}
          >
            Select none
          </button>
          <b>{selected.length} selected</b>
        </div>
        <details className="region">
          <summary>Choose individual products ({visible.length})</summary>
          <div className="choices">
            {visible.map((p) => (
              <label key={p.sku_id} className="actions">
                <input
                  type="checkbox"
                  checked={!excluded.includes(p.sku_id)}
                  onChange={(e) =>
                    exclude(
                      e.target.checked
                        ? excluded.filter((x) => x !== p.sku_id)
                        : [...excluded, p.sku_id],
                    )
                  }
                />
                {p.sku_id} · {p.sku_name}
              </label>
            ))}
          </div>
        </details>
      </div>
      {selected.length ? (
        <Policy d={d} skus={selected.map((p) => p.sku_id)}>
          {(orders) => (
            <div className="panel flush">
              <div className="inset">
                <h2>
                  {num(orders.reduce((n, o) => n + o.units, 0))} planned units
                </h2>
                <p>
                  {distinct(selected, "category")
                    .map(
                      (k) =>
                        label(k) +
                        " " +
                        num(
                          orders.reduce(
                            (n, o) =>
                              n +
                              (byId.get(o.sku)?.category === k ? o.units : 0),
                            0,
                          ),
                        ),
                    )
                    .join(" · ")}
                </p>
                <small>
                  Sum of SKU-level optimal orders under the active policy (not a
                  joint portfolio prediction interval).
                </small>
              </div>
              <ScrollRegion label="Portfolio purchase plan">
                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th className="num">Planned units</th>
                      <th className="num">Expected short</th>
                      <th className="num">Expected left</th>
                      <th className="num">Modeled loss · cost units</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((o) => (
                      <tr key={o.sku}>
                        <td>
                          <ProductLink p={byId.get(o.sku)!} />
                        </td>
                        <td className="num">
                          <b>{num(o.units)}</b>
                        </td>
                        <td className="num">{num(o.expected_shortage, 1)}</td>
                        <td className="num">{num(o.expected_leftover, 1)}</td>
                        <td className="num">{num(o.expected_loss, 2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </ScrollRegion>
            </div>
          )}
        </Policy>
      ) : (
        <p>Select products to calculate a plan.</p>
      )}
    </>
  );
}

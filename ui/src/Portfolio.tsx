import { useState } from "react";
import { type Workspace, type Product, label, num, distinct } from "./domain";
import { Policy } from "./Planner";
import { ProductLink } from "./shared";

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
        <button onClick={() => save({ done: false, text: "" })}>Clear</button>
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
          The ten widest eight-week P90–P10 ranges favour high-volume products.
          Width measures units exposed, not the chance of failure. Notes and
          checkmarks stay in this browser and never change rank.
        </p>
      </div>
      <div className="panel">
        <b>What to challenge</b>
        <p>
          Check large launches for underforecasting, especially week one and
          winterwear. Nine incoming products have an unfamiliar material or
          colour. Historical tests reused cohorts and incoming sales are
          unknown.
        </p>
      </div>
      {queue.map((p) => (
        <div key={p.sku_id} className="panel split">
          <div>
            <b>
              Review #{p.rank} · {num(p.width)} units wide
            </b>
            <div className="region">
              <ProductLink p={p} />
            </div>
            <p>
              {num(p.low)} – {num(p.high)} units · Buy {num(p.buy)} at 1:1
            </p>
            <p>
              Buy sensitivity · {num(p.lowBuy)} at 1:3 to {num(p.highBuy)} at
              3:1
            </p>
            {p.unseen && <p>Unseen material or colour</p>}
            <a href={"#product/" + p.sku_id + "/plan"}>Challenge buy →</a>
          </div>
          <ReviewNote storageKey={"launchiq.v1." + d.snapshot + p.sku_id} />
        </div>
      ))}
    </>
  );
}

export function Portfolio({ d }: { d: Workspace }) {
  const [category, set] = useState("");
  const [excluded, exclude] = useState<string[]>([]);
  const visible = d.products.filter(
    (p) => !category || p.category === category,
  );
  const selected = visible.filter((p) => !excluded.includes(p.sku_id));
  const byId = new Map<string, Product>(visible.map((p) => [p.sku_id, p]));
  return (
    <>
      <div>
        <h1>Portfolio planner</h1>
        <p>
          Apply one policy across selected launches. Quantities are national
          initial buys.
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
          <button onClick={() => exclude([])}>Select all</button>
          <button onClick={() => exclude(visible.map((p) => p.sku_id))}>
            Select none
          </button>
          <b>{selected.length} selected</b>
        </div>
        <details className="region">
          <summary>Choose products</summary>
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
              </div>
              <div className="scroll">
                <table>
                  <thead>
                    <tr>
                      {[
                        "Product",
                        "Planned units",
                        "Expected short",
                        "Expected left",
                        "Loss · cost units",
                      ].map((t) => (
                        <th key={t}>{t}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((o) => (
                      <tr key={o.sku}>
                        <td>
                          <ProductLink p={byId.get(o.sku)!} />
                        </td>
                        <td>{num(o.units)}</td>
                        <td>{num(o.expected_shortage, 1)}</td>
                        <td>{num(o.expected_leftover, 1)}</td>
                        <td>{num(o.expected_loss, 2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </Policy>
      ) : (
        <p>Select products to calculate a plan.</p>
      )}
    </>
  );
}

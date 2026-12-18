import { useState } from "react";
import { ArrowDown, PackageCheck } from "lucide-react";
import { type Workspace, type Product, label, num, distinct } from "./domain";
import { Export, Policy, type Order } from "./Planner";
import { ProductLink, ScrollRegion, reviewReasons } from "./shared";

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
          The ten widest sales ranges. Wide means more units at stake, not a
          worse forecast. Notes stay in this browser.
        </p>
      </div>
      <details className="panel"><summary>Ten lowest-confidence forecasts by analogue distance</summary>
        <p>These products have the weakest matching historical launch. Check launch assumptions against their comparables. This distance ranked higher relative errors in four historical Phase 7 cohorts. Its performance for Phase 39 remains unverified.</p>
        <ol>{[...d.products].sort((a,b)=>b.analogueDistance-a.analogueDistance || a.sku_id.localeCompare(b.sku_id)).slice(0,10).map(p=>
          <li key={p.sku_id}><a href={"#product/"+p.sku_id+"/matches"}>{p.sku_name} · {p.sku_id}</a> · nearest distance {p.analogueDistance.toFixed(3)}</li>)}</ol>
      </details>
      <h2>Ten highest commercial exposures</h2>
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
              Range <b>{num(p.low)} – {num(p.high)} units</b> · central estimate
              and 1:1 order <b>{num(p.buy)} units</b> · order moves{" "}
              {num(p.lowBuy)} (1:3) to {num(p.highBuy)} (3:1)
            </p>
            {reviewReasons(p).length > 0 && <>
              <b>Also check</b>
              <ul className="reviewReasons">
                {reviewReasons(p).map((r) => <li key={r}>{r}</li>)}
              </ul>
            </>}
            <a href={"#product/" + p.sku_id + "/plan"}>Challenge buy</a>
          </div>
          <ReviewNote storageKey={"launchiq.v1." + d.snapshot + p.sku_id} />
        </div>
      ))}
    </>
  );
}

const PAGE_SIZE = 12;

function PortfolioResults({ orders, selected, snapshot }: { orders: Order[]; selected: Product[]; snapshot: string }) {
  const [page, setPage] = useState(0);
  const pageCount = Math.ceil(orders.length / PAGE_SIZE);
  const currentPage = Math.min(page, pageCount - 1);
  const start = currentPage * PAGE_SIZE;
  const byId = new Map(selected.map((p) => [p.sku_id, p]));
  const totals = orders.reduce((sum, o) => ({
    units: sum.units + o.units, short: sum.short + o.expected_shortage, left: sum.left + o.expected_leftover
  }), { units: 0, short: 0, left: 0 });
  return <section className="portfolioResults" aria-labelledby="portfolio-results">
    <div className="portfolioResultHead">
      <div><h2 id="portfolio-results">Your order plan</h2></div>
      <Export orders={orders} snapshot={snapshot} />
    </div>
    <dl className="portfolioFigures" data-reveal>
      <div><dt>Planned units</dt><dd>{num(totals.units)}</dd></div>
      <div><dt>Expected units short</dt><dd>{num(totals.short, 1)}</dd></div>
      <div><dt>Expected units left</dt><dd>{num(totals.left, 1)}</dd></div>
    </dl>
    <details className="portfolioMix"><summary>See starting stock by category</summary>
      <ul>{distinct(selected, "category").map((category) => <li key={category}>
        {label(category)} <b>{num(orders.reduce((total, o) => total + (byId.get(o.sku)?.category === category ? o.units : 0), 0))} units</b>
      </li>)}</ul>
    </details>
    <p className="portfolioScope">Sums of per-product plans.</p>
    <ScrollRegion label="Portfolio purchase plan">
      <table>
        <thead><tr>
          <th>Product</th><th className="num">Planned units</th><th className="num">Expected short</th>
          <th className="num">Expected left</th><th className="num">Modeled loss · cost units</th>
        </tr></thead>
        <tbody>{orders.slice(start, start + PAGE_SIZE).map((o) => <tr key={o.sku}>
          <td><ProductLink p={byId.get(o.sku)!} /></td>
          <td className="num"><b>{num(o.units)}</b></td>
          <td className="num">{num(o.expected_shortage, 1)}</td>
          <td className="num">{num(o.expected_leftover, 1)}</td>
          <td className="num">{num(o.expected_loss, 2)}</td>
        </tr>)}</tbody>
      </table>
    </ScrollRegion>
    <div className="portfolioPager">
      <p role="status">{start + 1}–{Math.min(start + PAGE_SIZE, orders.length)} of {orders.length} products</p>
      {pageCount > 1 && <div className="actions">
        <button type="button" disabled={currentPage === 0} onClick={() => setPage(currentPage - 1)}>Previous page</button>
        <button type="button" disabled={currentPage + 1 >= pageCount} onClick={() => setPage(currentPage + 1)}>Next page</button>
      </div>}
    </div>
  </section>;
}

export function Portfolio({ d }: { d: Workspace }) {
  const [category, set] = useState("");
  const [priorityOnly, setPriorityOnly] = useState(false);
  const [excluded, exclude] = useState<string[]>([]);
  const visible = d.products.filter(
    (p) => (!category || p.category === category) && (!priorityOnly || p.rank),
  );
  const selected = visible.filter((p) => !excluded.includes(p.sku_id));
  return (
    <>
      <section className="portfolioHero" aria-labelledby="portfolio-title">
        <div><h1 id="portfolio-title">Portfolio planner</h1>
          <p>Pick products and costs to get one starting order each.</p>
          <a href="#portfolio-selection" onClick={(event) => {
            event.preventDefault();
            const target = document.getElementById("portfolio-selection");
            target?.focus({ preventScroll: true });
            target?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
          }}>Review the selection <ArrowDown aria-hidden="true" size={16} /></a></div>
        <div className="portfolioSlip"><PackageCheck size={25} aria-hidden="true" />
          <strong>{num(selected.length)}</strong><span>products selected</span>
          <small>from {num(d.products.length)} verified launches</small>
        </div>
      </section>
      <section className="portfolioSelection" id="portfolio-selection" tabIndex={-1} aria-labelledby="portfolio-selection-title">
        <h2 id="portfolio-selection-title">Products in this plan</h2>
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
      </section>
      {selected.length ? (
        <Policy d={d} skus={selected.map((p) => p.sku_id)} collapsible>
          {(orders) => (
            <PortfolioResults key={selected.map((p) => p.sku_id).join(",")} orders={orders}
              selected={selected} snapshot={d.snapshot} />
          )}
        </Policy>
      ) : (
        <p>Select products to calculate a plan.</p>
      )}
    </>
  );
}

import {
  type Workspace,
  type Product,
  distinct,
  label,
  date,
  num,
  match,
} from "./domain";
import { ProductLink } from "./shared";

export function Catalogue({
  d,
  params,
}: {
  d: Workspace;
  params: URLSearchParams;
}) {
  const get = (key: string) => params.get(key) || "";
  function change(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (key !== "page") next.delete("page");
    if (value) next.set(key, value);
    else next.delete(key);
    if (key === "category") next.delete("sub_category");
    location.replace("#catalogue?" + next);
  }
  const filters = [
    "category",
    "sub_category",
    "launch_date",
    "marketing_spend_flag",
  ] as const;
  const rows = d.products.filter(
    (p) =>
      match(p, get("q")) &&
      filters.every((k) => !get(k) || String(p[k]) === get(k)) &&
      (!get("review") || p.rank),
  );
  const sort: Record<string, (a: Product, b: Product) => number> = {
    launch: (a, b) => a.launch_date.localeCompare(b.launch_date),
    buy: (a, b) => b.buy - a.buy,
    risk: (a, b) => b.width - a.width,
    name: (a, b) => a.sku_name.localeCompare(b.sku_name),
    price: (a, b) => a.price_inr - b.price_inr,
  };
  rows.sort(
    Object.hasOwn(sort, get("sort"))
      ? sort[get("sort")]
      : get("review")
        ? sort.risk
        : sort.launch,
  );
  const pages = Math.max(1, Math.ceil(rows.length / 12));
  const page = Math.min(pages, Math.max(1, parseInt(get("page")) || 1));
  return (
    <>
      <div className="heading">
        <h1>Launch catalogue</h1>
        <p>
          Choose a product to inspect its national forecast. Prices are in
          Indian rupees.
        </p>
      </div>
      <div className="panel flush">
        <div className="actions inset">
          <input
            aria-label="Filter catalogue"
            placeholder="Product or SKU…"
            value={get("q")}
            onChange={(e) => change("q", e.target.value)}
          />
          {filters.map((k) => (
            <select
              aria-label={label(k)}
              key={k}
              value={get(k)}
              onChange={(e) => change(k, e.target.value)}
            >
              <option value="">
                {k === "marketing_spend_flag" ? "Campaign" : label(k)}
              </option>
              {distinct(
                d.products.filter(
                  (p) =>
                    k !== "sub_category" ||
                    !get("category") ||
                    p.category === get("category"),
                ),
                k,
              ).map((v) => (
                <option key={v} value={v}>
                  {k === "launch_date"
                    ? date(v)
                    : k === "marketing_spend_flag"
                      ? v === "1"
                        ? "Campaign on"
                        : "Campaign off"
                      : label(v)}
                </option>
              ))}
            </select>
          ))}
          <button
            aria-pressed={!!get("review")}
            onClick={() => change("review", get("review") ? "" : "yes")}
          >
            {get("review") ? "✓ " : ""}Priority only
          </button>
          <a href="#catalogue">Clear</a>
        </div>
        <div className="row inset">
          <b>{rows.length} products</b>
          <select
            aria-label="Sort by"
            value={get("sort") || (get("review") ? "risk" : "launch")}
            onChange={(e) => change("sort", e.target.value)}
          >
            <option value="launch">Earliest launch</option>
            <option value="risk">Widest range</option>
            <option value="name">Product A–Z</option>
            <option value="price">Lowest price</option>
            <option value="buy">Largest buy</option>
          </select>
        </div>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  "Product",
                  "Launch",
                  "Price",
                  "Campaign",
                  "8-week P50",
                  "P10 – P90",
                  "Review",
                ].map((t) => (
                  <th key={t}>{t}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.slice(12 * (page - 1), 12 * page).map((p) => (
                <tr key={p.sku_id}>
                  <td>
                    <ProductLink p={p} />
                    <small>
                      {label(p.category)} · {label(p.sub_category)}
                    </small>
                  </td>
                  <td>{date(p.launch_date)}</td>
                  <td>₹{num(p.price_inr)}</td>
                  <td>{p.marketing_spend_flag === "1" ? "Yes" : "No"}</td>
                  <td>{num(p.median)}</td>
                  <td>
                    {num(p.low)} – {num(p.high)}
                  </td>
                  <td>{p.rank ? "Priority " + p.rank : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!rows.length && (
          <p className="inset" role="status">
            No products match. <a href="#catalogue">Clear filters</a>
          </p>
        )}
        <div className="row inset">
          <button
            disabled={page === 1}
            onClick={() => change("page", String(page - 1))}
          >
            Previous
          </button>
          Page {page} of {pages}
          <button
            disabled={page === pages}
            onClick={() => change("page", String(page + 1))}
          >
            Next
          </button>
        </div>
      </div>
    </>
  );
}

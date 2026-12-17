import {
  Shirt,
  Footprints,
  Layers3,
  CookingPot,
  ArrowUpRight,
} from "lucide-react";
import { type Product, label, num, date } from "./domain";
export function Status({ error }: { error?: string }) {
  return (
    <div className="panel" role="status">
      {error ? (
        <>
          <p>{error}</p>
          <button onClick={() => location.reload()}>Retry</button>
        </>
      ) : (
        "Loading verified data…"
      )}
    </div>
  );
}
export const icons: Record<string, typeof Shirt> = {
  apparel: Shirt,
  footwear: Footprints,
  home_textiles: Layers3,
  kitchenware: CookingPot,
};
export function ProductLink({ p }: { p: Product }) {
  const Icon = icons[p.category];
  return (
    <a className="item" href={"#product/" + p.sku_id}>
      <i className={"tile " + p.category}>
        <Icon />
      </i>
      <span>
        {p.sku_name}
        <small>{p.sku_id}</small>
      </span>
    </a>
  );
}
export function ReviewPreview({ rows }: { rows: Product[] }) {
  return (
    <div className="panel flush">
      <div className="row inset">
        <h2>Priority review</h2>
        <a href="#catalogue?review=yes">
          View all <ArrowUpRight />
        </a>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Product</th>
              <th>Category</th>
              <th>Launch</th>
              <th>8-week range · units</th>
              <th>Buy · 1:1</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((p) => (
              <tr key={p.sku_id}>
                <td>
                  <ProductLink p={p} />
                </td>
                <td>{label(p.category)}</td>
                <td>{date(p.launch_date)}</td>
                <td>
                  {num(p.low)} – {num(p.high)}
                </td>
                <td>
                  <b>{num(p.buy)}</b>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

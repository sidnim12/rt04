import { type ReactNode } from "react";
import { ArrowUpRight } from "lucide-react";
import { type Product, label, num, date } from "./domain";
export function ScrollRegion({
  label: regionLabel,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <div className="scroll" tabIndex={0} role="region" aria-label={regionLabel}>
      {children}
    </div>
  );
}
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
export function ProductLink({
  p,
  subtitle,
}: {
  p: Product;
  subtitle?: string;
}) {
  return (
    <a className="item" href={"#product/" + p.sku_id}>
      <span className="itemStack">
        <span className="itemTitle">{p.sku_name}</span>
        <small>
          {p.sku_id}
          {subtitle ? " · " + subtitle : ""}
        </small>
      </span>
    </a>
  );
}
export function reviewReason(p: Product): string {
  const parts = [`Wide range (${num(p.width)} units)`];
  if (p.unseen) parts.push("unseen material/colour");
  return parts.join(" · ");
}
export function ReviewPreview({ rows }: { rows: Product[] }) {
  return (
    <div className="panel flush">
      <div className="row inset">
        <div>
          <h2>Priority review</h2>
          <small>
            Widest 8-week demand ranges to inspect before committing stock
          </small>
        </div>
        <a href="#review">
          View all 10 <ArrowUpRight />
        </a>
      </div>
      <ScrollRegion label="Priority review preview">
        <table>
          <thead>
            <tr>
              <th>Product</th>
              <th>Launch</th>
              <th className="num">Central estimate</th>
              <th className="num">Estimated range · units</th>
              <th className="num">1:1 order · units</th>
              <th>Why flagged</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((p) => (
              <tr key={p.sku_id}>
                <td>
                  <ProductLink p={p} subtitle={label(p.category)} />
                </td>
                <td>{date(p.launch_date)}</td>
                <td className="num">{num(p.median)}</td>
                <td className="num">
                  {num(p.low)} – {num(p.high)}
                </td>
                <td className="num">
                  <b>{num(p.buy)}</b>
                </td>
                <td className="reasonCell">{reviewReason(p)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </ScrollRegion>
    </div>
  );
}

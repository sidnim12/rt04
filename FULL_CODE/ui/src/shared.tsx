import { type ReactNode } from "react";
import { type Product } from "./domain";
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
export function reviewReasons(p: Product): string[] {
  const parts: string[] = [];
  if (p.median >= 3000)
    parts.push("High volume: historical forecasts undershot the biggest sellers by about 21%");
  if (p.unseen) parts.push("Unseen material or colour");
  if (p.sub_category === "winterwear") parts.push("Winterwear: weaker past accuracy");
  if (p.marketing_spend_flag === "1") parts.push("Campaign launch: week one is least accurate");
  return parts;
}

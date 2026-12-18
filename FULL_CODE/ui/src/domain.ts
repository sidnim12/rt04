import { useState, useEffect } from "react";
export type Product = {
  analogueDistance: number;
  sku_id: string;
  sku_name: string;
  category: string;
  sub_category: string;
  price_inr: number;
  brand_tier: string;
  price_band: string;
  material: string;
  colour: string;
  launch_date: string;
  launch_month: string;
  marketing_spend_flag: string;
  season: string;
  low: number;
  median: number;
  high: number;
  width: number;
  rank?: number;
  lowBuy: number;
  highBuy: number;
  buy: number;
  unseen?: boolean;
  curve: number[];
};
export type Week = {
  week: number;
  start: string;
  holiday: string;
  events?: string[];
  p10: number;
  p50: number;
  p90: number;
  band: number[];
  raw: number;
  components: { model: string; field: string; effect: number; units: number }[];
};
export type Workspace = {
  snapshot: string;
  revision: string;
  hashes: Record<string, string>;
  model: string;
  role: string;
  products: Product[];
  score: number;
  wape: number;
  coverage: number;
  launches: number;
  weeks: number;
  scenarios: number;
  inference: boolean;
};
export type Detail = {
  snapshot: string;
  weeks: Week[];
  matches: {
    sku: string;
    name: string;
    launch: string;
    distance: number;
    same: string[];
    differences: Record<string, string>;
    missing?: string[];
    curve: number[];
  }[];
};
export const num = (n: number, places = 0) =>
  n.toLocaleString("en-US", { maximumFractionDigits: places });
export const label = (s: string) =>
  s.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
export const date = (s: string) =>
  new Date(s + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
  });
export const match = (p: Product, q: string) =>
  (p.sku_id + " " + p.sku_name).toLowerCase().includes(q.trim().toLowerCase());
export const sum = (ps: Product[]) => ps.reduce((s, p) => s + p.buy, 0);
export const distinct = (ps: Product[], k: keyof Product) =>
  [...new Set(ps.map((p) => String(p[k])))].sort();
export async function request<T>(
  path: string,
  signal: AbortSignal,
  body?: string,
): Promise<T> {
  const r = await fetch("/api/" + path, {
    signal,
    ...(body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body,
        }
      : {}),
  });
  if (!r.ok) {
    const msg = (await r.json().catch(() => ({}))).detail;
    throw Error(
      typeof msg === "string"
        ? msg
        : "Check your inputs or restart the local server.",
    );
  }
  return r.json();
}
export function useData<T extends { snapshot: string }>(
  path: string,
  snapshot?: string,
  body?: string,
) {
  const [state, set] = useState<{ key: string; data?: T; error?: string }>({
    key: "",
  });
  const key = JSON.stringify([path, snapshot, body]);
  useEffect(() => {
    const c = new AbortController();
    request<T>(path, c.signal, body)
      .then((data) => {
        if (snapshot && snapshot !== data.snapshot)
          throw Error("Snapshot changed. Refresh the workspace.");
        if (!c.signal.aborted) set({ key, data });
      })
      .catch((e) => {
        if (!c.signal.aborted) set({ key, error: e.message });
      });
    return () => c.abort();
  }, [path, snapshot, body, key]);
  return state.key === key ? state : { key };
}

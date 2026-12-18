import { useEffect, useState, type ReactNode } from "react";
import { Download } from "lucide-react";
import {
  BarChart,
  Bar,
  CartesianGrid,
  ReferenceLine,
  Tooltip,
  XAxis,
  YAxis,
  ResponsiveContainer,
} from "recharts";
import { num, request, type Product, type Workspace } from "./domain";
import { explainPurchase } from "./reasoning";
import { RangeScale } from "./RangeScale";
import { ScrollRegion, Status } from "./shared";
import { SupplierCheck } from "./SupplierCheck";

type Allocation = {
  cluster_id: string;
  cluster_name: string;
  share: number;
  buy_qty: number;
};
export type Order = {
  sku: string;
  shortage: number;
  leftover: number;
  recommended: number;
  recommended_loss?: number;
  recommended_shortage?: number;
  recommended_leftover?: number;
  units: number;
  expected_shortage: number;
  expected_leftover: number;
  expected_loss: number;
  shortage_probability: number;
  allocation: Allocation[];
  totals: number[];
  fill_rate: number;
  comparison: {
    policy: string;
    units: number;
    short: number;
    left: number;
    loss: number;
  }[];
};
type Result = { snapshot: string; orders: Order[] };

export function csvCell(value: string | number): string {
  if (typeof value === "number") {
    return '"' + (Number.isFinite(value) ? String(value) : "") + '"';
  }
  const safe = /^[\t\r\n ]*[=+\-@]|^[\t\r]/.test(value)
    ? "'" + value
    : value;
  return '"' + safe.replaceAll('"', '""') + '"';
}

export function download(name: string, rows: (string | number)[][]) {
  const file = new Blob(
    [
      rows.map((row) => row.map((x) => csvCell(x)).join(",")).join("\r\n") +
        "\r\n",
    ],
    { type: "text/csv;charset=utf-8" },
  );
  const a = document.createElement("a");
  a.href = URL.createObjectURL(file);
  a.download = name + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

export function Export({
  orders,
  snapshot,
}: {
  orders: Order[];
  snapshot: string;
}) {
  return (
    <button
      type="button"
      onClick={() =>
        download("buyer-plan-" + snapshot, [
          [
            "sku_id",
            "snapshot",
            "shortage_cost",
            "leftover_cost",
            "recommended_units",
            "planned_units",
            "expected_shortage",
            "expected_leftover",
            "expected_loss",
            "shortage_probability",
          ],
          ...orders.map((o) => [
            o.sku,
            snapshot,
            o.shortage,
            o.leftover,
            o.recommended,
            o.units,
            o.expected_shortage,
            o.expected_leftover,
            o.expected_loss,
            o.shortage_probability,
          ]),
        ])
      }
    >
      <Download />
      Export plan CSV
    </button>
  );
}

export function Policy({
  d,
  skus,
  children,
  collapsible = false,
}: {
  d: Workspace;
  skus: string[];
  children: (orders: Order[]) => ReactNode;
  collapsible?: boolean;
}) {
  const skusKey = skus.join(",");
  const [u, setU] = useState("1");
  const [o, setO] = useState("1");
  const [qty, setQty] = useState("");
  const single = skus.length === 1;

  const uTrim = u.trim();
  const oTrim = o.trim();
  const qTrim = qty.trim();

  const valid =
    [uTrim, oTrim].every(
      (s) => s !== "" && Number.isFinite(+s) && +s > 0 && +s <= 1e12,
    ) &&
    (!single || !qTrim || (/^\d+$/.test(qTrim) && +qTrim <= 10000000));

  const [costs, apply] = useState({
    shortage: 1,
    leftover: 1,
    override: "",
    sku: single ? skus[0] : "",
  });

  // Reset single-SKU override cleanly whenever SKU selection changes.
  useEffect(() => {
    setQty("");
    apply((prev) => ({
      shortage: prev.shortage,
      leftover: prev.leftover,
      override: "",
      sku: single ? skusKey : "",
    }));
  }, [skusKey, single]);

  const override = single && costs.sku === skus[0] ? costs.override : "";
  const body = JSON.stringify({
    snapshot: d.snapshot,
    skus,
    shortage: costs.shortage,
    leftover: costs.leftover,
    overrides: override ? { [skus[0]]: +override } : {},
  });

  const [resState, setResState] = useState<{
    key: string;
    data?: Result;
    appliedCosts?: { shortage: number; leftover: number; override: string };
    error?: string;
    loading: boolean;
  }>({ key: "", loading: true });

  const requestKey = `${d.snapshot}|${skusKey}|${body}`;

  useEffect(() => {
    const c = new AbortController();
    setResState((prev) => ({ ...prev, loading: true, error: undefined }));
    request<Result>("plan", c.signal, body)
      .then((data) => {
        if (data.snapshot !== d.snapshot) {
          throw Error("Snapshot changed. Refresh the workspace.");
        }
        if (!c.signal.aborted) {
          setResState({
            key: requestKey,
            data,
            appliedCosts: {
              shortage: costs.shortage,
              leftover: costs.leftover,
              override,
            },
            loading: false,
          });
        }
      })
      .catch((e) => {
        if (!c.signal.aborted) {
          setResState((prev) => ({
            ...prev,
            key: requestKey,
            error: e.message,
            loading: false,
          }));
        }
      });
    return () => c.abort();
  }, [body, d.snapshot, requestKey, costs.shortage, costs.leftover, override]);

  const dirty =
    +uTrim !== costs.shortage ||
    +oTrim !== costs.leftover ||
    (single && qTrim !== override);

  function preset(a: number, b: number) {
    setU(String(a));
    setO(String(b));
    setQty("");
    apply({
      shortage: a,
      leftover: b,
      override: "",
      sku: single ? skus[0] : "",
    });
  }

  const activeData =
    resState.data && resState.data.orders.length === skus.length &&
      resState.data.orders.every((order, i) => order.sku === skus[i])
      ? resState.data
      : undefined;

  const form = (
      <form
        className={collapsible ? "portfolioCostForm" : "panel"}
        onSubmit={(e) => {
          e.preventDefault();
          if (valid) {
            apply({
              shortage: +uTrim,
              leftover: +oTrim,
              override: qTrim,
              sku: single ? skus[0] : "",
            });
          }
        }}
      >
        <div className="row wrap">
          <h2>Cost assumptions</h2>
          <div className="actions">
            {[
              [1, 1],
              [3, 1],
              [1, 3],
            ].map(([a, b]) => (
              <button
                type="button"
                key={a + ":" + b}
                aria-pressed={+uTrim === a && +oTrim === b && !qTrim}
                onClick={() => preset(a, b)}
              >
                {a}:{b}
              </button>
            ))}
            <button type="button" onClick={() => preset(1, 1)}>
              Reset
            </button>
          </div>
        </div>
        <p>
          Illustrative penalties per unit. A higher shortage penalty generally
          raises or maintains the initial order. The demand forecast stays
          fixed.
        </p>
        <div className={single ? "inputs" : "inputs inputsPortfolio"}>
          <label>
            Shortage cost
            <input
              type="number"
              step="any"
              value={u}
              onChange={(e) => setU(e.target.value)}
              required
            />
          </label>
          <label>
            Leftover cost
            <input
              type="number"
              step="any"
              value={o}
              onChange={(e) => setO(e.target.value)}
              required
            />
          </label>
          {single && (
            <label>
              Override units (optional)
              <input
                type="text"
                inputMode="numeric"
                value={qty}
                placeholder="Use recommendation…"
                onChange={(e) => setQty(e.target.value)}
              />
            </label>
          )}
          <button className="primary" disabled={!valid || resState.loading}>
            {resState.loading ? "Calculating…" : "Calculate"}
          </button>
        </div>
        {!valid && (
          <p className="fieldError" role="alert">
            Use positive costs up to 10¹² and whole quantities from 0 to 10
            million.
          </p>
        )}
        {valid && dirty && (
          <p className="pendingNote" role="status">
            Inputs edited —{" "}
            {activeData && resState.appliedCosts
              ? `showing last calculated plan (${resState.appliedCosts.shortage}:${resState.appliedCosts.leftover}). `
              : ""}
            Click Calculate to apply these changes.
          </p>
        )}
        {!collapsible && activeData && !resState.error && (
          <div className="planSummaryBar">
            <span>
              <b>{skus.length} selected</b> · Active policy{" "}
              {resState.appliedCosts?.shortage ?? costs.shortage}:
              {resState.appliedCosts?.leftover ?? costs.leftover} shortage to
              leftover
              {resState.loading ? " · Updating…" : ""}
            </span>
            <Export orders={activeData.orders} snapshot={d.snapshot} />
          </div>
        )}
      </form>
  );
  return (
    <>
      {collapsible ? <details className="portfolioDisclosure" data-reveal>
        <summary><span><b>Cost assumptions</b><small> Shortage to leftover: {costs.shortage}:{costs.leftover}</small></span></summary>
        {form}
      </details> : form}
      {resState.error ? (
        <Status error={resState.error} />
      ) : !activeData ? (
        <Status />
      ) : (
        children(activeData.orders)
      )}
    </>
  );
}

function Distribution({ o }: { o: Order }) {
  const maxVal = Math.max(...o.totals, 1);
  const size = Math.max(1, Math.ceil(maxVal / 14));
  const bins = Array.from({ length: 14 }, (_, i) => ({
    range: num(size * i) + " – " + num(size * (i + 1)),
    units: (i + 0.5) * size,
    count: 0,
  }));
  for (const v of o.totals) bins[Math.min(13, Math.floor(v / size))].count++;
  return (
    <div className="panel">
      <h2>Eight-week demand distribution</h2>
      <p className="caption">
        Scenario count across {o.totals.length} trajectories · vertical marker
        at {num(o.units)} planned units
      </p>
      <div className="chart">
        <ResponsiveContainer>
          <BarChart data={bins}>
            <CartesianGrid vertical={false} />
            <XAxis
              type="number"
              domain={[0, Math.max(14 * size, o.units)]}
              dataKey="units"
              tickFormatter={(n) => num(n)}
            />
            <YAxis width={30} allowDecimals={false} />
            <Tooltip
              labelFormatter={(_, payload) =>
                payload?.[0]?.payload.range + " units"
              }
              formatter={(v) => [`${v} scenarios`, "Count"]}
            />
            <Bar
              dataKey="count"
              name="Scenarios"
              fill="var(--chart-primary)"
              radius={[3, 3, 0, 0]}
              isAnimationActive={false}
            />
            <ReferenceLine x={o.units} stroke="var(--chart-warning)" strokeWidth={2.5} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <details>
        <summary>Scenario counts table</summary>
        {bins.map((b) => (
          <p className="row" key={b.range}>
            <span>{b.range} units</span>
            <b>{b.count}</b>
          </p>
        ))}
      </details>
    </div>
  );
}

function Regional({ o, equalBuy }: { o: Order; equalBuy: number }) {
  const customOrOverride = o.units !== equalBuy;
  return (
    <div className="panel">
      <div className="row wrap">
        <div>
          <h2>Regional cluster allocation</h2>
          <small>
            Descriptive historical subcategory shares applied to{" "}
            {num(o.units)} national units
          </small>
        </div>
        <button
          type="button"
          onClick={() =>
            download("buyer-allocation-" + o.sku, [
              ["sku_id", "cluster_id", "buy_qty"],
              ...o.allocation.map((c) => [o.sku, c.cluster_id, c.buy_qty]),
            ])
          }
        >
          <Download />
          Allocation CSV
        </button>
      </div>
      <p>
        Historical first-eight-week subcategory sales shares rounded by largest
        remainder so cluster quantities sum exactly to your planned national
        order. These shares do not measure independent regional demand
        uncertainty.
        {customOrOverride
          ? ` Equal-cost (1:1) baseline was ${num(equalBuy)} national units; current split reflects your active ${num(o.units)}-unit plan.`
          : ""}
      </p>
      {o.allocation.map((c) => (
        <div className="region" key={c.cluster_id}>
          <div className="row">
            <span>
              {c.cluster_name} · {c.cluster_id}
            </span>
            <b>{num(c.buy_qty)} units</b>
          </div>
          <div className="track">
            <i style={{ width: c.share * 100 + "%" }} />
          </div>
          <small>{num(c.share * 100, 2)}% historical share</small>
        </div>
      ))}
      <b>
        {num(o.allocation.reduce((s, c) => s + c.buy_qty, 0))} allocated of{" "}
        {num(o.units)} planned units
      </b>
    </div>
  );
}

export function Planner({ p, d }: { p: Product; d: Workspace }) {
  return (
    <Policy d={d} skus={[p.sku_id]}>
      {([o]) => {
        const why = explainPurchase(p, o);
        return (
          <>
            <div className="panel">
              <div className="reasonSplit" style={{ marginTop: 0, paddingTop: 0, borderTop: 0 }}>
                <div>
                  <span className="metricLabel">Recommended initial order</span>
                  <strong className="quantity">
                    {num(o.recommended)} units
                  </strong>
                  <p>
                    Eight-week initial stock at {o.shortage}:{o.leftover}{" "}
                    shortage-to-leftover costs · {num(p.buy)} at 1:1
                  </p>
                  {o.units !== o.recommended && (
                    <p className="calloutWarn">
                      Override active: <b>{num(o.units)} units</b> planned
                    </p>
                  )}
                </div>
                <div className="reasonBox">
                  <h3>Why this order quantity</h3>
                  <p>{why.headline}</p>
                  <p>{why.tradeoff}</p>
                  <p>{why.comparisonNote}</p>
                  {why.overrideNote && <p>{why.overrideNote}</p>}
                </div>
              </div>
              <RangeScale
                low={p.low}
                median={p.median}
                high={p.high}
                recommended={o.recommended}
                planned={o.units}
                maxScenario={Math.max(...o.totals)}
              />
            </div>

            <SupplierCheck key={o.sku} order={o} />
            <div className="split">
              <Distribution o={o} />
              <div className="panel">
                <h2>Trade-off summary</h2>
                <p>
                  Plan · <b>{num(o.units)} units</b>
                </p>
                {Object.entries({
                  "Expected unit fill": num(o.fill_rate * 100, 1) + "%",
                  "Expected short": num(o.expected_shortage, 1) + " units",
                  "Expected left": num(o.expected_leftover, 1) + " units",
                  "Stockout chance":
                    num(100 * o.shortage_probability, 1) + "%",
                  "Modeled expected loss":
                    num(o.expected_loss, 2) + " cost units",
                }).map(([k, v]) => (
                  <p className="row" key={k}>
                    <span>{k}</span>
                    <b>{v}</b>
                  </p>
                ))}
              </div>
            </div>

            <div className="panel flush">
              <div className="inset">
                <h2>Compare initial orders</h2>
                <p>
                  Each preset selects a quantity. All modeled losses below are
                  evaluated under your active {o.shortage}:{o.leftover}{" "}
                  penalties so alternatives compare on identical terms.
                </p>
              </div>
              <ScrollRegion label="Order policy comparison">
                <table>
                  <thead>
                    <tr>
                      <th>Order source</th>
                      <th className="num">Units</th>
                      <th className="num">Expected short</th>
                      <th className="num">Expected left</th>
                      <th className="num">Modeled loss · cost units</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ...o.comparison,
                      {
                        policy: "Your plan",
                        units: o.units,
                        short: o.expected_shortage,
                        left: o.expected_leftover,
                        loss: o.expected_loss,
                      },
                    ].map((r) => (
                      <tr
                        className={r.policy === "Your plan" ? "highlight" : ""}
                        key={r.policy}
                      >
                        <th>{r.policy}</th>
                        <td className="num">{num(r.units)}</td>
                        <td className="num">{num(r.short, 1)}</td>
                        <td className="num">{num(r.left, 1)}</td>
                        <td className="num">{num(r.loss, 2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </ScrollRegion>
            </div>
            <Regional o={o} equalBuy={p.buy} />
          </>
        );
      }}
    </Policy>
  );
}

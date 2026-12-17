import { useState, type ReactNode } from "react";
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
import { num, useData, type Product, type Workspace } from "./domain";
import { Status } from "./shared";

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
}: {
  d: Workspace;
  skus: string[];
  children: (orders: Order[]) => ReactNode;
}) {
  const [u, setU] = useState("1"),
    [o, setO] = useState("1"),
    [qty, setQty] = useState("");
  const single = skus.length === 1;
  const valid =
    [u, o].every((s) => Number.isFinite(+s) && +s > 0 && +s <= 1e12) &&
    (!single || !qty || (/^\d+$/.test(qty) && +qty <= 10000000));
  const [costs, apply] = useState({
    shortage: 1,
    leftover: 1,
    override: "",
    sku: "",
  });
  const override = single && costs.sku === skus[0] ? costs.override : "";
  const body = JSON.stringify({
    snapshot: d.snapshot,
    skus,
    shortage: costs.shortage,
    leftover: costs.leftover,
    overrides: override ? { [skus[0]]: +override } : {},
  });
  const { data, error } = useData<Result>("plan", d.snapshot, body);
  const dirty =
    +u !== costs.shortage ||
    +o !== costs.leftover ||
    (single && qty !== override);
  function preset(a: number, b: number) {
    setU(String(a));
    setO(String(b));
    setQty("");
    apply({ shortage: a, leftover: b, override: "", sku: "" });
  }
  return (
    <>
      <form
        className="panel"
        onSubmit={(e) => {
          e.preventDefault();
          if (valid)
            apply({ shortage: +u, leftover: +o, override: qty, sku: skus[0] });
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
                aria-pressed={+u === a && +o === b && !qty}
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
          raises the initial buy. The demand forecast stays fixed.
        </p>
        <div className="actions inputs">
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
          <button className="primary" disabled={!valid}>
            Calculate
          </button>
        </div>
        {!valid && (
          <p role="alert">
            Use positive costs up to 10¹² and whole quantities from 0 to 10
            million.
          </p>
        )}
      </form>
      {valid &&
        (dirty ? (
          <p role="status">Calculate to apply these changes.</p>
        ) : !data ? (
          <Status error={error} />
        ) : (
          <>
            <div className="row wrap">
              <b>
                {skus.length} selected · {costs.shortage}:{costs.leftover}{" "}
                shortage to leftover
              </b>
              <Export orders={data.orders} snapshot={d.snapshot} />
            </div>
            {children(data.orders)}
          </>
        ))}
    </>
  );
}
function Distribution({ o }: { o: Order }) {
  const size = Math.ceil(Math.max(...o.totals) / 14);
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
        Scenario count by units · line marks {num(o.units)} planned units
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
            />
            <Bar
              dataKey="count"
              name="Scenarios"
              fill="#50b6a6"
              isAnimationActive={false}
            />
            <ReferenceLine x={o.units} stroke="#954606" strokeWidth={3} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <details>
        <summary>Scenario counts</summary>
        {bins.map((b) => (
          <p key={b.range}>
            {b.range} units · {b.count}
          </p>
        ))}
      </details>
    </div>
  );
}
function Regional({ o }: { o: Order }) {
  return (
    <div className="panel">
      <div className="row wrap">
        <h2>Regional allocation</h2>
        <button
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
        Historical first-eight-week sales shares for the subcategory, rounded by
        largest remainder. These shares describe past sales and do not estimate
        regional uncertainty.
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
      {([o]) => (
        <>
          <div className="split">
            <Distribution o={o} />
            <div className="panel">
              <h2>Initial purchase</h2>
              <strong className="quantity">{num(o.recommended)} units</strong>
              <p>
                Recommended for all eight weeks · {num(p.buy)} at equal costs
              </p>
              <h2 className="region">Plan · {num(o.units)} units</h2>
              {Object.entries({
                "Expected unit fill": num(o.fill_rate * 100, 1) + "%",
                "Expected short": num(o.expected_shortage, 1) + " units",
                "Expected left": num(o.expected_leftover, 1) + " units",
                "Shortage probability":
                  num(100 * o.shortage_probability, 1) + "%",
                "Expected loss": num(o.expected_loss, 2) + " cost units",
              }).map(([k, v]) => (
                <p className="row" key={k}>
                  {k}
                  <b>{v}</b>
                </p>
              ))}
            </div>
          </div>
          <div className="panel flush">
            <div className="inset">
              <h2>Compare initial orders</h2>
              <p>
                Each preset chooses a quantity. All losses below use your
                current {o.shortage}:{o.leftover} penalties, so you can compare
                those quantities on the same terms.
              </p>
            </div>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    {[
                      "Order source",
                      "Units",
                      "Expected short",
                      "Expected left",
                      "Loss · cost units",
                    ].map((k) => (
                      <th key={k}>{k}</th>
                    ))}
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
                      <td>{num(r.units)}</td>
                      <td>{num(r.short, 1)}</td>
                      <td>{num(r.left, 1)}</td>
                      <td>{num(r.loss, 2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          <Regional o={o} />
        </>
      )}
    </Policy>
  );
}

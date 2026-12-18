import { useState } from "react";
import {
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { type Detail, type Product, num, date } from "./domain";
import {
  driverLabel,
  explainForecast,
  formatFieldValue,
  productAttrValue,
} from "./reasoning";

function fullDate(s: string) {
  return new Date(s + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export function Evidence({
  data,
  p,
  scenarios,
}: {
  data: Detail;
  p: Product;
  scenarios: number;
}) {
  const [index, set] = useState(0);
  const w = data.weeks[index];
  const reasoning = explainForecast(p, data.weeks, scenarios);

  if (!w) {
    return (
      <div className="panel" role="status">
        Weekly forecast driver details are unavailable for this SKU.
      </div>
    );
  }

  return (
    <>
      <div className="panel">
        <h2>Why this sales estimate</h2>
        <p>{reasoning.driverNote}</p>
        <p>{reasoning.calibrationNote}</p>
        {reasoning.caution && (
          <p className="calloutWarn" role="note">
            {reasoning.caution}
          </p>
        )}
      </div>
      <div className="panel">
        <div className="row wrap">
          <div>
            <h2>What influenced the forecast?</h2>
            <p>
              Top attribute per model in week {w.week}. Plus raises, minus
              lowers. Associations, not causes.
            </p>
          </div>
          <select
            aria-label="Driver week"
            value={index}
            onChange={(e) => set(+e.target.value)}
          >
            {data.weeks.map((r, i) => (
              <option key={i} value={i}>
                Week {r.week} · {date(r.start)}
              </option>
            ))}
          </select>
        </div>
        <div className="driverSplit">
          {w.components.map((c, i) => (
            <div className="driverCol" key={c.model}>
              <small className="driverModel">
                {i === 0 ? "CatBoost" : "LightGBM"} · 50% weight
              </small>
              <div className="driverUnits">
                <strong>{num(c.units)}</strong>
                <span>units forecast</span>
              </div>
              <div className={`driverEffect ${c.effect >= 0 ? "up" : "down"}`}>
                <span>Top driver: <b>{driverLabel(c.field)}</b></span>
                <b className="driverValue">
                  {c.effect > 0 ? "+" : ""}
                  {c.effect.toFixed(4)}
                </b>
                <small>
                  ≈ ×{Math.exp(c.effect).toFixed(2)} ·{" "}
                  {c.effect >= 0 ? "raises" : "lowers"} this model
                </small>
              </div>
            </div>
          ))}
        </div>
        <div className="driverResult" aria-label={`Week ${w.week} forecast`}>
          <div>
            <span>Average of both models</span>
            <strong className="driverRaw">{num(w.raw)}</strong>
          </div>
          <span className="driverArrow" aria-hidden="true">→</span>
          <div className="driverFinal">
            <span>Final week {w.week} P50</span>
            <strong>{num(w.p50)} units</strong><span>Combined adjustments and calibration: {num(w.p50-w.raw, 1)} units</span>
            <span>Median of eight-week scenarios: <b>{num(p.median)} units</b></span>
          </div>
        </div>
      </div>
    </>
  );
}

export function Matches({ data, p }: { data: Detail; p: Product }) {
  const [index, set] = useState(0);
  const m = data.matches[index];
  if (!m) {
    return (
      <div className="panel" role="status">
        No eligible historical comparables met the overlap and maturity rules.
      </div>
    );
  }

  const diffEntries = Object.entries(m.differences).filter(
    ([, v]) => v !== "?",
  );

  return (
    <>
      <div className="panel">
        <h2>Historical comparables</h2>
        <p>
          The 12 most similar past launches. Context only; they do not change
          the forecast. Lower distance = closer match.
        </p>
        <label className="region">
          Comparable product
          <select value={index} onChange={(e) => set(+e.target.value)}>
            {data.matches.map((x, i) => (
              <option key={x.sku} value={i}>
                {i + 1}. {x.name} · distance {x.distance.toFixed(2)}
              </option>
            ))}
          </select>
        </label>
        <div className="metaBlock">
          <b>
            {m.sku} · launched {fullDate(m.launch)}
          </b>
          <p>
            <b>Differs in:</b>{" "}
            {diffEntries.length
              ? diffEntries
                  .map(
                    ([k, v]) =>
                      `${driverLabel(k)}: ${formatFieldValue(k, v)} (this SKU: ${productAttrValue(p, k)})`,
                  )
                  .join(" · ")
              : "None"}
          </p>
          {!!m.missing?.length && (
            <p>
              <b>Excluded (missing in record):</b>{" "}
              {m.missing.map(driverLabel).join(", ")}
            </p>
          )}
        </div>
      </div>
      <div className="panel">
        <h2>Weekly sales: past launch vs this forecast</h2>
        <p className="caption">
          <i className="dot" />
          Incoming estimate (P50){" "}
          <i className="dot" style={{ background: "var(--chart-secondary)" }} />
          Comparable historical sales
        </p>
        <div className="chart">
          <ResponsiveContainer>
            <LineChart
              data={data.weeks.map((r, i) => ({
                ...r,
                label: `W${r.week} (${date(r.start)})`,
                sales: m.curve[i],
              }))}
            >
              <CartesianGrid vertical={false} strokeDasharray="4 4" />
              <XAxis
                dataKey="week"
                tickFormatter={(v) => "W" + v}
                axisLine={false}
                tickLine={false}
              />
              <YAxis width={48} axisLine={false} tickLine={false} />
              <Tooltip
                labelFormatter={(v) => {
                  const row = data.weeks[Number(v) - 1];
                  return row
                    ? `Week ${v} · ${date(row.start)}`
                    : `Week ${v}`;
                }}
                formatter={(v, name) => [
                  num(Number(v), 0) +
                    " units",
                  String(name),
                ]}
              />
              <Line
                name="Comparable historical sales"
                dataKey="sales"
                stroke="var(--chart-secondary)"
                strokeWidth={2}
                isAnimationActive={false}
              />
              <Line
                name="Incoming estimate (P50)"
                dataKey="p50"
                stroke="var(--chart-primary)"
                strokeWidth={2.5}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <p>Past sales may have been capped by stock.</p>
      </div>
    </>
  );
}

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
import { ScrollRegion } from "./shared";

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
        <p>{reasoning.calendarNote}</p>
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
              Strongest attribute for each model component in Week {w.week}. A
              positive value raises that model’s log prediction relative to its
              baseline (association only, not causation).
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
              <small>{i === 0 ? "CatBoost" : "LightGBM"} · 50% weight</small>
              <h3>{driverLabel(c.field)}</h3>
              <strong className="quantity">
                {c.effect > 0 ? "+" : ""}
                {c.effect.toFixed(4)}
              </strong>
              <small>
                log(1 + units) ·{" "}
                {c.effect >= 0 ? "Raises estimate" : "Lowers estimate"}
              </small>
              <p>Raw component forecast · {num(c.units, 2)} units</p>
            </div>
          ))}
        </div>
        <p>
          The two raw forecasts average to <b>{num(w.raw, 2)} units</b>. Fixed
          X3 calibration applies historical error trajectories to that blend,
          giving a week {w.week} median of <b>{num(w.p50, 2)} units</b>.
        </p>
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
          The 12 closest complete historical launches matured by 6 July 2026
          (context only — analogues do not drive the model prediction or review
          rank). Lower weighted Gower distance means a closer attribute match.
        </p>
        <label className="region">
          Comparable product
          <select value={index} onChange={(e) => set(+e.target.value)}>
            {data.matches.map((x, i) => (
              <option key={x.sku} value={i}>
                {i + 1}. {x.name} · Distance {x.distance.toFixed(3)}
              </option>
            ))}
          </select>
        </label>
        <div className="metaBlock">
          <b>
            {m.sku} · Launched {fullDate(m.launch)} · Distance{" "}
            {m.distance.toFixed(4)}
          </b>
          <p>
            <b>Shared attributes:</b>{" "}
            {m.same.map(driverLabel).join(", ") || "None"}
          </p>
          <p>
            <b>Differing attributes:</b>{" "}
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
        <h2>National units by launch week</h2>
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
                  num(Number(v), name === "Incoming estimate (P50)" ? 2 : 0) +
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
        <ScrollRegion label="Comparable weekly sales vs forecast">
          <table>
            <thead>
              <tr>
                <th>Series (units)</th>
                {data.weeks.map((r) => (
                  <th className="num" key={r.week}>
                    W{r.week}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <th>Historical sales</th>
                {m.curve.map((v, i) => (
                  <td className="num" key={i}>
                    {num(v)}
                  </td>
                ))}
              </tr>
              <tr>
                <th>Incoming P50</th>
                {data.weeks.map((r) => (
                  <td className="num" key={r.week}>
                    {num(r.p50, 2)}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </ScrollRegion>
        <p>
          Past sales may reflect unrecorded stock limits. Comparables provide
          supporting context only and do not drive the model forecast or review
          rank.
        </p>
      </div>
    </>
  );
}

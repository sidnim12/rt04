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
import { type Detail, label, num, date } from "./domain";
export function Evidence({ data }: { data: Detail }) {
  const [index, set] = useState(0);
  const w = data.weeks[index];
  return (
    <div className="panel">
      <div className="row wrap">
        <h2>What influenced the forecast?</h2>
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
      <p>
        Each model reports its strongest input. A positive value raises that
        model’s log prediction relative to its baseline. This association does
        not establish causation.
      </p>
      <div className="grid region">
        {w.components.map((c, i) => (
          <div className="panel" key={c.model}>
            <small>{i === 0 ? "CatBoost" : "LightGBM"} · 50% weight</small>
            <h2>{label(c.field)}</h2>
            <strong className="quantity">
              {c.effect > 0 ? "+" : ""}
              {c.effect.toFixed(4)}
            </strong>{" "}
            log(1 + units)<p>Raw forecast · {num(c.units, 2)} units</p>
          </div>
        ))}
      </div>
      <p>
        The two raw forecasts average to <b>{num(w.raw, 2)} units</b>. Fixed X3
        calibration applies historical error trajectories to that blend, giving
        a week {w.week} median of <b>{num(w.p50, 2)} units</b>.
      </p>
    </div>
  );
}
export function Matches({ data }: { data: Detail }) {
  const [index, set] = useState(0);
  const m = data.matches[index];
  if (!m) return <p>No eligible comparables.</p>;
  return (
    <>
      <div className="panel">
        <h2>Historical comparables</h2>
        <p>
          The 12 closest complete launches matured by 6 July 2026. Lower
          weighted Gower distance means a closer match. Subcategory carries the
          most weight, followed by price. Month wraps across December. Missing
          fields are excluded and at least half the weight must overlap.
        </p>
        <label className="region">
          Comparable product
          <select value={index} onChange={(e) => set(+e.target.value)}>
            {data.matches.map((x, i) => (
              <option key={x.sku} value={i}>
                {i + 1}. {x.name} · {x.distance.toFixed(3)}
              </option>
            ))}
          </select>
        </label>
        <b>
          {m.sku} · {m.launch} · Distance {m.distance.toFixed(4)}
        </b>
        <p>Shared fields · {m.same.map(label).join(", ") || "None"}</p>
        <p>
          Different historical values ·{" "}
          {Object.entries(m.differences)
            .map(([k, v]) => label(k) + " " + (v === "?" ? "unknown" : v))
            .join(", ") || "None"}
        </p>
      </div>
      <div className="panel">
        <h2>National units by launch week</h2>
        <p className="caption">
          <i className="dot" />
          Incoming P50 <i className="dot" style={{ background: "#4863b6" }} />
          Historical sales
        </p>
        <div className="chart">
          <ResponsiveContainer>
            <LineChart
              data={data.weeks.map((r, i) => ({ ...r, sales: m.curve[i] }))}
            >
              <CartesianGrid vertical={false} />
              <XAxis dataKey="week" />
              <YAxis width={44} />
              <Tooltip />
              <Line
                dataKey="sales"
                stroke="#4863b6"
                strokeWidth={2}
                isAnimationActive={false}
              />
              <Line
                dataKey="p50"
                stroke="#00776b"
                strokeWidth={2}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Week</th>
                {data.weeks.map((r) => (
                  <th key={r.week}>{r.week}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <th>Historical sales</th>
                {m.curve.map((v, i) => (
                  <td key={i}>{num(v)}</td>
                ))}
              </tr>
              <tr>
                <th>Incoming P50</th>
                {data.weeks.map((r) => (
                  <td key={r.week}>{num(r.p50, 2)}</td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
        <p>
          Past sales may reflect stock limits. Comparables provide context only
          and do not determine forecasts or review rank.
        </p>
      </div>
    </>
  );
}

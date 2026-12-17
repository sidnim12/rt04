import { useState } from "react";
import {
  Boxes,
  ShoppingBag,
  ScanEye,
  ChartNoAxesCombined,
  CalendarDays,
  ArrowUpRight,
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { type Workspace, distinct, sum, num, label, date } from "./domain";
import { ReviewPreview, icons } from "./shared";

export function Overview({ d }: { d: Workspace }) {
  const ps = d.products;
  const [launch, set] = useState(false);
  const review = ps.filter((p) => p.rank).sort((a, b) => a.rank! - b.rank!);
  const dates = distinct(ps, "launch_date");
  const calendar: Record<string, number> = {};
  for (const p of ps)
    p.curve.forEach((v, i) => {
      const key = new Date(Date.parse(p.launch_date) + i * 604800000)
        .toISOString()
        .slice(0, 10);
      calendar[key] = (calendar[key] || 0) + v;
    });
  const points = (launch ? dates : Object.keys(calendar).sort()).map((k) => ({
    date: date(k),
    value: launch
      ? ps.filter((p) => p.launch_date === k).length
      : Math.round(calendar[k]),
  }));
  const stats = [
    [
      "Incoming products",
      num(ps.length),
      distinct(ps, "category").length + " categories",
      Boxes,
      "teal",
    ],
    [
      "Recommended buy",
      num(sum(ps)),
      "Units at 1:1 costs",
      ShoppingBag,
      "blue",
    ],
    [
      "Priority reviews",
      num(review.length),
      "Widest demand ranges",
      ScanEye,
      "amber",
    ],
    [
      "Historical score",
      d.score.toFixed(4),
      num(d.coverage * 100, 1) + "% interval coverage",
      ChartNoAxesCombined,
      "violet",
    ],
  ] as const;
  return (
    <>
      <div className="heading row">
        <div>
          <h1>Launch overview</h1>
          <p>
            National demand and initial buys for the first {d.weeks} weeks of
            each launch.
          </p>
        </div>
        <div className="actions">
          <span className="date">
            <CalendarDays />
            {date(dates[0])} – {date(dates.at(-1)!)} 2026
          </span>
          <a className="primary" href="#catalogue">
            Explore catalogue <ArrowUpRight />
          </a>
        </div>
      </div>
      <div className="stats">
        {stats.map(([title, n, hint, Icon, tone]) => (
          <div className="panel" key={title}>
            <div className="row">
              <b>{title}</b>
              <i className={"tile " + tone}>
                <Icon />
              </i>
            </div>
            <strong>{n}</strong>
            <small>{hint}</small>
          </div>
        ))}
      </div>
      <div className="split">
        <div className="panel">
          <div className="row wrap">
            <h2>{launch ? "Launch calendar" : "Weekly demand forecast"}</h2>
            <div className="switch">
              {["Demand", "Launches"].map((title, i) => (
                <button
                  key={i}
                  aria-pressed={launch === !!i}
                  onClick={() => set(!!i)}
                >
                  {title}
                </button>
              ))}
            </div>
          </div>
          <p className="caption">
            <i className="dot" />
            {launch
              ? "Products launching per week"
              : "Sum of weekly SKU medians · units"}
          </p>
          <div className="chart">
            <ResponsiveContainer>
              <AreaChart
                data={points}
                margin={{ left: -8, right: 15, top: 10, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="wash" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#0da28f" stopOpacity=".22" />
                    <stop
                      offset="100%"
                      stopColor="#0da28f"
                      stopOpacity=".015"
                    />
                  </linearGradient>
                </defs>
                <CartesianGrid vertical={false} strokeDasharray="4 4" />
                <XAxis
                  dataKey="date"
                  tickLine={false}
                  axisLine={false}
                  tickMargin={10}
                  minTickGap={18}
                />
                <YAxis
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(n) => (n >= 1000 ? n / 1000 + "k" : n)}
                />
                <Tooltip formatter={(v) => num(Number(v))} />
                <Area
                  dataKey="value"
                  name={launch ? "Launches" : "Units"}
                  type="monotone"
                  stroke="#008779"
                  fill="url(#wash)"
                  strokeWidth={2.6}
                  dot={{ r: 3, fill: "white", strokeWidth: 2 }}
                  isAnimationActive={false}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <details className="chartData">
            <summary>Weekly values</summary>
            {points.map((p) => (
              <p className="row" key={p.date}>
                {p.date}
                <b>{num(p.value)}</b>
              </p>
            ))}
          </details>
        </div>
        <div className="panel mix">
          <h2>Category mix</h2>
          <p>Share of incoming products</p>
          {distinct(ps, "category").map((k) => {
            const n = ps.filter((p) => p.category === k).length;
            const Icon = icons[k];
            return (
              <a key={k} href={"#catalogue?category=" + k} className={k}>
                <div className="row">
                  <b>
                    <Icon />
                    {label(k)}
                  </b>
                  <span>
                    {n} <em>{num((n / ps.length) * 100, 1)}%</em>
                  </span>
                </div>
                <div className="track">
                  <i style={{ width: (n / ps.length) * 100 + "%" }} />
                </div>
              </a>
            );
          })}
        </div>
      </div>
      <ReviewPreview rows={review.slice(0, 4)} />
    </>
  );
}

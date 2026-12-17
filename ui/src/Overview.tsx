import { useState } from "react";
import {
  Boxes,
  ShoppingBag,
  ScanEye,
  Clock,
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
import { ReviewPreview } from "./shared";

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
      distinct(ps, "category").length + " categories · Jul–Sep 2026",
      Boxes,
      "teal",
    ],
    [
      "Starting stock (1:1)",
      num(sum(ps)),
      `Units at 1:1 costs · ${d.snapshot}`,
      ShoppingBag,
      "blue",
    ],
    [
      "Forecast horizon",
      `${d.weeks} weeks`,
      `${d.scenarios} scenarios per launch`,
      Clock,
      "violet",
    ],
    [
      "Needs review",
      num(review.length),
      "Widest 8-week sales ranges",
      ScanEye,
      "amber",
    ],
  ] as const;

  return (
    <>
      <div className="heading row">
        <div>
          <h1>Plan your next product launch</h1>
          <p>
            Estimate sales, choose your starting stock and understand the risk
            of ordering too much or too little.
          </p>
        </div>
        <div className="actions">
          <span className="date">
            <CalendarDays />
            {date(dates[0])} – {date(dates.at(-1)!)} 2026
          </span>
          <a className="btn" href="#review">
            Review priority queue
          </a>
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

      <div className="panel howBanner">
        <div>
          <b>How recommendations work</b>
          <p>
            Historical launches inform each product’s 8-week sales estimate and
            uncertainty range; your shortage and leftover costs determine the
            recommended initial order.
          </p>
        </div>
        <div className="actions">
          <a href="#insights">Historical evidence</a>
          <a href="#sources">Methodology & limitations</a>
        </div>
      </div>

      <div className="split">
        <div className="panel">
          <div className="row wrap">
            <h2>
              {launch ? "Launch schedule" : "Weekly sales estimates (all SKUs)"}
            </h2>
            <div className="switch">
              {["Demand", "Launches"].map((title, i) => (
                <button
                  type="button"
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
              ? "Incoming products launching each Monday"
              : "Sum of weekly central SKU estimates (not a joint portfolio interval)"}
          </p>
          <div className="chart">
            <ResponsiveContainer>
              <AreaChart
                data={points}
                margin={{ left: -8, right: 15, top: 10, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="wash" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#08766c" stopOpacity=".18" />
                    <stop
                      offset="100%"
                      stopColor="#08766c"
                      stopOpacity=".01"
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
                <Tooltip
                  formatter={(v) => [
                    num(Number(v)) + (launch ? " products" : " units"),
                    launch ? "Launches" : "Sum of medians",
                  ]}
                />
                <Area
                  dataKey="value"
                  name={launch ? "Launches" : "Units"}
                  type="monotone"
                  stroke="#08766c"
                  fill="url(#wash)"
                  strokeWidth={2.5}
                  dot={{ r: 2.5, fill: "white", strokeWidth: 2 }}
                  isAnimationActive={false}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <details className="chartData">
            <summary>Weekly values</summary>
            {points.map((p) => (
              <p className="row" key={p.date}>
                <span>{p.date}</span>
                <b>{num(p.value)}</b>
              </p>
            ))}
          </details>
        </div>

        <div className="panel mix">
          <h2>Category mix</h2>
          <p>Incoming products by category</p>
          {distinct(ps, "category").map((k) => {
            const n = ps.filter((p) => p.category === k).length;
            return (
              <a key={k} href={"#catalogue?category=" + k} className={k}>
                <div className="row">
                  <b>
                    <i className="catDot" />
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

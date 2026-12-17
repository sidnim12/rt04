import { Planner } from "./Planner";
import { Evidence, Matches } from "./Evidence";
import {
  Area,
  ComposedChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import {
  type Product,
  type Workspace,
  type Detail,
  date,
  useData,
  num,
  label,
} from "./domain";
import { Status } from "./shared";
export function ProductPage({
  p,
  d,
  tab = "forecast",
}: {
  p: Product;
  d: Workspace;
  tab?: string;
}) {
  const { data, error } = useData<Detail>(
    "products/" + p.sku_id + "?snapshot=" + d.snapshot,
    d.snapshot,
  );
  if (!data) return <Status error={error} />;
  const weeks = data.weeks;
  const sections = [
    ["forecast", "Demand forecast"],
    ["plan", "Purchase planner"],
    ["drivers", "Model drivers"],
    ["matches", "Comparables"],
  ];
  return (
    <>
      <div>
        <a href="#catalogue">← Catalogue</a> · {p.sku_id}{" "}
        {p.unseen && <b> · Unseen material or colour</b>}{" "}
        {p.rank && <b> · Review #{p.rank}</b>}
        <h1>{p.sku_name}</h1>
        <p>
          {[
            label(p.category),
            label(p.sub_category),
            p.material,
            p.colour,
            "₹" + num(p.price_inr),
            label(p.price_band),
            label(p.brand_tier),
            date(p.launch_date) + " 2026",
            label(p.season),
            p.marketing_spend_flag === "1"
              ? "Campaign weeks 1–4"
              : "No campaign",
          ].join(" · ")}
        </p>
      </div>
      <div className="actions">
        {sections.map(([key, text]) => (
          <a
            className={tab === key ? "primary" : "btn"}
            key={key}
            href={"#product/" + p.sku_id + "/" + key}
          >
            {text}
          </a>
        ))}
      </div>
      {tab === "forecast" ? (
        <>
          <div className="split">
            <div className="panel">
              <h2>Weekly demand · national units</h2>
              <p className="caption">
                <i className="dot" /> P50 median · shaded P10–P90 range
              </p>
              <div className="chart">
                <ResponsiveContainer>
                  <ComposedChart data={weeks}>
                    <CartesianGrid vertical={false} strokeDasharray="4 4" />
                    <XAxis
                      dataKey="week"
                      tickFormatter={(v) => "W" + v}
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis width={46} axisLine={false} tickLine={false} />
                    <Tooltip
                      labelFormatter={(v) =>
                        "Week " + v + " · " + date(weeks[Number(v) - 1].start)
                      }
                      formatter={(v) =>
                        Array.isArray(v)
                          ? v.map((x) => num(Number(x), 2)).join(" – ")
                          : num(Number(v), 2)
                      }
                    />
                    <Area
                      name="P10–P90"
                      dataKey="band"
                      stroke="none"
                      fill="#95dece"
                      fillOpacity={0.52}
                      isAnimationActive={false}
                    />
                    <Line
                      name="P50"
                      dataKey="p50"
                      stroke="#00776b"
                      strokeWidth={3}
                      isAnimationActive={false}
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="panel">
              <h2>Eight-week demand</h2>
              <p>National units across {d.scenarios} joint scenarios</p>
              {["Lower · P10", "Median · P50", "Upper · P90"].map((s, i) => (
                <div className="row inset" key={s}>
                  {s}
                  <b>{num([p.low, p.median, p.high][i])}</b>
                </div>
              ))}
              <small>
                Each scenario adds all eight weeks before calculating
                percentiles. Half the scenarios fall at or below P50.
              </small>
            </div>
          </div>
          <div className="panel flush">
            <div className="inset">
              <h2>Launch calendar</h2>
              <p>
                About 10% of outcomes are expected below P10 and 10% above P90.
                Holiday labels give calendar context only.
              </p>
            </div>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    {["Week", "Starting", "P10", "P50", "P90", "Holiday"].map(
                      (t) => (
                        <th key={t}>{t}</th>
                      ),
                    )}
                  </tr>
                </thead>
                <tbody>
                  {weeks.map((w) => (
                    <tr key={w.week}>
                      <td>{w.week}</td>
                      <td>{date(w.start)}</td>
                      <td>{num(w.p10, 2)}</td>
                      <td>
                        <b>{num(w.p50, 2)}</b>
                      </td>
                      <td>{num(w.p90, 2)}</td>
                      <td className="holiday">{w.holiday || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : tab === "plan" ? (
        <Planner p={p} d={d} />
      ) : tab === "drivers" ? (
        <Evidence data={data} />
      ) : tab === "matches" ? (
        <Matches data={data} />
      ) : (
        <p>Choose a product view.</p>
      )}
      <small>
        {d.model} · {d.role} · {d.snapshot}
      </small>
    </>
  );
}

import { useEffect, useRef, useState } from "react";
import { ChevronDown, ChevronLeft, ShieldCheck } from "lucide-react";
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
  match,
  request,
  useData,
  num,
  label,
} from "./domain";
import { explainForecast, explainPurchase } from "./reasoning";
import { Export, Planner, type Order } from "./Planner";
import { Evidence, Matches } from "./Evidence";
import { RangeScale } from "./RangeScale";
import { ScrollRegion, Status } from "./shared";

function ProductSwitcher({
  products,
  current,
  tab,
}: {
  products: Product[];
  current: Product;
  tab: string;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      requestAnimationFrame(() => inputRef.current?.focus());
    } else {
      setQuery("");
    }
  }, [open]);

  const filtered = products
    .filter((item) => match(item, query))
    .slice(0, 12);
  const suffix = tab && tab !== "forecast" ? "/" + tab : "";

  return (
    <div
      className="switcher"
      ref={containerRef}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false);
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") setOpen(false);
      }}
    >
      <button
        type="button"
        aria-expanded={open}
        aria-haspopup="listbox"
        onClick={() => setOpen((v) => !v)}
      >
        Switch product <ChevronDown />
      </button>
      {open && (
        <div className="switcherMenu" role="listbox" aria-label="Products">
          <input
            ref={inputRef}
            aria-label="Filter products to switch"
            placeholder="Filter by name or SKU…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <div className="switcherList">
            {filtered.length ? (
              filtered.map((item) => (
                <a
                  key={item.sku_id}
                  href={"#product/" + item.sku_id + suffix}
                  className={
                    item.sku_id === current.sku_id ? "activeChoice" : ""
                  }
                  onClick={() => setOpen(false)}
                >
                  <span>{item.sku_name}</span>
                  <small>
                    {item.sku_id} · Est. {num(item.median)} units
                  </small>
                </a>
              ))
            ) : (
              <p className="emptyChoice">No matching products.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export function ProductPage({
  p,
  d,
  tab = "forecast",
}: {
  p: Product;
  d: Workspace;
  tab?: string;
}) {
  const [quickRatio, setQuickRatio] = useState<[number, number]>([1, 1]);

  // Load SKU weekly detail & canonical plan concurrently to avoid request waterfalls.
  const { data: detailData, error: detailError } = useData<Detail>(
    "products/" + p.sku_id + "?snapshot=" + d.snapshot,
    d.snapshot,
  );

  const [quickPlan, setQuickPlan] = useState<{
    order?: Order;
    loading: boolean;
  }>({ loading: true });

  useEffect(() => {
    if (tab !== "forecast") return;
    const c = new AbortController();
    setQuickPlan((prev) => ({ ...prev, loading: true }));
    request<{ snapshot: string; orders: Order[] }>(
      "plan",
      c.signal,
      JSON.stringify({
        snapshot: d.snapshot,
        skus: [p.sku_id],
        shortage: quickRatio[0],
        leftover: quickRatio[1],
        overrides: {},
      }),
    )
      .then((res) => {
        if (!c.signal.aborted && res.snapshot === d.snapshot) {
          setQuickPlan({ order: res.orders[0], loading: false });
        }
      })
      .catch(() => {
        if (!c.signal.aborted) setQuickPlan((prev) => ({ ...prev, loading: false }));
      });
    return () => c.abort();
  }, [d.snapshot, p.sku_id, quickRatio, tab]);

  const sections = [
    ["forecast", "Demand forecast"],
    ["plan", "Purchase planner"],
    ["drivers", "Model drivers"],
    ["matches", "Comparables"],
  ];

  const activeOrder = quickPlan.order;
  const quickBuy =
    quickRatio[0] === 1 && quickRatio[1] === 1
      ? p.buy
      : quickRatio[0] === 3
        ? p.highBuy
        : p.lowBuy;

  const forecastReason = detailData
    ? explainForecast(p, detailData.weeks, d.scenarios)
    : undefined;
  const purchaseReason = activeOrder
    ? explainPurchase(p, activeOrder)
    : undefined;

  return (
    <>
      <div className="productTop">
        <div>
          <div className="crumbMeta">
            <a className="backLink" href="#catalogue">
              <ChevronLeft aria-hidden="true" />
              Catalogue
            </a>
            <span aria-hidden="true">/</span>
            <span>{p.sku_id}</span>
            {p.rank && (
              <span className="statusPill warn">Needs review (#{p.rank})</span>
            )}
            {p.unseen && (
              <span className="statusPill warn">Unseen material or colour</span>
            )}
          </div>
          <h1>{p.sku_name}</h1>
          <div className="attrBar">
            <span>
              Category: <b>{label(p.category)}</b> · {label(p.sub_category)}
            </span>
            <span>
              Spec: <b>{p.material}</b> · {p.colour}
            </span>
            <span>
              Price:{" "}
              <b>
                ₹{num(p.price_inr)} ({label(p.price_band)})
              </b>{" "}
              · {label(p.brand_tier)}
            </span>
            <span>
              Launch: <b>{date(p.launch_date)} 2026</b> ({label(p.season)})
            </span>
            <span>
              Campaign:{" "}
              <b>{p.marketing_spend_flag === "1" ? "Weeks 1–4" : "None"}</b>
            </span>
          </div>
        </div>
        <div className="actions">
          <ProductSwitcher products={d.products} current={p} tab={tab} />
          {tab === "forecast" && activeOrder && (
            <Export orders={[activeOrder]} snapshot={d.snapshot} />
          )}
        </div>
      </div>

      <nav className="tabNav" aria-label="Product workspace views">
        {sections.map(([key, text]) => (
          <a
            key={key}
            aria-current={tab === key ? "page" : undefined}
            href={"#product/" + p.sku_id + "/" + key}
          >
            {text}
          </a>
        ))}
      </nav>

      {tab === "forecast" && <div className="forecastTrust">
        <ShieldCheck aria-hidden="true" size={18} />
        <p><strong>Before you order:</strong> the central estimate is {num(p.median)} units over eight weeks, with a range of {num(p.low)}–{num(p.high)} units. This forecast covers all six store clusters. <a href={"#product/" + p.sku_id + "/drivers"}>Inspect the forecast evidence</a> or <a href="#trust">see the buyer safeguards</a>.</p>
      </div>}

      {tab === "forecast" ? (
        !detailData ? (
          <Status error={detailError} />
        ) : (
          <>
            <div className="panel">
              <div className="heroDecision">
                <div className="heroMetric">
                  <span className="metricLabel">Recommended initial order</span>
                  <strong className="quantity">
                    {num(activeOrder?.recommended ?? quickBuy)} units
                  </strong>
                  <small>
                    At {quickRatio[0]}:{quickRatio[1]} shortage-to-leftover
                    costs{quickPlan.loading ? " · updating…" : ""}
                  </small>
                  <div className="actions heroCosts">
                    {(
                      [
                        [1, 1],
                        [3, 1],
                        [1, 3],
                      ] as [number, number][]
                    ).map(([a, b]) => (
                      <button
                        type="button"
                        key={`${a}:${b}`}
                        aria-pressed={
                          quickRatio[0] === a && quickRatio[1] === b
                        }
                        onClick={() => setQuickRatio([a, b])}
                      >
                        {a}:{b}
                      </button>
                    ))}
                    <a
                      className="btn"
                      href={"#product/" + p.sku_id + "/plan"}
                    >
                      Custom costs & override
                    </a>
                  </div>
                </div>
                <div className="heroEstimate">
                  <span className="metricLabel">
                    Estimated sales (8 weeks)
                  </span>
                  <strong className="heroStat">{num(p.median)} units</strong>
                  <p>
                    Estimated sales range:{" "}
                    <b>
                      {num(p.low)} – {num(p.high)} units
                    </b>{" "}
                    ({d.scenarios} scenarios)
                  </p>
                </div>
              </div>

              <RangeScale
                low={p.low}
                median={p.median}
                high={p.high}
                recommended={activeOrder?.recommended ?? quickBuy}
                planned={activeOrder?.units ?? quickBuy}
                maxScenario={
                  activeOrder ? Math.max(...activeOrder.totals) : undefined
                }
              />

              <div className="reasonSplit">
                <div className="reasonBox">
                  <h3>Why this sales estimate</h3>
                  <p>{forecastReason?.driverNote}</p>
                  <p>{forecastReason?.calendarNote}</p>
                  {forecastReason?.caution && (
                    <p className="calloutWarn">{forecastReason.caution}</p>
                  )}
                </div>
                <div className="reasonBox">
                  <h3>Why this order quantity</h3>
                  {purchaseReason ? (
                    <>
                      <p>{purchaseReason.headline}</p>
                      <p>{purchaseReason.tradeoff}</p>
                      <p>{purchaseReason.comparisonNote}</p>
                    </>
                  ) : (
                    <p>
                      At {quickRatio[0]}:{quickRatio[1]} costs, the model
                      balances stockout risk against leftover stock across{" "}
                      {d.scenarios} joint launch scenarios.
                    </p>
                  )}
                </div>
              </div>
            </div>

            <div className="split">
              <div className="panel">
                <h2>Weekly demand · national units</h2>
                <p className="caption">
                  <i className="dot" /> Central estimate (P50) · shaded
                  estimated range (P10–P90)
                </p>
                <div className="chart">
                  <ResponsiveContainer>
                    <ComposedChart data={detailData.weeks}>
                      <CartesianGrid vertical={false} strokeDasharray="4 4" />
                      <XAxis
                        dataKey="week"
                        tickFormatter={(v) => "W" + v}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis width={46} axisLine={false} tickLine={false} />
                      <Tooltip
                        labelFormatter={(v) => {
                          const wk = detailData.weeks[Number(v) - 1];
                          const extra = [wk?.holiday, ...(wk?.events ?? [])]
                            .filter(Boolean)
                            .join(" · ");
                          return (
                            `Week ${v} · ${date(wk.start)}` +
                            (extra ? ` (${extra})` : "")
                          );
                        }}
                        formatter={(v) =>
                          Array.isArray(v)
                            ? v.map((x) => num(Number(x), 2)).join(" – ") +
                              " units"
                            : num(Number(v), 2) + " units"
                        }
                      />
                      <Area
                        name="Estimated range (P10–P90)"
                        dataKey="band"
                        stroke="none"
                        fill="var(--chart-band)"
                        fillOpacity={0.52}
                        isAnimationActive={false}
                      />
                      <Line
                        name="Central estimate (P50)"
                        dataKey="p50"
                        stroke="var(--chart-primary)"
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
                {[
                  ["Lower bound · P10", p.low],
                  ["Central estimate · P50", p.median],
                  ["Upper bound · P90", p.high],
                ].map(([s, val]) => (
                  <div className="row insetRow" key={String(s)}>
                    <span>{s}</span>
                    <b>{num(Number(val))} units</b>
                  </div>
                ))}
                <small>
                  Each scenario totals all eight weeks before computing
                  percentiles. About 10% of scenarios fall below P10 and 10%
                  above P90.
                </small>
              </div>
            </div>

            <div className="panel flush">
              <div className="inset">
                <h2>Launch calendar</h2>
                <p>
                  Weekly sales estimates in national units. Holidays and retail
                  windows provide calendar context only.
                </p>
              </div>
              <ScrollRegion label="Eight-week launch calendar">
                <table>
                  <thead>
                    <tr>
                      <th>Week</th>
                      <th>Starting</th>
                      <th className="num">Lower (P10)</th>
                      <th className="num">Central (P50)</th>
                      <th className="num">Upper (P90)</th>
                      <th>Calendar context</th>
                    </tr>
                  </thead>
                  <tbody>
                    {detailData.weeks.map((w) => {
                      const context = [w.holiday, ...(w.events ?? [])]
                        .filter(Boolean)
                        .join(" · ");
                      return (
                        <tr key={w.week}>
                          <td>{w.week}</td>
                          <td>{date(w.start)}</td>
                          <td className="num">{num(w.p10, 2)}</td>
                          <td className="num">
                            <b>{num(w.p50, 2)}</b>
                          </td>
                          <td className="num">{num(w.p90, 2)}</td>
                          <td className="holiday">{context || "Standard week"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </ScrollRegion>
            </div>
          </>
        )
      ) : tab === "plan" ? (
        <Planner p={p} d={d} />
      ) : tab === "drivers" ? (
        !detailData ? (
          <Status error={detailError} />
        ) : (
          <Evidence data={detailData} p={p} scenarios={d.scenarios} />
        )
      ) : tab === "matches" ? (
        !detailData ? (
          <Status error={detailError} />
        ) : (
          <Matches data={detailData} p={p} />
        )
      ) : (
        <p>Choose a product view.</p>
      )}
      <small>
        {d.model} · {d.role} · {d.snapshot}
      </small>
    </>
  );
}

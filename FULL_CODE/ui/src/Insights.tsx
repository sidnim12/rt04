import { useState } from "react";
import { num, useData, type Workspace } from "./domain";
import { ScrollRegion, Status } from "./shared";

type Score = {
  scope: string;
  launches: number;
  name: string;
  role: string;
  evidence: string;
  family: string;
  primary: number;
  wape: number;
  coverage: number;
  sis: number;
  wape_points: number;
  coverage_points: number;
  interval_points: number;
};
type Audit = { snapshot: string; revision: string; rows: Score[] };

export function Insights({ d }: { d: Workspace }) {
  const [scope, set] = useState("pooled");
  const [all, showAll] = useState(false);
  const { data, error } = useData<Audit>(
    "audit?snapshot=" + d.snapshot,
    d.snapshot,
  );
  if (!data) return <Status error={error} />;
  const rows = data.rows.filter((r) => r.scope === scope);
  const current = rows.find((r) => r.role === "Final submission") ?? rows.find((r) => r.role === "Working candidate")!;
  const url =
    "https://github.com/sidnim12/rt04/tree/" +
    data.revision +
    "/research/improvement_v2/results/score_audit";
  return (
    <>
      <div>
        <h1>Model insights</h1>
        <p>
          Evaluated on previously inspected launches from Jul 2025 to Apr 2026.
          The organizers hold the outcomes for the 150 submitted launches.
        </p>
      </div>
      <section className="panel">
        <h2>Final submission model</h2>
        <p>{d.model} · {d.launches} historical launches</p>
        <dl className="portfolioFigures">
          <div><dt>Official historical score</dt><dd>{d.score.toFixed(6)}</dd></div>
          <div><dt>Historical WAPE</dt><dd>{num(d.wape * 100, 2)}%</dd></div>
          <div><dt>Weekly coverage</dt><dd>{num(d.coverage * 100, 2)}%</dd></div>
        </dl>
        <a href={`https://github.com/sidnim12/rt04/blob/${d.revision}/research/improvement_v2/PHASE7_LIFT_RESULTS.md`}>
          See the final evaluation and results by period
        </a>
      </section>
      <div className="panel flush">
        <div className="row inset wrap">
          <div>
            <h2>Historical model comparison</h2>
            <small>
              {current.launches} launches · {num(current.launches * 8)}{" "}
              SKU-weeks
            </small>
          </div>
          <select
            aria-label="Evaluation cohort"
            value={scope}
            onChange={(e) => set(e.target.value)}
          >
            {[...new Set(data.rows.map((r) => r.scope))].map((s) => (
              <option key={s} value={s}>
                {s === "pooled" ? "All four cohorts" : s}
              </option>
            ))}
          </select>
        </div>
        <ScrollRegion label="Historical model comparison table">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>Status</th>
                <th className="num">Official score ↑</th>
                <th className="num">WAPE ↓</th>
                <th className="num">Coverage</th>
                <th className="num">SIS ↓</th>
              </tr>
            </thead>
            <tbody>
              {(all ? rows : rows.slice(0, 4)).map((r) => (
                <tr key={r.name} className={r === current ? "highlight" : ""}>
                  <th>{r.name}</th>
                  <td>{r.role === "Working candidate" ? "Earlier blend" : r.role}</td>
                  <td className="num">
                    {r.primary.toFixed(4)}
                  </td>
                  <td className="num">{num(100 * r.wape, 1)}%</td>
                  <td className="num">{num(100 * r.coverage, 1)}%</td>
                  <td className="num">{r.sis.toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </ScrollRegion>
        <div className="inset">
          {rows.length > 4 && (
            <button type="button" onClick={() => showAll((v) => !v)}>
              {all ? "Show fewer" : `Show all ${rows.length} models`}
            </button>
          )}
          <p>
            Highlighted row: WAPE skill contributes {current.wape_points.toFixed(4)} points
            (60%), coverage closeness {current.coverage_points.toFixed(4)} (25%)
            and scaled interval skill {current.interval_points.toFixed(4)}{" "}
            (15%).
          </p>
          <a href={url} target="_blank" rel="noreferrer">
            Open score audit on GitHub ↗
          </a>
        </div>
      </div>
      <div className="grid">
        <div className="panel">
          <h2>How to read the scores</h2>
          <p>
            <b>WAPE</b>: weekly error as a share of units sold (lower is
            better). <b>Coverage</b>: share of weeks inside the range (target
            80%). <b>SIS</b>: penalises wide or missed ranges.
          </p>
        </div>
        <div className="panel">
          <h2>Where the model struggles</h2>
          <p>
            Week one, winterwear, unseen materials or colours, and the
            biggest sellers (underforecast by about 21%).
          </p>
        </div>
      </div>
      <details className="panel">
        <summary>Research decisions and limitations</summary>
        <p>
          The holiday overlay improved pooled score by 0.000809, below the 0.005
          gate. Its 75 historical rows covered Diwali only. It stays inactive.
          Sale and festival lifts, a Tweedie objective, and seed bagging were tested and left out of the final model.
        </p>
        <p>
          Width alone surfaced 36.39% of historical 3:1 loss versus 27.06% with
          analogue dispersion. These figures measure exposed loss, not savings.
          Review policy leaves forecasts unchanged.
        </p>
        <p>
          The submission’s training command can refit and rescore the four historical cohorts.
          The matched baseline uses archived rounded metrics because its rolling predictions were unavailable.
        </p>
      </details>
    </>
  );
}

export function Sources({ d }: { d: Workspace }) {
  const [message, set] = useState("");
  const [busy, setBusy] = useState(false);

  async function verify() {
    setBusy(true);
    set("Checking files…");
    try {
      const r = await fetch("/api/refresh", { method: "POST" });
      if (!r.ok) throw Error();
      const body = await r.json();
      set(
        `Snapshot ${body.snapshot} rechecked and verified against all pinned SHA-256 digests.`,
      );
    } catch {
      set(
        "Recheck failed. Restore the organizer pack and candidate files, then retry.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="row wrap">
        <div>
          <h1>Data & methodology</h1>
          <p>Where the numbers come from and how orders are set.</p>
        </div>
        <button type="button" disabled={busy} onClick={verify}>
          {busy ? "Checking…" : "Recheck snapshot"}
        </button>
      </div>
      {message && (
        <div className="panel" role="status">
          {message}
        </div>
      )}
      <div className="panel">
        <h2>
          {d.model} · {d.role}
        </h2>
        <p>
          {d.snapshot} · {d.products.length} launches ·{" "}
          {num(d.products.length * d.weeks)} weekly forecasts and matching
          drivers · {d.scenarios} totals per launch
        </p>
        <p>
          Revision <code>{d.revision}</code>. Matches the submitted forecasts.
        </p>
      </div>
      <div className="grid">
        <div className="panel">
          <h2>From launch to forecast</h2>
          <p>
            Trained on 1,050 past launches with full eight-week sales. Price is
            fixed; campaigns run weeks 1–4. Past sales may be capped by stock.
          </p>
          <p>
            Error paths from 123 separate launches set the range. Four later historical cohorts measure accuracy.
          </p>
        </div>
        <div className="panel">
          <h2>From forecast to order</h2>
          <p>
            CatBoost and LightGBM learn from launch attributes, seasons and sales patterns over past products’ lifetimes.
            Past errors turn each forecast into {d.scenarios} possible eight-week totals.
          </p>
          <p>
            The order is the quantity with the lowest expected cost of
            shortages plus leftovers.
          </p>
        </div>
      </div>
      <details className="panel">
        <summary>Verified input files and SHA-256 hashes</summary>
        {Object.entries(d.hashes).map(([path, hash]) => (
          <p key={path}>
            <b>{path}</b>
            <br />
            <code>{hash}</code>
          </p>
        ))}
      </details>
    </>
  );
}

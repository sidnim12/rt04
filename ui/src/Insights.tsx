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
  const { data, error } = useData<Audit>(
    "audit?snapshot=" + d.snapshot,
    d.snapshot,
  );
  if (!data) return <Status error={error} />;
  const rows = data.rows.filter((r) => r.scope === scope);
  const current = rows.find((r) => r.role === "Working candidate")!;
  const url =
    "https://github.com/sidnim12/rt04/tree/" +
    data.revision +
    "/research/improvement_v2/results/score_audit";
  return (
    <>
      <div>
        <h1>Model insights</h1>
        <p>
          The final submission model was evaluated on previously inspected
          historical launches from July 2025 to April 2026. The hidden
          competition score is unknown.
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
                <th className="num">Coverage · 80% target</th>
                <th className="num">SIS ↓</th>
                <th>Evidence</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.name} className={r === current ? "highlight" : ""}>
                  <th>{r.name}</th>
                  <td>{r.role === "Working candidate" ? "Earlier blend" : r.role}</td>
                  <td className="num">
                    {r.primary.toFixed(6)}
                    <div className="track">
                      <i style={{ width: r.primary * 100 + "%" }} />
                    </div>
                  </td>
                  <td className="num">{num(100 * r.wape, 4)}%</td>
                  <td className="num">{num(100 * r.coverage, 4)}%</td>
                  <td className="num">{r.sis.toFixed(4)}</td>
                  <td>{r.evidence}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </ScrollRegion>
        <div className="inset">
          <b>Earlier blend · {current.primary.toFixed(6)}</b>
          <p>
            WAPE skill contributes {current.wape_points.toFixed(4)} points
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
            WAPE divides absolute median forecast errors by total observed
            units. Coverage is the fraction of observations inside P10–P90,
            including endpoints. Both overcoverage and undercoverage lose
            points.
          </p>
          <p>
            SIS measures interval width plus ten times any miss outside it,
            scaled by average sales. Narrow, well-placed intervals score better.
          </p>
        </div>
        <div className="panel">
          <h2>Where the model struggles</h2>
          <p>
            The final model improved three historical periods relative to the version
            without lifetime sales shape. October 2025 scored slightly lower, and
            the historical confidence interval for the pooled gain included zero.
            Watch week one, winterwear, high-volume underforecasting and unseen attributes.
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
          The audit reused saved forecasts. The matched baseline uses archived
          rounded metrics because rolling predictions were missing. Regional and
          review comparisons do not establish national accuracy.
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
          <p>
            Snapshot provenance, cold-start assumptions, and purchase policy
            definitions.
          </p>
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
          Source revision <code>{d.revision}</code>. The weekly forecasts shown
          here match the tracked competition submission.
        </p>
        <p>
          Forecasts, total-demand scenarios, explanations and purchase records
          are checked against the final release. This app reads the saved outputs.
          New product inputs support validation only.
        </p>
      </div>
      <div className="grid">
        <div className="panel">
          <h2>From launch to forecast</h2>
          <p>
            The synthetic Saffron Retail catalogue assumes a fixed price for
            eight weeks and an evenly spread campaign in weeks 1–4 when flagged.
          </p>
          <p>
            Each training SKU needs a complete eight-week curve and a launch at
            least 56 days before prediction. Of 1,200 historical products, 1,050
            have complete launches. Observed sales may be limited by stock.
          </p>
          <p>
            Earlier cohorts tune the model. A separate 123-launch cohort
            supplies fixed X3 error trajectories. Four subsequent cohorts
            provide historical evaluation.
          </p>
        </div>
        <div className="panel">
          <h2>From forecast to order</h2>
          <p>
            CatBoost and LightGBM each contribute half of raw national units.
            Both use seasonal patterns by subcategory and a lifetime sales curve.
            X3 applies relative errors across all eight weeks together. Each
            scenario total represents one possible launch across six clusters.
          </p>
          <p>
            X9 targets the shortage penalty divided by both penalties added
            together. The lower expected loss at the two adjacent integers
            determines the buy. A tie selects the lower integer.
          </p>
          <p>
            Buyer exports are for planning. Review notes stay in this browser.
          </p>
        </div>
      </div>
      <details className="panel">
        <summary>Verified input files and SHA-256 hashes</summary>
        <p>
          Release CSV hashes follow the published manifest. Windows and Unix
          newline variants are accepted. Organizer hashes use original bytes.
        </p>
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

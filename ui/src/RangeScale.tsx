import { num } from "./domain";

type RangeScaleProps = {
  low: number;
  median: number;
  high: number;
  recommended: number;
  planned: number;
  maxScenario?: number;
};

export function RangeScale({
  low,
  median,
  high,
  recommended,
  planned,
  maxScenario,
}: RangeScaleProps) {
  const maxVal = Math.max(high, recommended, planned, maxScenario ?? 0, 1);
  const axisMax = Math.ceil(maxVal * 1.05);
  const pct = (v: number) =>
    Math.min(100, Math.max(0, (v / axisMax) * 100));

  const lowPct = pct(low);
  const highPct = pct(high);
  const medPct = pct(median);
  const recPct = pct(recommended);
  const planPct = pct(planned);
  const hasOverride = planned !== recommended;
  const outsideHigh = planned > high;
  const outsideLow = planned < low;

  return (
    <div
      className="rangeScale"
      aria-label={`Estimated range ${num(low)} to ${num(high)} units, central estimate ${num(median)}, planned order ${num(planned)} units`}
    >
      {(outsideHigh || outsideLow) && (
        <div className="rangeScaleHead">
          <span className="statusPill warn">
            {outsideHigh ? "Order above the 80% range" : "Order below the 80% range"}
          </span>
        </div>
      )}
      <div className="rangeTrack">
        <div
          className="rangeBand"
          style={{
            left: `${lowPct}%`,
            width: `${Math.max(0.5, highPct - lowPct)}%`,
          }}
        />
        <div
          className="rangeMarker median"
          style={{ left: `${medPct}%` }}
          title={`Central estimate (P50): ${num(median)} units`}
        />
        {hasOverride && (
          <div
            className="rangeMarker recommended"
            style={{ left: `${recPct}%` }}
            title={`Recommended order: ${num(recommended)} units`}
          />
        )}
        <div
          className="rangeMarker order"
          style={{ left: `${planPct}%` }}
          title={`${hasOverride ? "Your planned override" : "Recommended order"}: ${num(planned)} units`}
        />
      </div>
      <div className="rangeTicks" aria-hidden="true">
        <span className="tickMid" style={{ left: `${lowPct}%` }}>{num(low)}</span>
        <span className="tickMid" style={{ left: `${highPct}%` }}>{num(high)}</span>
      </div>
      <div className="rangeLegend">
        <span>
          <i className="swatch band" /> 80% range
        </span>
        <span>
          <i className="swatch median" /> Central
        </span>
        {hasOverride && (
          <span>
            <i className="swatch rec" /> Recommended
          </span>
        )}
        <span>
          <i className="swatch order" /> {hasOverride ? "Your plan" : "Order"}
        </span>
      </div>
    </div>
  );
}

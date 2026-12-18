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
      <div className="rangeScaleHead">
        <span>Truthful numeric scale (0 to {num(axisMax)} units)</span>
        {(outsideHigh || outsideLow) && (
          <span className="statusPill warn">
            {outsideHigh
              ? "Order sits above upper P90 bound"
              : "Order sits below lower P10 bound"}
          </span>
        )}
      </div>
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
        <span style={{ left: "0%" }}>0</span>
        <span className="tickMid" style={{ left: "50%" }}>
          {num(Math.round(axisMax / 2))}
        </span>
        <span className="tickEnd" style={{ right: "0%" }}>
          {num(axisMax)}
        </span>
      </div>
      <div className="rangeLegend">
        <span>
          <i className="swatch band" /> 80% range: {num(low)} – {num(high)}
        </span>
        <span>
          <i className="swatch median" /> Central: {num(median)}
        </span>
        {hasOverride && (
          <span>
            <i className="swatch rec" /> Recommended: {num(recommended)}
          </span>
        )}
        <span>
          <i className="swatch order" />{" "}
          {hasOverride ? "Your plan" : "Recommended order"}: {num(planned)}
        </span>
      </div>
    </div>
  );
}

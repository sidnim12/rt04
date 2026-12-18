import { label, num, type Product, type Week } from "./domain";
import type { Order } from "./Planner";

export const DRIVER_LABELS: Record<string, string> = {
  price_inr: "Selling price (INR)",
  sub_category: "Product subcategory",
  category: "Product category",
  age: "Launch week (weeks 1–8)",
  price_band: "Price tier",
  brand_tier: "Brand tier",
  material: "Material",
  colour: "Colour",
  campaign: "Campaign (weeks 1–4)",
  marketing_spend_flag: "Campaign flag",
  festive_sale_flag: "Festive sale window",
  launch_month: "Launch month",
  imd_season: "Seasonal period",
  trend: "Historical launch trend",
  age_shape: "Typical sales curve by week after launch",
  season_sub: "Subcategory and season",
};

export function driverLabel(field: string): string {
  return DRIVER_LABELS[field] ?? label(field);
}

export function formatFieldValue(field: string, value: string): string {
  if (value === "?") return "Unknown";
  if (field === "price_inr") {
    const n = Number(value);
    return Number.isFinite(n) ? "₹" + num(n) : value;
  }
  if (field === "marketing_spend_flag") {
    return value === "1" ? "Campaign active" : "No campaign";
  }
  if (field === "launch_month") {
    const m = Number(value);
    if (Number.isInteger(m) && m >= 1 && m <= 12) {
      return new Date(2026, m - 1, 1).toLocaleDateString("en-GB", {
        month: "short",
      });
    }
  }
  return label(value);
}

export function productAttrValue(p: Product, field: string): string {
  const map: Record<string, string> = {
    category: p.category,
    sub_category: p.sub_category,
    price_band: p.price_band,
    brand_tier: p.brand_tier,
    material: p.material,
    colour: p.colour,
    marketing_spend_flag: p.marketing_spend_flag,
    price_inr: String(p.price_inr),
    launch_month: String(p.launch_month),
    season: p.season,
  };
  return formatFieldValue(field, map[field] ?? "?");
}

export type ForecastReasoning = {
  headline: string;
  driverNote: string;
  calibrationNote: string;
  calendarNote: string;
  caution?: string;
};

export function explainForecast(
  p: Product,
  weeks: Week[],
  scenarios: number,
): ForecastReasoning {
  if (!weeks.length) {
    return {
      headline: "Weekly forecast evidence is unavailable for this SKU.",
      driverNote: "No component driver records were loaded for this launch.",
      calibrationNote: `Calibrated 8-week range: ${num(p.low)}–${num(p.high)} units.`,
      calendarNote: "Calendar details are unavailable.",
      caution: p.unseen
        ? "This product uses a material or colour unseen in mature historical launches."
        : undefined,
    };
  }

  const counts = new Map<
    string,
    { pos: number; neg: number; totalAbs: number }
  >();
  let rawWeeklySum = 0;
  for (const w of weeks) {
    rawWeeklySum += w.raw;
    for (const c of w.components) {
      const entry = counts.get(c.field) ?? { pos: 0, neg: 0, totalAbs: 0 };
      if (c.effect >= 0) entry.pos += 1;
      else entry.neg += 1;
      entry.totalAbs += Math.abs(c.effect);
      counts.set(c.field, entry);
    }
  }

  const ranked = [...counts.entries()].sort(
    (a, b) =>
      b[1].pos + b[1].neg - (a[1].pos + a[1].neg) ||
      b[1].totalAbs - a[1].totalAbs,
  );
  const top = ranked.slice(0, 2);

  const describe = ([field, stat]: [
    string,
    { pos: number; neg: number; totalAbs: number },
  ]) => {
    const name = driverLabel(field).toLowerCase();
    const attrMap: Record<string, string> = {
      price_inr: formatFieldValue("price_inr", String(p.price_inr)),
      sub_category: label(p.sub_category),
      category: label(p.category),
      price_band: label(p.price_band),
      brand_tier: label(p.brand_tier),
      material: formatFieldValue("material", p.material),
      colour: formatFieldValue("colour", p.colour),
      imd_season: label(p.season),
      launch_month: formatFieldValue("launch_month", String(p.launch_month)),
    };
    const val = attrMap[field] ? ` (${attrMap[field]})` : "";
    if (stat.pos > 0 && stat.neg === 0)
      return `${name}${val} (raises model estimate)`;
    if (stat.neg > 0 && stat.pos === 0)
      return `${name}${val} (lowers model estimate)`;
    return `${name}${val} (mixed across weeks/models)`;
  };

  const headline =
    p.median <= 0
      ? "Modeled scenarios center near zero units across the 8 launch weeks."
      : `Central estimate is ${num(p.median)} units over 8 weeks (${num(p.low)}–${num(p.high)} range across ${scenarios} scenarios).`;

  const driverNote = top.length
    ? `Across the 8 weeks, the CatBoost and LightGBM components most often associate ${top.map(describe).join(" and ")} relative to each model's baseline. These are model associations, not causal effects.`
    : "Component driver attributions are unavailable for this snapshot.";

  const calibrationNote = `Averaging the two uncalibrated weekly curves gives ${num(rawWeeklySum)} units; applying ${scenarios} historical error paths produces the calibrated central estimate of ${num(p.median)} units.`;

  const namedHolidays = weeks
    .filter((w) => w.holiday)
    .map((w) => `Week ${w.week} (${w.holiday})`);

  const eventWeeks = new Map<string, number[]>();
  for (const w of weeks) {
    for (const ev of w.events ?? []) {
      const list = eventWeeks.get(ev) ?? [];
      list.push(w.week);
      eventWeeks.set(ev, list);
    }
  }
  const eventNotes = [...eventWeeks.entries()].map(([ev, wks]) => {
    const span =
      wks.length > 1 && wks.every((wk, idx) => idx === 0 || wk === wks[idx - 1] + 1)
        ? `Weeks ${wks[0]}–${wks[wks.length - 1]}`
        : wks.map((wk) => `Week ${wk}`).join(", ");
    return `${span} (${ev})`;
  });

  const calendarParts = [...namedHolidays, ...eventNotes];

  const campaignText =
    p.marketing_spend_flag === "1"
      ? "A launch campaign runs during weeks 1–4."
      : "No launch campaign is flagged.";

  const calendarNote = calendarParts.length
    ? `${campaignText} Calendar context includes ${calendarParts.join("; ")}.`
    : `${campaignText} No major holiday or sale flags fall within these 8 weeks.`;

  const caution = p.unseen
    ? "Caution: this launch combines a material or colour unseen in mature historical launches. Review comparable products before finalizing stock."
    : undefined;

  return { headline, driverNote, calibrationNote, calendarNote, caution };
}

export type PurchaseReasoning = {
  headline: string;
  tradeoff: string;
  comparisonNote: string;
  overrideNote?: string;
};

export function explainPurchase(p: Product, o: Order): PurchaseReasoning {
  const sumCost = o.shortage + o.leftover;
  const fractile = sumCost > 0 ? (100 * o.shortage) / sumCost : 50;
  const eq = o.comparison.find((c) => c.policy === "1:1");

  let headline = `Order ${num(o.recommended)} units at ${o.shortage}:${o.leftover} penalties.`;
  let tradeoff = "";

  if (o.shortage > o.leftover) {
    const ratio = o.shortage / o.leftover;
    headline = `Recommended buy (${num(o.recommended)} units) exceeds the central estimate (${num(p.median)}) because missing a sale costs ${num(ratio, 2)}× more than leftover stock.`;
    tradeoff = `Targeting the ${num(fractile, 1)}% scenario level keeps expected stockout to ${num(o.recommended_shortage ?? o.expected_shortage, 1)} units while accepting ${num(o.recommended_leftover ?? o.expected_leftover, 1)} expected leftover units.`;
  } else if (o.leftover > o.shortage) {
    const ratio = o.leftover / o.shortage;
    headline = `Recommended buy (${num(o.recommended)} units) sits below the central estimate (${num(p.median)}) because leftover stock costs ${num(ratio, 2)}× more than a stockout.`;
    tradeoff = `Targeting the ${num(fractile, 1)}% scenario level limits expected leftover stock to ${num(o.recommended_leftover ?? o.expected_leftover, 1)} units while accepting ${num(o.recommended_shortage ?? o.expected_shortage, 1)} expected short units.`;
  } else {
    headline = `Equal penalties (${o.shortage}:${o.leftover}) set the recommended order at ${num(o.recommended)} units near the middle of the ${num(p.low)}–${num(p.high)} demand range.`;
    tradeoff = `Among the discrete scenario totals, ${num(o.recommended)} units minimizes modeled expected loss (${num(o.recommended_loss ?? o.expected_loss, 2)} cost units), balancing ${num(o.recommended_shortage ?? o.expected_shortage, 1)} expected short against ${num(o.recommended_leftover ?? o.expected_leftover, 1)} expected left.`;
  }

  let comparisonNote = `Modeled expected loss at the recommended order is ${num(o.recommended_loss ?? o.expected_loss, 2)} cost units.`;
  if (eq && eq.units !== o.recommended) {
    const recLoss = o.recommended_loss ?? o.expected_loss;
    const saved = eq.loss - recLoss;
    comparisonNote =
      saved >= 0
        ? `Under your ${o.shortage}:${o.leftover} penalties, ordering ${num(o.recommended)} units lowers modeled expected loss from ${num(eq.loss, 2)} (at equal-cost ${num(eq.units)} units) to ${num(recLoss, 2)} cost units.`
        : `Compare ${num(o.recommended)} units (${num(recLoss, 2)} cost units) against equal-cost ${num(eq.units)} units (${num(eq.loss, 2)} cost units) under active penalties.`;
  }

  let overrideNote: string | undefined;
  if (o.units !== o.recommended) {
    const recLoss = o.recommended_loss ?? o.expected_loss;
    const deltaLoss = o.expected_loss - recLoss;
    const diffUnits = o.units - o.recommended;
    overrideNote = `Manual override active (${num(o.units)} units, ${diffUnits > 0 ? "+" : ""}${num(diffUnits)} vs recommended). Expected loss changes by ${deltaLoss >= 0 ? "+" : ""}${num(deltaLoss, 2)} cost units (${num(o.expected_shortage, 1)} short, ${num(o.expected_leftover, 1)} left).`;
  }

  return { headline, tradeoff, comparisonNote, overrideNote };
}

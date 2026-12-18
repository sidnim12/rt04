import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { num, type Week } from "./domain";

export default function LaunchChart({ weeks }: { weeks: Week[] }) {
  const data = weeks.map((week) => ({ label: "W" + week.week, range: [week.p10, week.p90], middle: week.p50 }));
  return <ResponsiveContainer width="100%" height="100%">
    <ComposedChart data={data} margin={{ top: 14, right: 12, bottom: 0, left: 0 }} accessibilityLayer>
      <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="3 5" />
      <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: "var(--muted)", fontSize: 11 }} />
      <YAxis width={48} domain={[0, "auto"]} tickLine={false} axisLine={false} tick={{ fill: "var(--muted)", fontSize: 11 }} tickFormatter={(value) => num(value)} />
      <Tooltip contentStyle={{ background: "var(--surface)", borderColor: "var(--line)", color: "var(--ink)" }}
        formatter={(value) => Array.isArray(value) ? value.map((x) => num(Number(x))).join("–") + " units" : num(Number(value)) + " units"} />
      <Area type="linear" dataKey="range" name="Likely sales range" fill="var(--chart-band)" fillOpacity={.55} stroke="none" isAnimationActive={false} />
      <Line type="linear" dataKey="middle" name="Middle sales estimate" stroke="var(--chart-primary)" dot={{ r: 3 }} strokeWidth={3} isAnimationActive={false} />
    </ComposedChart>
  </ResponsiveContainer>;
}

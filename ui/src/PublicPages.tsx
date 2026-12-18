import { lazy, Suspense, useState } from "react";
import { ArrowRight, BarChart3, Check, CircleHelp, GitFork, Moon, Quote, ShieldCheck, Sun } from "lucide-react";
import { type Detail, type Product, type Workspace, num, useData } from "./domain";

const LaunchChart = lazy(() => import("./LaunchChart"));

export type Theme = "light" | "dark";
export function ThemeButton({ theme, switchTheme }: { theme: Theme; switchTheme: () => void }) {
  return <button className="themeToggle" type="button" onClick={switchTheme} aria-label={theme === "dark" ? "Use light theme" : "Use dark theme"}>
    {theme === "dark" ? <Sun size={19} /> : <Moon size={19} />}
  </button>;
}

const steps = [
  ["Check", "Look for missing or unfamiliar product details."],
  ["Predict", "See the middle sales estimate and the range for eight weeks."],
  ["Explain", "See what drove the forecast."],
  ["Plan", "Compare what it costs to run short or have stock left over."],
  ["Review", "Check your budget and supplier terms before choosing an order."],
  ["Approve", "Keep a record of what you chose and why."],
];

function Preview({ product, workspace }: { product: Product; workspace: Workspace }) {
  const { data, error } = useData<Detail>("products/" + encodeURIComponent(product.sku_id) + "?snapshot=" + encodeURIComponent(workspace.snapshot), workspace.snapshot);
  return <figure className="launchPreview">
    <figcaption>
      <span><BarChart3 size={17} aria-hidden="true" /> Eight-week sales preview</span>
      <strong>{product.sku_name}</strong>
    </figcaption>
    <div className="previewMetric"><b>{num(product.median)}</b><span>units · middle estimate</span></div>
    <div className="previewChart">
      {data ? <Suspense fallback={<p role="status">Loading chart…</p>}><LaunchChart weeks={data.weeks} /></Suspense> :
        <p role="status">{error ? "Weekly forecast unavailable. The total below is still from the verified snapshot." : "Loading weekly range…"}</p>}
    </div>
    <div className="previewFoot"><span><i /> Middle sales estimate</span><span><i /> Likely sales range</span></div>
    <p className="previewScope">Eight-week total range: <b>{num(product.low)}–{num(product.high)} units</b> · National forecast</p>
  </figure>;
}

function Landing({ workspace, error, retry }: { workspace?: Workspace; error?: string; retry: () => void }) {
  const featured = (workspace?.products ?? []).filter((product) => typeof product.rank === "number")
    .sort((a, b) => a.rank! - b.rank! || a.sku_id.localeCompare(b.sku_id)).slice(0, 5);
  return <>
    <section className="launchHero">
      <div className="launchIntro">
        <h1>Know what could sell.<br /><em>Buy with a plan.</em></h1>
        <p>For products with no sales history: how much could sell in eight weeks, and how much stock to start with.</p>
        <div className="launchActions">
          <a className="primary" href="#overview">Open workspace <ArrowRight size={17} aria-hidden="true" /></a>
          <a className="btn" href="#trust">How we handle risk</a>
        </div>
      </div>
      {workspace && featured[0] ? <Preview product={featured[0]} workspace={workspace} /> :
        <div className="launchPreview launchEmpty" role={error ? "alert" : "status"}>
          <BarChart3 size={28} aria-hidden="true" />
          <h2>{error ? "Forecasts are temporarily unavailable" : "Loading the forecast catalogue"}</h2>
          {error && <><p>{error}</p><button onClick={retry} type="button">Try again</button></>}
        </div>}
    </section>
    <section className="launchCallout"><ShieldCheck size={24} aria-hidden="true" /><div><h2>You decide what to order</h2>
      <p>Compare quantities and see the risk of running short or having stock left over.</p></div>
      <a href="#trust" className="btn">See the buyer safeguards <ArrowRight size={16} aria-hidden="true" /></a>
    </section>
  </>;
}

function About() {
  return <>
    <section className="aboutHero">
      <div className="infoHeading"><h1>About LaunchIQ</h1>
        <p>Buyers order before a new product has sold anything. LaunchIQ uses past launches to estimate sales and set the order.</p>
        <a className="btn" href="https://github.com/sidnim12/rt04"><GitFork size={18} aria-hidden="true" /> View the GitHub repository <ArrowRight size={16} aria-hidden="true" /></a>
      </div>
      <figure className="aboutQuote"><Quote size={26} aria-hidden="true" />
        <blockquote>“Before you spend on stock, you should be able to see what could sell, what could go wrong, and what you can do about it.”</blockquote>
        <figcaption>The LaunchIQ design principle</figcaption>
      </figure>
    </section>
    <ol className="methodList">
      {steps.map(([title, description], index) => <li key={title}>
        <span>{index + 1}</span><div><h2>{title}</h2><p>{description}</p></div>
      </li>)}
    </ol>
    <div className="launchCallout"><BarChart3 size={24} aria-hidden="true" /><div><h2>What the model does</h2>
      <p>Two models estimate weekly sales from product details and the calendar. Past errors give the range; your costs set the order.</p></div>
      <a href="#sources" className="btn">See the methodology <ArrowRight size={16} aria-hidden="true" /></a>
    </div>
  </>;
}

const safeguards = [
  ["Start with what’s known", "Verify unfamiliar materials or colours."],
  ["Read the range before the order", "The middle estimate is a starting point; the range shows how far sales could move."],
  ["Check where the forecast could miss", "See the model drivers and similar past launches."],
  ["Compare quantities using the same costs", "See units short, left over and cost for each order."],
  ["Check what your shop can carry", "Forecasts are national. Check budget, pack size and minimum order."],
  ["Keep control of the final choice", "Record what you chose and why. Exports never place orders."],
];

function Trust({ workspace }: { workspace?: Workspace }) {
  return <>
    <div className="infoHeading"><h1>Trust the evidence. Keep the decision.</h1>
      <p>Check inputs, uncertainty and costs. You make the final call.</p>
    </div>
    <div className="trustGrid">
      {safeguards.map(([title, body]) => <article key={title}><Check size={20} aria-hidden="true" /><h2>{title}</h2><p>{body}</p></article>)}
    </div>
    <section className="launchCallout"><CircleHelp size={24} aria-hidden="true" /><div><h2>How often did the range hold up?</h2>
      <p>{workspace ? `Actual sales fell within the weekly range in ${num(workspace.coverage * 100, 2)}% of past product-weeks (target 80%).` : "Historical coverage is available when the verified snapshot is loaded."} A single launch can still miss.</p></div>
      <a href="#insights" className="btn">Review historical results <ArrowRight size={16} aria-hidden="true" /></a>
    </section>
  </>;
}

export function PublicPages({ page, workspace, error, retry, theme, switchTheme }: {
  page: string; workspace?: Workspace; error?: string; retry: () => void; theme: Theme; switchTheme: () => void;
}) {
  const [menu, toggle] = useState(false);
  return <div className="publicShell">
    <a className="skip" href="#main" onClick={(event) => { event.preventDefault(); document.getElementById("main")?.focus(); }}>Skip to content</a>
    <header className="launchNav">
      <div className="launchNavInner">
        <a href="#home" className="launchWordmark" onClick={() => toggle(false)}><BarChart3 size={23} aria-hidden="true" /> Launch<span>IQ</span></a>
        <button className="launchMenu" type="button" aria-expanded={menu} aria-controls="public-navigation" onClick={() => toggle(!menu)}>Menu</button>
        <nav id="public-navigation" className={menu ? "expanded" : ""} aria-label="Site navigation">
          {([["home", "Home"], ["about", "About"], ["trust", "Buyer trust"]] as const).map(([key, name]) =>
            <a href={"#" + key} key={key} onClick={() => toggle(false)} aria-current={key === page ? "page" : undefined}>{name}</a>)}
        </nav>
        <div className="launchNavActions"><ThemeButton theme={theme} switchTheme={switchTheme} />
          <a className="primary" href="#overview">Open workspace <ArrowRight size={16} aria-hidden="true" /></a></div>
      </div>
    </header>
    <main id="main" className="launchMain" key={page} tabIndex={-1}>
      {page === "about" ? <About /> : page === "trust" ? <Trust workspace={workspace} /> :
        <Landing workspace={workspace} error={error} retry={retry} />}
    </main>
    <footer className="launchFooter"><b>LaunchIQ</b><span>Launch planning for the Saffron Retail demo.</span><a href="#trust">Buyer safeguards</a></footer>
  </div>;
}

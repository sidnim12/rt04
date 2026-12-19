import { ChartColumn, Database, GitCompare } from "lucide-react";
import { Insights, Sources } from "./Insights";
import { Intake } from "./Intake";
import { Portfolio, Review } from "./Portfolio";
import { ClipboardList, ShoppingBag, ScanEye } from "lucide-react";
import { createRoot } from "react-dom/client";
import { useState, useEffect, useRef } from "react";
import {
  LayoutDashboard,
  Boxes,
  ChartSpline,
  Menu,
  Search,
  ChevronRight,
  CircleHelp,
  ShieldCheck,
  X,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./theme.css";
import "./launch.css";
import "./workspace.css";
import { useWorkspaceMotion } from "./workspaceMotion";
import { match, num, useData, type Workspace } from "./domain";
import { PublicPages, ThemeButton, type Theme } from "./PublicPages";
import { Status, ProductLink } from "./shared";
import { ProductPage } from "./ProductPage";
import { Catalogue } from "./Catalogue";
import { Overview } from "./Overview";

function App() {
  const [url, route] = useState(location.hash);
  const [theme, setTheme] = useState<Theme>(() => document.documentElement.dataset.theme === "dark" ? "dark" : "light");
  const [attempt, retry] = useState(0);
  const [recent, remember] = useState("");
  const [open, toggle] = useState(false);
  const [q, search] = useState("");
  const [activeMatch, setActiveMatch] = useState(0);
  const opener = useRef<HTMLButtonElement>(null);
  const close = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (open) close.current?.focus();
  }, [open]);
  const help = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const { data: d, error } = useData<Workspace>("workspace" + (attempt ? "?retry=" + attempt : ""));
  const [path, query] = url.slice(1).split("?");
  const [page = "home", id, tab] = path ? path.split("/") : ["home"];
  const params = new URLSearchParams(query);
  useWorkspaceMotion(url + String(Boolean(d)));
  const switchTheme = () => setTheme((value) => value === "dark" ? "light" : "dark");
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("launchiq-theme", theme); } catch { /* Theme still applies for this session. */ }
  }, [theme]);
  useEffect(() => {
    function navigate() {
      route(location.hash);
      toggle(false);
      search("");
      setActiveMatch(0);
      if (!location.hash.startsWith("#catalogue?")) {
        window.scrollTo(0, 0);
        requestAnimationFrame(() => document.querySelector("main")?.focus({ preventScroll: true }));
      }
    }
    function keys(e: KeyboardEvent) {
      if (e.key === "Escape") {
        search("");
        setActiveMatch(0);
        if (close.current?.closest("aside")?.contains(document.activeElement))
          requestAnimationFrame(() => opener.current?.focus());
        toggle(false);
      }
      if (!help.current?.open && (e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        toggle(false);
        requestAnimationFrame(() => input.current?.focus());
      }
    }
    window.addEventListener("hashchange", navigate);
    window.addEventListener("keydown", keys);
    return () => {
      window.removeEventListener("hashchange", navigate);
      window.removeEventListener("keydown", keys);
    };
  }, []);
  useEffect(() => {
    if (d?.products.some((p) => p.sku_id === id)) remember(id);
  }, [id, d]);
  useEffect(() => {
    setActiveMatch(0);
  }, [q]);

  if (["home", "about", "trust"].includes(page))
    return <PublicPages page={page} workspace={d} error={error} retry={() => retry((n) => n + 1)} theme={theme} switchTheme={switchTheme} />;

  if (!d)
    return (
      <main id="main" tabIndex={-1}>
        <Status error={error} />
        {error && <div className="actions"><button type="button" onClick={() => retry((n) => n + 1)}>Try again</button><a href="#home">Return home</a></div>}
      </main>
    );

  const allMatches = q.trim() ? d.products.filter((p) => match(p, q)) : [];
  const matches = allMatches.slice(0, 6);
  const selected =
    d.products.find((p) => p.sku_id === (id || recent)) ?? d.products[0];
  const nav = [
    {
      section: "The buyer's problem",
      items: [
        ["overview", "1 · Launch overview", LayoutDashboard],
        ["catalogue", "2 · 150 new products", Boxes],
      ],
    },
    {
      section: "One product, end to end",
      items: [
        ["product/" + selected.sku_id, "3 · Weekly forecast & why", ChartSpline],
        [
          "product/" + selected.sku_id + "/plan",
          "4 · Order under costs",
          ShoppingBag,
        ],
        ["product/" + selected.sku_id + "/matches", "5 · Similar past launches", GitCompare],
      ],
    },
    {
      section: "Whole range & trust",
      items: [
        ["review", "6 · Ten to review", ScanEye],
        ["portfolio", "7 · Order plan, all 150", ClipboardList],
        ["insights", "8 · How accurate & limits", ChartColumn],
        ["sources", "9 · Data & method", Database],
      ],
    },
  ] as const;

  const title =
    nav
      .flatMap((n) =>
        Array.from(n.items as readonly (readonly [string, string, unknown])[]),
      )
      .find(
        ([link]) =>
          link.split("/")[0] === page &&
          (page !== "product" ||
            link ===
              "product/" +
                selected.sku_id +
                (["plan", "matches"].includes(tab) ? "/" + tab : "")),
      )?.[1] ?? "Workspace";

  return (
    <div className={`shell workspaceShell ${open ? "open" : ""}`}>
      <a
        className="skip"
        href="#main"
        onClick={(e) => {
          e.preventDefault();
          document.querySelector("main")?.focus();
        }}
      >
        Skip to content
      </a>
      {open && (
        <button
          type="button"
          className="veil"
          aria-label="Dismiss menu"
          onClick={() => toggle(false)}
        />
      )}
      <aside>
        <div className="brand">
          <a href="#home" className="workspaceBrand" aria-label="LaunchIQ home">
            <i className="logo" aria-hidden="true"><i /><i /><i /></i>
            Launch<span>IQ</span>
          </a>
          <button
            type="button"
            className="drawerClose icon"
            onClick={() => toggle(false)}
            ref={close}
            aria-label="Close menu"
          >
            <X />
          </button>
        </div>
        <nav aria-label="Main navigation">
          {nav.map((g) => (
            <section key={g.section}>
              <div className="groupLabel">{g.section}</div>
              {g.items.map(([link, text, Icon]) => (
                <a
                  key={link}
                  href={"#" + link}
                  onClick={() => toggle(false)}
                  aria-current={title === text ? "page" : undefined}
                >
                  <Icon aria-hidden="true" />
                  {text}
                </a>
              ))}
            </section>
          ))}
        </nav>
        <div className="bottom">
          <ShieldCheck aria-hidden="true" />
          <div>
            <b>Verified snapshot</b>
            <small>{d.snapshot}</small>
          </div>
        </div>
      </aside>
      <div className="body" inert={open}>
        <header>
          <button
            type="button"
            className="menuTrigger icon"
            aria-expanded={open}
            ref={opener}
            aria-label="Open menu"
            onClick={() => toggle(true)}
          >
            <Menu />
          </button>
          <a className="deskWordmark" href="#home" aria-label="LaunchIQ home">Launch<span>IQ</span></a>
          <div className="crumb">
            Saffron Retail <ChevronRight aria-hidden="true" /> <b>{title}</b>
          </div>
          <nav className="workspaceTopLinks" aria-label="Site pages">
            <a href="#home">Home</a>
          </nav>
          <div
            className="global"
            onBlur={(e) => {
              if (!e.currentTarget.contains(e.relatedTarget)) search("");
            }}
          >
            <Search aria-hidden="true" />
            <input
              aria-label="Search products"
              placeholder="Search name or SKU…"
              autoComplete="off"
              spellCheck={false}
              ref={input}
              value={q}
              onChange={(e) => search(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "ArrowDown" && matches.length) {
                  e.preventDefault();
                  setActiveMatch((i) => (i + 1) % matches.length);
                } else if (e.key === "ArrowUp" && matches.length) {
                  e.preventDefault();
                  setActiveMatch(
                    (i) => (i - 1 + matches.length) % matches.length,
                  );
                } else if (e.key === "Enter" && matches.length) {
                  const chosen = matches[activeMatch] ?? matches[0];
                  location.hash = "product/" + chosen.sku_id;
                  search("");
                }
              }}
            />
            {!q && <kbd>Ctrl K</kbd>}
            {q && (
              <div className="results" role="listbox" aria-label="Search matches">
                {matches.length ? (
                  <>
                    {matches.map((p, idx) => (
                      <div
                        key={p.sku_id}
                        className={idx === activeMatch ? "activeChoice" : ""}
                      >
                        <ProductLink
                          p={p}
                          subtitle={`Est. ${num(p.median)} units`}
                        />
                      </div>
                    ))}
                    {allMatches.length > 6 && (
                      <a
                        className="resultsMore"
                        href={"#catalogue?q=" + encodeURIComponent(q.trim())}
                      >
                        See all {allMatches.length} matches in catalogue
                      </a>
                    )}
                  </>
                ) : (
                  <span className="emptyChoice">No matching products</span>
                )}
              </div>
            )}
          </div>
          <ThemeButton theme={theme} switchTheme={switchTheme} />
          <button
            type="button"
            className="icon"
            aria-label="Planning help"
            onClick={() => help.current?.showModal()}
          >
            <CircleHelp />
          </button>
        </header>
        <nav className="workspaceRoutes" aria-label="Workspace shortcuts">
          {([["overview", "Overview", LayoutDashboard], ["catalogue", "Catalogue", Boxes], ["review", "Ten to review", ScanEye], ["portfolio", "Order plan", ClipboardList], ["insights", "Accuracy & limits", ChartColumn]] as const)
            .map(([key, name, Icon]) => <a key={key} href={"#" + key} aria-current={page === key ? "page" : undefined}><Icon aria-hidden="true" />{name}</a>)}
        </nav>
        <main tabIndex={-1} id="main" className={`workspaceMain ${page === "portfolio" ? "portfolioMain" : ""}`} key={page}>
          {page === "overview" ? (
            <Overview d={d} />
          ) : page === "sources" ? (
            <Sources d={d} />
          ) : page === "insights" ? (
            <Insights d={d} />
          ) : page === "input" ? (
            <Intake d={d} />
          ) : page === "review" ? (
            <Review d={d} />
          ) : page === "portfolio" ? (
            <Portfolio d={d} />
          ) : page === "catalogue" ? (
            <Catalogue d={d} params={params} />
          ) : page === "product" && selected.sku_id === id ? (
            <ProductPage p={selected} d={d} tab={tab} key={id} />
          ) : (
            <div className="panel" role="status">
              <p>
                Page unavailable. <a href="#overview">Return to overview</a>
              </p>
            </div>
          )}
        </main>
      </div>
      <dialog ref={help}>
        <div className="row">
          <h2>Planning help</h2>
          <button
            type="button"
            className="icon"
            aria-label="Close"
            onClick={() => help.current?.close()}
          >
            <X />
          </button>
        </div>
        <p>
          Search any product or SKU with <kbd>Ctrl K</kbd>. Each launch shows
          estimated national sales across eight weeks (six store clusters).
        </p>
        <p>
          <b>Estimated sales</b> (P50) is the central forecast.{" "}
          <b>Estimated sales range</b> (P10–P90) marks the lower and upper ends
          of a target 80% interval from {d.scenarios} joint scenarios.
        </p>
        <p>
          <b>Recommended order</b> balances shortage cost (missed sales)
          against leftover cost (unsold units after week 8). Costs are
          illustrative penalties per unit. Planning exports never place real
          orders.
        </p>
        <b>
          {d.model} · {d.role}
        </b>
      </dialog>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);

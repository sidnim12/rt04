import { ChartColumn, Database, GitCompare } from "lucide-react";
import { Insights, Sources } from "./Insights";
import { FilePlus2 } from "lucide-react";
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
  PanelLeft,
  ChevronRight,
  CircleHelp,
  ShieldCheck,
  X,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./theme.css";
import { match, num, useData, type Workspace } from "./domain";
import { Status, ProductLink } from "./shared";
import { ProductPage } from "./ProductPage";
import { Catalogue } from "./Catalogue";
import { Overview } from "./Overview";

function App() {
  const [url, route] = useState(location.hash);
  const [recent, remember] = useState("");
  const [open, toggle] = useState(false);
  const [compact, collapse] = useState(false);
  const [q, search] = useState("");
  const [activeMatch, setActiveMatch] = useState(0);
  const opener = useRef<HTMLButtonElement>(null);
  const close = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (open) close.current?.focus();
    const onResize = () => {
      if (window.innerWidth > 1000) toggle(false);
    };
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, [open]);
  const help = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const { data: d, error } = useData<Workspace>("workspace");
  const [path, query] = url.slice(1).split("?");
  const [page = "overview", id, tab] = path ? path.split("/") : ["overview"];
  const params = new URLSearchParams(query);
  useEffect(() => {
    function navigate() {
      route(location.hash);
      toggle(false);
      search("");
      setActiveMatch(0);
      if (!location.hash.startsWith("#catalogue?")) {
        window.scrollTo(0, 0);
        document.querySelector("main")?.focus({ preventScroll: true });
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

  if (!d)
    return (
      <main>
        <Status error={error} />
      </main>
    );

  const allMatches = q.trim() ? d.products.filter((p) => match(p, q)) : [];
  const matches = allMatches.slice(0, 6);
  const selected =
    d.products.find((p) => p.sku_id === (id || recent)) ?? d.products[0];
  const nav = [
    {
      section: "Workspace",
      items: [
        ["overview", "Overview", LayoutDashboard],
        ["catalogue", "Launch catalogue", Boxes],
        ["product/" + selected.sku_id, "Demand forecast", ChartSpline],
        ["input", "New product", FilePlus2],
      ],
    },
    {
      section: "Planning",
      items: [
        [
          "product/" + selected.sku_id + "/plan",
          "Purchase planner",
          ShoppingBag,
        ],
        ["portfolio", "Portfolio planner", ClipboardList],
        ["review", "Risk review", ScanEye],
      ],
    },
    {
      section: "Intelligence",
      items: [
        ["product/" + selected.sku_id + "/matches", "Comparables", GitCompare],
        ["insights", "Model insights", ChartColumn],
        ["sources", "Data & methodology", Database],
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
    <div className={`shell ${compact ? "compact" : ""} ${open ? "open" : ""}`}>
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
          <i className="logo" aria-hidden="true">
            <i />
            <i />
            <i />
          </i>
          Launch<span>IQ</span>
          <button
            type="button"
            className="mobile icon"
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
            className="mobile icon"
            aria-expanded={open}
            ref={opener}
            aria-label="Open menu"
            onClick={() => toggle(true)}
          >
            <Menu />
          </button>
          <button
            type="button"
            className="desktop icon"
            aria-label="Toggle sidebar"
            onClick={() => collapse(!compact)}
          >
            <PanelLeft />
          </button>
          <div className="crumb">
            Saffron Retail <ChevronRight aria-hidden="true" /> <b>{title}</b>
          </div>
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
                        See all {allMatches.length} matches in catalogue →
                      </a>
                    )}
                  </>
                ) : (
                  <span className="emptyChoice">No matching products</span>
                )}
              </div>
            )}
          </div>
          <button
            type="button"
            className="icon"
            aria-label="Planning help"
            onClick={() => help.current?.showModal()}
          >
            <CircleHelp />
          </button>
        </header>
        <main tabIndex={-1} id="main">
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
          of a target 80% interval from 123 joint scenarios.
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

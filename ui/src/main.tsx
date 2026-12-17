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
import { match, useData, type Workspace } from "./domain";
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
      if (!location.hash.startsWith("#catalogue?")) {
        window.scrollTo(0, 0);
        document.querySelector("main")?.focus({ preventScroll: true });
      }
    }
    function keys(e: KeyboardEvent) {
      if (e.key === "Escape") {
        search("");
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
  if (!d)
    return (
      <main>
        <Status error={error} />
      </main>
    );
  const matches = d.products.filter((p) => match(p, q)).slice(0, 6);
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
          className="veil"
          aria-label="Dismiss menu"
          onClick={() => toggle(false)}
        />
      )}
      <aside>
        <div className="brand">
          <i className="logo">
            <i />
            <i />
            <i />
          </i>
          Launch<span>IQ</span>
          <button
            className="mobile icon"
            onClick={() => toggle(false)}
            ref={close}
            aria-label="Close menu"
          >
            <X />
          </button>
        </div>
        <nav>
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
                  <Icon />
                  {text}
                </a>
              ))}
            </section>
          ))}
        </nav>
        <div className="bottom">
          <ShieldCheck />
          <div>
            <b>Verified snapshot</b>
            <small>{d.snapshot}</small>
          </div>
        </div>
      </aside>
      <div className="body" inert={open}>
        <header>
          <button
            className="mobile icon"
            aria-expanded={open}
            ref={opener}
            aria-label="Open menu"
            onClick={() => toggle(true)}
          >
            <Menu />
          </button>
          <button
            className="desktop icon"
            aria-label="Toggle sidebar"
            onClick={() => collapse(!compact)}
          >
            <PanelLeft />
          </button>
          <div className="crumb">
            Workspace <ChevronRight /> <b>{title}</b>
          </div>
          <div
            className="global"
            onBlur={(e) => {
              if (!e.currentTarget.contains(e.relatedTarget)) search("");
            }}
          >
            <Search />
            <input
              aria-label="Search products"
              placeholder="Search name or SKU…"
              autoComplete="off"
              spellCheck={false}
              ref={input}
              value={q}
              onChange={(e) => search(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && matches.length) {
                  location.hash = "product/" + matches[0].sku_id;
                  search("");
                }
              }}
            />
            {!q && <kbd>Ctrl K</kbd>}
            {q && (
              <div className="results">
                {matches.length
                  ? matches.map((p) => <ProductLink key={p.sku_id} p={p} />)
                  : "No matching products"}
              </div>
            )}
          </div>
          <button
            className="icon"
            aria-label="Planning help"
            onClick={() => help.current?.showModal()}
          >
            <CircleHelp />
          </button>
          <div className="identity" title="Saffron Retail">
            SR
          </div>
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
            <p>
              Page unavailable. <a href="#overview">Return to overview</a>
            </p>
          )}
        </main>
      </div>
      <dialog ref={help}>
        <div className="row">
          <h2>Planning help</h2>
          <button
            className="icon"
            aria-label="Close"
            onClick={() => help.current?.close()}
          >
            <X />
          </button>
        </div>
        <p>
          Search by product or SKU with Ctrl K. Each launch has eight national
          forecast weeks across six store clusters.
        </p>
        <p>
          P50 is the middle forecast. P10 and P90 mark the lower and upper ends
          of a target 80% range. Joint totals preserve the relationship between
          launch weeks.
        </p>
        <p>
          A shortage means demand exceeds the buy. Leftovers are units remaining
          after week eight. The two costs are illustrative penalties per unit.
          Planning never places an order.
        </p>
        <b>
          {d.model} · {d.role}
        </b>
      </dialog>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);

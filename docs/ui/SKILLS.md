# Design Benchmark, Tools & Skills Evaluation

Recorded per Sections 4 and 7 of `RT04_Final_UI_Refinement.md`.

## 1. Benchmark Comparison Against Public Retail & Analytics References

| Reference | Inspected Public Pattern | Strengths | Weaknesses / Gaps for RT-04 | LaunchIQ Decision |
| --- | --- | --- | --- | --- |
| [Shopify Product Inventory Analytics](https://help.shopify.com/en/manual/products/analytics) & [Inventory Reports](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/inventory-reports) | Product-level metrics linking to detail; clear metric definitions and missing-value rules | Scannable catalogue tables; transparent handling of unavailable metrics | Assumes live stock-on-hand and past sell-through; no cold-start uncertainty interval | Surface estimated 8-week sales, range, and explicit `Not flagged`/`Needs review` state in catalogue; never fabricate stock-on-hand |
| [Inventory Planner 101](https://help.inventory-planner.com/en/articles/3456738-inventory-planner-101) & [Sage Inventory Planner API](https://developer.sage.com/inventory-planner) | Left navigation, replenishment priority view, forecast + purchasing CSV/API separation | Actionable purchasing priority separate from raw forecast numbers | Heavy operational ERP modules (POs, suppliers, multi-warehouse transfers) not applicable to single initial cold-start buy | Keep left sidebar focused on cold-start decisions; keep forecasting separate from `purchase.recommend` cost-policy engine |
| [Linear](https://linear.app/) & [Stripe Dashboard](https://stripe.com/) | High-density calm neutral surfaces, 1px hairline borders, universal `tabular-nums`, keyboard command focus | Effortless numeric column scanning and low cognitive friction | Stripe/Linear dark or marketing pages are overkill for retail buying | Use light-first neutral canvas (`#F6F8F8`), `#FFFFFF` surfaces, 1px borders, `tabular-nums` right-aligned tables, restrained `#08766C` teal |

### Measurable Buyer Walkthrough Benchmark Tasks
1. **Find a product:** Search `SKU-0LNJNANY` or filter Catalogue -> target `<= 2` clicks / `Ctrl+K` + Enter.
2. **Understand sales range:** Read central 8-week estimate + lower-to-upper range on truthful scale -> immediate above-the-fold comprehension without ML jargon.
3. **Change cost assumptions:** Switch `1:1` -> `3:1` (or custom penalty) -> `1` click/submit, zero page reload, preserving last valid state during transition.
4. **Explain an order:** Read deterministic forecast reasoning & purchase trade-off summary right beside the recommendation -> `0` extra tab clicks required.
5. **Export a decision:** Click `Export plan CSV` -> `1` click, sanitized CSV matching active snapshot & cost assumptions.

## 2. Evaluated Free Tools and Skills (10 Domains)

| Domain | Candidate | Source & License Verification | Adoption Decision & Rationale |
| --- | --- | --- | --- |
| Design critique skill | **Impeccable** (`pbakaus/impeccable`, `.agents/skills/impeccable`) | Verified official GitHub (`pbakaus/impeccable`, Apache-2.0) and installed pure Markdown references (`SKILL.md` + `reference/*.md`) in `C:\Users\DELL\.agents\skills\impeccable`. | **Installed & applied** (`Operate` + `Quieter` + `Polish` + `Craft Floor`): eliminated box-in-box nesting, replaced 4 icon-badge KPI boxes with hairline strip, removed tracked ALL-CAPS eyebrows. |
| Frontend craft skill | **Anthropic Frontend Design** (`anthropics/skills`, `frontend-design`) | Verified official GitHub (`anthropics/skills`, Apache-2.0) and installed Markdown + license (`SKILL.md`, `LICENSE.txt`) in `C:\Users\DELL\.agents\skills\frontend-design`. | **Installed & applied:** broke SaaS-card uniformity with hairline column splits, architectural underline workspace tabs, clear typographic scale, and screenshot-driven self-critique. |
| Workspace & taste skill | **Taste Skill 2.6** (`Leonxlnx/taste-skill`) | Verified official GitHub (`Leonxlnx/taste-skill`, MIT) and installed pure Markdown (`SKILL.md` + `references/*.md`, no script hooks) in `C:\Users\DELL\.agents\skills\taste-skill`. | **Installed & applied:** dashboard mode hierarchy, stripped routine trailing arrows on internal links/buttons, clean attribute groups replacing dot chains, concise active buyer voice. |
| UI/UX system & touch rules | **UI/UX Pro Max** (`nextlevelbuilder/ui-ux-pro-max-skill`) & **Vercel Web Design Guidelines** (`vercel-labs/web-interface-guidelines`) | Verified MIT repo installed in `C:\Users\DELL\.agents\skills\ui-ux-pro-max` + pre-installed `C:\Users\DELL\.agents\skills\web-design-guidelines`. | **Installed & applied:** `>=44px` mobile/coarse touch targets, `touch-action: manipulation`, `overscroll-behavior: contain`, `spellCheck={false}` on SKUs, `text-wrap: balance`, `tabular-nums`, reduced-motion transitions. |
| Additional design skill | **RedTomatoes / Red Tomatoes** | Searched GitHub/web; only unrelated fitness app and consulting site (`redtomatoes.biz`) found. No verified frontend design skill exists under that name. | **Rejected (unverified)** per Section 7 rule ("if unverified, use established design guidance instead"). |
| Interaction primitives | **React Bits** (`reactbits.dev`) | Verified `MIT + Commons Clause` license (copy-in source, no runtime bloat). | **Deferred / Selective restraint:** Kept native accessible HTML/CSS interactions (`<dialog>`, `<details>`, clean keyboard controls) to avoid decorative motion on analytics screens. |
| Component primitives | Native HTML + custom shared primitives (`shared.tsx`) | Existing repo pattern, zero extra dependency overhead. | **Retained** native accessible semantics over heavy Radix/shadcn migration; added `<RangeScale>` and accessible `<ScrollRegion>`. |
| Styling & tokens | `ui/src/theme.css` CSS custom properties | Native CSS, zero build overhead. | **Adopted & refined** to Section 7 palette (`#F6F8F8`, `#18252B`, `#08766C`), `4/8px` spacing rhythm, `8px` radii, and reduced-motion rules. |
| Icons & typography | `lucide-react` (`1.94.0`, ISC) & `@fontsource-variable/inter` (`5.3.2`, OFL-1.1) | Already locked locally in `ui/package.json` for offline use. | **Retained** local Inter Variable with `tabular-nums`; removed noisy repeated category icon tiles in tables. |
| Charts & analytics | `recharts` (`3.11.3`, MIT) | Already locked in `ui/package.json`. | **Retained** for weekly P50 + P10–P90 band, scenario distribution, and historical comparable curves; added custom truthful SVG range scale bar. |
| Data & validation | FastAPI + Pydantic v2 (`strict=True`), TypeScript 6.0.3 | Already locked in `launchiq/requirements.txt` & `ui/package.json`. | **Retained** strict server/client schema boundaries. |
| Browser QA | `playwright` (`1.66.0`, Apache-2.0) | Already locked in `ui/package.json` with local Chrome. | **Adopted & expanded** for 5-viewport layout, 200% zoom, interactive walkthroughs, and export verification. |
| Accessibility & security audit | `@axe-core/playwright` (`4.14.1`, MPL-2.0), `ruff`, `pytest`, `npm audit` | Already locked in repo. | **Expanded** axe scans to mobile (`390x844`) as well as desktop (`1440x900`), plus `npm audit` (0 vulnerabilities). |

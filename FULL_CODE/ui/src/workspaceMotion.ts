import { useEffect } from "react";

export function useWorkspaceMotion(route: string) {
  useEffect(() => {
    const root = document.querySelector("main");
    if (!root) return;
    const seen = new WeakSet<Element>();
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    const visible = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        if (!reduce.matches) entry.target.animate(
          [{ transform: "translateY(10px)" }, { transform: "translateY(0)" }],
          { duration: 380, easing: "cubic-bezier(.2,.7,.23,1)" },
        );
        visible.unobserve(entry.target);
      }
    }, { threshold: .08 });
    const register = () => {
      for (const section of root.querySelectorAll(":scope > section, :scope > .panel, [data-reveal]")) {
        if (seen.has(section)) continue;
        seen.add(section);
        visible.observe(section);
      }
    };
    register();
    const changes = new MutationObserver(register);
    changes.observe(root, { childList: true, subtree: true });
    const point = (event: PointerEvent) => {
      if (event.pointerType !== "mouse" || reduce.matches) return;
      const block = (event.target as Element).closest<HTMLElement>(".launchHero, .portfolioHero, .demoLink, .aboutQuote");
      if (!block) return;
      const bounds = block.getBoundingClientRect();
      block.style.setProperty("--pointer-x", `${event.clientX - bounds.left}px`);
      block.style.setProperty("--pointer-y", `${event.clientY - bounds.top}px`);
    };
    root.addEventListener("pointermove", point);
    return () => {
      root.removeEventListener("pointermove", point);
      changes.disconnect();
      visible.disconnect();
    };
  }, [route]);
}

"use client";

import { useEffect } from "react";
import { readMotionMode } from "@/lib/motion-mode";

/** Cards that tilt toward the pointer, with a glare that follows it. */
const TILT = ".bento-tile, .realm-card-open, [data-tilt]";
/** Buttons and links that lean toward the pointer when it comes close. */
const MAGNETIC = "[data-magnetic]";
const MAX_TILT = 9; // degrees
const MAX_PULL = 10; // pixels

/**
 * Pointer effects for the whole site: 3D tilt with a glare on cards, and a magnetic pull on the
 * main buttons. They only run with a fine pointer (a mouse or trackpad) and when motion is allowed
 * (not reduced motion, not Focus mode, effects not Off). They react to the pointer and never move
 * on their own, and they change transforms only, so layout and reading order never shift.
 */
export function PointerEffects() {
  useEffect(() => {
    const root = document.documentElement;
    const fine = window.matchMedia("(pointer: fine)");
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    let active = false;
    let tilted: HTMLElement | null = null;
    let pulled: HTMLElement | null = null;
    let frame = 0;
    let last: PointerEvent | null = null;

    const reset = (el: HTMLElement | null) => {
      if (!el) return;
      el.style.transform = "";
      el.style.removeProperty("--glare");
    };

    const apply = () => {
      frame = 0;
      const e = last;
      if (!e || !active) return;
      const target = e.target instanceof Element ? e.target : null;

      const card = target?.closest<HTMLElement>(TILT) ?? null;
      if (card !== tilted) {
        reset(tilted);
        tilted = card;
      }
      if (card) {
        const r = card.getBoundingClientRect();
        const px = (e.clientX - r.left) / Math.max(1, r.width);
        const py = (e.clientY - r.top) / Math.max(1, r.height);
        card.style.transform = `perspective(900px) rotateX(${((0.5 - py) * MAX_TILT).toFixed(2)}deg) rotateY(${((px - 0.5) * MAX_TILT).toFixed(2)}deg) translateZ(0)`;
        card.style.setProperty("--gx", `${(px * 100).toFixed(1)}%`);
        card.style.setProperty("--gy", `${(py * 100).toFixed(1)}%`);
        card.style.setProperty("--glare", "1");
      }

      const button = target?.closest<HTMLElement>(MAGNETIC) ?? null;
      if (button !== pulled) {
        reset(pulled);
        pulled = button;
      }
      if (button) {
        const r = button.getBoundingClientRect();
        const dx = (e.clientX - (r.left + r.width / 2)) / Math.max(1, r.width / 2);
        const dy = (e.clientY - (r.top + r.height / 2)) / Math.max(1, r.height / 2);
        button.style.transform = `translate(${(dx * MAX_PULL).toFixed(1)}px, ${(dy * MAX_PULL * 0.6).toFixed(1)}px)`;
      }
    };

    const onMove = (e: PointerEvent) => {
      if (e.pointerType !== "mouse" && e.pointerType !== "pen") return;
      last = e;
      if (!frame) frame = requestAnimationFrame(apply);
    };
    const onLeave = () => {
      reset(tilted);
      reset(pulled);
      tilted = pulled = null;
    };

    const sync = () => {
      const on = fine.matches && readMotionMode() === "animated";
      if (on === active) return;
      active = on;
      if (on) {
        root.dataset.pointerFx = "on";
        document.addEventListener("pointermove", onMove, { passive: true });
        document.addEventListener("pointerleave", onLeave);
      } else {
        delete root.dataset.pointerFx;
        document.removeEventListener("pointermove", onMove);
        document.removeEventListener("pointerleave", onLeave);
        onLeave();
      }
    };
    sync();
    fine.addEventListener("change", sync);
    reduced.addEventListener("change", sync);
    const observer = new MutationObserver(sync);
    observer.observe(root, { attributes: true, attributeFilter: ["data-focus", "data-fx"] });

    return () => {
      active = true; // so the call below switches everything off
      fine.removeEventListener("change", sync);
      reduced.removeEventListener("change", sync);
      observer.disconnect();
      cancelAnimationFrame(frame);
      delete root.dataset.pointerFx;
      document.removeEventListener("pointermove", onMove);
      document.removeEventListener("pointerleave", onLeave);
      onLeave();
    };
  }, []);

  return null;
}

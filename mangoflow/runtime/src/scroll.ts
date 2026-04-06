/**
 * Scroll restoration for SPA navigation.
 *
 * - New page navigation: scroll to top (or to #anchor)
 * - Back/forward (popstate): restore previous scroll position
 * - data-mango-no-scroll: skip scroll for this navigation
 */

import { log } from "./shared";

/** Save current scroll position into history.state */
export function saveScrollPosition(): void {
  const state = {
    ...(history.state || {}),
    _mangoScroll: { x: window.scrollX, y: window.scrollY },
  };
  history.replaceState(state, "");
}

/** Restore scroll position from history.state (for popstate) */
export function restoreScrollPosition(): void {
  const scroll = history.state?._mangoScroll;
  if (scroll) {
    log("Scroll", `restoring to ${scroll.x}, ${scroll.y}`);
    window.scrollTo(scroll.x, scroll.y);
  }
}

/** Scroll to top or to a hash target */
export function scrollToTarget(url: string): void {
  const hash = new URL(url, location.origin).hash;
  if (hash) {
    const target = document.querySelector(hash);
    if (target) {
      log("Scroll", `scrolling to ${hash}`);
      target.scrollIntoView({ behavior: "smooth" });
      return;
    }
  }

  log("Scroll", "scrolling to top");
  window.scrollTo(0, 0);
}

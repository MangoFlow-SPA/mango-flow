/**
 * View Transitions API wrapper with CSS fallback.
 *
 * Uses the native View Transitions API (Chrome 111+) when available,
 * otherwise applies a simple CSS fade transition.
 */

import { log } from "./shared";

/**
 * Execute a DOM update within a view transition.
 */
export async function withTransition(
  updateFn: () => void | Promise<void>
): Promise<void> {
  if ("startViewTransition" in document) {
    log("Transitions", "using View Transitions API");
    const transition = (document as any).startViewTransition(async () => {
      await updateFn();
    });
    await transition.finished;
  } else {
    // CSS fallback: fade out, update, fade in
    log("Transitions", "using CSS fallback");
    const main = document.querySelector("main") || document.body;
    main.style.opacity = "0";
    main.style.transition = "opacity 100ms ease";

    await new Promise((r) => setTimeout(r, 100));
    await updateFn();

    main.style.opacity = "1";
    await new Promise((r) => setTimeout(r, 100));
    main.style.transition = "";
    main.style.opacity = "";
  }
}

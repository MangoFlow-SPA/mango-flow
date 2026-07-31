/**
 * HMR client — hot template reload with x-data state reconciliation.
 *
 * Dev only. Listens to /_mango/hmr (SSE, pushed by the watchdog watcher),
 * re-fetches the current page, morphs the DOM, and restores the reactive
 * state of every x-data scope so counters, inputs and expansions survive
 * the reload (REMAINING_ITEMS #7).
 */

import { config, log, warn } from "./shared";
import { morphDOM } from "./morph";
import {
  refreshReactive,
  serializeReactiveStates,
  restoreReactiveStates,
} from "./reactive";

let source: EventSource | null = null;
let reloading = false;

export function initHMR(): void {
  if (!config.debug) return;
  if (typeof EventSource === "undefined") return;

  connect();
  log("HMR", "client connected to /_mango/hmr");
}

function connect(): void {
  try {
    source = new EventSource("/_mango/hmr");
  } catch {
    return;
  }

  source.onmessage = (e: MessageEvent) => {
    let event: { type?: string; path?: string };
    try {
      event = JSON.parse(e.data);
    } catch {
      return;
    }
    if (event.type === "change") {
      void reload(event.path || "");
    }
  };

  // The server closes the stream every ~30s; EventSource reconnects on its
  // own. Nothing to do on error beyond letting that built-in retry happen.
}

async function reload(path: string): Promise<void> {
  if (reloading) return;
  reloading = true;
  try {
    const response = await fetch(window.location.href, {
      headers: { "X-MangoFlow-HMR": "true" },
      credentials: "same-origin",
    });
    if (!response.ok) {
      window.location.reload();
      return;
    }
    const html = await response.text();
    const doc = new DOMParser().parseFromString(html, "text/html");

    // 1. Snapshot reactive state, keyed by stable scope identity
    const states = serializeReactiveStates();

    // 2. Morph the DOM to the new markup
    morphDOM(document.body, doc.body.innerHTML);
    if (doc.title) document.title = doc.title;

    // 3. Re-init scopes on the new DOM, then re-inject the saved state
    refreshReactive();
    const restored = restoreReactiveStates(states);

    log("HMR", `reloaded after change in ${path} — ${restored} scope state(s) preserved`);
    window.dispatchEvent(new CustomEvent("mango:hmr", { detail: { path, restored } }));
  } catch (err) {
    warn("HMR", "reload failed, falling back to full reload:", err);
    window.location.reload();
  } finally {
    reloading = false;
  }
}

export function destroyHMR(): void {
  source?.close();
  source = null;
}

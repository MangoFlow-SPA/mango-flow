/**
 * MangoFlow Client Runtime — entry point.
 *
 * Orchestrates all runtime modules: SPA router, reactive engine,
 * prefetching, scroll restoration, and view transitions.
 */

import { configure, config, log, type MangoFlowConfig } from "./shared";
import { initRouter, navigateTo } from "./spa-router";
import { initReactive, refreshReactive, destroyReactive } from "./reactive";
import { initPrefetch } from "./prefetch";
import { callAction } from "./actions";

// ── Initialization ──

function init(): void {
  // Read configuration from the page (injected by {% framework_scripts %})
  const configEl = document.querySelector<HTMLScriptElement>(
    "script[data-mangoflow-config]"
  );

  if (configEl) {
    try {
      const pageConfig = JSON.parse(configEl.textContent || "{}");
      configure(pageConfig);
    } catch {
      // Use defaults
    }
  }

  log("Core", `MangoFlow runtime v0.1.0 (debug=${config.debug})`);

  // Initialize modules
  initRouter();
  initReactive();
  initPrefetch();

  log("Core", "all modules initialized");
}

// ── Auto-initialize on DOM ready ──

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}

// ── Public API (exposed on window for debugging) ──

const MangoFlow = {
  navigate: navigateTo,
  action: callAction,
  refresh: refreshReactive,
  config,
  configure,
  get debug() {
    return config.debug;
  },
  set debug(value: boolean | string[]) {
    config.debug = !!value;
  },
};

// Expose globally
(window as unknown as Record<string, unknown>).MangoFlow = MangoFlow;

export { MangoFlow, navigateTo, initReactive, refreshReactive, destroyReactive };
export type { MangoFlowConfig };

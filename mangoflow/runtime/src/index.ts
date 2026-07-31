/**
 * MangoFlow Client Runtime — entry point.
 *
 * Orchestrates all runtime modules: SPA router, reactive engine,
 * prefetching, scroll restoration, and view transitions.
 */

import { configure, config, log, type MangoFlowConfig } from "./shared";
import { initRouter, navigateTo } from "./spa-router";
import { initReactive, refreshReactive, destroyReactive, setStoreGetter } from "./reactive";
import { initPrefetch } from "./prefetch";
import { callAction } from "./actions";
import { initStores, storeManager, getStore } from "./stores";
import { initHMR } from "./hmr";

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

  // Initialize modules (stores before reactive — stores must be available for $store)
  initStores();
  setStoreGetter(getStore);
  initRouter();
  initReactive();
  initPrefetch();
  initHMR(); // no-op unless config.debug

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
  store: getStore,
  stores: storeManager,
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

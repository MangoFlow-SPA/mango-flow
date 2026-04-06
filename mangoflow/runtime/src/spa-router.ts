/**
 * SPA Router — intercepts link clicks and fetches page fragments.
 *
 * Flow:
 * 1. Intercept clicks on internal <a href> links
 * 2. Fetch the page with X-MangoFlow-SPA header (returns fragment, no layout)
 * 3. Morph the DOM with the new content
 * 4. Update the URL via History API
 * 5. Restore scroll position on back/forward
 */

import { config, log, emit } from "./shared";
import { morphDOM } from "./morph";
import {
  saveScrollPosition,
  restoreScrollPosition,
  scrollToTarget,
} from "./scroll";
import { withTransition } from "./transitions";
import { getCachedHTML, rescan } from "./prefetch";

let currentAbortController: AbortController | null = null;

/**
 * Initialize the SPA router — call once on page load.
 */
export function initRouter(): void {
  if (!config.spaEnabled) return;

  // Intercept link clicks
  document.addEventListener("click", handleLinkClick);

  // Handle back/forward navigation
  window.addEventListener("popstate", handlePopState);

  log("Router", "initialized");
}

// ── Link interception ──

function handleLinkClick(e: MouseEvent): void {
  // Only handle left clicks without modifiers
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)
    return;

  const link = (e.target as Element).closest?.("a[href]") as HTMLAnchorElement | null;
  if (!link) return;

  // Skip non-navigable links
  if (!shouldIntercept(link)) return;

  e.preventDefault();

  const url = link.href;
  const noScroll = link.hasAttribute("data-mango-no-scroll");

  navigateTo(url, { pushState: true, scroll: !noScroll });
}

function shouldIntercept(link: HTMLAnchorElement): boolean {
  // External links
  if (link.origin !== location.origin) return false;

  // Special attributes
  if (link.hasAttribute("download")) return false;
  if (link.hasAttribute("data-mango-no-spa")) return false;
  if (link.target && link.target !== "_self") return false;

  // Non-HTTP protocols
  const href = link.getAttribute("href") || "";
  if (href.startsWith("mailto:") || href.startsWith("tel:") || href.startsWith("javascript:"))
    return false;

  // Hash-only links on same page
  if (href.startsWith("#")) return false;

  return true;
}

// ── Navigation ──

interface NavigateOptions {
  pushState?: boolean;
  scroll?: boolean;
}

export async function navigateTo(
  url: string,
  options: NavigateOptions = {}
): Promise<void> {
  const { pushState = true, scroll = true } = options;

  // Abort any in-flight navigation
  currentAbortController?.abort();
  currentAbortController = new AbortController();
  const signal = currentAbortController.signal;

  emit("navigate:start", url);
  log("Router", `navigating to ${url}`);

  try {
    // Save scroll position of current page
    saveScrollPosition();

    // Check prefetch cache first
    let html = getCachedHTML(url);

    if (!html) {
      // Fetch the page fragment
      const response = await fetch(url, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin",
        signal,
      });

      if (!response.ok) {
        // Fall back to full page navigation on error
        location.href = url;
        return;
      }

      html = await response.text();
    }

    if (signal.aborted) return;

    // Morph the DOM within a view transition
    await withTransition(() => {
      const target = document.querySelector("main") || document.body;
      morphDOM(target, html!);
    });

    // Update URL
    if (pushState) {
      history.pushState({ _mangoflow: true }, "", url);
    }

    // Scroll
    if (scroll) {
      scrollToTarget(url);
    }

    // Re-initialize reactive components on new content
    emit("navigate:end", url);

    // Re-scan for new links to prefetch
    rescan();

    log("Router", `navigation complete: ${url}`);
  } catch (err) {
    if ((err as Error).name === "AbortError") {
      log("Router", "navigation aborted");
      return;
    }
    // On any error, fall back to full page navigation
    log("Router", `navigation failed, falling back: ${err}`);
    location.href = url;
  }
}

// ── Popstate (back/forward) ──

function handlePopState(_e: PopStateEvent): void {
  const url = location.href;
  log("Router", `popstate: ${url}`);

  navigateTo(url, { pushState: false, scroll: false }).then(() => {
    restoreScrollPosition();
  });
}

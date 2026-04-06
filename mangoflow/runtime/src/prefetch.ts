/**
 * Prefetching module — preload pages before the user navigates.
 *
 * Strategies:
 *   viewport: prefetch links visible in the viewport (IntersectionObserver)
 *   hover: prefetch on mouseover with a short delay
 *   none: no automatic prefetching
 */

import { config, log } from "./shared";

const prefetchCache: Map<string, string> = new Map();
const prefetchedUrls: Set<string> = new Set();
let observer: IntersectionObserver | null = null;

/**
 * Initialize the prefetch system based on the configured strategy.
 */
export function initPrefetch(): void {
  const strategy = config.prefetch;
  log("Prefetch", `strategy: ${strategy}`);

  if (strategy === "none") return;

  if (strategy === "viewport") {
    initViewportPrefetch();
  } else if (strategy === "hover") {
    initHoverPrefetch();
  }
}

/**
 * Get a cached prefetch result, or null if not prefetched.
 */
export function getCachedHTML(url: string): string | null {
  return prefetchCache.get(url) ?? null;
}

/**
 * Re-scan the DOM for new links after a navigation.
 */
export function rescan(): void {
  if (config.prefetch === "viewport" && observer) {
    observeNewLinks();
  }
}

// ── Viewport strategy ──

function initViewportPrefetch(): void {
  observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          const link = entry.target as HTMLAnchorElement;
          const url = link.href;
          // Small delay to avoid prefetching links that are just scrolled past
          setTimeout(() => {
            if (entry.isIntersecting) doPrefetch(url);
          }, 100);
          observer!.unobserve(link);
        }
      }
    },
    { rootMargin: "0px" }
  );

  observeNewLinks();
}

function observeNewLinks(): void {
  if (!observer) return;
  const links = document.querySelectorAll<HTMLAnchorElement>("a[href]");
  for (const link of links) {
    if (isInternalLink(link) && !prefetchedUrls.has(link.href)) {
      observer.observe(link);
    }
  }
}

// ── Hover strategy ──

function initHoverPrefetch(): void {
  document.addEventListener("mouseover", (e) => {
    const link = (e.target as Element).closest?.("a[href]") as HTMLAnchorElement | null;
    if (!link || !isInternalLink(link)) return;

    const url = link.href;
    if (prefetchedUrls.has(url)) return;

    // 65ms delay to avoid prefetching on accidental hovers
    const timer = setTimeout(() => doPrefetch(url), 65);
    link.addEventListener("mouseout", () => clearTimeout(timer), { once: true });
  });
}

// ── Core ──

async function doPrefetch(url: string): Promise<void> {
  if (prefetchedUrls.has(url)) return;
  prefetchedUrls.add(url);

  try {
    log("Prefetch", url);
    const response = await fetch(url, {
      headers: { "X-MangoFlow-SPA": "true" },
      credentials: "same-origin",
    });

    if (response.ok) {
      const html = await response.text();
      prefetchCache.set(url, html);
    }
  } catch {
    // Silently ignore prefetch failures
    prefetchedUrls.delete(url);
  }
}

function isInternalLink(link: HTMLAnchorElement): boolean {
  return (
    link.origin === location.origin &&
    !link.hasAttribute("download") &&
    !link.hasAttribute("target") &&
    !link.hasAttribute("data-mango-no-spa") &&
    !link.href.startsWith("mailto:") &&
    !link.href.startsWith("tel:")
  );
}

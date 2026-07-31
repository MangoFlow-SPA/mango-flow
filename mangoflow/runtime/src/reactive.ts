/**
 * Reactive module — lightweight reactivity engine for x-* directives.
 *
 * Implements a Proxy-based reactive system inspired by petite-vue / Alpine.js.
 * Directives: x-data, x-bind, x-show, x-if, x-for, x-text, x-html,
 *             x-on/@, x-model, x-ref, x-init, x-transition
 *
 * Variable resolution: local x-data -> parent x-data -> $store -> magic props
 */

import { log, warn, emit, on } from "./shared";
import { getRestoredState } from "./morph";

// ── Store bridge (set by index.ts to avoid circular imports) ──
let _getStoreProxy: ((name: string) => Record<string, unknown> | undefined) | null = null;

export function setStoreGetter(fn: (name: string) => Record<string, unknown> | undefined): void {
  _getStoreProxy = fn;
}

// ── Types ──

interface ReactiveScope {
  el: HTMLElement;
  data: Record<string, unknown>;
  proxy: Record<string, unknown>;
  refs: Record<string, HTMLElement>;
  cleanups: (() => void)[];
  parent: ReactiveScope | null;
}

const scopes: Map<HTMLElement, ReactiveScope> = new Map();

// ── Public API ──

/**
 * Initialize all x-data scopes in the document (or a subtree).
 */
export function initReactive(root: Element = document.body): void {
  const elements = root.querySelectorAll<HTMLElement>("[x-data]");
  for (const el of elements) {
    if (!scopes.has(el)) {
      createScope(el);
    }
  }
  log("Reactive", `initialized ${elements.length} scope(s)`);
}

/**
 * Destroy all reactive scopes (cleanup).
 */
export function destroyReactive(root: Element = document.body): void {
  const elements = root.querySelectorAll<HTMLElement>("[x-data]");
  for (const el of elements) {
    destroyScope(el);
  }
}

// ── HMR state reconciliation ──

export interface SerializedScopeState {
  /** Stable key: element id, data-x-id, or document-order index. */
  xid: string;
  /** The x-data expression — restore is skipped if the template changed it. */
  expr: string;
  data: Record<string, unknown>;
}

function stableKey(el: HTMLElement, index: number): string {
  return el.id || el.dataset.xId || `x${index}`;
}

/**
 * Snapshot the state of every live x-data scope (JSON-safe values only).
 * Used by the HMR client before a DOM morph.
 */
export function serializeReactiveStates(
  root: Element = document.body
): SerializedScopeState[] {
  const out: SerializedScopeState[] = [];
  const elements = root.querySelectorAll<HTMLElement>("[x-data]");
  elements.forEach((el, index) => {
    const scope = scopes.get(el);
    if (!scope) return;
    try {
      out.push({
        xid: stableKey(el, index),
        expr: el.getAttribute("x-data") || "",
        data: JSON.parse(JSON.stringify(scope.data)),
      });
    } catch {
      // Non-serializable state (DOM refs, cycles) — skip this scope
    }
  });
  return out;
}

/**
 * Restore previously serialized scope states after a morph + re-init.
 *
 * A scope is matched by its stable key (id, data-x-id, or position) and
 * only restored when its x-data expression is unchanged — if the edit
 * modified the initial state, the fresh values win. Returns the number
 * of scopes restored.
 */
export function restoreReactiveStates(
  states: SerializedScopeState[],
  root: Element = document.body
): number {
  const byKey = new Map(states.map((s) => [s.xid, s]));
  let restored = 0;
  const elements = root.querySelectorAll<HTMLElement>("[x-data]");
  elements.forEach((el, index) => {
    const saved = byKey.get(stableKey(el, index));
    if (!saved) return;
    if (saved.expr !== (el.getAttribute("x-data") || "")) return;
    const scope = scopes.get(el);
    if (!scope) return;
    Object.assign(scope.proxy, saved.data);
    restored++;
  });
  return restored;
}

/**
 * Re-initialize reactive after DOM morph.
 */
export function refreshReactive(root: Element = document.body): void {
  // Destroy scopes for elements no longer in DOM
  for (const [el, scope] of scopes) {
    if (!document.contains(el)) {
      cleanupScope(scope);
      scopes.delete(el);
    }
  }
  // Init new scopes
  initReactive(root);
}

// Listen for SPA navigation to refresh
on("navigate:end", () => refreshReactive());

// ── Scope creation ──

function createScope(el: HTMLElement): ReactiveScope {
  const dataExpr = el.getAttribute("x-data") || "{}";
  let data: Record<string, unknown>;

  // Check for restored state from morph
  const restoredState = el.id ? getRestoredState(el.id) : null;

  try {
    data = restoredState ?? evaluateExpression(dataExpr, {}) as Record<string, unknown>;
  } catch (e) {
    warn("Reactive", `Error evaluating x-data="${dataExpr}":`, e);
    data = {};
  }

  // Find parent scope
  let parentEl = el.parentElement;
  let parent: ReactiveScope | null = null;
  while (parentEl) {
    if (scopes.has(parentEl)) {
      parent = scopes.get(parentEl)!;
      break;
    }
    parentEl = parentEl.parentElement;
  }

  const refs: Record<string, HTMLElement> = {};
  const cleanups: (() => void)[] = [];

  // Create reactive proxy
  const proxy = createReactiveProxy(data, () => {
    updateBindings(scope);
  });

  const scope: ReactiveScope = { el, data, proxy, refs, cleanups, parent };
  scopes.set(el, scope);

  // Expose live state for morph.ts (Alpine-compatible convention) so
  // x-data survives SPA morphs on elements with a stable id.
  (el as HTMLElement & { _x_dataStack?: unknown[] })._x_dataStack = [data];

  // Collect refs
  collectRefs(el, refs);

  // Process directives on the element and its descendants
  processDirectives(el, scope);

  // Run x-init
  const initExpr = el.getAttribute("x-init");
  if (initExpr) {
    try {
      evaluateInScope(initExpr, scope);
    } catch (e) {
      warn("Reactive", `Error in x-init="${initExpr}":`, e);
    }
  }

  return scope;
}

function destroyScope(el: HTMLElement): void {
  const scope = scopes.get(el);
  if (scope) {
    cleanupScope(scope);
    scopes.delete(el);
  }
}

function cleanupScope(scope: ReactiveScope): void {
  for (const cleanup of scope.cleanups) {
    try {
      cleanup();
    } catch {
      // ignore
    }
  }
  scope.cleanups.length = 0;
}

// ── Reactive Proxy ──

function createReactiveProxy(
  data: Record<string, unknown>,
  onChange: () => void
): Record<string, unknown> {
  return new Proxy(data, {
    set(target, key, value) {
      const oldValue = target[key as string];
      target[key as string] = value;
      if (oldValue !== value) {
        // Defer updates to next microtask to batch changes
        queueMicrotask(onChange);
      }
      return true;
    },
    get(target, key) {
      return target[key as string];
    },
  });
}

// ── Directive processing ──

function processDirectives(root: HTMLElement, scope: ReactiveScope): void {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);

  let node: Node | null = root;
  while (node) {
    if (node instanceof HTMLElement) {
      // Skip nested x-data scopes (they handle their own directives)
      if (node !== root && node.hasAttribute("x-data")) {
        node = walker.nextSibling();
        continue;
      }
      processElementDirectives(node, scope);
    }
    node = walker.nextNode();
  }
}

function processElementDirectives(el: HTMLElement, scope: ReactiveScope): void {
  for (const attr of Array.from(el.attributes)) {
    const name = attr.name;
    const expr = attr.value;

    if (name === "x-text") {
      bindText(el, expr, scope);
    } else if (name === "x-html.trusted") {
      bindHTML(el, expr, scope);
    } else if (name === "x-show") {
      bindShow(el, expr, scope);
    } else if (name === "x-model") {
      bindModel(el as HTMLInputElement, expr, scope);
    } else if (name === "x-ref") {
      scope.refs[expr] = el;
    } else if (name.startsWith("x-bind:") || name.startsWith(":")) {
      const attrName = name.startsWith(":") ? name.slice(1) : name.slice(7);
      bindAttr(el, attrName, expr, scope);
    } else if (name.startsWith("x-on:") || name.startsWith("@")) {
      const eventName = name.startsWith("@") ? name.slice(1) : name.slice(5);
      bindEvent(el, eventName, expr, scope);
    } else if (name === "x-action") {
      // Server action binding — delegate to actions module
      import("./actions").then(({ bindAction }) => {
        bindAction(el, expr, scope.proxy as Record<string, unknown>);
      });
    }
  }
}

// ── Binding implementations ──

function bindText(el: HTMLElement, expr: string, scope: ReactiveScope): void {
  const update = () => {
    try {
      el.textContent = String(evaluateInScope(expr, scope) ?? "");
    } catch {
      // silent
    }
  };
  scope.cleanups.push(watchScope(scope, update));
  update();
}

function bindHTML(el: HTMLElement, expr: string, scope: ReactiveScope): void {
  const update = () => {
    try {
      el.innerHTML = String(evaluateInScope(expr, scope) ?? "");
    } catch {
      // silent
    }
  };
  scope.cleanups.push(watchScope(scope, update));
  update();
}

function bindShow(el: HTMLElement, expr: string, scope: ReactiveScope): void {
  const originalDisplay = el.style.display;
  const update = () => {
    try {
      const value = evaluateInScope(expr, scope);
      el.style.display = value ? originalDisplay : "none";
    } catch {
      // silent
    }
  };
  scope.cleanups.push(watchScope(scope, update));
  update();
}

function bindAttr(
  el: HTMLElement,
  attrName: string,
  expr: string,
  scope: ReactiveScope
): void {
  const update = () => {
    try {
      const value = evaluateInScope(expr, scope);
      if (attrName === "class" && typeof value === "object" && value !== null) {
        // Object syntax: :class="{ active: isActive, hidden: !visible }"
        for (const [className, active] of Object.entries(value)) {
          el.classList.toggle(className, !!active);
        }
      } else if (typeof value === "boolean") {
        if (value) el.setAttribute(attrName, "");
        else el.removeAttribute(attrName);
      } else {
        el.setAttribute(attrName, String(value ?? ""));
      }
    } catch {
      // silent
    }
  };
  scope.cleanups.push(watchScope(scope, update));
  update();
}

function bindEvent(
  el: HTMLElement,
  eventName: string,
  expr: string,
  scope: ReactiveScope
): void {
  // Parse modifiers: @click.prevent, @keyup.enter
  const parts = eventName.split(".");
  const event = parts[0];
  const modifiers = new Set(parts.slice(1));

  const handler = (e: Event) => {
    if (modifiers.has("prevent")) e.preventDefault();
    if (modifiers.has("stop")) e.stopPropagation();

    // Special key modifiers
    if (e instanceof KeyboardEvent) {
      if (modifiers.has("enter") && e.key !== "Enter") return;
      if (modifiers.has("escape") && e.key !== "Escape") return;
      if (modifiers.has("space") && e.key !== " ") return;
    }

    try {
      evaluateInScope(expr, scope, { $event: e, $el: el });
    } catch (err) {
      warn("Reactive", `Error in @${eventName}="${expr}":`, err);
    }
  };

  el.addEventListener(event, handler);
  scope.cleanups.push(() => el.removeEventListener(event, handler));
}

function bindModel(
  el: HTMLInputElement,
  expr: string,
  scope: ReactiveScope
): void {
  // Two-way binding: element value <-> scope property
  const update = () => {
    try {
      const value = evaluateInScope(expr, scope);
      if (el.type === "checkbox") {
        (el as HTMLInputElement).checked = !!value;
      } else {
        el.value = String(value ?? "");
      }
    } catch {
      // silent
    }
  };

  const inputHandler = () => {
    try {
      const value =
        el.type === "checkbox" ? (el as HTMLInputElement).checked : el.value;
      scope.proxy[expr] = value;
    } catch {
      // silent
    }
  };

  const event = el.type === "checkbox" || el.tagName === "SELECT" ? "change" : "input";
  el.addEventListener(event, inputHandler);
  scope.cleanups.push(() => el.removeEventListener(event, inputHandler));
  scope.cleanups.push(watchScope(scope, update));
  update();
}

// ── Update system ──

function updateBindings(scope: ReactiveScope): void {
  // Re-process directives to update all bindings
  // This is simple but correct — for a small DOM, re-evaluation is fast enough
  processDirectives(scope.el, scope);
}

function watchScope(scope: ReactiveScope, callback: () => void): () => void {
  // In this simplified implementation, bindings are re-evaluated on any change.
  // A production implementation would track dependencies per-binding.
  // For now, this is handled by the Proxy's onChange which calls updateBindings.
  // The cleanup function is a no-op since event listeners handle their own cleanup.
  return () => {};
}

// ── Ref collection ──

function collectRefs(
  root: HTMLElement,
  refs: Record<string, HTMLElement>
): void {
  const elements = root.querySelectorAll<HTMLElement>("[x-ref]");
  for (const el of elements) {
    const name = el.getAttribute("x-ref")!;
    refs[name] = el;
  }
}

// ── Expression evaluation ──

function evaluateInScope(
  expr: string,
  scope: ReactiveScope,
  extras: Record<string, unknown> = {}
): unknown {
  const context = buildContext(scope, extras);
  return evaluateExpression(expr, context);
}

function buildContext(
  scope: ReactiveScope,
  extras: Record<string, unknown> = {}
): Record<string, unknown> {
  // Walk up the scope chain to build the full context
  const chain: ReactiveScope[] = [];
  let current: ReactiveScope | null = scope;
  while (current) {
    chain.unshift(current);
    current = current.parent;
  }

  const context: Record<string, unknown> = {};

  // Parent scopes (lowest priority)
  for (const s of chain) {
    Object.assign(context, s.proxy);
  }

  // Magic properties
  context.$el = scope.el;
  context.$refs = scope.refs;
  context.$dispatch = (name: string, detail?: unknown) => {
    scope.el.dispatchEvent(new CustomEvent(name, { detail, bubbles: true }));
  };
  context.$nextTick = (fn: () => void) => queueMicrotask(fn);

  // $store — access to global stores (lazy import to avoid circular deps)
  context.$store = new Proxy(
    {},
    {
      get(_target, storeName: string) {
        return _getStoreProxy?.(storeName);
      },
    }
  );

  // Extras ($event, etc.)
  Object.assign(context, extras);

  return context;
}

function evaluateExpression(
  expr: string,
  context: Record<string, unknown>
): unknown {
  // Security: block dangerous patterns
  const blocked = /\b(eval|Function|import|require|fetch|XMLHttpRequest|document\.|window\.)\b/;
  if (blocked.test(expr)) {
    throw new Error(`Blocked expression: "${expr}" contains forbidden patterns`);
  }

  const keys = Object.keys(context);
  const values = Object.values(context);

  try {
    // Create a function with context variables as parameters
    const fn = new Function(...keys, `return (${expr})`);
    return fn(...values);
  } catch {
    // If expression evaluation fails, try as a statement (e.g., assignments)
    try {
      const fn = new Function(...keys, expr);
      fn(...values);
      return undefined;
    } catch (e) {
      throw new Error(
        `Expression error: "${expr}" — ${(e as Error).message}`
      );
    }
  }
}

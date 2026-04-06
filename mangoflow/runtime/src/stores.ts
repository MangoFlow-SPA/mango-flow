/**
 * Store system — client-side state management.
 *
 * Receives store definitions (JSON from server), creates reactive store
 * instances with mutation methods and computed getters, handles persistence
 * to localStorage, and applies server-sent store_updates.
 */

import { log, warn, on } from "./shared";

// ── Types ──

interface StoreDefinition {
  name: string;
  state: Record<string, unknown>;
  mutations: MutationDef[];
  computeds: ComputedDef[];
  persist: boolean;
  version: number;
}

interface MutationDef {
  name: string;
  op: string;
  field: string;
  [key: string]: unknown;
}

interface ComputedDef {
  name: string;
  op: string;
  field: string;
  expression: string;
  [key: string]: unknown;
}

// ── Store Manager ──

class StoreManager {
  private stores: Map<string, ReactiveStore> = new Map();
  private definitions: Map<string, StoreDefinition> = new Map();

  register(def: StoreDefinition): void {
    this.definitions.set(def.name, def);
    const store = new ReactiveStore(def);
    this.stores.set(def.name, store);
    log("Store", `registered: ${def.name}`);
  }

  get(name: string): Record<string, unknown> | undefined {
    return this.stores.get(name)?.proxy;
  }

  applyUpdate(name: string, delta: Record<string, unknown>): void {
    const store = this.stores.get(name);
    if (!store) {
      warn("Store", `store '${name}' not found for update`);
      return;
    }

    if (delta._mutation) {
      const mut = delta._mutation as MutationDef;
      store.executeMutation(mut.op, mut.field, delta);
    } else {
      // Direct state update
      for (const [key, value] of Object.entries(delta)) {
        if (key.startsWith("_")) continue;
        store.state[key] = value;
      }
    }

    store.notifyChange();
    log("Store", `updated: ${name}`, delta);
  }

  getAll(): Record<string, Record<string, unknown>> {
    const result: Record<string, Record<string, unknown>> = {};
    for (const [name, store] of this.stores) {
      result[name] = { ...store.state };
    }
    return result;
  }
}

// ── Reactive Store ──

class ReactiveStore {
  state: Record<string, unknown>;
  proxy: Record<string, unknown>;
  private def: StoreDefinition;
  private defaults: Record<string, unknown>;
  private listeners: Set<() => void> = new Set();

  constructor(def: StoreDefinition) {
    this.def = def;
    this.defaults = { ...def.state };

    // Restore from localStorage if persisted
    this.state = this.loadPersistedState() ?? { ...def.state };

    // Create proxy with mutation methods and computed getters
    this.proxy = this.createProxy();
  }

  private createProxy(): Record<string, unknown> {
    const self = this;

    const handler: ProxyHandler<Record<string, unknown>> = {
      get(target, prop: string) {
        // Check mutation methods
        const mutation = self.def.mutations.find((m) => m.name === prop);
        if (mutation) {
          return (...args: unknown[]) => {
            self.executeMutation(mutation.op, mutation.field, mutation, args[0]);
            self.notifyChange();
          };
        }

        // Check computed properties
        const computed = self.def.computeds.find((c) => c.name === prop);
        if (computed) {
          return self.evaluateComputed(computed);
        }

        // State access
        return self.state[prop];
      },

      set(target, prop: string, value) {
        self.state[prop] = value;
        self.notifyChange();
        return true;
      },
    };

    return new Proxy({}, handler);
  }

  executeMutation(op: string, field: string, def: Record<string, unknown>, value?: unknown): void {
    switch (op) {
      case "set":
        this.state[field] = value;
        break;
      case "reset":
        this.state[field] = structuredClone(this.defaults[field]);
        break;
      case "toggle":
        this.state[field] = !this.state[field];
        break;
      case "increment":
        (this.state[field] as number) += ((def.by as number) ?? 1);
        break;
      case "decrement":
        (this.state[field] as number) -= ((def.by as number) ?? 1);
        break;
      case "append":
        (this.state[field] as unknown[]).push(value);
        break;
      case "prepend":
        (this.state[field] as unknown[]).unshift(value);
        break;
      case "filter_out": {
        const by = (def.by as string) ?? "id";
        const arr = this.state[field] as Record<string, unknown>[];
        this.state[field] = arr.filter((item) => item[by] !== value);
        break;
      }
      case "update_where": {
        const match = (def.match as string) ?? "id";
        const setField = (def.set as string) ?? "";
        const arr = this.state[field] as Record<string, unknown>[];
        const item = arr.find((i) => i[match] === value);
        if (item && setField) item[setField] = value;
        break;
      }
      case "sort": {
        const by = (def.by as string) ?? "";
        const desc = (def.desc as boolean) ?? false;
        const arr = this.state[field] as Record<string, unknown>[];
        arr.sort((a, b) => {
          const va = by ? (a[by] as string) : String(a);
          const vb = by ? (b[by] as string) : String(b);
          return desc ? vb.localeCompare(va) : va.localeCompare(vb);
        });
        break;
      }
      case "clear_all":
        for (const key of Object.keys(this.defaults)) {
          this.state[key] = structuredClone(this.defaults[key]);
        }
        break;
      case "merge":
        Object.assign(this.state[field] as Record<string, unknown>, value);
        break;
    }
  }

  private evaluateComputed(def: ComputedDef): unknown {
    const list = this.state[def.field] as unknown[];

    switch (def.op) {
      case "sum": {
        if (!Array.isArray(list)) return 0;
        if (def.expression) {
          return list.reduce((sum, item) => {
            return sum + evaluateDSL(def.expression, item as Record<string, unknown>);
          }, 0);
        }
        return list.reduce((s, v) => s + (v as number), 0);
      }
      case "count":
        return Array.isArray(list) ? list.length : 0;
      case "count_where":
        if (!Array.isArray(list)) return 0;
        return list.filter((item) =>
          evaluateDSLBool(def.expression, item as Record<string, unknown>)
        ).length;
      case "min":
        if (!Array.isArray(list) || list.length === 0) return 0;
        return Math.min(...list.map((i) => (i as Record<string, unknown>)[def.expression] as number));
      case "max":
        if (!Array.isArray(list) || list.length === 0) return 0;
        return Math.max(...list.map((i) => (i as Record<string, unknown>)[def.expression] as number));
      case "any":
        if (!Array.isArray(list)) return false;
        return list.some((i) => !!(i as Record<string, unknown>)[def.expression]);
      case "all":
        if (!Array.isArray(list)) return false;
        return list.every((i) => !!(i as Record<string, unknown>)[def.expression]);
      case "expr":
        return evaluateDSL(def.expression, this.state);
      case "format": {
        let result = def.expression;
        for (const [key, val] of Object.entries(this.state)) {
          result = result.replace(`{${key}}`, String(val ?? ""));
        }
        return result;
      }
    }
    return undefined;
  }

  notifyChange(): void {
    for (const listener of this.listeners) listener();
    if (this.def.persist) this.persistState();
  }

  onChange(fn: () => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  private persistState(): void {
    try {
      const data = JSON.stringify({
        _v: this.def.version,
        _store: this.def.name,
        state: this.state,
      });
      localStorage.setItem(`mango_store_${this.def.name}`, data);
    } catch {
      /* quota exceeded or private browsing */
    }
  }

  private loadPersistedState(): Record<string, unknown> | null {
    if (!this.def.persist) return null;
    try {
      const raw = localStorage.getItem(`mango_store_${this.def.name}`);
      if (!raw) return null;
      const data = JSON.parse(raw);
      if (data._v !== this.def.version) {
        localStorage.removeItem(`mango_store_${this.def.name}`);
        return null; // Schema changed — discard
      }
      return data.state;
    } catch {
      return null;
    }
  }
}

// ── Micro-DSL Evaluator ──

function evaluateDSL(expr: string, context: Record<string, unknown>): number {
  const jsExpr = translateDSL(expr);
  try {
    const keys = Object.keys(context);
    const values = Object.values(context);
    const fn = new Function(...keys, `return (${jsExpr})`);
    return fn(...values) as number;
  } catch {
    return 0;
  }
}

function evaluateDSLBool(expr: string, context: Record<string, unknown>): boolean {
  const jsExpr = translateDSL(expr);
  try {
    const keys = Object.keys(context);
    const values = Object.values(context);
    const fn = new Function(...keys, `return !!(${jsExpr})`);
    return fn(...values) as boolean;
  } catch {
    return false;
  }
}

function translateDSL(expr: string): string {
  let js = expr;
  // Python -> JS translations
  js = js.replace(/\bTrue\b/g, "true");
  js = js.replace(/\bFalse\b/g, "false");
  js = js.replace(/\bNone\b/g, "null");
  js = js.replace(/\band\b/g, "&&");
  js = js.replace(/\bor\b/g, "||");
  js = js.replace(/\bnot\b/g, "!");
  js = js.replace(/\b==\b/g, "===");
  js = js.replace(/\b!=\b/g, "!==");
  js = js.replace(/\blen\((\w+)\)/g, "$1.length");
  js = js.replace(/\babs\(([^)]+)\)/g, "Math.abs($1)");
  js = js.replace(/\bround\(([^)]+)\)/g, "Math.round($1)");
  return js;
}

// ── Global Instance ──

export const storeManager = new StoreManager();

/**
 * Initialize stores from the page's embedded JSON definitions.
 */
export function initStores(): void {
  // Load definitions from <script data-mango-store-defs>
  const defsEl = document.querySelector<HTMLScriptElement>(
    "script[data-mango-store-defs]"
  );
  if (defsEl) {
    try {
      const defs = JSON.parse(defsEl.textContent || "{}");
      for (const [_name, def] of Object.entries(defs)) {
        storeManager.register(def as StoreDefinition);
      }
    } catch (e) {
      warn("Store", "failed to parse store definitions:", e);
    }
  }

  // Load initial state from <script data-mango-stores>
  const stateEl = document.querySelector<HTMLScriptElement>(
    "script[data-mango-stores]"
  );
  if (stateEl) {
    try {
      const states = JSON.parse(stateEl.textContent || "{}");
      for (const [name, state] of Object.entries(states)) {
        storeManager.applyUpdate(name, state as Record<string, unknown>);
      }
    } catch {
      // ignore
    }
  }

  log("Store", `initialized ${Object.keys(storeManager.getAll()).length} store(s)`);
}

/**
 * Get a store's reactive proxy by name. Used by $store in templates.
 */
export function getStore(name: string): Record<string, unknown> | undefined {
  return storeManager.get(name);
}

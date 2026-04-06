/**
 * Shared utilities, event bus, and constants for the MangoFlow runtime.
 */

// ── Configuration ──

export interface MangoFlowConfig {
  prefetch: "viewport" | "hover" | "none";
  debug: boolean;
  spaEnabled: boolean;
}

export const config: MangoFlowConfig = {
  prefetch: "viewport",
  debug: false,
  spaEnabled: true,
};

export function configure(overrides: Partial<MangoFlowConfig>): void {
  Object.assign(config, overrides);
}

// ── Event Bus ──

type EventHandler = (...args: unknown[]) => void;
const listeners: Map<string, Set<EventHandler>> = new Map();

export function on(event: string, handler: EventHandler): void {
  if (!listeners.has(event)) listeners.set(event, new Set());
  listeners.get(event)!.add(handler);
}

export function off(event: string, handler: EventHandler): void {
  listeners.get(event)?.delete(handler);
}

export function emit(event: string, ...args: unknown[]): void {
  listeners.get(event)?.forEach((handler) => {
    try {
      handler(...args);
    } catch (e) {
      console.error(`[MangoFlow] Error in event handler for '${event}':`, e);
    }
  });
}

// ── DOM Utilities ──

export function qs<T extends Element = Element>(
  selector: string,
  parent: ParentNode = document
): T | null {
  return parent.querySelector<T>(selector);
}

export function qsa<T extends Element = Element>(
  selector: string,
  parent: ParentNode = document
): T[] {
  return Array.from(parent.querySelectorAll<T>(selector));
}

// ── Logging ──

export function log(category: string, ...args: unknown[]): void {
  if (config.debug) {
    console.log(`[MangoFlow:${category}]`, ...args);
  }
}

export function warn(category: string, ...args: unknown[]): void {
  console.warn(`[MangoFlow:${category}]`, ...args);
}

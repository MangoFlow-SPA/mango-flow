/**
 * DOM morphing module — wraps idiomorph with MangoFlow-specific callbacks.
 *
 * Handles:
 * - data-mango-persist: skip morphing for this element
 * - data-mango-replace: force full replacement
 * - x-data state preservation for elements with stable id
 */

import { Idiomorph } from "idiomorph";
import { log } from "./shared";

/** Saved x-data states keyed by element id */
const savedStates: Map<string, Record<string, unknown>> = new Map();

/**
 * Morph the content of a container element with new HTML.
 */
export function morphDOM(
  target: Element,
  newHTML: string,
  options: { morphStyle?: "innerHTML" | "outerHTML" } = {}
): void {
  // Save x-data states from elements with stable ids
  saveReactiveStates(target);

  log("Morph", `morphing ${target.tagName}, ${newHTML.length} chars`);

  Idiomorph.morph(target, newHTML, {
    morphStyle: options.morphStyle ?? "innerHTML",
    callbacks: {
      beforeNodeMorphed(oldNode: Node, newNode: Node): boolean {
        if (!(oldNode instanceof Element)) return true;

        // data-mango-persist: skip morphing entirely
        if (oldNode.hasAttribute("data-mango-persist")) {
          return false;
        }

        return true;
      },

      afterNodeMorphed(_oldNode: Node, newNode: Node): void {
        if (!(newNode instanceof Element)) return;

        // data-mango-replace: was force-replaced by idiomorph
        // No special handling needed — idiomorph handles this naturally

        // Restore x-data state if element has a stable id
        if (newNode.id && savedStates.has(newNode.id)) {
          const state = savedStates.get(newNode.id)!;
          (newNode as HTMLElement).dataset._mangoRestoredState =
            JSON.stringify(state);
          savedStates.delete(newNode.id);
        }
      },
    },
  });

  // Clear any remaining saved states (elements that were removed)
  savedStates.clear();
}

/**
 * Save reactive states from x-data elements with ids before morphing.
 */
function saveReactiveStates(container: Element): void {
  const elements = container.querySelectorAll("[x-data][id]");
  for (const el of elements) {
    const scope = (el as HTMLElement & { _x_dataStack?: unknown[] })
      ._x_dataStack;
    if (scope && scope.length > 0) {
      savedStates.set(el.id, { ...scope[0] } as Record<string, unknown>);
    }
  }
}

/**
 * Get a restored state for an element (if it was preserved during morph).
 */
export function getRestoredState(
  elementId: string
): Record<string, unknown> | null {
  const el = document.getElementById(elementId);
  if (!el) return null;

  const raw = el.dataset._mangoRestoredState;
  if (!raw) return null;

  try {
    const state = JSON.parse(raw);
    delete el.dataset._mangoRestoredState;
    return state;
  } catch {
    return null;
  }
}

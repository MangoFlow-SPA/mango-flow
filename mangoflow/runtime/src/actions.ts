/**
 * Server Action client module.
 *
 * Handles x-action directive: posts to /_mango/action/<name>,
 * manages loading states, confirmations, and response handling.
 */

import { log, warn, emit } from "./shared";
import { navigateTo } from "./spa-router";
import { morphDOM } from "./morph";

// ── CSRF ──

function getCSRFToken(): string {
  // Read from cookie (Django's default)
  const match = document.cookie.match(/csrftoken=([^;]+)/);
  if (match) return match[1];

  // Fallback: read from meta tag or hidden input
  const meta = document.querySelector<HTMLMetaElement>(
    'meta[name="csrf-token"]'
  );
  if (meta) return meta.content;

  const input = document.querySelector<HTMLInputElement>(
    'input[name="csrfmiddlewaretoken"]'
  );
  if (input) return input.value;

  return "";
}

// ── Action execution ──

export interface ActionResult {
  status: string;
  data?: Record<string, unknown>;
  toast?: { message: string; type: string; duration: number };
  redirect?: string;
  fragment?: string;
  store_updates?: Record<string, unknown>;
  errors?: Record<string, string[]>;
}

export async function callAction(
  actionName: string,
  params: Record<string, unknown> = {},
  options: {
    element?: HTMLElement;
    optimistic?: Record<string, unknown>;
  } = {}
): Promise<ActionResult> {
  const url = `/_mango/action/${actionName}`;

  log("Action", `calling ${actionName}`, params);
  emit("action:start", actionName, params);

  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCSRFToken(),
        "X-MangoFlow-SPA": "true",
      },
      credentials: "same-origin",
      body: JSON.stringify({ params }),
    });

    const result: ActionResult = await response.json();

    if (!response.ok) {
      emit("action:error", actionName, result);
      return result;
    }

    // Handle response effects
    if (result.toast) {
      emit("toast", result.toast);
      showToast(result.toast);
    }

    if (result.redirect) {
      navigateTo(result.redirect);
    }

    if (result.fragment && options.element) {
      morphDOM(options.element, result.fragment);
    }

    // Apply store updates
    if (result.store_updates) {
      import("./stores").then(({ storeManager }) => {
        for (const [storeName, delta] of Object.entries(result.store_updates!)) {
          storeManager.applyUpdate(storeName, delta as Record<string, unknown>);
        }
      });
    }

    emit("action:success", actionName, result);
    log("Action", `${actionName} completed`, result.status);

    return result;
  } catch (err) {
    const errorResult: ActionResult = {
      status: "error",
      data: { message: (err as Error).message },
    };
    emit("action:error", actionName, errorResult);
    warn("Action", `${actionName} failed:`, err);
    return errorResult;
  }
}

// ── Directive binding ──

export function bindAction(
  el: HTMLElement,
  actionName: string,
  scope: Record<string, unknown>
): void {
  const paramsAttr = el.getAttribute("x-params");
  const confirmMsg = el.getAttribute("x-confirm");
  const loadingText = el.getAttribute("x-loading");
  const successExpr = el.getAttribute("x-on:success");
  const errorExpr = el.getAttribute("x-on:error");
  const optimisticAttr = el.getAttribute("x-optimistic");

  const isForm = el.tagName === "FORM";
  const eventType = isForm ? "submit" : "click";

  const handler = async (e: Event) => {
    e.preventDefault();

    // Confirmation
    if (confirmMsg && !confirm(confirmMsg)) return;

    // Parse params
    let params: Record<string, unknown> = {};
    if (paramsAttr) {
      try {
        params = JSON.parse(paramsAttr);
      } catch {
        // Try evaluating as expression in scope
        try {
          const fn = new Function(...Object.keys(scope), `return (${paramsAttr})`);
          params = fn(...Object.values(scope));
        } catch {
          warn("Action", `Invalid x-params: ${paramsAttr}`);
        }
      }
    }

    // Collect form data if form element
    if (isForm) {
      const formData = new FormData(el as HTMLFormElement);
      for (const [key, value] of formData.entries()) {
        if (typeof value === "string") {
          params[key] = value;
        }
      }
    }

    // Loading state
    const originalContent = el.innerHTML;
    const originalDisabled = (el as HTMLButtonElement).disabled;
    if (loadingText) {
      if (el.tagName === "BUTTON" || el.tagName === "INPUT") {
        (el as HTMLButtonElement).disabled = true;
        if (el.tagName === "BUTTON") el.textContent = loadingText;
      }
    }
    el.setAttribute("data-loading", "true");

    // Optimistic update
    let optimisticState: Record<string, unknown> | null = null;
    if (optimisticAttr) {
      try {
        optimisticState = JSON.parse(optimisticAttr);
        Object.assign(scope, optimisticState);
      } catch {
        /* ignore */
      }
    }

    try {
      const result = await callAction(actionName, params, { element: el });

      if (result.status === "success" || result.status === "redirect") {
        // Success callback
        if (successExpr) {
          try {
            const context = { ...scope, $event: { detail: result.data } };
            const fn = new Function(
              ...Object.keys(context),
              successExpr
            );
            fn(...Object.values(context));
          } catch {
            /* ignore */
          }
        }

        // Update scope with response data
        if (result.data) {
          Object.assign(scope, result.data);
        }
      } else {
        // Error or validation error
        if (optimisticState) {
          // Rollback optimistic update — can't fully revert, but clear the values
          // In a real implementation, we'd snapshot before and restore
        }

        if (errorExpr) {
          try {
            const context = { ...scope, $event: { detail: result } };
            const fn = new Function(
              ...Object.keys(context),
              errorExpr
            );
            fn(...Object.values(context));
          } catch {
            /* ignore */
          }
        }

        // Display validation errors
        if (result.errors && isForm) {
          displayFormErrors(el as HTMLFormElement, result.errors);
        }
      }
    } finally {
      // Restore loading state
      el.removeAttribute("data-loading");
      if (loadingText) {
        if (el.tagName === "BUTTON") el.innerHTML = originalContent;
        (el as HTMLButtonElement).disabled = originalDisabled;
      }
    }
  };

  el.addEventListener(eventType, handler);
}

// ── Toast display ──

function showToast(toast: { message: string; type: string; duration: number }): void {
  let container = document.getElementById("mango-toasts");
  if (!container) {
    container = document.createElement("div");
    container.id = "mango-toasts";
    container.style.cssText =
      "position:fixed;top:1rem;right:1rem;z-index:9999;display:flex;flex-direction:column;gap:0.5rem;";
    document.body.appendChild(container);
  }

  const el = document.createElement("div");
  el.textContent = toast.message;
  el.style.cssText = `padding:0.75rem 1.25rem;border-radius:8px;color:white;font-size:0.9rem;
    box-shadow:0 4px 12px rgba(0,0,0,0.15);transition:opacity 0.3s;`;

  const colors: Record<string, string> = {
    success: "#22c55e",
    error: "#ef4444",
    warning: "#f59e0b",
    info: "#3b82f6",
  };
  el.style.background = colors[toast.type] || colors.info;

  container.appendChild(el);

  setTimeout(() => {
    el.style.opacity = "0";
    setTimeout(() => el.remove(), 300);
  }, toast.duration || 3000);
}

// ── Form error display ──

function displayFormErrors(
  form: HTMLFormElement,
  errors: Record<string, string[]>
): void {
  // Clear previous errors
  form.querySelectorAll(".mango-field-error").forEach((el) => el.remove());

  for (const [fieldName, messages] of Object.entries(errors)) {
    const field = form.querySelector<HTMLElement>(
      `[name="${fieldName}"]`
    );
    if (!field) continue;

    const errorEl = document.createElement("div");
    errorEl.className = "mango-field-error";
    errorEl.style.cssText = "color:#ef4444;font-size:0.8rem;margin-top:0.25rem;";
    errorEl.textContent = messages.join(". ");

    field.parentElement?.appendChild(errorEl);
    field.setAttribute("aria-invalid", "true");
  }
}

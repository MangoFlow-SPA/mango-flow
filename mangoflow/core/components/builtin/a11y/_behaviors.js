/**
 * MangoFlow a11y component behaviors — modal, tabs, menu, combobox, toast.
 *
 * Served at /_mango/a11y.js. Dependency-free. Implements the WAI-ARIA
 * authoring practices: focus trap + Escape for dialogs, roving tabindex
 * for tabs, arrow navigation + type-ahead for menus, ARIA 1.2 combobox,
 * polite live-region toasts.
 */
(function () {
  "use strict";
  if (window.__mangoA11y) return;
  window.__mangoA11y = true;

  var FOCUSABLE =
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), ' +
    'textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  // Minimal functional styles (positioning only — visuals stay yours).
  var css =
    "[data-mango-modal][hidden]{display:none}" +
    "[data-mango-modal]{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center}" +
    ".mango-modal-backdrop{position:absolute;inset:0;background:rgba(0,0,0,.5)}" +
    ".mango-modal-panel{position:relative;background:#fff;color:#111;border-radius:8px;padding:1.25rem;max-width:32rem;width:calc(100% - 2rem);max-height:85vh;overflow:auto}" +
    ".mango-modal-header{display:flex;align-items:center;justify-content:space-between;gap:1rem}" +
    ".mango-modal-close{background:none;border:0;font-size:1.5rem;cursor:pointer;line-height:1}" +
    ".mango-menu{position:relative;display:inline-block}" +
    ".mango-menu-list{position:absolute;min-width:10rem;background:#fff;color:#111;border:1px solid #ddd;border-radius:6px;padding:.25rem;z-index:100}" +
    ".mango-menu-list [role=menuitem]{display:block;width:100%;text-align:left;padding:.4rem .6rem;background:none;border:0;cursor:pointer;text-decoration:none;color:inherit}" +
    ".mango-menu-list [role=menuitem]:focus{outline:2px solid #4a90d9;outline-offset:-2px}" +
    ".mango-combobox{position:relative}" +
    ".mango-combobox-list{position:absolute;left:0;right:0;margin:0;padding:.25rem;list-style:none;background:#fff;color:#111;border:1px solid #ddd;border-radius:6px;max-height:14rem;overflow:auto;z-index:100}" +
    ".mango-combobox-list [role=option]{padding:.4rem .6rem;cursor:pointer}" +
    ".mango-combobox-list [role=option][aria-selected=true]{background:#e8f0fe}" +
    ".mango-toasts{position:fixed;display:flex;flex-direction:column;gap:.5rem;z-index:1100;pointer-events:none}" +
    ".mango-toasts--bottom-right{bottom:1rem;right:1rem}" +
    ".mango-toasts--bottom-left{bottom:1rem;left:1rem}" +
    ".mango-toasts--top-right{top:1rem;right:1rem}" +
    ".mango-toasts--top-left{top:1rem;left:1rem}" +
    ".mango-toast{pointer-events:auto;display:flex;align-items:center;gap:.75rem;background:#222;color:#fff;padding:.6rem .9rem;border-radius:6px;box-shadow:0 4px 12px rgba(0,0,0,.25)}" +
    ".mango-toast--success{background:#1e7e34}.mango-toast--error{background:#b02a37}.mango-toast--warning{background:#996500}" +
    ".mango-toast button{background:none;border:0;color:inherit;cursor:pointer;font-size:1.1rem;line-height:1}";
  var style = document.createElement("style");
  style.setAttribute("data-mango-a11y", "");
  style.textContent = css;
  document.head.appendChild(style);

  function focusables(root) {
    return Array.prototype.filter.call(root.querySelectorAll(FOCUSABLE), function (el) {
      return el.offsetParent !== null || el === document.activeElement;
    });
  }

  // ── Modal (dialog pattern) ──

  var openModal = null;
  var lastTrigger = null;

  function modalOpen(modal, trigger) {
    if (openModal) modalClose(openModal);
    openModal = modal;
    lastTrigger = trigger || document.activeElement;
    modal.removeAttribute("hidden");
    var panel = modal.querySelector("[role=dialog]");
    var first = focusables(panel)[0];
    (first || panel).focus();
    document.addEventListener("keydown", modalKeydown, true);
  }

  function modalClose(modal) {
    modal.setAttribute("hidden", "");
    document.removeEventListener("keydown", modalKeydown, true);
    openModal = null;
    if (lastTrigger && document.contains(lastTrigger)) lastTrigger.focus();
    lastTrigger = null;
  }

  function modalKeydown(e) {
    if (!openModal) return;
    if (e.key === "Escape") {
      e.preventDefault();
      modalClose(openModal);
      return;
    }
    if (e.key === "Tab") {
      var panel = openModal.querySelector("[role=dialog]");
      var els = focusables(panel);
      if (!els.length) {
        e.preventDefault();
        panel.focus();
        return;
      }
      var first = els[0];
      var last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  }

  document.addEventListener("click", function (e) {
    var opener = e.target.closest && e.target.closest("[data-modal-open]");
    if (opener) {
      var target = document.getElementById(opener.getAttribute("data-modal-open"));
      if (target && target.hasAttribute("data-mango-modal")) {
        e.preventDefault();
        modalOpen(target, opener);
      }
      return;
    }
    var closer = e.target.closest && e.target.closest("[data-modal-close]");
    if (closer && openModal && openModal.contains(closer)) {
      e.preventDefault();
      modalClose(openModal);
    }
  });

  // ── Tabs (tabs pattern, roving tabindex) ──

  function initTabs(root) {
    var containers = (root || document).querySelectorAll(
      "[data-mango-tabs]:not([data-a11y-ready])"
    );
    containers.forEach(function (container) {
      container.setAttribute("data-a11y-ready", "1");
      var panels = Array.prototype.slice.call(
        container.querySelectorAll(":scope > [data-tab-label]")
      );
      if (!panels.length) return;

      var list = document.createElement("div");
      list.setAttribute("role", "tablist");
      list.setAttribute("aria-label", container.getAttribute("data-tabs-label") || "Tabs");

      var tabs = panels.map(function (panel, i) {
        var id = container.id + "-tab-" + i;
        var panelId = container.id + "-panel-" + i;
        panel.id = panel.id || panelId;
        panel.setAttribute("role", "tabpanel");
        panel.setAttribute("aria-labelledby", id);
        panel.setAttribute("tabindex", "0");

        var tab = document.createElement("button");
        tab.type = "button";
        tab.id = id;
        tab.setAttribute("role", "tab");
        tab.setAttribute("aria-controls", panel.id);
        tab.textContent = panel.getAttribute("data-tab-label");
        list.appendChild(tab);
        return tab;
      });

      function select(index, focus) {
        tabs.forEach(function (tab, i) {
          var active = i === index;
          tab.setAttribute("aria-selected", active ? "true" : "false");
          tab.setAttribute("tabindex", active ? "0" : "-1");
          panels[i].hidden = !active;
        });
        if (focus) tabs[index].focus();
      }

      list.addEventListener("keydown", function (e) {
        var current = tabs.indexOf(document.activeElement);
        if (current === -1) return;
        var next = null;
        if (e.key === "ArrowRight") next = (current + 1) % tabs.length;
        else if (e.key === "ArrowLeft") next = (current - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") next = 0;
        else if (e.key === "End") next = tabs.length - 1;
        if (next !== null) {
          e.preventDefault();
          select(next, true);
        }
      });
      tabs.forEach(function (tab, i) {
        tab.addEventListener("click", function () {
          select(i, true);
        });
      });

      container.insertBefore(list, panels[0]);
      select(0, false);
    });
  }

  // ── Menu (menu-button pattern) ──

  function initMenus(root) {
    var menus = (root || document).querySelectorAll(
      "[data-mango-menu]:not([data-a11y-ready])"
    );
    menus.forEach(function (menu) {
      menu.setAttribute("data-a11y-ready", "1");
      var trigger = menu.querySelector("[data-menu-trigger]");
      var list = menu.querySelector("[role=menu]");
      if (!trigger || !list) return;

      var items = Array.prototype.slice.call(list.querySelectorAll("button, a"));
      items.forEach(function (item) {
        item.setAttribute("role", "menuitem");
        item.setAttribute("tabindex", "-1");
      });

      function setOpen(open, focusIndex) {
        list.hidden = !open;
        trigger.setAttribute("aria-expanded", open ? "true" : "false");
        if (open && items.length && focusIndex !== undefined) {
          items[focusIndex].focus();
        }
      }

      trigger.addEventListener("click", function () {
        setOpen(list.hidden, 0);
      });
      trigger.addEventListener("keydown", function (e) {
        if (e.key === "ArrowDown" || e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          setOpen(true, 0);
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          setOpen(true, items.length - 1);
        }
      });

      list.addEventListener("keydown", function (e) {
        var current = items.indexOf(document.activeElement);
        if (e.key === "Escape") {
          e.preventDefault();
          setOpen(false);
          trigger.focus();
        } else if (e.key === "ArrowDown") {
          e.preventDefault();
          items[(current + 1) % items.length].focus();
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          items[(current - 1 + items.length) % items.length].focus();
        } else if (e.key === "Home") {
          e.preventDefault();
          items[0].focus();
        } else if (e.key === "End") {
          e.preventDefault();
          items[items.length - 1].focus();
        } else if (e.key.length === 1 && /\S/.test(e.key)) {
          // Type-ahead: jump to the next item starting with the typed char
          var ch = e.key.toLowerCase();
          for (var i = 1; i <= items.length; i++) {
            var candidate = items[(current + i) % items.length];
            if ((candidate.textContent || "").trim().toLowerCase().indexOf(ch) === 0) {
              candidate.focus();
              break;
            }
          }
        }
      });

      document.addEventListener("click", function (e) {
        if (!list.hidden && !menu.contains(e.target)) setOpen(false);
      });
    });
  }

  // ── Combobox (ARIA 1.2 combobox + listbox) ──

  function initComboboxes(root) {
    var boxes = (root || document).querySelectorAll(
      "[data-mango-combobox]:not([data-a11y-ready])"
    );
    boxes.forEach(function (box) {
      box.setAttribute("data-a11y-ready", "1");
      var input = box.querySelector("[role=combobox]");
      var listbox = box.querySelector("[role=listbox]");
      if (!input || !listbox) return;

      var options = Array.prototype.slice.call(listbox.querySelectorAll("[role=option]"));
      options.forEach(function (opt, i) {
        opt.id = opt.id || box.id + "-option-" + i;
      });
      var active = -1;

      function visibleOptions() {
        return options.filter(function (o) {
          return !o.hidden;
        });
      }

      function setExpanded(open) {
        listbox.hidden = !open;
        input.setAttribute("aria-expanded", open ? "true" : "false");
        if (!open) setActive(-1);
      }

      function setActive(index) {
        var visible = visibleOptions();
        options.forEach(function (o) {
          o.setAttribute("aria-selected", "false");
        });
        active = index;
        if (index >= 0 && visible[index]) {
          visible[index].setAttribute("aria-selected", "true");
          input.setAttribute("aria-activedescendant", visible[index].id);
          visible[index].scrollIntoView({ block: "nearest" });
        } else {
          input.removeAttribute("aria-activedescendant");
        }
      }

      function selectOption(opt) {
        input.value = opt.getAttribute("data-value") || opt.textContent.trim();
        setExpanded(false);
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }

      input.addEventListener("input", function () {
        var q = input.value.toLowerCase();
        options.forEach(function (o) {
          o.hidden = q && (o.textContent || "").toLowerCase().indexOf(q) === -1;
        });
        setExpanded(true);
        setActive(-1);
      });

      input.addEventListener("keydown", function (e) {
        var visible = visibleOptions();
        if (e.key === "ArrowDown") {
          e.preventDefault();
          if (listbox.hidden) setExpanded(true);
          setActive(Math.min(active + 1, visible.length - 1));
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          setActive(Math.max(active - 1, 0));
        } else if (e.key === "Home" && !listbox.hidden) {
          e.preventDefault();
          setActive(0);
        } else if (e.key === "End" && !listbox.hidden) {
          e.preventDefault();
          setActive(visible.length - 1);
        } else if (e.key === "Enter") {
          if (!listbox.hidden && active >= 0 && visible[active]) {
            e.preventDefault();
            selectOption(visible[active]);
          }
        } else if (e.key === "Escape") {
          setExpanded(false);
        }
      });

      input.addEventListener("focus", function () {
        setExpanded(true);
      });
      listbox.addEventListener("mousedown", function (e) {
        var opt = e.target.closest && e.target.closest("[role=option]");
        if (opt) {
          e.preventDefault();
          selectOption(opt);
        }
      });
      document.addEventListener("click", function (e) {
        if (!box.contains(e.target)) setExpanded(false);
      });
    });
  }

  // ── Toast (live region) ──

  function toast(message, opts) {
    opts = opts || {};
    var region = document.querySelector("[data-mango-toasts]");
    if (!region) {
      console.warn("[MangoFlow] no {% component 'a11y/toast' %} region on this page");
      return;
    }
    var el = document.createElement("div");
    el.className = "mango-toast" + (opts.type ? " mango-toast--" + opts.type : "");
    var text = document.createElement("span");
    text.textContent = message;
    var close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Dismiss");
    close.innerHTML = "&times;";
    close.addEventListener("click", function () {
      el.remove();
    });
    el.appendChild(text);
    el.appendChild(close);
    region.appendChild(el);

    var duration = opts.duration !== undefined
      ? opts.duration
      : parseInt(region.getAttribute("data-duration") || "4000", 10);
    if (duration > 0) {
      setTimeout(function () {
        el.remove();
      }, duration);
    }
    return el;
  }

  document.addEventListener("mango:toast", function (e) {
    var detail = e.detail || {};
    toast(detail.message || String(detail), detail);
  });

  window.MangoFlow = window.MangoFlow || {};
  window.MangoFlow.toast = toast;

  // ── Init + SPA re-init ──

  function initAll() {
    initTabs(document);
    initMenus(document);
    initComboboxes(document);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }

  var observer = new MutationObserver(function (mutations) {
    for (var i = 0; i < mutations.length; i++) {
      if (mutations[i].addedNodes.length) {
        initAll();
        return;
      }
    }
  });
  observer.observe(document.body || document.documentElement, {
    childList: true,
    subtree: true,
  });
})();

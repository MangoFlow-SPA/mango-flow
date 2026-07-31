/**
 * MangoFlow dataviz client — charts, datatables, CSV export.
 *
 * Dependency-free. Chart.js is dynamically imported ONLY when a
 * [data-mango-chart] element is present on the page, so pages without
 * charts never download it. Re-initializes automatically after SPA
 * navigation via a MutationObserver.
 */
(function () {
  "use strict";
  if (window.__mangoDataviz) return;
  window.__mangoDataviz = true;

  var scriptEl = document.querySelector("script[data-mango-dataviz]");
  var CHARTJS_URL =
    window.MANGO_CHARTJS_URL ||
    (scriptEl && scriptEl.getAttribute("data-chartjs-url")) ||
    "https://cdn.jsdelivr.net/npm/chart.js@4/auto/+esm";

  function parseConfig(el, attr) {
    try {
      return JSON.parse(el.getAttribute(attr) || "{}");
    } catch (e) {
      return null;
    }
  }

  // ── Charts (lazy Chart.js) ──

  var chartModulePromise = null;

  function loadChartJs() {
    if (!chartModulePromise) {
      chartModulePromise = import(/* @vite-ignore */ CHARTJS_URL).then(function (mod) {
        return mod.Chart || mod.default || window.Chart;
      });
    }
    return chartModulePromise;
  }

  function initCharts(root) {
    var els = (root || document).querySelectorAll(
      "canvas[data-mango-chart]:not([data-mango-chart-ready])"
    );
    if (!els.length) return; // no chart on this page -> Chart.js never loaded

    loadChartJs()
      .then(function (Chart) {
        if (!Chart) return;
        els.forEach(function (el) {
          if (el.hasAttribute("data-mango-chart-ready")) return;
          var cfg = parseConfig(el, "data-mango-chart");
          if (!cfg) return;
          el.setAttribute("data-mango-chart-ready", "1");
          new Chart(el, cfg);
        });
      })
      .catch(function (err) {
        console.warn("[MangoFlow] Chart.js could not be loaded:", err);
      });
  }

  // ── Datatables: client-side pagination + search ──

  function initTables(root) {
    var tables = (root || document).querySelectorAll(
      "table[data-mango-table]:not([data-mango-table-ready])"
    );
    tables.forEach(function (table) {
      var cfg = parseConfig(table, "data-mango-table");
      if (!cfg) return;
      table.setAttribute("data-mango-table-ready", "1");

      var tbody = table.tBodies[0];
      if (!tbody) return;
      var allRows = Array.prototype.slice
        .call(tbody.rows)
        .filter(function (r) {
          return !r.hasAttribute("data-mango-empty");
        });
      var perPage = cfg.perPage > 0 ? cfg.perPage : allRows.length || 1;
      var state = { page: 1, query: "" };

      function matchingRows() {
        if (!state.query) return allRows;
        var q = state.query.toLowerCase();
        return allRows.filter(function (r) {
          return (r.textContent || "").toLowerCase().indexOf(q) !== -1;
        });
      }

      var pager = null;
      function render() {
        var rows = matchingRows();
        var pages = Math.max(1, Math.ceil(rows.length / perPage));
        if (state.page > pages) state.page = pages;
        var start = (state.page - 1) * perPage;
        var visible = rows.slice(start, start + perPage);

        allRows.forEach(function (r) {
          r.style.display = visible.indexOf(r) !== -1 ? "" : "none";
        });

        if (pager) {
          pager.querySelector("[data-info]").textContent =
            state.page + " / " + pages + " (" + rows.length + ")";
          pager.querySelector("[data-prev]").disabled = state.page <= 1;
          pager.querySelector("[data-next]").disabled = state.page >= pages;
          pager.style.display = rows.length > perPage ? "" : "none";
        }
      }

      // Search input
      if (cfg.search) {
        var input = document.createElement("input");
        input.type = "search";
        input.placeholder = "Search…";
        input.className = "mango-datatable-search";
        input.addEventListener("input", function () {
          state.query = input.value;
          state.page = 1;
          render();
        });
        table.parentNode.insertBefore(input, table);
      }

      // Pager controls
      if (allRows.length > perPage) {
        pager = document.createElement("div");
        pager.className = "mango-datatable-pager";
        pager.innerHTML =
          '<button type="button" data-prev>‹</button>' +
          ' <span data-info></span> ' +
          '<button type="button" data-next>›</button>';
        pager.querySelector("[data-prev]").addEventListener("click", function () {
          state.page--;
          render();
        });
        pager.querySelector("[data-next]").addEventListener("click", function () {
          state.page++;
          render();
        });
        table.parentNode.insertBefore(pager, table.nextSibling);
      }

      render();
    });
  }

  // ── CSV export ──

  function csvEscape(value) {
    var s = String(value == null ? "" : value);
    if (/[",\r\n;]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function tableToCsv(table) {
    var lines = [];
    Array.prototype.forEach.call(table.rows, function (row) {
      if (row.hasAttribute("data-mango-empty")) return;
      var cells = Array.prototype.map.call(row.cells, function (cell) {
        return csvEscape(cell.textContent.trim());
      });
      lines.push(cells.join(","));
    });
    return "﻿" + lines.join("\r\n");
  }

  function handleExport(btn) {
    var cfg = parseConfig(btn, "data-mango-export");
    if (!cfg || !cfg.target) return;
    var table = document.getElementById(cfg.target);
    if (!table) {
      console.warn("[MangoFlow] export target not found: #" + cfg.target);
      return;
    }
    var blob = new Blob([tableToCsv(table)], { type: "text/csv;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = cfg.filename || "export.csv";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1000);
  }

  document.addEventListener("click", function (event) {
    var btn = event.target && event.target.closest
      ? event.target.closest("[data-mango-export]")
      : null;
    if (btn) handleExport(btn);
  });

  // ── Init + SPA re-init ──

  function initAll() {
    initCharts(document);
    initTables(document);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }

  // Re-scan after SPA navigations / DOM morphs.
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

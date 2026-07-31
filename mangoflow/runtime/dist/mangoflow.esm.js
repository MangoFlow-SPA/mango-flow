var he = Object.defineProperty;
var pe = (e, t, n) => t in e ? he(e, t, { enumerable: !0, configurable: !0, writable: !0, value: n }) : e[t] = n;
var j = (e, t, n) => pe(e, typeof t != "symbol" ? t + "" : t, n);
const R = {
  prefetch: "viewport",
  debug: !1,
  spaEnabled: !0
};
function te(e) {
  Object.assign(R, e);
}
const W = /* @__PURE__ */ new Map();
function me(e, t) {
  W.has(e) || W.set(e, /* @__PURE__ */ new Set()), W.get(e).add(t);
}
function C(e, ...t) {
  var n;
  (n = W.get(e)) == null || n.forEach((r) => {
    try {
      r(...t);
    } catch (o) {
      console.error(`[MangoFlow] Error in event handler for '${e}':`, o);
    }
  });
}
function T(e, ...t) {
  R.debug && console.log(`[MangoFlow:${e}]`, ...t);
}
function H(e, ...t) {
  console.warn(`[MangoFlow:${e}]`, ...t);
}
var ge = (function() {
  const e = () => {
  }, t = {
    morphStyle: "outerHTML",
    callbacks: {
      beforeNodeAdded: e,
      afterNodeAdded: e,
      beforeNodeMorphed: e,
      afterNodeMorphed: e,
      beforeNodeRemoved: e,
      afterNodeRemoved: e,
      beforeAttributeUpdated: e
    },
    head: {
      style: "merge",
      shouldPreserve: (b) => b.getAttribute("im-preserve") === "true",
      shouldReAppend: (b) => b.getAttribute("im-re-append") === "true",
      shouldRemove: e,
      afterHeadMorphed: e
    },
    restoreFocus: !0
  };
  function n(b, k, y = {}) {
    b = L(b);
    const S = O(k), v = x(b, S, y), p = o(v, () => w(
      v,
      b,
      S,
      /** @param {MorphContext} ctx */
      (c) => c.morphStyle === "innerHTML" ? (s(c, b, S), Array.from(b.childNodes)) : r(c, b, S)
    ));
    return v.pantry.remove(), p;
  }
  function r(b, k, y) {
    const S = O(k);
    return s(
      b,
      S,
      y,
      // these two optional params are the secret sauce
      k,
      // start point for iteration
      k.nextSibling
      // end point for iteration
    ), Array.from(S.childNodes);
  }
  function o(b, k) {
    var f;
    if (!b.config.restoreFocus) return k();
    let y = (
      /** @type {HTMLInputElement|HTMLTextAreaElement|null} */
      document.activeElement
    );
    if (!(y instanceof HTMLInputElement || y instanceof HTMLTextAreaElement))
      return k();
    const { id: S, selectionStart: v, selectionEnd: p } = y, c = k();
    return S && S !== ((f = document.activeElement) == null ? void 0 : f.getAttribute("id")) && (y = b.target.querySelector(`[id="${S}"]`), y == null || y.focus()), y && !y.selectionEnd && p && y.setSelectionRange(v, p), c;
  }
  const s = /* @__PURE__ */ (function() {
    function b(i, a, u, l = null, m = null) {
      a instanceof HTMLTemplateElement && u instanceof HTMLTemplateElement && (a = a.content, u = u.content), l || (l = a.firstChild);
      for (const d of u.childNodes) {
        if (l && l != m) {
          const A = y(
            i,
            d,
            l,
            m
          );
          if (A) {
            A !== l && v(i, l, A), h(A, d, i), l = A.nextSibling;
            continue;
          }
        }
        if (d instanceof Element) {
          const A = (
            /** @type {String} */
            d.getAttribute("id")
          );
          if (i.persistentIds.has(A)) {
            const E = p(
              a,
              A,
              l,
              i
            );
            h(E, d, i), l = E.nextSibling;
            continue;
          }
        }
        const g = k(
          a,
          d,
          l,
          i
        );
        g && (l = g.nextSibling);
      }
      for (; l && l != m; ) {
        const d = l;
        l = l.nextSibling, S(i, d);
      }
    }
    function k(i, a, u, l) {
      if (l.callbacks.beforeNodeAdded(a) === !1) return null;
      if (l.idMap.has(a)) {
        const m = document.createElement(
          /** @type {Element} */
          a.tagName
        );
        return i.insertBefore(m, u), h(m, a, l), l.callbacks.afterNodeAdded(m), m;
      } else {
        const m = document.importNode(a, !0);
        return i.insertBefore(m, u), l.callbacks.afterNodeAdded(m), m;
      }
    }
    const y = /* @__PURE__ */ (function() {
      function i(l, m, d, g) {
        let A = null, E = m.nextSibling, F = 0, $ = d;
        for (; $ && $ != g; ) {
          if (u($, m)) {
            if (a(l, $, m))
              return $;
            A === null && (l.idMap.has($) || (A = $));
          }
          if (A === null && E && u($, E) && (F++, E = E.nextSibling, F >= 2 && (A = void 0)), l.activeElementAndParents.includes($)) break;
          $ = $.nextSibling;
        }
        return A || null;
      }
      function a(l, m, d) {
        let g = l.idMap.get(m), A = l.idMap.get(d);
        if (!A || !g) return !1;
        for (const E of g)
          if (A.has(E))
            return !0;
        return !1;
      }
      function u(l, m) {
        var A, E, F;
        const d = (
          /** @type {Element} */
          l
        ), g = (
          /** @type {Element} */
          m
        );
        return d.nodeType === g.nodeType && d.tagName === g.tagName && // If oldElt has an `id` with possible state and it doesn't match newElt.id then avoid morphing.
        // We'll still match an anonymous node with an IDed newElt, though, because if it got this far,
        // its not persistent, and new nodes can't have any hidden state.
        // We can't use .id because of form input shadowing, and we can't count on .getAttribute's presence because it could be a document-fragment
        (!((A = d.getAttribute) != null && A.call(d, "id")) || ((E = d.getAttribute) == null ? void 0 : E.call(d, "id")) === ((F = g.getAttribute) == null ? void 0 : F.call(g, "id")));
      }
      return i;
    })();
    function S(i, a) {
      var u;
      if (i.idMap.has(a))
        f(i.pantry, a, null);
      else {
        if (i.callbacks.beforeNodeRemoved(a) === !1) return;
        (u = a.parentNode) == null || u.removeChild(a), i.callbacks.afterNodeRemoved(a);
      }
    }
    function v(i, a, u) {
      let l = a;
      for (; l && l !== u; ) {
        let m = (
          /** @type {Node} */
          l
        );
        l = l.nextSibling, S(i, m);
      }
      return l;
    }
    function p(i, a, u, l) {
      var d, g;
      const m = (
        /** @type {Element} - will always be found */
        // ctx.target.id unsafe because of form input shadowing
        // ctx.target could be a document fragment which doesn't have `getAttribute`
        ((g = (d = l.target).getAttribute) == null ? void 0 : g.call(d, "id")) === a && l.target || l.target.querySelector(`[id="${a}"]`) || l.pantry.querySelector(`[id="${a}"]`)
      );
      return c(m, l), f(i, m, u), m;
    }
    function c(i, a) {
      const u = (
        /** @type {String} */
        i.getAttribute("id")
      );
      for (; i = i.parentNode; ) {
        let l = a.idMap.get(i);
        l && (l.delete(u), l.size || a.idMap.delete(i));
      }
    }
    function f(i, a, u) {
      if (i.moveBefore)
        try {
          i.moveBefore(a, u);
        } catch {
          i.insertBefore(a, u);
        }
      else
        i.insertBefore(a, u);
    }
    return b;
  })(), h = /* @__PURE__ */ (function() {
    function b(c, f, i) {
      return i.ignoreActive && c === document.activeElement ? null : (i.callbacks.beforeNodeMorphed(c, f) === !1 || (c instanceof HTMLHeadElement && i.head.ignore || (c instanceof HTMLHeadElement && i.head.style !== "morph" ? M(
        c,
        /** @type {HTMLHeadElement} */
        f,
        i
      ) : (k(c, f, i), p(c, i) || s(i, c, f))), i.callbacks.afterNodeMorphed(c, f)), c);
    }
    function k(c, f, i) {
      let a = f.nodeType;
      if (a === 1) {
        const u = (
          /** @type {Element} */
          c
        ), l = (
          /** @type {Element} */
          f
        ), m = u.attributes, d = l.attributes;
        for (const g of d)
          v(g.name, u, "update", i) || u.getAttribute(g.name) !== g.value && u.setAttribute(g.name, g.value);
        for (let g = m.length - 1; 0 <= g; g--) {
          const A = m[g];
          if (A && !l.hasAttribute(A.name)) {
            if (v(A.name, u, "remove", i))
              continue;
            u.removeAttribute(A.name);
          }
        }
        p(u, i) || y(u, l, i);
      }
      (a === 8 || a === 3) && c.nodeValue !== f.nodeValue && (c.nodeValue = f.nodeValue);
    }
    function y(c, f, i) {
      if (c instanceof HTMLInputElement && f instanceof HTMLInputElement && f.type !== "file") {
        let a = f.value, u = c.value;
        S(c, f, "checked", i), S(c, f, "disabled", i), f.hasAttribute("value") ? u !== a && (v("value", c, "update", i) || (c.setAttribute("value", a), c.value = a)) : v("value", c, "remove", i) || (c.value = "", c.removeAttribute("value"));
      } else if (c instanceof HTMLOptionElement && f instanceof HTMLOptionElement)
        S(c, f, "selected", i);
      else if (c instanceof HTMLTextAreaElement && f instanceof HTMLTextAreaElement) {
        let a = f.value, u = c.value;
        if (v("value", c, "update", i))
          return;
        a !== u && (c.value = a), c.firstChild && c.firstChild.nodeValue !== a && (c.firstChild.nodeValue = a);
      }
    }
    function S(c, f, i, a) {
      const u = f[i], l = c[i];
      if (u !== l) {
        const m = v(
          i,
          c,
          "update",
          a
        );
        m || (c[i] = f[i]), u ? m || c.setAttribute(i, "") : v(i, c, "remove", a) || c.removeAttribute(i);
      }
    }
    function v(c, f, i, a) {
      return c === "value" && a.ignoreActiveValue && f === document.activeElement ? !0 : a.callbacks.beforeAttributeUpdated(c, f, i) === !1;
    }
    function p(c, f) {
      return !!f.ignoreActiveValue && c === document.activeElement && c !== document.body;
    }
    return b;
  })();
  function w(b, k, y, S) {
    if (b.head.block) {
      const v = k.querySelector("head"), p = y.querySelector("head");
      if (v && p) {
        const c = M(v, p, b);
        return Promise.all(c).then(() => {
          const f = Object.assign(b, {
            head: {
              block: !1,
              ignore: !0
            }
          });
          return S(f);
        });
      }
    }
    return S(b);
  }
  function M(b, k, y) {
    let S = [], v = [], p = [], c = [], f = /* @__PURE__ */ new Map();
    for (const a of k.children)
      f.set(a.outerHTML, a);
    for (const a of b.children) {
      let u = f.has(a.outerHTML), l = y.head.shouldReAppend(a), m = y.head.shouldPreserve(a);
      u || m ? l ? v.push(a) : (f.delete(a.outerHTML), p.push(a)) : y.head.style === "append" ? l && (v.push(a), c.push(a)) : y.head.shouldRemove(a) !== !1 && v.push(a);
    }
    c.push(...f.values());
    let i = [];
    for (const a of c) {
      let u = (
        /** @type {ChildNode} */
        document.createRange().createContextualFragment(a.outerHTML).firstChild
      );
      if (y.callbacks.beforeNodeAdded(u) !== !1) {
        if ("href" in u && u.href || "src" in u && u.src) {
          let l, m = new Promise(function(d) {
            l = d;
          });
          u.addEventListener("load", function() {
            l();
          }), i.push(m);
        }
        b.appendChild(u), y.callbacks.afterNodeAdded(u), S.push(u);
      }
    }
    for (const a of v)
      y.callbacks.beforeNodeRemoved(a) !== !1 && (b.removeChild(a), y.callbacks.afterNodeRemoved(a));
    return y.head.afterHeadMorphed(b, {
      added: S,
      kept: p,
      removed: v
    }), i;
  }
  const x = /* @__PURE__ */ (function() {
    function b(i, a, u) {
      const { persistentIds: l, idMap: m } = c(i, a), d = k(u), g = d.morphStyle || "outerHTML";
      if (!["innerHTML", "outerHTML"].includes(g))
        throw `Do not understand how to morph style ${g}`;
      return {
        target: i,
        newContent: a,
        config: d,
        morphStyle: g,
        ignoreActive: d.ignoreActive,
        ignoreActiveValue: d.ignoreActiveValue,
        restoreFocus: d.restoreFocus,
        idMap: m,
        persistentIds: l,
        pantry: y(),
        activeElementAndParents: S(i),
        callbacks: d.callbacks,
        head: d.head
      };
    }
    function k(i) {
      let a = Object.assign({}, t);
      return Object.assign(a, i), a.callbacks = Object.assign(
        {},
        t.callbacks,
        i.callbacks
      ), a.head = Object.assign({}, t.head, i.head), a;
    }
    function y() {
      const i = document.createElement("div");
      return i.hidden = !0, document.body.insertAdjacentElement("afterend", i), i;
    }
    function S(i) {
      let a = [], u = document.activeElement;
      if ((u == null ? void 0 : u.tagName) !== "BODY" && i.contains(u))
        for (; u && (a.push(u), u !== i); )
          u = u.parentElement;
      return a;
    }
    function v(i) {
      var u;
      let a = Array.from(i.querySelectorAll("[id]"));
      return (u = i.getAttribute) != null && u.call(i, "id") && a.push(i), a;
    }
    function p(i, a, u, l) {
      for (const m of l) {
        const d = (
          /** @type {String} */
          m.getAttribute("id")
        );
        if (a.has(d)) {
          let g = m;
          for (; g; ) {
            let A = i.get(g);
            if (A == null && (A = /* @__PURE__ */ new Set(), i.set(g, A)), A.add(d), g === u) break;
            g = g.parentElement;
          }
        }
      }
    }
    function c(i, a) {
      const u = v(i), l = v(a), m = f(u, l);
      let d = /* @__PURE__ */ new Map();
      p(d, m, i, u);
      const g = a.__idiomorphRoot || a;
      return p(d, m, g, l), { persistentIds: m, idMap: d };
    }
    function f(i, a) {
      let u = /* @__PURE__ */ new Set(), l = /* @__PURE__ */ new Map();
      for (const { id: d, tagName: g } of i)
        l.has(d) ? u.add(d) : l.set(d, g);
      let m = /* @__PURE__ */ new Set();
      for (const { id: d, tagName: g } of a)
        m.has(d) ? u.add(d) : l.get(d) === g && m.add(d);
      for (const d of u)
        m.delete(d);
      return m;
    }
    return b;
  })(), { normalizeElement: L, normalizeParent: O } = /* @__PURE__ */ (function() {
    const b = /* @__PURE__ */ new WeakSet();
    function k(p) {
      return p instanceof Document ? p.documentElement : p;
    }
    function y(p) {
      if (p == null)
        return document.createElement("div");
      if (typeof p == "string")
        return y(v(p));
      if (b.has(
        /** @type {Element} */
        p
      ))
        return (
          /** @type {Element} */
          p
        );
      if (p instanceof Node) {
        if (p.parentNode)
          return (
            /** @type {any} */
            new S(p)
          );
        {
          const c = document.createElement("div");
          return c.append(p), c;
        }
      } else {
        const c = document.createElement("div");
        for (const f of [...p])
          c.append(f);
        return c;
      }
    }
    class S {
      /** @param {Node} node */
      constructor(c) {
        this.originalNode = c, this.realParentNode = /** @type {Element} */
        c.parentNode, this.previousSibling = c.previousSibling, this.nextSibling = c.nextSibling;
      }
      /** @returns {Node[]} */
      get childNodes() {
        const c = [];
        let f = this.previousSibling ? this.previousSibling.nextSibling : this.realParentNode.firstChild;
        for (; f && f != this.nextSibling; )
          c.push(f), f = f.nextSibling;
        return c;
      }
      /**
       * @param {string} selector
       * @returns {Element[]}
       */
      querySelectorAll(c) {
        return this.childNodes.reduce(
          (f, i) => {
            if (i instanceof Element) {
              i.matches(c) && f.push(i);
              const a = i.querySelectorAll(c);
              for (let u = 0; u < a.length; u++)
                f.push(a[u]);
            }
            return f;
          },
          /** @type {Element[]} */
          []
        );
      }
      /**
       * @param {Node} node
       * @param {Node} referenceNode
       * @returns {Node}
       */
      insertBefore(c, f) {
        return this.realParentNode.insertBefore(c, f);
      }
      /**
       * @param {Node} node
       * @param {Node} referenceNode
       * @returns {Node}
       */
      moveBefore(c, f) {
        return this.realParentNode.moveBefore(c, f);
      }
      /**
       * for later use with populateIdMapWithTree to halt upwards iteration
       * @returns {Node}
       */
      get __idiomorphRoot() {
        return this.originalNode;
      }
    }
    function v(p) {
      let c = new DOMParser(), f = p.replace(
        /<svg(\s[^>]*>|>)([\s\S]*?)<\/svg>/gim,
        ""
      );
      if (f.match(/<\/html>/) || f.match(/<\/head>/) || f.match(/<\/body>/)) {
        let i = c.parseFromString(p, "text/html");
        if (f.match(/<\/html>/))
          return b.add(i), i;
        {
          let a = i.firstChild;
          return a && b.add(a), a;
        }
      } else {
        let a = (
          /** @type {HTMLTemplateElement} */
          c.parseFromString(
            "<body><template>" + p + "</template></body>",
            "text/html"
          ).body.querySelector("template").content
        );
        return b.add(a), a;
      }
    }
    return { normalizeElement: k, normalizeParent: y };
  })();
  return {
    morph: n,
    defaults: t
  };
})();
const B = /* @__PURE__ */ new Map();
function K(e, t, n = {}) {
  be(e), T("Morph", `morphing ${e.tagName}, ${t.length} chars`), ge.morph(e, t, {
    morphStyle: n.morphStyle ?? "innerHTML",
    callbacks: {
      beforeNodeMorphed(r, o) {
        return r instanceof Element ? !r.hasAttribute("data-mango-persist") : !0;
      },
      afterNodeMorphed(r, o) {
        if (o instanceof Element && o.id && B.has(o.id)) {
          const s = B.get(o.id);
          o.dataset._mangoRestoredState = JSON.stringify(s), B.delete(o.id);
        }
      }
    }
  }), B.clear();
}
function be(e) {
  const t = e.querySelectorAll("[x-data][id]");
  for (const n of t) {
    const r = n._x_dataStack;
    r && r.length > 0 && B.set(n.id, { ...r[0] });
  }
}
function ye(e) {
  const t = document.getElementById(e);
  if (!t) return null;
  const n = t.dataset._mangoRestoredState;
  if (!n) return null;
  try {
    const r = JSON.parse(n);
    return delete t.dataset._mangoRestoredState, r;
  } catch {
    return null;
  }
}
function ve() {
  const e = {
    ...history.state || {},
    _mangoScroll: { x: window.scrollX, y: window.scrollY }
  };
  history.replaceState(e, "");
}
function Se() {
  var t;
  const e = (t = history.state) == null ? void 0 : t._mangoScroll;
  e && (T("Scroll", `restoring to ${e.x}, ${e.y}`), window.scrollTo(e.x, e.y));
}
function Ae(e) {
  const t = new URL(e, location.origin).hash;
  if (t) {
    const n = document.querySelector(t);
    if (n) {
      T("Scroll", `scrolling to ${t}`), n.scrollIntoView({ behavior: "smooth" });
      return;
    }
  }
  T("Scroll", "scrolling to top"), window.scrollTo(0, 0);
}
async function we(e) {
  if ("startViewTransition" in document)
    T("Transitions", "using View Transitions API"), await document.startViewTransition(async () => {
      await e();
    }).finished;
  else {
    T("Transitions", "using CSS fallback");
    const t = document.querySelector("main") || document.body;
    t.style.opacity = "0", t.style.transition = "opacity 100ms ease", await new Promise((n) => setTimeout(n, 100)), await e(), t.style.opacity = "1", await new Promise((n) => setTimeout(n, 100)), t.style.transition = "", t.style.opacity = "";
  }
}
const ne = /* @__PURE__ */ new Map(), P = /* @__PURE__ */ new Set();
let V = null;
function Me() {
  const e = R.prefetch;
  T("Prefetch", `strategy: ${e}`), e !== "none" && (e === "viewport" ? xe() : e === "hover" && Ee());
}
function ke(e) {
  return ne.get(e) ?? null;
}
function Te() {
  R.prefetch === "viewport" && V && re();
}
function xe() {
  V = new IntersectionObserver(
    (e) => {
      for (const t of e)
        if (t.isIntersecting) {
          const n = t.target, r = n.href;
          setTimeout(() => {
            t.isIntersecting && se(r);
          }, 100), V.unobserve(n);
        }
    },
    { rootMargin: "0px" }
  ), re();
}
function re() {
  if (!V) return;
  const e = document.querySelectorAll("a[href]");
  for (const t of e)
    oe(t) && !P.has(t.href) && V.observe(t);
}
function Ee() {
  document.addEventListener("mouseover", (e) => {
    var o, s;
    const t = (s = (o = e.target).closest) == null ? void 0 : s.call(o, "a[href]");
    if (!t || !oe(t)) return;
    const n = t.href;
    if (P.has(n)) return;
    const r = setTimeout(() => se(n), 65);
    t.addEventListener("mouseout", () => clearTimeout(r), { once: !0 });
  });
}
async function se(e) {
  if (!P.has(e)) {
    P.add(e);
    try {
      T("Prefetch", e);
      const t = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin"
      });
      if (t.ok) {
        const n = await t.text();
        ne.set(e, n);
      }
    } catch {
      P.delete(e);
    }
  }
}
function oe(e) {
  return e.origin === location.origin && !e.hasAttribute("download") && !e.hasAttribute("target") && !e.hasAttribute("data-mango-no-spa") && !e.href.startsWith("mailto:") && !e.href.startsWith("tel:");
}
let q = null;
function Oe() {
  R.spaEnabled && (document.addEventListener("click", $e), window.addEventListener("popstate", Re), T("Router", "initialized"));
}
function $e(e) {
  var o, s;
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)
    return;
  const t = (s = (o = e.target).closest) == null ? void 0 : s.call(o, "a[href]");
  if (!t || !Le(t)) return;
  e.preventDefault();
  const n = t.href, r = t.hasAttribute("data-mango-no-scroll");
  J(n, { pushState: !0, scroll: !r });
}
function Le(e) {
  if (e.origin !== location.origin || e.hasAttribute("download") || e.hasAttribute("data-mango-no-spa") || e.target && e.target !== "_self") return !1;
  const t = e.getAttribute("href") || "";
  return !(t.startsWith("mailto:") || t.startsWith("tel:") || t.startsWith("javascript:") || t.startsWith("#"));
}
async function J(e, t = {}) {
  const { pushState: n = !0, scroll: r = !0 } = t;
  q == null || q.abort(), q = new AbortController();
  const o = q.signal;
  C("navigate:start", e), T("Router", `navigating to ${e}`);
  try {
    ve();
    let s = ke(e);
    if (!s) {
      const h = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin",
        signal: o
      });
      if (!h.ok) {
        location.href = e;
        return;
      }
      s = await h.text();
    }
    if (o.aborted) return;
    await we(() => {
      const h = document.querySelector("main") || document.body;
      K(h, s);
    }), n && history.pushState({ _mangoflow: !0 }, "", e), r && Ae(e), C("navigate:end", e), Te(), T("Router", `navigation complete: ${e}`);
  } catch (s) {
    if (s.name === "AbortError") {
      T("Router", "navigation aborted");
      return;
    }
    T("Router", `navigation failed, falling back: ${s}`), location.href = e;
  }
}
function Re(e) {
  const t = location.href;
  T("Router", `popstate: ${t}`), J(t, { pushState: !1, scroll: !1 }).then(() => {
    Se();
  });
}
let z = null;
function _e(e) {
  z = e;
}
const _ = /* @__PURE__ */ new Map();
function ie(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const n of t)
    _.has(n) || Ce(n);
  T("Reactive", `initialized ${t.length} scope(s)`);
}
function ct(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const n of t)
    Ne(n);
}
function ae(e, t) {
  return e.id || e.dataset.xId || `x${t}`;
}
function je(e = document.body) {
  const t = [];
  return e.querySelectorAll("[x-data]").forEach((r, o) => {
    const s = _.get(r);
    if (s)
      try {
        t.push({
          xid: ae(r, o),
          expr: r.getAttribute("x-data") || "",
          data: JSON.parse(JSON.stringify(s.data))
        });
      } catch {
      }
  }), t;
}
function He(e, t = document.body) {
  const n = new Map(e.map((s) => [s.xid, s]));
  let r = 0;
  return t.querySelectorAll("[x-data]").forEach((s, h) => {
    const w = n.get(ae(s, h));
    if (!w || w.expr !== (s.getAttribute("x-data") || "")) return;
    const M = _.get(s);
    M && (Object.assign(M.proxy, w.data), r++);
  }), r;
}
function X(e = document.body) {
  for (const [t, n] of _)
    document.contains(t) || (ce(n), _.delete(t));
  ie(e);
}
me("navigate:end", () => X());
function Ce(e) {
  const t = e.getAttribute("x-data") || "{}";
  let n;
  const r = e.id ? ye(e.id) : null;
  try {
    n = r ?? le(t, {});
  } catch (O) {
    H("Reactive", `Error evaluating x-data="${t}":`, O), n = {};
  }
  let o = e.parentElement, s = null;
  for (; o; ) {
    if (_.has(o)) {
      s = _.get(o);
      break;
    }
    o = o.parentElement;
  }
  const h = {}, w = [], M = Ie(n, () => {
    ze(x);
  }), x = { el: e, data: n, proxy: M, refs: h, cleanups: w, parent: s };
  _.set(e, x), e._x_dataStack = [n], Je(e, h), ue(e, x);
  const L = e.getAttribute("x-init");
  if (L)
    try {
      N(L, x);
    } catch (O) {
      H("Reactive", `Error in x-init="${L}":`, O);
    }
  return x;
}
function Ne(e) {
  const t = _.get(e);
  t && (ce(t), _.delete(e));
}
function ce(e) {
  for (const t of e.cleanups)
    try {
      t();
    } catch {
    }
  e.cleanups.length = 0;
}
function Ie(e, t) {
  return new Proxy(e, {
    set(n, r, o) {
      const s = n[r];
      return n[r] = o, s !== o && queueMicrotask(t), !0;
    },
    get(n, r) {
      return n[r];
    }
  });
}
function ue(e, t) {
  const n = document.createTreeWalker(e, NodeFilter.SHOW_ELEMENT);
  let r = e;
  for (; r; ) {
    if (r instanceof HTMLElement) {
      if (r !== e && r.hasAttribute("x-data")) {
        r = n.nextSibling();
        continue;
      }
      Fe(r, t);
    }
    r = n.nextNode();
  }
}
function Fe(e, t) {
  for (const n of Array.from(e.attributes)) {
    const r = n.name, o = n.value;
    if (r === "x-text")
      qe(e, o, t);
    else if (r === "x-html.trusted")
      Be(e, o, t);
    else if (r === "x-show")
      Pe(e, o, t);
    else if (r === "x-model")
      We(e, o, t);
    else if (r === "x-ref")
      t.refs[o] = e;
    else if (r.startsWith("x-bind:") || r.startsWith(":")) {
      const s = r.startsWith(":") ? r.slice(1) : r.slice(7);
      Ve(e, s, o, t);
    } else if (r.startsWith("x-on:") || r.startsWith("@")) {
      const s = r.startsWith("@") ? r.slice(1) : r.slice(5);
      De(e, s, o, t);
    } else r === "x-action" && Promise.resolve().then(() => Qe).then(({ bindAction: s }) => {
      s(e, o, t.proxy);
    });
  }
}
function qe(e, t, n) {
  const r = () => {
    try {
      e.textContent = String(N(t, n) ?? "");
    } catch {
    }
  };
  n.cleanups.push(D()), r();
}
function Be(e, t, n) {
  const r = () => {
    try {
      e.innerHTML = String(N(t, n) ?? "");
    } catch {
    }
  };
  n.cleanups.push(D()), r();
}
function Pe(e, t, n) {
  const r = e.style.display, o = () => {
    try {
      const s = N(t, n);
      e.style.display = s ? r : "none";
    } catch {
    }
  };
  n.cleanups.push(D()), o();
}
function Ve(e, t, n, r) {
  const o = () => {
    try {
      const s = N(n, r);
      if (t === "class" && typeof s == "object" && s !== null)
        for (const [h, w] of Object.entries(s))
          e.classList.toggle(h, !!w);
      else typeof s == "boolean" ? s ? e.setAttribute(t, "") : e.removeAttribute(t) : e.setAttribute(t, String(s ?? ""));
    } catch {
    }
  };
  r.cleanups.push(D()), o();
}
function De(e, t, n, r) {
  const o = t.split("."), s = o[0], h = new Set(o.slice(1)), w = (M) => {
    if (h.has("prevent") && M.preventDefault(), h.has("stop") && M.stopPropagation(), !(M instanceof KeyboardEvent && (h.has("enter") && M.key !== "Enter" || h.has("escape") && M.key !== "Escape" || h.has("space") && M.key !== " ")))
      try {
        N(n, r, { $event: M, $el: e });
      } catch (x) {
        H("Reactive", `Error in @${t}="${n}":`, x);
      }
  };
  e.addEventListener(s, w), r.cleanups.push(() => e.removeEventListener(s, w));
}
function We(e, t, n) {
  const r = () => {
    try {
      const h = N(t, n);
      e.type === "checkbox" ? e.checked = !!h : e.value = String(h ?? "");
    } catch {
    }
  }, o = () => {
    try {
      const h = e.type === "checkbox" ? e.checked : e.value;
      n.proxy[t] = h;
    } catch {
    }
  }, s = e.type === "checkbox" || e.tagName === "SELECT" ? "change" : "input";
  e.addEventListener(s, o), n.cleanups.push(() => e.removeEventListener(s, o)), n.cleanups.push(D()), r();
}
function ze(e) {
  ue(e.el, e);
}
function D(e, t) {
  return () => {
  };
}
function Je(e, t) {
  const n = e.querySelectorAll("[x-ref]");
  for (const r of n) {
    const o = r.getAttribute("x-ref");
    t[o] = r;
  }
}
function N(e, t, n = {}) {
  const r = Ue(t, n);
  return le(e, r);
}
function Ue(e, t = {}) {
  const n = [];
  let r = e;
  for (; r; )
    n.unshift(r), r = r.parent;
  const o = {};
  for (const s of n)
    Object.assign(o, s.proxy);
  return o.$el = e.el, o.$refs = e.refs, o.$dispatch = (s, h) => {
    e.el.dispatchEvent(new CustomEvent(s, { detail: h, bubbles: !0 }));
  }, o.$nextTick = (s) => queueMicrotask(s), o.$store = new Proxy(
    {},
    {
      get(s, h) {
        return z == null ? void 0 : z(h);
      }
    }
  ), Object.assign(o, t), o;
}
function le(e, t) {
  if (/\b(eval|Function|import|require|fetch|XMLHttpRequest|document\.|window\.)\b/.test(e))
    throw new Error(`Blocked expression: "${e}" contains forbidden patterns`);
  const r = Object.keys(t), o = Object.values(t);
  try {
    return new Function(...r, `return (${e})`)(...o);
  } catch {
    try {
      new Function(...r, e)(...o);
      return;
    } catch (s) {
      throw new Error(
        `Expression error: "${e}" — ${s.message}`
      );
    }
  }
}
function Ke() {
  const e = document.cookie.match(/csrftoken=([^;]+)/);
  if (e) return e[1];
  const t = document.querySelector(
    'meta[name="csrf-token"]'
  );
  if (t) return t.content;
  const n = document.querySelector(
    'input[name="csrfmiddlewaretoken"]'
  );
  return n ? n.value : "";
}
async function Y(e, t = {}, n = {}) {
  const r = `/_mango/action/${e}`;
  T("Action", `calling ${e}`, t), C("action:start", e, t);
  try {
    const o = await fetch(r, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": Ke(),
        "X-MangoFlow-SPA": "true"
      },
      credentials: "same-origin",
      body: JSON.stringify({ params: t })
    }), s = await o.json();
    return o.ok ? (s.toast && (C("toast", s.toast), Ye(s.toast)), s.redirect && J(s.redirect), s.fragment && n.element && K(n.element, s.fragment), s.store_updates && Promise.resolve().then(() => nt).then(({ storeManager: h }) => {
      for (const [w, M] of Object.entries(s.store_updates))
        h.applyUpdate(w, M);
    }), C("action:success", e, s), T("Action", `${e} completed`, s.status), s) : (C("action:error", e, s), s);
  } catch (o) {
    const s = {
      status: "error",
      data: { message: o.message }
    };
    return C("action:error", e, s), H("Action", `${e} failed:`, o), s;
  }
}
function Xe(e, t, n) {
  const r = e.getAttribute("x-params"), o = e.getAttribute("x-confirm"), s = e.getAttribute("x-loading"), h = e.getAttribute("x-on:success"), w = e.getAttribute("x-on:error"), M = e.getAttribute("x-optimistic"), x = e.tagName === "FORM", L = x ? "submit" : "click", O = async (b) => {
    if (b.preventDefault(), o && !confirm(o)) return;
    let k = {};
    if (r)
      try {
        k = JSON.parse(r);
      } catch {
        try {
          k = new Function(...Object.keys(n), `return (${r})`)(...Object.values(n));
        } catch {
          H("Action", `Invalid x-params: ${r}`);
        }
      }
    if (x) {
      const p = new FormData(e);
      for (const [c, f] of p.entries())
        typeof f == "string" && (k[c] = f);
    }
    const y = e.innerHTML, S = e.disabled;
    s && (e.tagName === "BUTTON" || e.tagName === "INPUT") && (e.disabled = !0, e.tagName === "BUTTON" && (e.textContent = s)), e.setAttribute("data-loading", "true");
    let v = null;
    if (M)
      try {
        v = JSON.parse(M), Object.assign(n, v);
      } catch {
      }
    try {
      const p = await Y(t, k, { element: e });
      if (p.status === "success" || p.status === "redirect") {
        if (h)
          try {
            const c = { ...n, $event: { detail: p.data } };
            new Function(
              ...Object.keys(c),
              h
            )(...Object.values(c));
          } catch {
          }
        p.data && Object.assign(n, p.data);
      } else {
        if (w)
          try {
            const c = { ...n, $event: { detail: p } };
            new Function(
              ...Object.keys(c),
              w
            )(...Object.values(c));
          } catch {
          }
        p.errors && x && Ge(e, p.errors);
      }
    } finally {
      e.removeAttribute("data-loading"), s && (e.tagName === "BUTTON" && (e.innerHTML = y), e.disabled = S);
    }
  };
  e.addEventListener(L, O);
}
function Ye(e) {
  let t = document.getElementById("mango-toasts");
  t || (t = document.createElement("div"), t.id = "mango-toasts", t.style.cssText = "position:fixed;top:1rem;right:1rem;z-index:9999;display:flex;flex-direction:column;gap:0.5rem;", document.body.appendChild(t));
  const n = document.createElement("div");
  n.textContent = e.message, n.style.cssText = `padding:0.75rem 1.25rem;border-radius:8px;color:white;font-size:0.9rem;
    box-shadow:0 4px 12px rgba(0,0,0,0.15);transition:opacity 0.3s;`;
  const r = {
    success: "#22c55e",
    error: "#ef4444",
    warning: "#f59e0b",
    info: "#3b82f6"
  };
  n.style.background = r[e.type] || r.info, t.appendChild(n), setTimeout(() => {
    n.style.opacity = "0", setTimeout(() => n.remove(), 300);
  }, e.duration || 3e3);
}
function Ge(e, t) {
  var n;
  e.querySelectorAll(".mango-field-error").forEach((r) => r.remove());
  for (const [r, o] of Object.entries(t)) {
    const s = e.querySelector(
      `[name="${r}"]`
    );
    if (!s) continue;
    const h = document.createElement("div");
    h.className = "mango-field-error", h.style.cssText = "color:#ef4444;font-size:0.8rem;margin-top:0.25rem;", h.textContent = o.join(". "), (n = s.parentElement) == null || n.appendChild(h), s.setAttribute("aria-invalid", "true");
  }
}
const Qe = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  bindAction: Xe,
  callAction: Y
}, Symbol.toStringTag, { value: "Module" }));
class Ze {
  constructor() {
    j(this, "stores", /* @__PURE__ */ new Map());
    j(this, "definitions", /* @__PURE__ */ new Map());
  }
  register(t) {
    this.definitions.set(t.name, t);
    const n = new et(t);
    this.stores.set(t.name, n), T("Store", `registered: ${t.name}`);
  }
  get(t) {
    var n;
    return (n = this.stores.get(t)) == null ? void 0 : n.proxy;
  }
  applyUpdate(t, n) {
    const r = this.stores.get(t);
    if (!r) {
      H("Store", `store '${t}' not found for update`);
      return;
    }
    if (n._mutation) {
      const o = n._mutation;
      r.executeMutation(o.op, o.field, n);
    } else
      for (const [o, s] of Object.entries(n))
        o.startsWith("_") || (r.state[o] = s);
    r.notifyChange(), T("Store", `updated: ${t}`, n);
  }
  getAll() {
    const t = {};
    for (const [n, r] of this.stores)
      t[n] = { ...r.state };
    return t;
  }
}
class et {
  constructor(t) {
    j(this, "state");
    j(this, "proxy");
    j(this, "def");
    j(this, "defaults");
    j(this, "listeners", /* @__PURE__ */ new Set());
    this.def = t, this.defaults = { ...t.state }, this.state = this.loadPersistedState() ?? { ...t.state }, this.proxy = this.createProxy();
  }
  createProxy() {
    const t = this, n = {
      get(r, o) {
        const s = t.def.mutations.find((w) => w.name === o);
        if (s)
          return (...w) => {
            t.executeMutation(s.op, s.field, s, w[0]), t.notifyChange();
          };
        const h = t.def.computeds.find((w) => w.name === o);
        return h ? t.evaluateComputed(h) : t.state[o];
      },
      set(r, o, s) {
        return t.state[o] = s, t.notifyChange(), !0;
      }
    };
    return new Proxy({}, n);
  }
  executeMutation(t, n, r, o) {
    switch (t) {
      case "set":
        this.state[n] = o;
        break;
      case "reset":
        this.state[n] = structuredClone(this.defaults[n]);
        break;
      case "toggle":
        this.state[n] = !this.state[n];
        break;
      case "increment":
        this.state[n] += r.by ?? 1;
        break;
      case "decrement":
        this.state[n] -= r.by ?? 1;
        break;
      case "append":
        this.state[n].push(o);
        break;
      case "prepend":
        this.state[n].unshift(o);
        break;
      case "filter_out": {
        const s = r.by ?? "id", h = this.state[n];
        this.state[n] = h.filter((w) => w[s] !== o);
        break;
      }
      case "update_where": {
        const s = r.match ?? "id", h = r.set ?? "", M = this.state[n].find((x) => x[s] === o);
        M && h && (M[h] = o);
        break;
      }
      case "sort": {
        const s = r.by ?? "", h = r.desc ?? !1;
        this.state[n].sort((M, x) => {
          const L = s ? M[s] : String(M), O = s ? x[s] : String(x);
          return h ? O.localeCompare(L) : L.localeCompare(O);
        });
        break;
      }
      case "clear_all":
        for (const s of Object.keys(this.defaults))
          this.state[s] = structuredClone(this.defaults[s]);
        break;
      case "merge":
        Object.assign(this.state[n], o);
        break;
    }
  }
  evaluateComputed(t) {
    const n = this.state[t.field];
    switch (t.op) {
      case "sum":
        return Array.isArray(n) ? t.expression ? n.reduce((r, o) => r + Q(t.expression, o), 0) : n.reduce((r, o) => r + o, 0) : 0;
      case "count":
        return Array.isArray(n) ? n.length : 0;
      case "count_where":
        return Array.isArray(n) ? n.filter(
          (r) => tt(t.expression, r)
        ).length : 0;
      case "min":
        return !Array.isArray(n) || n.length === 0 ? 0 : Math.min(...n.map((r) => r[t.expression]));
      case "max":
        return !Array.isArray(n) || n.length === 0 ? 0 : Math.max(...n.map((r) => r[t.expression]));
      case "any":
        return Array.isArray(n) ? n.some((r) => !!r[t.expression]) : !1;
      case "all":
        return Array.isArray(n) ? n.every((r) => !!r[t.expression]) : !1;
      case "expr":
        return Q(t.expression, this.state);
      case "format": {
        let r = t.expression;
        for (const [o, s] of Object.entries(this.state))
          r = r.replace(`{${o}}`, String(s ?? ""));
        return r;
      }
    }
  }
  notifyChange() {
    for (const t of this.listeners) t();
    this.def.persist && this.persistState();
  }
  onChange(t) {
    return this.listeners.add(t), () => this.listeners.delete(t);
  }
  persistState() {
    try {
      const t = JSON.stringify({
        _v: this.def.version,
        _store: this.def.name,
        state: this.state
      });
      localStorage.setItem(`mango_store_${this.def.name}`, t);
    } catch {
    }
  }
  loadPersistedState() {
    if (!this.def.persist) return null;
    try {
      const t = localStorage.getItem(`mango_store_${this.def.name}`);
      if (!t) return null;
      const n = JSON.parse(t);
      return n._v !== this.def.version ? (localStorage.removeItem(`mango_store_${this.def.name}`), null) : n.state;
    } catch {
      return null;
    }
  }
}
function Q(e, t) {
  const n = fe(e);
  try {
    const r = Object.keys(t), o = Object.values(t);
    return new Function(...r, `return (${n})`)(...o);
  } catch {
    return 0;
  }
}
function tt(e, t) {
  const n = fe(e);
  try {
    const r = Object.keys(t), o = Object.values(t);
    return new Function(...r, `return !!(${n})`)(...o);
  } catch {
    return !1;
  }
}
function fe(e) {
  let t = e;
  return t = t.replace(/\bTrue\b/g, "true"), t = t.replace(/\bFalse\b/g, "false"), t = t.replace(/\bNone\b/g, "null"), t = t.replace(/\band\b/g, "&&"), t = t.replace(/\bor\b/g, "||"), t = t.replace(/\bnot\b/g, "!"), t = t.replace(/\b==\b/g, "==="), t = t.replace(/\b!=\b/g, "!=="), t = t.replace(/\blen\((\w+)\)/g, "$1.length"), t = t.replace(/\babs\(([^)]+)\)/g, "Math.abs($1)"), t = t.replace(/\bround\(([^)]+)\)/g, "Math.round($1)"), t;
}
const I = new Ze();
function de() {
  const e = document.querySelector(
    "script[data-mango-store-defs]"
  );
  if (e)
    try {
      const n = JSON.parse(e.textContent || "{}");
      for (const [r, o] of Object.entries(n))
        I.register(o);
    } catch (n) {
      H("Store", "failed to parse store definitions:", n);
    }
  const t = document.querySelector(
    "script[data-mango-stores]"
  );
  if (t)
    try {
      const n = JSON.parse(t.textContent || "{}");
      for (const [r, o] of Object.entries(n))
        I.applyUpdate(r, o);
    } catch {
    }
  T("Store", `initialized ${Object.keys(I.getAll()).length} store(s)`);
}
function G(e) {
  return I.get(e);
}
const nt = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  getStore: G,
  initStores: de,
  storeManager: I
}, Symbol.toStringTag, { value: "Module" }));
let Z = null, U = !1;
function rt() {
  R.debug && (typeof EventSource > "u" || (st(), T("HMR", "client connected to /_mango/hmr")));
}
function st() {
  try {
    Z = new EventSource("/_mango/hmr");
  } catch {
    return;
  }
  Z.onmessage = (e) => {
    let t;
    try {
      t = JSON.parse(e.data);
    } catch {
      return;
    }
    t.type === "change" && ot(t.path || "");
  };
}
async function ot(e) {
  if (!U) {
    U = !0;
    try {
      const t = await fetch(window.location.href, {
        headers: { "X-MangoFlow-HMR": "true" },
        credentials: "same-origin"
      });
      if (!t.ok) {
        window.location.reload();
        return;
      }
      const n = await t.text(), r = new DOMParser().parseFromString(n, "text/html"), o = je();
      K(document.body, r.body.innerHTML), r.title && (document.title = r.title), X();
      const s = He(o);
      T("HMR", `reloaded after change in ${e} — ${s} scope state(s) preserved`), window.dispatchEvent(new CustomEvent("mango:hmr", { detail: { path: e, restored: s } }));
    } catch (t) {
      H("HMR", "reload failed, falling back to full reload:", t), window.location.reload();
    } finally {
      U = !1;
    }
  }
}
function ee() {
  const e = document.querySelector(
    "script[data-mangoflow-config]"
  );
  if (e)
    try {
      const t = JSON.parse(e.textContent || "{}");
      te(t);
    } catch {
    }
  T("Core", `MangoFlow runtime v0.1.0 (debug=${R.debug})`), de(), _e(G), Oe(), ie(), Me(), rt(), T("Core", "all modules initialized");
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", ee) : ee();
const it = {
  navigate: J,
  action: Y,
  store: G,
  stores: I,
  refresh: X,
  config: R,
  configure: te,
  get debug() {
    return R.debug;
  },
  set debug(e) {
    R.debug = !!e;
  }
};
window.MangoFlow = it;
export {
  it as MangoFlow,
  ct as destroyReactive,
  ie as initReactive,
  J as navigateTo,
  X as refreshReactive
};
//# sourceMappingURL=mangoflow.esm.js.map

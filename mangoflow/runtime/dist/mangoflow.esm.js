var le = Object.defineProperty;
var fe = (e, t, n) => t in e ? le(e, t, { enumerable: !0, configurable: !0, writable: !0, value: n }) : e[t] = n;
var j = (e, t, n) => fe(e, typeof t != "symbol" ? t + "" : t, n);
const R = {
  prefetch: "viewport",
  debug: !1,
  spaEnabled: !0
};
function G(e) {
  Object.assign(R, e);
}
const W = /* @__PURE__ */ new Map();
function de(e, t) {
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
var he = (function() {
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
  function n(b, w, y = {}) {
    b = L(b);
    const S = O(w), v = E(b, S, y), h = o(v, () => M(
      v,
      b,
      S,
      /** @param {MorphContext} ctx */
      (c) => c.morphStyle === "innerHTML" ? (i(c, b, S), Array.from(b.childNodes)) : r(c, b, S)
    ));
    return v.pantry.remove(), h;
  }
  function r(b, w, y) {
    const S = O(w);
    return i(
      b,
      S,
      y,
      // these two optional params are the secret sauce
      w,
      // start point for iteration
      w.nextSibling
      // end point for iteration
    ), Array.from(S.childNodes);
  }
  function o(b, w) {
    var f;
    if (!b.config.restoreFocus) return w();
    let y = (
      /** @type {HTMLInputElement|HTMLTextAreaElement|null} */
      document.activeElement
    );
    if (!(y instanceof HTMLInputElement || y instanceof HTMLTextAreaElement))
      return w();
    const { id: S, selectionStart: v, selectionEnd: h } = y, c = w();
    return S && S !== ((f = document.activeElement) == null ? void 0 : f.getAttribute("id")) && (y = b.target.querySelector(`[id="${S}"]`), y == null || y.focus()), y && !y.selectionEnd && h && y.setSelectionRange(v, h), c;
  }
  const i = /* @__PURE__ */ (function() {
    function b(s, a, u, l = null, p = null) {
      a instanceof HTMLTemplateElement && u instanceof HTMLTemplateElement && (a = a.content, u = u.content), l || (l = a.firstChild);
      for (const d of u.childNodes) {
        if (l && l != p) {
          const A = y(
            s,
            d,
            l,
            p
          );
          if (A) {
            A !== l && v(s, l, A), m(A, d, s), l = A.nextSibling;
            continue;
          }
        }
        if (d instanceof Element) {
          const A = (
            /** @type {String} */
            d.getAttribute("id")
          );
          if (s.persistentIds.has(A)) {
            const x = h(
              a,
              A,
              l,
              s
            );
            m(x, d, s), l = x.nextSibling;
            continue;
          }
        }
        const g = w(
          a,
          d,
          l,
          s
        );
        g && (l = g.nextSibling);
      }
      for (; l && l != p; ) {
        const d = l;
        l = l.nextSibling, S(s, d);
      }
    }
    function w(s, a, u, l) {
      if (l.callbacks.beforeNodeAdded(a) === !1) return null;
      if (l.idMap.has(a)) {
        const p = document.createElement(
          /** @type {Element} */
          a.tagName
        );
        return s.insertBefore(p, u), m(p, a, l), l.callbacks.afterNodeAdded(p), p;
      } else {
        const p = document.importNode(a, !0);
        return s.insertBefore(p, u), l.callbacks.afterNodeAdded(p), p;
      }
    }
    const y = /* @__PURE__ */ (function() {
      function s(l, p, d, g) {
        let A = null, x = p.nextSibling, F = 0, $ = d;
        for (; $ && $ != g; ) {
          if (u($, p)) {
            if (a(l, $, p))
              return $;
            A === null && (l.idMap.has($) || (A = $));
          }
          if (A === null && x && u($, x) && (F++, x = x.nextSibling, F >= 2 && (A = void 0)), l.activeElementAndParents.includes($)) break;
          $ = $.nextSibling;
        }
        return A || null;
      }
      function a(l, p, d) {
        let g = l.idMap.get(p), A = l.idMap.get(d);
        if (!A || !g) return !1;
        for (const x of g)
          if (A.has(x))
            return !0;
        return !1;
      }
      function u(l, p) {
        var A, x, F;
        const d = (
          /** @type {Element} */
          l
        ), g = (
          /** @type {Element} */
          p
        );
        return d.nodeType === g.nodeType && d.tagName === g.tagName && // If oldElt has an `id` with possible state and it doesn't match newElt.id then avoid morphing.
        // We'll still match an anonymous node with an IDed newElt, though, because if it got this far,
        // its not persistent, and new nodes can't have any hidden state.
        // We can't use .id because of form input shadowing, and we can't count on .getAttribute's presence because it could be a document-fragment
        (!((A = d.getAttribute) != null && A.call(d, "id")) || ((x = d.getAttribute) == null ? void 0 : x.call(d, "id")) === ((F = g.getAttribute) == null ? void 0 : F.call(g, "id")));
      }
      return s;
    })();
    function S(s, a) {
      var u;
      if (s.idMap.has(a))
        f(s.pantry, a, null);
      else {
        if (s.callbacks.beforeNodeRemoved(a) === !1) return;
        (u = a.parentNode) == null || u.removeChild(a), s.callbacks.afterNodeRemoved(a);
      }
    }
    function v(s, a, u) {
      let l = a;
      for (; l && l !== u; ) {
        let p = (
          /** @type {Node} */
          l
        );
        l = l.nextSibling, S(s, p);
      }
      return l;
    }
    function h(s, a, u, l) {
      var d, g;
      const p = (
        /** @type {Element} - will always be found */
        // ctx.target.id unsafe because of form input shadowing
        // ctx.target could be a document fragment which doesn't have `getAttribute`
        ((g = (d = l.target).getAttribute) == null ? void 0 : g.call(d, "id")) === a && l.target || l.target.querySelector(`[id="${a}"]`) || l.pantry.querySelector(`[id="${a}"]`)
      );
      return c(p, l), f(s, p, u), p;
    }
    function c(s, a) {
      const u = (
        /** @type {String} */
        s.getAttribute("id")
      );
      for (; s = s.parentNode; ) {
        let l = a.idMap.get(s);
        l && (l.delete(u), l.size || a.idMap.delete(s));
      }
    }
    function f(s, a, u) {
      if (s.moveBefore)
        try {
          s.moveBefore(a, u);
        } catch {
          s.insertBefore(a, u);
        }
      else
        s.insertBefore(a, u);
    }
    return b;
  })(), m = /* @__PURE__ */ (function() {
    function b(c, f, s) {
      return s.ignoreActive && c === document.activeElement ? null : (s.callbacks.beforeNodeMorphed(c, f) === !1 || (c instanceof HTMLHeadElement && s.head.ignore || (c instanceof HTMLHeadElement && s.head.style !== "morph" ? k(
        c,
        /** @type {HTMLHeadElement} */
        f,
        s
      ) : (w(c, f, s), h(c, s) || i(s, c, f))), s.callbacks.afterNodeMorphed(c, f)), c);
    }
    function w(c, f, s) {
      let a = f.nodeType;
      if (a === 1) {
        const u = (
          /** @type {Element} */
          c
        ), l = (
          /** @type {Element} */
          f
        ), p = u.attributes, d = l.attributes;
        for (const g of d)
          v(g.name, u, "update", s) || u.getAttribute(g.name) !== g.value && u.setAttribute(g.name, g.value);
        for (let g = p.length - 1; 0 <= g; g--) {
          const A = p[g];
          if (A && !l.hasAttribute(A.name)) {
            if (v(A.name, u, "remove", s))
              continue;
            u.removeAttribute(A.name);
          }
        }
        h(u, s) || y(u, l, s);
      }
      (a === 8 || a === 3) && c.nodeValue !== f.nodeValue && (c.nodeValue = f.nodeValue);
    }
    function y(c, f, s) {
      if (c instanceof HTMLInputElement && f instanceof HTMLInputElement && f.type !== "file") {
        let a = f.value, u = c.value;
        S(c, f, "checked", s), S(c, f, "disabled", s), f.hasAttribute("value") ? u !== a && (v("value", c, "update", s) || (c.setAttribute("value", a), c.value = a)) : v("value", c, "remove", s) || (c.value = "", c.removeAttribute("value"));
      } else if (c instanceof HTMLOptionElement && f instanceof HTMLOptionElement)
        S(c, f, "selected", s);
      else if (c instanceof HTMLTextAreaElement && f instanceof HTMLTextAreaElement) {
        let a = f.value, u = c.value;
        if (v("value", c, "update", s))
          return;
        a !== u && (c.value = a), c.firstChild && c.firstChild.nodeValue !== a && (c.firstChild.nodeValue = a);
      }
    }
    function S(c, f, s, a) {
      const u = f[s], l = c[s];
      if (u !== l) {
        const p = v(
          s,
          c,
          "update",
          a
        );
        p || (c[s] = f[s]), u ? p || c.setAttribute(s, "") : v(s, c, "remove", a) || c.removeAttribute(s);
      }
    }
    function v(c, f, s, a) {
      return c === "value" && a.ignoreActiveValue && f === document.activeElement ? !0 : a.callbacks.beforeAttributeUpdated(c, f, s) === !1;
    }
    function h(c, f) {
      return !!f.ignoreActiveValue && c === document.activeElement && c !== document.body;
    }
    return b;
  })();
  function M(b, w, y, S) {
    if (b.head.block) {
      const v = w.querySelector("head"), h = y.querySelector("head");
      if (v && h) {
        const c = k(v, h, b);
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
  function k(b, w, y) {
    let S = [], v = [], h = [], c = [], f = /* @__PURE__ */ new Map();
    for (const a of w.children)
      f.set(a.outerHTML, a);
    for (const a of b.children) {
      let u = f.has(a.outerHTML), l = y.head.shouldReAppend(a), p = y.head.shouldPreserve(a);
      u || p ? l ? v.push(a) : (f.delete(a.outerHTML), h.push(a)) : y.head.style === "append" ? l && (v.push(a), c.push(a)) : y.head.shouldRemove(a) !== !1 && v.push(a);
    }
    c.push(...f.values());
    let s = [];
    for (const a of c) {
      let u = (
        /** @type {ChildNode} */
        document.createRange().createContextualFragment(a.outerHTML).firstChild
      );
      if (y.callbacks.beforeNodeAdded(u) !== !1) {
        if ("href" in u && u.href || "src" in u && u.src) {
          let l, p = new Promise(function(d) {
            l = d;
          });
          u.addEventListener("load", function() {
            l();
          }), s.push(p);
        }
        b.appendChild(u), y.callbacks.afterNodeAdded(u), S.push(u);
      }
    }
    for (const a of v)
      y.callbacks.beforeNodeRemoved(a) !== !1 && (b.removeChild(a), y.callbacks.afterNodeRemoved(a));
    return y.head.afterHeadMorphed(b, {
      added: S,
      kept: h,
      removed: v
    }), s;
  }
  const E = /* @__PURE__ */ (function() {
    function b(s, a, u) {
      const { persistentIds: l, idMap: p } = c(s, a), d = w(u), g = d.morphStyle || "outerHTML";
      if (!["innerHTML", "outerHTML"].includes(g))
        throw `Do not understand how to morph style ${g}`;
      return {
        target: s,
        newContent: a,
        config: d,
        morphStyle: g,
        ignoreActive: d.ignoreActive,
        ignoreActiveValue: d.ignoreActiveValue,
        restoreFocus: d.restoreFocus,
        idMap: p,
        persistentIds: l,
        pantry: y(),
        activeElementAndParents: S(s),
        callbacks: d.callbacks,
        head: d.head
      };
    }
    function w(s) {
      let a = Object.assign({}, t);
      return Object.assign(a, s), a.callbacks = Object.assign(
        {},
        t.callbacks,
        s.callbacks
      ), a.head = Object.assign({}, t.head, s.head), a;
    }
    function y() {
      const s = document.createElement("div");
      return s.hidden = !0, document.body.insertAdjacentElement("afterend", s), s;
    }
    function S(s) {
      let a = [], u = document.activeElement;
      if ((u == null ? void 0 : u.tagName) !== "BODY" && s.contains(u))
        for (; u && (a.push(u), u !== s); )
          u = u.parentElement;
      return a;
    }
    function v(s) {
      var u;
      let a = Array.from(s.querySelectorAll("[id]"));
      return (u = s.getAttribute) != null && u.call(s, "id") && a.push(s), a;
    }
    function h(s, a, u, l) {
      for (const p of l) {
        const d = (
          /** @type {String} */
          p.getAttribute("id")
        );
        if (a.has(d)) {
          let g = p;
          for (; g; ) {
            let A = s.get(g);
            if (A == null && (A = /* @__PURE__ */ new Set(), s.set(g, A)), A.add(d), g === u) break;
            g = g.parentElement;
          }
        }
      }
    }
    function c(s, a) {
      const u = v(s), l = v(a), p = f(u, l);
      let d = /* @__PURE__ */ new Map();
      h(d, p, s, u);
      const g = a.__idiomorphRoot || a;
      return h(d, p, g, l), { persistentIds: p, idMap: d };
    }
    function f(s, a) {
      let u = /* @__PURE__ */ new Set(), l = /* @__PURE__ */ new Map();
      for (const { id: d, tagName: g } of s)
        l.has(d) ? u.add(d) : l.set(d, g);
      let p = /* @__PURE__ */ new Set();
      for (const { id: d, tagName: g } of a)
        p.has(d) ? u.add(d) : l.get(d) === g && p.add(d);
      for (const d of u)
        p.delete(d);
      return p;
    }
    return b;
  })(), { normalizeElement: L, normalizeParent: O } = /* @__PURE__ */ (function() {
    const b = /* @__PURE__ */ new WeakSet();
    function w(h) {
      return h instanceof Document ? h.documentElement : h;
    }
    function y(h) {
      if (h == null)
        return document.createElement("div");
      if (typeof h == "string")
        return y(v(h));
      if (b.has(
        /** @type {Element} */
        h
      ))
        return (
          /** @type {Element} */
          h
        );
      if (h instanceof Node) {
        if (h.parentNode)
          return (
            /** @type {any} */
            new S(h)
          );
        {
          const c = document.createElement("div");
          return c.append(h), c;
        }
      } else {
        const c = document.createElement("div");
        for (const f of [...h])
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
          (f, s) => {
            if (s instanceof Element) {
              s.matches(c) && f.push(s);
              const a = s.querySelectorAll(c);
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
    function v(h) {
      let c = new DOMParser(), f = h.replace(
        /<svg(\s[^>]*>|>)([\s\S]*?)<\/svg>/gim,
        ""
      );
      if (f.match(/<\/html>/) || f.match(/<\/head>/) || f.match(/<\/body>/)) {
        let s = c.parseFromString(h, "text/html");
        if (f.match(/<\/html>/))
          return b.add(s), s;
        {
          let a = s.firstChild;
          return a && b.add(a), a;
        }
      } else {
        let a = (
          /** @type {HTMLTemplateElement} */
          c.parseFromString(
            "<body><template>" + h + "</template></body>",
            "text/html"
          ).body.querySelector("template").content
        );
        return b.add(a), a;
      }
    }
    return { normalizeElement: w, normalizeParent: y };
  })();
  return {
    morph: n,
    defaults: t
  };
})();
const B = /* @__PURE__ */ new Map();
function Q(e, t, n = {}) {
  pe(e), T("Morph", `morphing ${e.tagName}, ${t.length} chars`), he.morph(e, t, {
    morphStyle: n.morphStyle ?? "innerHTML",
    callbacks: {
      beforeNodeMorphed(r, o) {
        return r instanceof Element ? !r.hasAttribute("data-mango-persist") : !0;
      },
      afterNodeMorphed(r, o) {
        if (o instanceof Element && o.id && B.has(o.id)) {
          const i = B.get(o.id);
          o.dataset._mangoRestoredState = JSON.stringify(i), B.delete(o.id);
        }
      }
    }
  }), B.clear();
}
function pe(e) {
  const t = e.querySelectorAll("[x-data][id]");
  for (const n of t) {
    const r = n._x_dataStack;
    r && r.length > 0 && B.set(n.id, { ...r[0] });
  }
}
function me(e) {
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
function ge() {
  const e = {
    ...history.state || {},
    _mangoScroll: { x: window.scrollX, y: window.scrollY }
  };
  history.replaceState(e, "");
}
function be() {
  var t;
  const e = (t = history.state) == null ? void 0 : t._mangoScroll;
  e && (T("Scroll", `restoring to ${e.x}, ${e.y}`), window.scrollTo(e.x, e.y));
}
function ye(e) {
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
async function ve(e) {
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
const Z = /* @__PURE__ */ new Map(), P = /* @__PURE__ */ new Set();
let V = null;
function Se() {
  const e = R.prefetch;
  T("Prefetch", `strategy: ${e}`), e !== "none" && (e === "viewport" ? Me() : e === "hover" && ke());
}
function Ae(e) {
  return Z.get(e) ?? null;
}
function we() {
  R.prefetch === "viewport" && V && ee();
}
function Me() {
  V = new IntersectionObserver(
    (e) => {
      for (const t of e)
        if (t.isIntersecting) {
          const n = t.target, r = n.href;
          setTimeout(() => {
            t.isIntersecting && te(r);
          }, 100), V.unobserve(n);
        }
    },
    { rootMargin: "0px" }
  ), ee();
}
function ee() {
  if (!V) return;
  const e = document.querySelectorAll("a[href]");
  for (const t of e)
    ne(t) && !P.has(t.href) && V.observe(t);
}
function ke() {
  document.addEventListener("mouseover", (e) => {
    var o, i;
    const t = (i = (o = e.target).closest) == null ? void 0 : i.call(o, "a[href]");
    if (!t || !ne(t)) return;
    const n = t.href;
    if (P.has(n)) return;
    const r = setTimeout(() => te(n), 65);
    t.addEventListener("mouseout", () => clearTimeout(r), { once: !0 });
  });
}
async function te(e) {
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
        Z.set(e, n);
      }
    } catch {
      P.delete(e);
    }
  }
}
function ne(e) {
  return e.origin === location.origin && !e.hasAttribute("download") && !e.hasAttribute("target") && !e.hasAttribute("data-mango-no-spa") && !e.href.startsWith("mailto:") && !e.href.startsWith("tel:");
}
let q = null;
function Te() {
  R.spaEnabled && (document.addEventListener("click", Ee), window.addEventListener("popstate", Oe), T("Router", "initialized"));
}
function Ee(e) {
  var o, i;
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)
    return;
  const t = (i = (o = e.target).closest) == null ? void 0 : i.call(o, "a[href]");
  if (!t || !xe(t)) return;
  e.preventDefault();
  const n = t.href, r = t.hasAttribute("data-mango-no-scroll");
  U(n, { pushState: !0, scroll: !r });
}
function xe(e) {
  if (e.origin !== location.origin || e.hasAttribute("download") || e.hasAttribute("data-mango-no-spa") || e.target && e.target !== "_self") return !1;
  const t = e.getAttribute("href") || "";
  return !(t.startsWith("mailto:") || t.startsWith("tel:") || t.startsWith("javascript:") || t.startsWith("#"));
}
async function U(e, t = {}) {
  const { pushState: n = !0, scroll: r = !0 } = t;
  q == null || q.abort(), q = new AbortController();
  const o = q.signal;
  C("navigate:start", e), T("Router", `navigating to ${e}`);
  try {
    ge();
    let i = Ae(e);
    if (!i) {
      const m = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin",
        signal: o
      });
      if (!m.ok) {
        location.href = e;
        return;
      }
      i = await m.text();
    }
    if (o.aborted) return;
    await ve(() => {
      const m = document.querySelector("main") || document.body;
      Q(m, i);
    }), n && history.pushState({ _mangoflow: !0 }, "", e), r && ye(e), C("navigate:end", e), we(), T("Router", `navigation complete: ${e}`);
  } catch (i) {
    if (i.name === "AbortError") {
      T("Router", "navigation aborted");
      return;
    }
    T("Router", `navigation failed, falling back: ${i}`), location.href = e;
  }
}
function Oe(e) {
  const t = location.href;
  T("Router", `popstate: ${t}`), U(t, { pushState: !1, scroll: !1 }).then(() => {
    be();
  });
}
let z = null;
function $e(e) {
  z = e;
}
const _ = /* @__PURE__ */ new Map();
function re(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const n of t)
    _.has(n) || Le(n);
  T("Reactive", `initialized ${t.length} scope(s)`);
}
function et(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const n of t)
    Re(n);
}
function se(e = document.body) {
  for (const [t, n] of _)
    document.contains(t) || (oe(n), _.delete(t));
  re(e);
}
de("navigate:end", () => se());
function Le(e) {
  const t = e.getAttribute("x-data") || "{}";
  let n;
  const r = e.id ? me(e.id) : null;
  try {
    n = r ?? ae(t, {});
  } catch (O) {
    H("Reactive", `Error evaluating x-data="${t}":`, O), n = {};
  }
  let o = e.parentElement, i = null;
  for (; o; ) {
    if (_.has(o)) {
      i = _.get(o);
      break;
    }
    o = o.parentElement;
  }
  const m = {}, M = [], k = je(n, () => {
    Be(E);
  }), E = { el: e, data: n, proxy: k, refs: m, cleanups: M, parent: i };
  _.set(e, E), Pe(e, m), ie(e, E);
  const L = e.getAttribute("x-init");
  if (L)
    try {
      I(L, E);
    } catch (O) {
      H("Reactive", `Error in x-init="${L}":`, O);
    }
  return E;
}
function Re(e) {
  const t = _.get(e);
  t && (oe(t), _.delete(e));
}
function oe(e) {
  for (const t of e.cleanups)
    try {
      t();
    } catch {
    }
  e.cleanups.length = 0;
}
function je(e, t) {
  return new Proxy(e, {
    set(n, r, o) {
      const i = n[r];
      return n[r] = o, i !== o && queueMicrotask(t), !0;
    },
    get(n, r) {
      return n[r];
    }
  });
}
function ie(e, t) {
  const n = document.createTreeWalker(e, NodeFilter.SHOW_ELEMENT);
  let r = e;
  for (; r; ) {
    if (r instanceof HTMLElement) {
      if (r !== e && r.hasAttribute("x-data")) {
        r = n.nextSibling();
        continue;
      }
      _e(r, t);
    }
    r = n.nextNode();
  }
}
function _e(e, t) {
  for (const n of Array.from(e.attributes)) {
    const r = n.name, o = n.value;
    if (r === "x-text")
      Ce(e, o, t);
    else if (r === "x-html.trusted")
      He(e, o, t);
    else if (r === "x-show")
      Ie(e, o, t);
    else if (r === "x-model")
      qe(e, o, t);
    else if (r === "x-ref")
      t.refs[o] = e;
    else if (r.startsWith("x-bind:") || r.startsWith(":")) {
      const i = r.startsWith(":") ? r.slice(1) : r.slice(7);
      Ne(e, i, o, t);
    } else if (r.startsWith("x-on:") || r.startsWith("@")) {
      const i = r.startsWith("@") ? r.slice(1) : r.slice(5);
      Fe(e, i, o, t);
    } else r === "x-action" && Promise.resolve().then(() => Je).then(({ bindAction: i }) => {
      i(e, o, t.proxy);
    });
  }
}
function Ce(e, t, n) {
  const r = () => {
    try {
      e.textContent = String(I(t, n) ?? "");
    } catch {
    }
  };
  n.cleanups.push(D()), r();
}
function He(e, t, n) {
  const r = () => {
    try {
      e.innerHTML = String(I(t, n) ?? "");
    } catch {
    }
  };
  n.cleanups.push(D()), r();
}
function Ie(e, t, n) {
  const r = e.style.display, o = () => {
    try {
      const i = I(t, n);
      e.style.display = i ? r : "none";
    } catch {
    }
  };
  n.cleanups.push(D()), o();
}
function Ne(e, t, n, r) {
  const o = () => {
    try {
      const i = I(n, r);
      if (t === "class" && typeof i == "object" && i !== null)
        for (const [m, M] of Object.entries(i))
          e.classList.toggle(m, !!M);
      else typeof i == "boolean" ? i ? e.setAttribute(t, "") : e.removeAttribute(t) : e.setAttribute(t, String(i ?? ""));
    } catch {
    }
  };
  r.cleanups.push(D()), o();
}
function Fe(e, t, n, r) {
  const o = t.split("."), i = o[0], m = new Set(o.slice(1)), M = (k) => {
    if (m.has("prevent") && k.preventDefault(), m.has("stop") && k.stopPropagation(), !(k instanceof KeyboardEvent && (m.has("enter") && k.key !== "Enter" || m.has("escape") && k.key !== "Escape" || m.has("space") && k.key !== " ")))
      try {
        I(n, r, { $event: k, $el: e });
      } catch (E) {
        H("Reactive", `Error in @${t}="${n}":`, E);
      }
  };
  e.addEventListener(i, M), r.cleanups.push(() => e.removeEventListener(i, M));
}
function qe(e, t, n) {
  const r = () => {
    try {
      const m = I(t, n);
      e.type === "checkbox" ? e.checked = !!m : e.value = String(m ?? "");
    } catch {
    }
  }, o = () => {
    try {
      const m = e.type === "checkbox" ? e.checked : e.value;
      n.proxy[t] = m;
    } catch {
    }
  }, i = e.type === "checkbox" || e.tagName === "SELECT" ? "change" : "input";
  e.addEventListener(i, o), n.cleanups.push(() => e.removeEventListener(i, o)), n.cleanups.push(D()), r();
}
function Be(e) {
  ie(e.el, e);
}
function D(e, t) {
  return () => {
  };
}
function Pe(e, t) {
  const n = e.querySelectorAll("[x-ref]");
  for (const r of n) {
    const o = r.getAttribute("x-ref");
    t[o] = r;
  }
}
function I(e, t, n = {}) {
  const r = Ve(t, n);
  return ae(e, r);
}
function Ve(e, t = {}) {
  const n = [];
  let r = e;
  for (; r; )
    n.unshift(r), r = r.parent;
  const o = {};
  for (const i of n)
    Object.assign(o, i.proxy);
  return o.$el = e.el, o.$refs = e.refs, o.$dispatch = (i, m) => {
    e.el.dispatchEvent(new CustomEvent(i, { detail: m, bubbles: !0 }));
  }, o.$nextTick = (i) => queueMicrotask(i), o.$store = new Proxy(
    {},
    {
      get(i, m) {
        return z == null ? void 0 : z(m);
      }
    }
  ), Object.assign(o, t), o;
}
function ae(e, t) {
  if (/\b(eval|Function|import|require|fetch|XMLHttpRequest|document\.|window\.)\b/.test(e))
    throw new Error(`Blocked expression: "${e}" contains forbidden patterns`);
  const r = Object.keys(t), o = Object.values(t);
  try {
    return new Function(...r, `return (${e})`)(...o);
  } catch {
    try {
      new Function(...r, e)(...o);
      return;
    } catch (i) {
      throw new Error(
        `Expression error: "${e}" — ${i.message}`
      );
    }
  }
}
function De() {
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
async function J(e, t = {}, n = {}) {
  const r = `/_mango/action/${e}`;
  T("Action", `calling ${e}`, t), C("action:start", e, t);
  try {
    const o = await fetch(r, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": De(),
        "X-MangoFlow-SPA": "true"
      },
      credentials: "same-origin",
      body: JSON.stringify({ params: t })
    }), i = await o.json();
    return o.ok ? (i.toast && (C("toast", i.toast), ze(i.toast)), i.redirect && U(i.redirect), i.fragment && n.element && Q(n.element, i.fragment), i.store_updates && Promise.resolve().then(() => Ge).then(({ storeManager: m }) => {
      for (const [M, k] of Object.entries(i.store_updates))
        m.applyUpdate(M, k);
    }), C("action:success", e, i), T("Action", `${e} completed`, i.status), i) : (C("action:error", e, i), i);
  } catch (o) {
    const i = {
      status: "error",
      data: { message: o.message }
    };
    return C("action:error", e, i), H("Action", `${e} failed:`, o), i;
  }
}
function We(e, t, n) {
  const r = e.getAttribute("x-params"), o = e.getAttribute("x-confirm"), i = e.getAttribute("x-loading"), m = e.getAttribute("x-on:success"), M = e.getAttribute("x-on:error"), k = e.getAttribute("x-optimistic"), E = e.tagName === "FORM", L = E ? "submit" : "click", O = async (b) => {
    if (b.preventDefault(), o && !confirm(o)) return;
    let w = {};
    if (r)
      try {
        w = JSON.parse(r);
      } catch {
        try {
          w = new Function(...Object.keys(n), `return (${r})`)(...Object.values(n));
        } catch {
          H("Action", `Invalid x-params: ${r}`);
        }
      }
    if (E) {
      const h = new FormData(e);
      for (const [c, f] of h.entries())
        typeof f == "string" && (w[c] = f);
    }
    const y = e.innerHTML, S = e.disabled;
    i && (e.tagName === "BUTTON" || e.tagName === "INPUT") && (e.disabled = !0, e.tagName === "BUTTON" && (e.textContent = i)), e.setAttribute("data-loading", "true");
    let v = null;
    if (k)
      try {
        v = JSON.parse(k), Object.assign(n, v);
      } catch {
      }
    try {
      const h = await J(t, w, { element: e });
      if (h.status === "success" || h.status === "redirect") {
        if (m)
          try {
            const c = { ...n, $event: { detail: h.data } };
            new Function(
              ...Object.keys(c),
              m
            )(...Object.values(c));
          } catch {
          }
        h.data && Object.assign(n, h.data);
      } else {
        if (M)
          try {
            const c = { ...n, $event: { detail: h } };
            new Function(
              ...Object.keys(c),
              M
            )(...Object.values(c));
          } catch {
          }
        h.errors && E && Ue(e, h.errors);
      }
    } finally {
      e.removeAttribute("data-loading"), i && (e.tagName === "BUTTON" && (e.innerHTML = y), e.disabled = S);
    }
  };
  e.addEventListener(L, O);
}
function ze(e) {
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
function Ue(e, t) {
  var n;
  e.querySelectorAll(".mango-field-error").forEach((r) => r.remove());
  for (const [r, o] of Object.entries(t)) {
    const i = e.querySelector(
      `[name="${r}"]`
    );
    if (!i) continue;
    const m = document.createElement("div");
    m.className = "mango-field-error", m.style.cssText = "color:#ef4444;font-size:0.8rem;margin-top:0.25rem;", m.textContent = o.join(". "), (n = i.parentElement) == null || n.appendChild(m), i.setAttribute("aria-invalid", "true");
  }
}
const Je = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  bindAction: We,
  callAction: J
}, Symbol.toStringTag, { value: "Module" }));
class Xe {
  constructor() {
    j(this, "stores", /* @__PURE__ */ new Map());
    j(this, "definitions", /* @__PURE__ */ new Map());
  }
  register(t) {
    this.definitions.set(t.name, t);
    const n = new Ke(t);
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
      for (const [o, i] of Object.entries(n))
        o.startsWith("_") || (r.state[o] = i);
    r.notifyChange(), T("Store", `updated: ${t}`, n);
  }
  getAll() {
    const t = {};
    for (const [n, r] of this.stores)
      t[n] = { ...r.state };
    return t;
  }
}
class Ke {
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
        const i = t.def.mutations.find((M) => M.name === o);
        if (i)
          return (...M) => {
            t.executeMutation(i.op, i.field, i, M[0]), t.notifyChange();
          };
        const m = t.def.computeds.find((M) => M.name === o);
        return m ? t.evaluateComputed(m) : t.state[o];
      },
      set(r, o, i) {
        return t.state[o] = i, t.notifyChange(), !0;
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
        const i = r.by ?? "id", m = this.state[n];
        this.state[n] = m.filter((M) => M[i] !== o);
        break;
      }
      case "update_where": {
        const i = r.match ?? "id", m = r.set ?? "", k = this.state[n].find((E) => E[i] === o);
        k && m && (k[m] = o);
        break;
      }
      case "sort": {
        const i = r.by ?? "", m = r.desc ?? !1;
        this.state[n].sort((k, E) => {
          const L = i ? k[i] : String(k), O = i ? E[i] : String(E);
          return m ? O.localeCompare(L) : L.localeCompare(O);
        });
        break;
      }
      case "clear_all":
        for (const i of Object.keys(this.defaults))
          this.state[i] = structuredClone(this.defaults[i]);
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
        return Array.isArray(n) ? t.expression ? n.reduce((r, o) => r + K(t.expression, o), 0) : n.reduce((r, o) => r + o, 0) : 0;
      case "count":
        return Array.isArray(n) ? n.length : 0;
      case "count_where":
        return Array.isArray(n) ? n.filter(
          (r) => Ye(t.expression, r)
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
        return K(t.expression, this.state);
      case "format": {
        let r = t.expression;
        for (const [o, i] of Object.entries(this.state))
          r = r.replace(`{${o}}`, String(i ?? ""));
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
function K(e, t) {
  const n = ce(e);
  try {
    const r = Object.keys(t), o = Object.values(t);
    return new Function(...r, `return (${n})`)(...o);
  } catch {
    return 0;
  }
}
function Ye(e, t) {
  const n = ce(e);
  try {
    const r = Object.keys(t), o = Object.values(t);
    return new Function(...r, `return !!(${n})`)(...o);
  } catch {
    return !1;
  }
}
function ce(e) {
  let t = e;
  return t = t.replace(/\bTrue\b/g, "true"), t = t.replace(/\bFalse\b/g, "false"), t = t.replace(/\bNone\b/g, "null"), t = t.replace(/\band\b/g, "&&"), t = t.replace(/\bor\b/g, "||"), t = t.replace(/\bnot\b/g, "!"), t = t.replace(/\b==\b/g, "==="), t = t.replace(/\b!=\b/g, "!=="), t = t.replace(/\blen\((\w+)\)/g, "$1.length"), t = t.replace(/\babs\(([^)]+)\)/g, "Math.abs($1)"), t = t.replace(/\bround\(([^)]+)\)/g, "Math.round($1)"), t;
}
const N = new Xe();
function ue() {
  const e = document.querySelector(
    "script[data-mango-store-defs]"
  );
  if (e)
    try {
      const n = JSON.parse(e.textContent || "{}");
      for (const [r, o] of Object.entries(n))
        N.register(o);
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
        N.applyUpdate(r, o);
    } catch {
    }
  T("Store", `initialized ${Object.keys(N.getAll()).length} store(s)`);
}
function X(e) {
  return N.get(e);
}
const Ge = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  getStore: X,
  initStores: ue,
  storeManager: N
}, Symbol.toStringTag, { value: "Module" }));
function Y() {
  const e = document.querySelector(
    "script[data-mangoflow-config]"
  );
  if (e)
    try {
      const t = JSON.parse(e.textContent || "{}");
      G(t);
    } catch {
    }
  T("Core", `MangoFlow runtime v0.1.0 (debug=${R.debug})`), ue(), $e(X), Te(), re(), Se(), T("Core", "all modules initialized");
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", Y) : Y();
const Qe = {
  navigate: U,
  action: J,
  store: X,
  stores: N,
  refresh: se,
  config: R,
  configure: G,
  get debug() {
    return R.debug;
  },
  set debug(e) {
    R.debug = !!e;
  }
};
window.MangoFlow = Qe;
export {
  Qe as MangoFlow,
  et as destroyReactive,
  re as initReactive,
  U as navigateTo,
  se as refreshReactive
};
//# sourceMappingURL=mangoflow.esm.js.map

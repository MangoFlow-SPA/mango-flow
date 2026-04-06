const O = {
  prefetch: "viewport",
  debug: !1,
  spaEnabled: !0
};
function U(e) {
  Object.assign(O, e);
}
const D = /* @__PURE__ */ new Map();
function re(e, t) {
  D.has(e) || D.set(e, /* @__PURE__ */ new Set()), D.get(e).add(t);
}
function I(e, ...t) {
  var i;
  (i = D.get(e)) == null || i.forEach((s) => {
    try {
      s(...t);
    } catch (u) {
      console.error(`[MangoFlow] Error in event handler for '${e}':`, u);
    }
  });
}
function M(e, ...t) {
  O.debug && console.log(`[MangoFlow:${e}]`, ...t);
}
function q(e, ...t) {
  console.warn(`[MangoFlow:${e}]`, ...t);
}
var ie = (function() {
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
      shouldPreserve: (g) => g.getAttribute("im-preserve") === "true",
      shouldReAppend: (g) => g.getAttribute("im-re-append") === "true",
      shouldRemove: e,
      afterHeadMorphed: e
    },
    restoreFocus: !0
  };
  function i(g, w, b = {}) {
    g = H(g);
    const S = $(w), y = E(g, S, b), h = u(y, () => L(
      y,
      g,
      S,
      /** @param {MorphContext} ctx */
      (o) => o.morphStyle === "innerHTML" ? (c(o, g, S), Array.from(g.childNodes)) : s(o, g, S)
    ));
    return y.pantry.remove(), h;
  }
  function s(g, w, b) {
    const S = $(w);
    return c(
      g,
      S,
      b,
      // these two optional params are the secret sauce
      w,
      // start point for iteration
      w.nextSibling
      // end point for iteration
    ), Array.from(S.childNodes);
  }
  function u(g, w) {
    var f;
    if (!g.config.restoreFocus) return w();
    let b = (
      /** @type {HTMLInputElement|HTMLTextAreaElement|null} */
      document.activeElement
    );
    if (!(b instanceof HTMLInputElement || b instanceof HTMLTextAreaElement))
      return w();
    const { id: S, selectionStart: y, selectionEnd: h } = b, o = w();
    return S && S !== ((f = document.activeElement) == null ? void 0 : f.getAttribute("id")) && (b = g.target.querySelector(`[id="${S}"]`), b == null || b.focus()), b && !b.selectionEnd && h && b.setSelectionRange(y, h), o;
  }
  const c = /* @__PURE__ */ (function() {
    function g(n, r, a, l = null, m = null) {
      r instanceof HTMLTemplateElement && a instanceof HTMLTemplateElement && (r = r.content, a = a.content), l || (l = r.firstChild);
      for (const d of a.childNodes) {
        if (l && l != m) {
          const A = b(
            n,
            d,
            l,
            m
          );
          if (A) {
            A !== l && y(n, l, A), v(A, d, n), l = A.nextSibling;
            continue;
          }
        }
        if (d instanceof Element) {
          const A = (
            /** @type {String} */
            d.getAttribute("id")
          );
          if (n.persistentIds.has(A)) {
            const k = h(
              r,
              A,
              l,
              n
            );
            v(k, d, n), l = k.nextSibling;
            continue;
          }
        }
        const p = w(
          r,
          d,
          l,
          n
        );
        p && (l = p.nextSibling);
      }
      for (; l && l != m; ) {
        const d = l;
        l = l.nextSibling, S(n, d);
      }
    }
    function w(n, r, a, l) {
      if (l.callbacks.beforeNodeAdded(r) === !1) return null;
      if (l.idMap.has(r)) {
        const m = document.createElement(
          /** @type {Element} */
          r.tagName
        );
        return n.insertBefore(m, a), v(m, r, l), l.callbacks.afterNodeAdded(m), m;
      } else {
        const m = document.importNode(r, !0);
        return n.insertBefore(m, a), l.callbacks.afterNodeAdded(m), m;
      }
    }
    const b = /* @__PURE__ */ (function() {
      function n(l, m, d, p) {
        let A = null, k = m.nextSibling, F = 0, R = d;
        for (; R && R != p; ) {
          if (a(R, m)) {
            if (r(l, R, m))
              return R;
            A === null && (l.idMap.has(R) || (A = R));
          }
          if (A === null && k && a(R, k) && (F++, k = k.nextSibling, F >= 2 && (A = void 0)), l.activeElementAndParents.includes(R)) break;
          R = R.nextSibling;
        }
        return A || null;
      }
      function r(l, m, d) {
        let p = l.idMap.get(m), A = l.idMap.get(d);
        if (!A || !p) return !1;
        for (const k of p)
          if (A.has(k))
            return !0;
        return !1;
      }
      function a(l, m) {
        var A, k, F;
        const d = (
          /** @type {Element} */
          l
        ), p = (
          /** @type {Element} */
          m
        );
        return d.nodeType === p.nodeType && d.tagName === p.tagName && // If oldElt has an `id` with possible state and it doesn't match newElt.id then avoid morphing.
        // We'll still match an anonymous node with an IDed newElt, though, because if it got this far,
        // its not persistent, and new nodes can't have any hidden state.
        // We can't use .id because of form input shadowing, and we can't count on .getAttribute's presence because it could be a document-fragment
        (!((A = d.getAttribute) != null && A.call(d, "id")) || ((k = d.getAttribute) == null ? void 0 : k.call(d, "id")) === ((F = p.getAttribute) == null ? void 0 : F.call(p, "id")));
      }
      return n;
    })();
    function S(n, r) {
      var a;
      if (n.idMap.has(r))
        f(n.pantry, r, null);
      else {
        if (n.callbacks.beforeNodeRemoved(r) === !1) return;
        (a = r.parentNode) == null || a.removeChild(r), n.callbacks.afterNodeRemoved(r);
      }
    }
    function y(n, r, a) {
      let l = r;
      for (; l && l !== a; ) {
        let m = (
          /** @type {Node} */
          l
        );
        l = l.nextSibling, S(n, m);
      }
      return l;
    }
    function h(n, r, a, l) {
      var d, p;
      const m = (
        /** @type {Element} - will always be found */
        // ctx.target.id unsafe because of form input shadowing
        // ctx.target could be a document fragment which doesn't have `getAttribute`
        ((p = (d = l.target).getAttribute) == null ? void 0 : p.call(d, "id")) === r && l.target || l.target.querySelector(`[id="${r}"]`) || l.pantry.querySelector(`[id="${r}"]`)
      );
      return o(m, l), f(n, m, a), m;
    }
    function o(n, r) {
      const a = (
        /** @type {String} */
        n.getAttribute("id")
      );
      for (; n = n.parentNode; ) {
        let l = r.idMap.get(n);
        l && (l.delete(a), l.size || r.idMap.delete(n));
      }
    }
    function f(n, r, a) {
      if (n.moveBefore)
        try {
          n.moveBefore(r, a);
        } catch {
          n.insertBefore(r, a);
        }
      else
        n.insertBefore(r, a);
    }
    return g;
  })(), v = /* @__PURE__ */ (function() {
    function g(o, f, n) {
      return n.ignoreActive && o === document.activeElement ? null : (n.callbacks.beforeNodeMorphed(o, f) === !1 || (o instanceof HTMLHeadElement && n.head.ignore || (o instanceof HTMLHeadElement && n.head.style !== "morph" ? T(
        o,
        /** @type {HTMLHeadElement} */
        f,
        n
      ) : (w(o, f, n), h(o, n) || c(n, o, f))), n.callbacks.afterNodeMorphed(o, f)), o);
    }
    function w(o, f, n) {
      let r = f.nodeType;
      if (r === 1) {
        const a = (
          /** @type {Element} */
          o
        ), l = (
          /** @type {Element} */
          f
        ), m = a.attributes, d = l.attributes;
        for (const p of d)
          y(p.name, a, "update", n) || a.getAttribute(p.name) !== p.value && a.setAttribute(p.name, p.value);
        for (let p = m.length - 1; 0 <= p; p--) {
          const A = m[p];
          if (A && !l.hasAttribute(A.name)) {
            if (y(A.name, a, "remove", n))
              continue;
            a.removeAttribute(A.name);
          }
        }
        h(a, n) || b(a, l, n);
      }
      (r === 8 || r === 3) && o.nodeValue !== f.nodeValue && (o.nodeValue = f.nodeValue);
    }
    function b(o, f, n) {
      if (o instanceof HTMLInputElement && f instanceof HTMLInputElement && f.type !== "file") {
        let r = f.value, a = o.value;
        S(o, f, "checked", n), S(o, f, "disabled", n), f.hasAttribute("value") ? a !== r && (y("value", o, "update", n) || (o.setAttribute("value", r), o.value = r)) : y("value", o, "remove", n) || (o.value = "", o.removeAttribute("value"));
      } else if (o instanceof HTMLOptionElement && f instanceof HTMLOptionElement)
        S(o, f, "selected", n);
      else if (o instanceof HTMLTextAreaElement && f instanceof HTMLTextAreaElement) {
        let r = f.value, a = o.value;
        if (y("value", o, "update", n))
          return;
        r !== a && (o.value = r), o.firstChild && o.firstChild.nodeValue !== r && (o.firstChild.nodeValue = r);
      }
    }
    function S(o, f, n, r) {
      const a = f[n], l = o[n];
      if (a !== l) {
        const m = y(
          n,
          o,
          "update",
          r
        );
        m || (o[n] = f[n]), a ? m || o.setAttribute(n, "") : y(n, o, "remove", r) || o.removeAttribute(n);
      }
    }
    function y(o, f, n, r) {
      return o === "value" && r.ignoreActiveValue && f === document.activeElement ? !0 : r.callbacks.beforeAttributeUpdated(o, f, n) === !1;
    }
    function h(o, f) {
      return !!f.ignoreActiveValue && o === document.activeElement && o !== document.body;
    }
    return g;
  })();
  function L(g, w, b, S) {
    if (g.head.block) {
      const y = w.querySelector("head"), h = b.querySelector("head");
      if (y && h) {
        const o = T(y, h, g);
        return Promise.all(o).then(() => {
          const f = Object.assign(g, {
            head: {
              block: !1,
              ignore: !0
            }
          });
          return S(f);
        });
      }
    }
    return S(g);
  }
  function T(g, w, b) {
    let S = [], y = [], h = [], o = [], f = /* @__PURE__ */ new Map();
    for (const r of w.children)
      f.set(r.outerHTML, r);
    for (const r of g.children) {
      let a = f.has(r.outerHTML), l = b.head.shouldReAppend(r), m = b.head.shouldPreserve(r);
      a || m ? l ? y.push(r) : (f.delete(r.outerHTML), h.push(r)) : b.head.style === "append" ? l && (y.push(r), o.push(r)) : b.head.shouldRemove(r) !== !1 && y.push(r);
    }
    o.push(...f.values());
    let n = [];
    for (const r of o) {
      let a = (
        /** @type {ChildNode} */
        document.createRange().createContextualFragment(r.outerHTML).firstChild
      );
      if (b.callbacks.beforeNodeAdded(a) !== !1) {
        if ("href" in a && a.href || "src" in a && a.src) {
          let l, m = new Promise(function(d) {
            l = d;
          });
          a.addEventListener("load", function() {
            l();
          }), n.push(m);
        }
        g.appendChild(a), b.callbacks.afterNodeAdded(a), S.push(a);
      }
    }
    for (const r of y)
      b.callbacks.beforeNodeRemoved(r) !== !1 && (g.removeChild(r), b.callbacks.afterNodeRemoved(r));
    return b.head.afterHeadMorphed(g, {
      added: S,
      kept: h,
      removed: y
    }), n;
  }
  const E = /* @__PURE__ */ (function() {
    function g(n, r, a) {
      const { persistentIds: l, idMap: m } = o(n, r), d = w(a), p = d.morphStyle || "outerHTML";
      if (!["innerHTML", "outerHTML"].includes(p))
        throw `Do not understand how to morph style ${p}`;
      return {
        target: n,
        newContent: r,
        config: d,
        morphStyle: p,
        ignoreActive: d.ignoreActive,
        ignoreActiveValue: d.ignoreActiveValue,
        restoreFocus: d.restoreFocus,
        idMap: m,
        persistentIds: l,
        pantry: b(),
        activeElementAndParents: S(n),
        callbacks: d.callbacks,
        head: d.head
      };
    }
    function w(n) {
      let r = Object.assign({}, t);
      return Object.assign(r, n), r.callbacks = Object.assign(
        {},
        t.callbacks,
        n.callbacks
      ), r.head = Object.assign({}, t.head, n.head), r;
    }
    function b() {
      const n = document.createElement("div");
      return n.hidden = !0, document.body.insertAdjacentElement("afterend", n), n;
    }
    function S(n) {
      let r = [], a = document.activeElement;
      if ((a == null ? void 0 : a.tagName) !== "BODY" && n.contains(a))
        for (; a && (r.push(a), a !== n); )
          a = a.parentElement;
      return r;
    }
    function y(n) {
      var a;
      let r = Array.from(n.querySelectorAll("[id]"));
      return (a = n.getAttribute) != null && a.call(n, "id") && r.push(n), r;
    }
    function h(n, r, a, l) {
      for (const m of l) {
        const d = (
          /** @type {String} */
          m.getAttribute("id")
        );
        if (r.has(d)) {
          let p = m;
          for (; p; ) {
            let A = n.get(p);
            if (A == null && (A = /* @__PURE__ */ new Set(), n.set(p, A)), A.add(d), p === a) break;
            p = p.parentElement;
          }
        }
      }
    }
    function o(n, r) {
      const a = y(n), l = y(r), m = f(a, l);
      let d = /* @__PURE__ */ new Map();
      h(d, m, n, a);
      const p = r.__idiomorphRoot || r;
      return h(d, m, p, l), { persistentIds: m, idMap: d };
    }
    function f(n, r) {
      let a = /* @__PURE__ */ new Set(), l = /* @__PURE__ */ new Map();
      for (const { id: d, tagName: p } of n)
        l.has(d) ? a.add(d) : l.set(d, p);
      let m = /* @__PURE__ */ new Set();
      for (const { id: d, tagName: p } of r)
        m.has(d) ? a.add(d) : l.get(d) === p && m.add(d);
      for (const d of a)
        m.delete(d);
      return m;
    }
    return g;
  })(), { normalizeElement: H, normalizeParent: $ } = /* @__PURE__ */ (function() {
    const g = /* @__PURE__ */ new WeakSet();
    function w(h) {
      return h instanceof Document ? h.documentElement : h;
    }
    function b(h) {
      if (h == null)
        return document.createElement("div");
      if (typeof h == "string")
        return b(y(h));
      if (g.has(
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
          const o = document.createElement("div");
          return o.append(h), o;
        }
      } else {
        const o = document.createElement("div");
        for (const f of [...h])
          o.append(f);
        return o;
      }
    }
    class S {
      /** @param {Node} node */
      constructor(o) {
        this.originalNode = o, this.realParentNode = /** @type {Element} */
        o.parentNode, this.previousSibling = o.previousSibling, this.nextSibling = o.nextSibling;
      }
      /** @returns {Node[]} */
      get childNodes() {
        const o = [];
        let f = this.previousSibling ? this.previousSibling.nextSibling : this.realParentNode.firstChild;
        for (; f && f != this.nextSibling; )
          o.push(f), f = f.nextSibling;
        return o;
      }
      /**
       * @param {string} selector
       * @returns {Element[]}
       */
      querySelectorAll(o) {
        return this.childNodes.reduce(
          (f, n) => {
            if (n instanceof Element) {
              n.matches(o) && f.push(n);
              const r = n.querySelectorAll(o);
              for (let a = 0; a < r.length; a++)
                f.push(r[a]);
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
      insertBefore(o, f) {
        return this.realParentNode.insertBefore(o, f);
      }
      /**
       * @param {Node} node
       * @param {Node} referenceNode
       * @returns {Node}
       */
      moveBefore(o, f) {
        return this.realParentNode.moveBefore(o, f);
      }
      /**
       * for later use with populateIdMapWithTree to halt upwards iteration
       * @returns {Node}
       */
      get __idiomorphRoot() {
        return this.originalNode;
      }
    }
    function y(h) {
      let o = new DOMParser(), f = h.replace(
        /<svg(\s[^>]*>|>)([\s\S]*?)<\/svg>/gim,
        ""
      );
      if (f.match(/<\/html>/) || f.match(/<\/head>/) || f.match(/<\/body>/)) {
        let n = o.parseFromString(h, "text/html");
        if (f.match(/<\/html>/))
          return g.add(n), n;
        {
          let r = n.firstChild;
          return r && g.add(r), r;
        }
      } else {
        let r = (
          /** @type {HTMLTemplateElement} */
          o.parseFromString(
            "<body><template>" + h + "</template></body>",
            "text/html"
          ).body.querySelector("template").content
        );
        return g.add(r), r;
      }
    }
    return { normalizeElement: w, normalizeParent: b };
  })();
  return {
    morph: i,
    defaults: t
  };
})();
const j = /* @__PURE__ */ new Map();
function J(e, t, i = {}) {
  oe(e), M("Morph", `morphing ${e.tagName}, ${t.length} chars`), ie.morph(e, t, {
    morphStyle: i.morphStyle ?? "innerHTML",
    callbacks: {
      beforeNodeMorphed(s, u) {
        return s instanceof Element ? !s.hasAttribute("data-mango-persist") : !0;
      },
      afterNodeMorphed(s, u) {
        if (u instanceof Element && u.id && j.has(u.id)) {
          const c = j.get(u.id);
          u.dataset._mangoRestoredState = JSON.stringify(c), j.delete(u.id);
        }
      }
    }
  }), j.clear();
}
function oe(e) {
  const t = e.querySelectorAll("[x-data][id]");
  for (const i of t) {
    const s = i._x_dataStack;
    s && s.length > 0 && j.set(i.id, { ...s[0] });
  }
}
function se(e) {
  const t = document.getElementById(e);
  if (!t) return null;
  const i = t.dataset._mangoRestoredState;
  if (!i) return null;
  try {
    const s = JSON.parse(i);
    return delete t.dataset._mangoRestoredState, s;
  } catch {
    return null;
  }
}
function ae() {
  const e = {
    ...history.state || {},
    _mangoScroll: { x: window.scrollX, y: window.scrollY }
  };
  history.replaceState(e, "");
}
function ce() {
  var t;
  const e = (t = history.state) == null ? void 0 : t._mangoScroll;
  e && (M("Scroll", `restoring to ${e.x}, ${e.y}`), window.scrollTo(e.x, e.y));
}
function ue(e) {
  const t = new URL(e, location.origin).hash;
  if (t) {
    const i = document.querySelector(t);
    if (i) {
      M("Scroll", `scrolling to ${t}`), i.scrollIntoView({ behavior: "smooth" });
      return;
    }
  }
  M("Scroll", "scrolling to top"), window.scrollTo(0, 0);
}
async function le(e) {
  if ("startViewTransition" in document)
    M("Transitions", "using View Transitions API"), await document.startViewTransition(async () => {
      await e();
    }).finished;
  else {
    M("Transitions", "using CSS fallback");
    const t = document.querySelector("main") || document.body;
    t.style.opacity = "0", t.style.transition = "opacity 100ms ease", await new Promise((i) => setTimeout(i, 100)), await e(), t.style.opacity = "1", await new Promise((i) => setTimeout(i, 100)), t.style.transition = "", t.style.opacity = "";
  }
}
const X = /* @__PURE__ */ new Map(), B = /* @__PURE__ */ new Set();
let V = null;
function fe() {
  const e = O.prefetch;
  M("Prefetch", `strategy: ${e}`), e !== "none" && (e === "viewport" ? me() : e === "hover" && pe());
}
function de(e) {
  return X.get(e) ?? null;
}
function he() {
  O.prefetch === "viewport" && V && K();
}
function me() {
  V = new IntersectionObserver(
    (e) => {
      for (const t of e)
        if (t.isIntersecting) {
          const i = t.target, s = i.href;
          setTimeout(() => {
            t.isIntersecting && Y(s);
          }, 100), V.unobserve(i);
        }
    },
    { rootMargin: "0px" }
  ), K();
}
function K() {
  if (!V) return;
  const e = document.querySelectorAll("a[href]");
  for (const t of e)
    G(t) && !B.has(t.href) && V.observe(t);
}
function pe() {
  document.addEventListener("mouseover", (e) => {
    var u, c;
    const t = (c = (u = e.target).closest) == null ? void 0 : c.call(u, "a[href]");
    if (!t || !G(t)) return;
    const i = t.href;
    if (B.has(i)) return;
    const s = setTimeout(() => Y(i), 65);
    t.addEventListener("mouseout", () => clearTimeout(s), { once: !0 });
  });
}
async function Y(e) {
  if (!B.has(e)) {
    B.add(e);
    try {
      M("Prefetch", e);
      const t = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin"
      });
      if (t.ok) {
        const i = await t.text();
        X.set(e, i);
      }
    } catch {
      B.delete(e);
    }
  }
}
function G(e) {
  return e.origin === location.origin && !e.hasAttribute("download") && !e.hasAttribute("target") && !e.hasAttribute("data-mango-no-spa") && !e.href.startsWith("mailto:") && !e.href.startsWith("tel:");
}
let C = null;
function ge() {
  O.spaEnabled && (document.addEventListener("click", be), window.addEventListener("popstate", ye), M("Router", "initialized"));
}
function be(e) {
  var u, c;
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)
    return;
  const t = (c = (u = e.target).closest) == null ? void 0 : c.call(u, "a[href]");
  if (!t || !ve(t)) return;
  e.preventDefault();
  const i = t.href, s = t.hasAttribute("data-mango-no-scroll");
  P(i, { pushState: !0, scroll: !s });
}
function ve(e) {
  if (e.origin !== location.origin || e.hasAttribute("download") || e.hasAttribute("data-mango-no-spa") || e.target && e.target !== "_self") return !1;
  const t = e.getAttribute("href") || "";
  return !(t.startsWith("mailto:") || t.startsWith("tel:") || t.startsWith("javascript:") || t.startsWith("#"));
}
async function P(e, t = {}) {
  const { pushState: i = !0, scroll: s = !0 } = t;
  C == null || C.abort(), C = new AbortController();
  const u = C.signal;
  I("navigate:start", e), M("Router", `navigating to ${e}`);
  try {
    ae();
    let c = de(e);
    if (!c) {
      const v = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin",
        signal: u
      });
      if (!v.ok) {
        location.href = e;
        return;
      }
      c = await v.text();
    }
    if (u.aborted) return;
    await le(() => {
      const v = document.querySelector("main") || document.body;
      J(v, c);
    }), i && history.pushState({ _mangoflow: !0 }, "", e), s && ue(e), I("navigate:end", e), he(), M("Router", `navigation complete: ${e}`);
  } catch (c) {
    if (c.name === "AbortError") {
      M("Router", "navigation aborted");
      return;
    }
    M("Router", `navigation failed, falling back: ${c}`), location.href = e;
  }
}
function ye(e) {
  const t = location.href;
  M("Router", `popstate: ${t}`), P(t, { pushState: !1, scroll: !1 }).then(() => {
    ce();
  });
}
const x = /* @__PURE__ */ new Map();
function Q(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const i of t)
    x.has(i) || Se(i);
  M("Reactive", `initialized ${t.length} scope(s)`);
}
function qe(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const i of t)
    Ae(i);
}
function Z(e = document.body) {
  for (const [t, i] of x)
    document.contains(t) || (ee(i), x.delete(t));
  Q(e);
}
re("navigate:end", () => Z());
function Se(e) {
  const t = e.getAttribute("x-data") || "{}";
  let i;
  const s = e.id ? se(e.id) : null;
  try {
    i = s ?? ne(t, {});
  } catch ($) {
    q("Reactive", `Error evaluating x-data="${t}":`, $), i = {};
  }
  let u = e.parentElement, c = null;
  for (; u; ) {
    if (x.has(u)) {
      c = x.get(u);
      break;
    }
    u = u.parentElement;
  }
  const v = {}, L = [], T = we(i, () => {
    $e(E);
  }), E = { el: e, data: i, proxy: T, refs: v, cleanups: L, parent: c };
  x.set(e, E), xe(e, v), te(e, E);
  const H = e.getAttribute("x-init");
  if (H)
    try {
      N(H, E);
    } catch ($) {
      q("Reactive", `Error in x-init="${H}":`, $);
    }
  return E;
}
function Ae(e) {
  const t = x.get(e);
  t && (ee(t), x.delete(e));
}
function ee(e) {
  for (const t of e.cleanups)
    try {
      t();
    } catch {
    }
  e.cleanups.length = 0;
}
function we(e, t) {
  return new Proxy(e, {
    set(i, s, u) {
      const c = i[s];
      return i[s] = u, c !== u && queueMicrotask(t), !0;
    },
    get(i, s) {
      return i[s];
    }
  });
}
function te(e, t) {
  const i = document.createTreeWalker(e, NodeFilter.SHOW_ELEMENT);
  let s = e;
  for (; s; ) {
    if (s instanceof HTMLElement) {
      if (s !== e && s.hasAttribute("x-data")) {
        s = i.nextSibling();
        continue;
      }
      Me(s, t);
    }
    s = i.nextNode();
  }
}
function Me(e, t) {
  for (const i of Array.from(e.attributes)) {
    const s = i.name, u = i.value;
    if (s === "x-text")
      Te(e, u, t);
    else if (s === "x-html.trusted")
      Ee(e, u, t);
    else if (s === "x-show")
      ke(e, u, t);
    else if (s === "x-model")
      Oe(e, u, t);
    else if (s === "x-ref")
      t.refs[u] = e;
    else if (s.startsWith("x-bind:") || s.startsWith(":")) {
      const c = s.startsWith(":") ? s.slice(1) : s.slice(7);
      Le(e, c, u, t);
    } else if (s.startsWith("x-on:") || s.startsWith("@")) {
      const c = s.startsWith("@") ? s.slice(1) : s.slice(5);
      Re(e, c, u, t);
    } else s === "x-action" && Promise.resolve().then(() => je).then(({ bindAction: c }) => {
      c(e, u, t.proxy);
    });
  }
}
function Te(e, t, i) {
  const s = () => {
    try {
      e.textContent = String(N(t, i) ?? "");
    } catch {
    }
  };
  i.cleanups.push(_()), s();
}
function Ee(e, t, i) {
  const s = () => {
    try {
      e.innerHTML = String(N(t, i) ?? "");
    } catch {
    }
  };
  i.cleanups.push(_()), s();
}
function ke(e, t, i) {
  const s = e.style.display, u = () => {
    try {
      const c = N(t, i);
      e.style.display = c ? s : "none";
    } catch {
    }
  };
  i.cleanups.push(_()), u();
}
function Le(e, t, i, s) {
  const u = () => {
    try {
      const c = N(i, s);
      if (t === "class" && typeof c == "object" && c !== null)
        for (const [v, L] of Object.entries(c))
          e.classList.toggle(v, !!L);
      else typeof c == "boolean" ? c ? e.setAttribute(t, "") : e.removeAttribute(t) : e.setAttribute(t, String(c ?? ""));
    } catch {
    }
  };
  s.cleanups.push(_()), u();
}
function Re(e, t, i, s) {
  const u = t.split("."), c = u[0], v = new Set(u.slice(1)), L = (T) => {
    if (v.has("prevent") && T.preventDefault(), v.has("stop") && T.stopPropagation(), !(T instanceof KeyboardEvent && (v.has("enter") && T.key !== "Enter" || v.has("escape") && T.key !== "Escape" || v.has("space") && T.key !== " ")))
      try {
        N(i, s, { $event: T, $el: e });
      } catch (E) {
        q("Reactive", `Error in @${t}="${i}":`, E);
      }
  };
  e.addEventListener(c, L), s.cleanups.push(() => e.removeEventListener(c, L));
}
function Oe(e, t, i) {
  const s = () => {
    try {
      const v = N(t, i);
      e.type === "checkbox" ? e.checked = !!v : e.value = String(v ?? "");
    } catch {
    }
  }, u = () => {
    try {
      const v = e.type === "checkbox" ? e.checked : e.value;
      i.proxy[t] = v;
    } catch {
    }
  }, c = e.type === "checkbox" || e.tagName === "SELECT" ? "change" : "input";
  e.addEventListener(c, u), i.cleanups.push(() => e.removeEventListener(c, u)), i.cleanups.push(_()), s();
}
function $e(e) {
  te(e.el, e);
}
function _(e, t) {
  return () => {
  };
}
function xe(e, t) {
  const i = e.querySelectorAll("[x-ref]");
  for (const s of i) {
    const u = s.getAttribute("x-ref");
    t[u] = s;
  }
}
function N(e, t, i = {}) {
  const s = He(t, i);
  return ne(e, s);
}
function He(e, t = {}) {
  const i = [];
  let s = e;
  for (; s; )
    i.unshift(s), s = s.parent;
  const u = {};
  for (const c of i)
    Object.assign(u, c.proxy);
  return u.$el = e.el, u.$refs = e.refs, u.$dispatch = (c, v) => {
    e.el.dispatchEvent(new CustomEvent(c, { detail: v, bubbles: !0 }));
  }, u.$nextTick = (c) => queueMicrotask(c), Object.assign(u, t), u;
}
function ne(e, t) {
  if (/\b(eval|Function|import|require|fetch|XMLHttpRequest|document\.|window\.)\b/.test(e))
    throw new Error(`Blocked expression: "${e}" contains forbidden patterns`);
  const s = Object.keys(t), u = Object.values(t);
  try {
    return new Function(...s, `return (${e})`)(...u);
  } catch {
    try {
      new Function(...s, e)(...u);
      return;
    } catch (c) {
      throw new Error(
        `Expression error: "${e}" — ${c.message}`
      );
    }
  }
}
function Ie() {
  const e = document.cookie.match(/csrftoken=([^;]+)/);
  if (e) return e[1];
  const t = document.querySelector(
    'meta[name="csrf-token"]'
  );
  if (t) return t.content;
  const i = document.querySelector(
    'input[name="csrfmiddlewaretoken"]'
  );
  return i ? i.value : "";
}
async function W(e, t = {}, i = {}) {
  const s = `/_mango/action/${e}`;
  M("Action", `calling ${e}`, t), I("action:start", e, t);
  try {
    const u = await fetch(s, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": Ie(),
        "X-MangoFlow-SPA": "true"
      },
      credentials: "same-origin",
      body: JSON.stringify({ params: t })
    }), c = await u.json();
    return u.ok ? (c.toast && (I("toast", c.toast), Fe(c.toast)), c.redirect && P(c.redirect), c.fragment && i.element && J(i.element, c.fragment), I("action:success", e, c), M("Action", `${e} completed`, c.status), c) : (I("action:error", e, c), c);
  } catch (u) {
    const c = {
      status: "error",
      data: { message: u.message }
    };
    return I("action:error", e, c), q("Action", `${e} failed:`, u), c;
  }
}
function Ne(e, t, i) {
  const s = e.getAttribute("x-params"), u = e.getAttribute("x-confirm"), c = e.getAttribute("x-loading"), v = e.getAttribute("x-on:success"), L = e.getAttribute("x-on:error"), T = e.getAttribute("x-optimistic"), E = e.tagName === "FORM", H = E ? "submit" : "click", $ = async (g) => {
    if (g.preventDefault(), u && !confirm(u)) return;
    let w = {};
    if (s)
      try {
        w = JSON.parse(s);
      } catch {
        try {
          w = new Function(...Object.keys(i), `return (${s})`)(...Object.values(i));
        } catch {
          q("Action", `Invalid x-params: ${s}`);
        }
      }
    if (E) {
      const h = new FormData(e);
      for (const [o, f] of h.entries())
        typeof f == "string" && (w[o] = f);
    }
    const b = e.innerHTML, S = e.disabled;
    c && (e.tagName === "BUTTON" || e.tagName === "INPUT") && (e.disabled = !0, e.tagName === "BUTTON" && (e.textContent = c)), e.setAttribute("data-loading", "true");
    let y = null;
    if (T)
      try {
        y = JSON.parse(T), Object.assign(i, y);
      } catch {
      }
    try {
      const h = await W(t, w, { element: e });
      if (h.status === "success" || h.status === "redirect") {
        if (v)
          try {
            const o = { ...i, $event: { detail: h.data } };
            new Function(
              ...Object.keys(o),
              v
            )(...Object.values(o));
          } catch {
          }
        h.data && Object.assign(i, h.data);
      } else {
        if (L)
          try {
            const o = { ...i, $event: { detail: h } };
            new Function(
              ...Object.keys(o),
              L
            )(...Object.values(o));
          } catch {
          }
        h.errors && E && Ce(e, h.errors);
      }
    } finally {
      e.removeAttribute("data-loading"), c && (e.tagName === "BUTTON" && (e.innerHTML = b), e.disabled = S);
    }
  };
  e.addEventListener(H, $);
}
function Fe(e) {
  let t = document.getElementById("mango-toasts");
  t || (t = document.createElement("div"), t.id = "mango-toasts", t.style.cssText = "position:fixed;top:1rem;right:1rem;z-index:9999;display:flex;flex-direction:column;gap:0.5rem;", document.body.appendChild(t));
  const i = document.createElement("div");
  i.textContent = e.message, i.style.cssText = `padding:0.75rem 1.25rem;border-radius:8px;color:white;font-size:0.9rem;
    box-shadow:0 4px 12px rgba(0,0,0,0.15);transition:opacity 0.3s;`;
  const s = {
    success: "#22c55e",
    error: "#ef4444",
    warning: "#f59e0b",
    info: "#3b82f6"
  };
  i.style.background = s[e.type] || s.info, t.appendChild(i), setTimeout(() => {
    i.style.opacity = "0", setTimeout(() => i.remove(), 300);
  }, e.duration || 3e3);
}
function Ce(e, t) {
  var i;
  e.querySelectorAll(".mango-field-error").forEach((s) => s.remove());
  for (const [s, u] of Object.entries(t)) {
    const c = e.querySelector(
      `[name="${s}"]`
    );
    if (!c) continue;
    const v = document.createElement("div");
    v.className = "mango-field-error", v.style.cssText = "color:#ef4444;font-size:0.8rem;margin-top:0.25rem;", v.textContent = u.join(". "), (i = c.parentElement) == null || i.appendChild(v), c.setAttribute("aria-invalid", "true");
  }
}
const je = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  bindAction: Ne,
  callAction: W
}, Symbol.toStringTag, { value: "Module" }));
function z() {
  const e = document.querySelector(
    "script[data-mangoflow-config]"
  );
  if (e)
    try {
      const t = JSON.parse(e.textContent || "{}");
      U(t);
    } catch {
    }
  M("Core", `MangoFlow runtime v0.1.0 (debug=${O.debug})`), ge(), Q(), fe(), M("Core", "all modules initialized");
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", z) : z();
const Be = {
  navigate: P,
  action: W,
  refresh: Z,
  config: O,
  configure: U,
  get debug() {
    return O.debug;
  },
  set debug(e) {
    O.debug = !!e;
  }
};
window.MangoFlow = Be;
export {
  Be as MangoFlow,
  qe as destroyReactive,
  Q as initReactive,
  P as navigateTo,
  Z as refreshReactive
};
//# sourceMappingURL=mangoflow.esm.js.map

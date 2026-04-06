const R = {
  prefetch: "viewport",
  debug: !1,
  spaEnabled: !0
};
function z(e) {
  Object.assign(R, e);
}
const _ = /* @__PURE__ */ new Map();
function te(e, t) {
  _.has(e) || _.set(e, /* @__PURE__ */ new Set()), _.get(e).add(t);
}
function x(e, ...t) {
  var o;
  (o = _.get(e)) == null || o.forEach((s) => {
    try {
      s(...t);
    } catch (l) {
      console.error(`[MangoFlow] Error in event handler for '${e}':`, l);
    }
  });
}
function w(e, ...t) {
  R.debug && console.log(`[MangoFlow:${e}]`, ...t);
}
function j(e, ...t) {
  console.warn(`[MangoFlow:${e}]`, ...t);
}
var ne = (function() {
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
  function o(g, M, b = {}) {
    g = O(g);
    const S = N(M), y = L(g, S, b), m = l(y, () => H(
      y,
      g,
      S,
      /** @param {MorphContext} ctx */
      (i) => i.morphStyle === "innerHTML" ? (d(i, g, S), Array.from(g.childNodes)) : s(i, g, S)
    ));
    return y.pantry.remove(), m;
  }
  function s(g, M, b) {
    const S = N(M);
    return d(
      g,
      S,
      b,
      // these two optional params are the secret sauce
      M,
      // start point for iteration
      M.nextSibling
      // end point for iteration
    ), Array.from(S.childNodes);
  }
  function l(g, M) {
    var u;
    if (!g.config.restoreFocus) return M();
    let b = (
      /** @type {HTMLInputElement|HTMLTextAreaElement|null} */
      document.activeElement
    );
    if (!(b instanceof HTMLInputElement || b instanceof HTMLTextAreaElement))
      return M();
    const { id: S, selectionStart: y, selectionEnd: m } = b, i = M();
    return S && S !== ((u = document.activeElement) == null ? void 0 : u.getAttribute("id")) && (b = g.target.querySelector(`[id="${S}"]`), b == null || b.focus()), b && !b.selectionEnd && m && b.setSelectionRange(y, m), i;
  }
  const d = /* @__PURE__ */ (function() {
    function g(n, r, a, c = null, h = null) {
      r instanceof HTMLTemplateElement && a instanceof HTMLTemplateElement && (r = r.content, a = a.content), c || (c = r.firstChild);
      for (const f of a.childNodes) {
        if (c && c != h) {
          const v = b(
            n,
            f,
            c,
            h
          );
          if (v) {
            v !== c && y(n, c, v), A(v, f, n), c = v.nextSibling;
            continue;
          }
        }
        if (f instanceof Element) {
          const v = (
            /** @type {String} */
            f.getAttribute("id")
          );
          if (n.persistentIds.has(v)) {
            const E = m(
              r,
              v,
              c,
              n
            );
            A(E, f, n), c = E.nextSibling;
            continue;
          }
        }
        const p = M(
          r,
          f,
          c,
          n
        );
        p && (c = p.nextSibling);
      }
      for (; c && c != h; ) {
        const f = c;
        c = c.nextSibling, S(n, f);
      }
    }
    function M(n, r, a, c) {
      if (c.callbacks.beforeNodeAdded(r) === !1) return null;
      if (c.idMap.has(r)) {
        const h = document.createElement(
          /** @type {Element} */
          r.tagName
        );
        return n.insertBefore(h, a), A(h, r, c), c.callbacks.afterNodeAdded(h), h;
      } else {
        const h = document.importNode(r, !0);
        return n.insertBefore(h, a), c.callbacks.afterNodeAdded(h), h;
      }
    }
    const b = /* @__PURE__ */ (function() {
      function n(c, h, f, p) {
        let v = null, E = h.nextSibling, V = 0, k = f;
        for (; k && k != p; ) {
          if (a(k, h)) {
            if (r(c, k, h))
              return k;
            v === null && (c.idMap.has(k) || (v = k));
          }
          if (v === null && E && a(k, E) && (V++, E = E.nextSibling, V >= 2 && (v = void 0)), c.activeElementAndParents.includes(k)) break;
          k = k.nextSibling;
        }
        return v || null;
      }
      function r(c, h, f) {
        let p = c.idMap.get(h), v = c.idMap.get(f);
        if (!v || !p) return !1;
        for (const E of p)
          if (v.has(E))
            return !0;
        return !1;
      }
      function a(c, h) {
        var v, E, V;
        const f = (
          /** @type {Element} */
          c
        ), p = (
          /** @type {Element} */
          h
        );
        return f.nodeType === p.nodeType && f.tagName === p.tagName && // If oldElt has an `id` with possible state and it doesn't match newElt.id then avoid morphing.
        // We'll still match an anonymous node with an IDed newElt, though, because if it got this far,
        // its not persistent, and new nodes can't have any hidden state.
        // We can't use .id because of form input shadowing, and we can't count on .getAttribute's presence because it could be a document-fragment
        (!((v = f.getAttribute) != null && v.call(f, "id")) || ((E = f.getAttribute) == null ? void 0 : E.call(f, "id")) === ((V = p.getAttribute) == null ? void 0 : V.call(p, "id")));
      }
      return n;
    })();
    function S(n, r) {
      var a;
      if (n.idMap.has(r))
        u(n.pantry, r, null);
      else {
        if (n.callbacks.beforeNodeRemoved(r) === !1) return;
        (a = r.parentNode) == null || a.removeChild(r), n.callbacks.afterNodeRemoved(r);
      }
    }
    function y(n, r, a) {
      let c = r;
      for (; c && c !== a; ) {
        let h = (
          /** @type {Node} */
          c
        );
        c = c.nextSibling, S(n, h);
      }
      return c;
    }
    function m(n, r, a, c) {
      var f, p;
      const h = (
        /** @type {Element} - will always be found */
        // ctx.target.id unsafe because of form input shadowing
        // ctx.target could be a document fragment which doesn't have `getAttribute`
        ((p = (f = c.target).getAttribute) == null ? void 0 : p.call(f, "id")) === r && c.target || c.target.querySelector(`[id="${r}"]`) || c.pantry.querySelector(`[id="${r}"]`)
      );
      return i(h, c), u(n, h, a), h;
    }
    function i(n, r) {
      const a = (
        /** @type {String} */
        n.getAttribute("id")
      );
      for (; n = n.parentNode; ) {
        let c = r.idMap.get(n);
        c && (c.delete(a), c.size || r.idMap.delete(n));
      }
    }
    function u(n, r, a) {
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
  })(), A = /* @__PURE__ */ (function() {
    function g(i, u, n) {
      return n.ignoreActive && i === document.activeElement ? null : (n.callbacks.beforeNodeMorphed(i, u) === !1 || (i instanceof HTMLHeadElement && n.head.ignore || (i instanceof HTMLHeadElement && n.head.style !== "morph" ? T(
        i,
        /** @type {HTMLHeadElement} */
        u,
        n
      ) : (M(i, u, n), m(i, n) || d(n, i, u))), n.callbacks.afterNodeMorphed(i, u)), i);
    }
    function M(i, u, n) {
      let r = u.nodeType;
      if (r === 1) {
        const a = (
          /** @type {Element} */
          i
        ), c = (
          /** @type {Element} */
          u
        ), h = a.attributes, f = c.attributes;
        for (const p of f)
          y(p.name, a, "update", n) || a.getAttribute(p.name) !== p.value && a.setAttribute(p.name, p.value);
        for (let p = h.length - 1; 0 <= p; p--) {
          const v = h[p];
          if (v && !c.hasAttribute(v.name)) {
            if (y(v.name, a, "remove", n))
              continue;
            a.removeAttribute(v.name);
          }
        }
        m(a, n) || b(a, c, n);
      }
      (r === 8 || r === 3) && i.nodeValue !== u.nodeValue && (i.nodeValue = u.nodeValue);
    }
    function b(i, u, n) {
      if (i instanceof HTMLInputElement && u instanceof HTMLInputElement && u.type !== "file") {
        let r = u.value, a = i.value;
        S(i, u, "checked", n), S(i, u, "disabled", n), u.hasAttribute("value") ? a !== r && (y("value", i, "update", n) || (i.setAttribute("value", r), i.value = r)) : y("value", i, "remove", n) || (i.value = "", i.removeAttribute("value"));
      } else if (i instanceof HTMLOptionElement && u instanceof HTMLOptionElement)
        S(i, u, "selected", n);
      else if (i instanceof HTMLTextAreaElement && u instanceof HTMLTextAreaElement) {
        let r = u.value, a = i.value;
        if (y("value", i, "update", n))
          return;
        r !== a && (i.value = r), i.firstChild && i.firstChild.nodeValue !== r && (i.firstChild.nodeValue = r);
      }
    }
    function S(i, u, n, r) {
      const a = u[n], c = i[n];
      if (a !== c) {
        const h = y(
          n,
          i,
          "update",
          r
        );
        h || (i[n] = u[n]), a ? h || i.setAttribute(n, "") : y(n, i, "remove", r) || i.removeAttribute(n);
      }
    }
    function y(i, u, n, r) {
      return i === "value" && r.ignoreActiveValue && u === document.activeElement ? !0 : r.callbacks.beforeAttributeUpdated(i, u, n) === !1;
    }
    function m(i, u) {
      return !!u.ignoreActiveValue && i === document.activeElement && i !== document.body;
    }
    return g;
  })();
  function H(g, M, b, S) {
    if (g.head.block) {
      const y = M.querySelector("head"), m = b.querySelector("head");
      if (y && m) {
        const i = T(y, m, g);
        return Promise.all(i).then(() => {
          const u = Object.assign(g, {
            head: {
              block: !1,
              ignore: !0
            }
          });
          return S(u);
        });
      }
    }
    return S(g);
  }
  function T(g, M, b) {
    let S = [], y = [], m = [], i = [], u = /* @__PURE__ */ new Map();
    for (const r of M.children)
      u.set(r.outerHTML, r);
    for (const r of g.children) {
      let a = u.has(r.outerHTML), c = b.head.shouldReAppend(r), h = b.head.shouldPreserve(r);
      a || h ? c ? y.push(r) : (u.delete(r.outerHTML), m.push(r)) : b.head.style === "append" ? c && (y.push(r), i.push(r)) : b.head.shouldRemove(r) !== !1 && y.push(r);
    }
    i.push(...u.values());
    let n = [];
    for (const r of i) {
      let a = (
        /** @type {ChildNode} */
        document.createRange().createContextualFragment(r.outerHTML).firstChild
      );
      if (b.callbacks.beforeNodeAdded(a) !== !1) {
        if ("href" in a && a.href || "src" in a && a.src) {
          let c, h = new Promise(function(f) {
            c = f;
          });
          a.addEventListener("load", function() {
            c();
          }), n.push(h);
        }
        g.appendChild(a), b.callbacks.afterNodeAdded(a), S.push(a);
      }
    }
    for (const r of y)
      b.callbacks.beforeNodeRemoved(r) !== !1 && (g.removeChild(r), b.callbacks.afterNodeRemoved(r));
    return b.head.afterHeadMorphed(g, {
      added: S,
      kept: m,
      removed: y
    }), n;
  }
  const L = /* @__PURE__ */ (function() {
    function g(n, r, a) {
      const { persistentIds: c, idMap: h } = i(n, r), f = M(a), p = f.morphStyle || "outerHTML";
      if (!["innerHTML", "outerHTML"].includes(p))
        throw `Do not understand how to morph style ${p}`;
      return {
        target: n,
        newContent: r,
        config: f,
        morphStyle: p,
        ignoreActive: f.ignoreActive,
        ignoreActiveValue: f.ignoreActiveValue,
        restoreFocus: f.restoreFocus,
        idMap: h,
        persistentIds: c,
        pantry: b(),
        activeElementAndParents: S(n),
        callbacks: f.callbacks,
        head: f.head
      };
    }
    function M(n) {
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
    function m(n, r, a, c) {
      for (const h of c) {
        const f = (
          /** @type {String} */
          h.getAttribute("id")
        );
        if (r.has(f)) {
          let p = h;
          for (; p; ) {
            let v = n.get(p);
            if (v == null && (v = /* @__PURE__ */ new Set(), n.set(p, v)), v.add(f), p === a) break;
            p = p.parentElement;
          }
        }
      }
    }
    function i(n, r) {
      const a = y(n), c = y(r), h = u(a, c);
      let f = /* @__PURE__ */ new Map();
      m(f, h, n, a);
      const p = r.__idiomorphRoot || r;
      return m(f, h, p, c), { persistentIds: h, idMap: f };
    }
    function u(n, r) {
      let a = /* @__PURE__ */ new Set(), c = /* @__PURE__ */ new Map();
      for (const { id: f, tagName: p } of n)
        c.has(f) ? a.add(f) : c.set(f, p);
      let h = /* @__PURE__ */ new Set();
      for (const { id: f, tagName: p } of r)
        h.has(f) ? a.add(f) : c.get(f) === p && h.add(f);
      for (const f of a)
        h.delete(f);
      return h;
    }
    return g;
  })(), { normalizeElement: O, normalizeParent: N } = /* @__PURE__ */ (function() {
    const g = /* @__PURE__ */ new WeakSet();
    function M(m) {
      return m instanceof Document ? m.documentElement : m;
    }
    function b(m) {
      if (m == null)
        return document.createElement("div");
      if (typeof m == "string")
        return b(y(m));
      if (g.has(
        /** @type {Element} */
        m
      ))
        return (
          /** @type {Element} */
          m
        );
      if (m instanceof Node) {
        if (m.parentNode)
          return (
            /** @type {any} */
            new S(m)
          );
        {
          const i = document.createElement("div");
          return i.append(m), i;
        }
      } else {
        const i = document.createElement("div");
        for (const u of [...m])
          i.append(u);
        return i;
      }
    }
    class S {
      /** @param {Node} node */
      constructor(i) {
        this.originalNode = i, this.realParentNode = /** @type {Element} */
        i.parentNode, this.previousSibling = i.previousSibling, this.nextSibling = i.nextSibling;
      }
      /** @returns {Node[]} */
      get childNodes() {
        const i = [];
        let u = this.previousSibling ? this.previousSibling.nextSibling : this.realParentNode.firstChild;
        for (; u && u != this.nextSibling; )
          i.push(u), u = u.nextSibling;
        return i;
      }
      /**
       * @param {string} selector
       * @returns {Element[]}
       */
      querySelectorAll(i) {
        return this.childNodes.reduce(
          (u, n) => {
            if (n instanceof Element) {
              n.matches(i) && u.push(n);
              const r = n.querySelectorAll(i);
              for (let a = 0; a < r.length; a++)
                u.push(r[a]);
            }
            return u;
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
      insertBefore(i, u) {
        return this.realParentNode.insertBefore(i, u);
      }
      /**
       * @param {Node} node
       * @param {Node} referenceNode
       * @returns {Node}
       */
      moveBefore(i, u) {
        return this.realParentNode.moveBefore(i, u);
      }
      /**
       * for later use with populateIdMapWithTree to halt upwards iteration
       * @returns {Node}
       */
      get __idiomorphRoot() {
        return this.originalNode;
      }
    }
    function y(m) {
      let i = new DOMParser(), u = m.replace(
        /<svg(\s[^>]*>|>)([\s\S]*?)<\/svg>/gim,
        ""
      );
      if (u.match(/<\/html>/) || u.match(/<\/head>/) || u.match(/<\/body>/)) {
        let n = i.parseFromString(m, "text/html");
        if (u.match(/<\/html>/))
          return g.add(n), n;
        {
          let r = n.firstChild;
          return r && g.add(r), r;
        }
      } else {
        let r = (
          /** @type {HTMLTemplateElement} */
          i.parseFromString(
            "<body><template>" + m + "</template></body>",
            "text/html"
          ).body.querySelector("template").content
        );
        return g.add(r), r;
      }
    }
    return { normalizeElement: M, normalizeParent: b };
  })();
  return {
    morph: o,
    defaults: t
  };
})();
const q = /* @__PURE__ */ new Map();
function re(e, t, o = {}) {
  ie(e), w("Morph", `morphing ${e.tagName}, ${t.length} chars`), ne.morph(e, t, {
    morphStyle: o.morphStyle ?? "innerHTML",
    callbacks: {
      beforeNodeMorphed(s, l) {
        return s instanceof Element ? !s.hasAttribute("data-mango-persist") : !0;
      },
      afterNodeMorphed(s, l) {
        if (l instanceof Element && l.id && q.has(l.id)) {
          const d = q.get(l.id);
          l.dataset._mangoRestoredState = JSON.stringify(d), q.delete(l.id);
        }
      }
    }
  }), q.clear();
}
function ie(e) {
  const t = e.querySelectorAll("[x-data][id]");
  for (const o of t) {
    const s = o._x_dataStack;
    s && s.length > 0 && q.set(o.id, { ...s[0] });
  }
}
function oe(e) {
  const t = document.getElementById(e);
  if (!t) return null;
  const o = t.dataset._mangoRestoredState;
  if (!o) return null;
  try {
    const s = JSON.parse(o);
    return delete t.dataset._mangoRestoredState, s;
  } catch {
    return null;
  }
}
function se() {
  const e = {
    ...history.state || {},
    _mangoScroll: { x: window.scrollX, y: window.scrollY }
  };
  history.replaceState(e, "");
}
function ae() {
  var t;
  const e = (t = history.state) == null ? void 0 : t._mangoScroll;
  e && (w("Scroll", `restoring to ${e.x}, ${e.y}`), window.scrollTo(e.x, e.y));
}
function ce(e) {
  const t = new URL(e, location.origin).hash;
  if (t) {
    const o = document.querySelector(t);
    if (o) {
      w("Scroll", `scrolling to ${t}`), o.scrollIntoView({ behavior: "smooth" });
      return;
    }
  }
  w("Scroll", "scrolling to top"), window.scrollTo(0, 0);
}
async function ue(e) {
  if ("startViewTransition" in document)
    w("Transitions", "using View Transitions API"), await document.startViewTransition(async () => {
      await e();
    }).finished;
  else {
    w("Transitions", "using CSS fallback");
    const t = document.querySelector("main") || document.body;
    t.style.opacity = "0", t.style.transition = "opacity 100ms ease", await new Promise((o) => setTimeout(o, 100)), await e(), t.style.opacity = "1", await new Promise((o) => setTimeout(o, 100)), t.style.transition = "", t.style.opacity = "";
  }
}
const K = /* @__PURE__ */ new Map(), F = /* @__PURE__ */ new Set();
let C = null;
function le() {
  const e = R.prefetch;
  w("Prefetch", `strategy: ${e}`), e !== "none" && (e === "viewport" ? he() : e === "hover" && pe());
}
function fe(e) {
  return K.get(e) ?? null;
}
function de() {
  R.prefetch === "viewport" && C && U();
}
function he() {
  C = new IntersectionObserver(
    (e) => {
      for (const t of e)
        if (t.isIntersecting) {
          const o = t.target, s = o.href;
          setTimeout(() => {
            t.isIntersecting && X(s);
          }, 100), C.unobserve(o);
        }
    },
    { rootMargin: "0px" }
  ), U();
}
function U() {
  if (!C) return;
  const e = document.querySelectorAll("a[href]");
  for (const t of e)
    J(t) && !F.has(t.href) && C.observe(t);
}
function pe() {
  document.addEventListener("mouseover", (e) => {
    var l, d;
    const t = (d = (l = e.target).closest) == null ? void 0 : d.call(l, "a[href]");
    if (!t || !J(t)) return;
    const o = t.href;
    if (F.has(o)) return;
    const s = setTimeout(() => X(o), 65);
    t.addEventListener("mouseout", () => clearTimeout(s), { once: !0 });
  });
}
async function X(e) {
  if (!F.has(e)) {
    F.add(e);
    try {
      w("Prefetch", e);
      const t = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin"
      });
      if (t.ok) {
        const o = await t.text();
        K.set(e, o);
      }
    } catch {
      F.delete(e);
    }
  }
}
function J(e) {
  return e.origin === location.origin && !e.hasAttribute("download") && !e.hasAttribute("target") && !e.hasAttribute("data-mango-no-spa") && !e.href.startsWith("mailto:") && !e.href.startsWith("tel:");
}
let B = null;
function me() {
  R.spaEnabled && (document.addEventListener("click", ge), window.addEventListener("popstate", ve), w("Router", "initialized"));
}
function ge(e) {
  var l, d;
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)
    return;
  const t = (d = (l = e.target).closest) == null ? void 0 : d.call(l, "a[href]");
  if (!t || !be(t)) return;
  e.preventDefault();
  const o = t.href, s = t.hasAttribute("data-mango-no-scroll");
  D(o, { pushState: !0, scroll: !s });
}
function be(e) {
  if (e.origin !== location.origin || e.hasAttribute("download") || e.hasAttribute("data-mango-no-spa") || e.target && e.target !== "_self") return !1;
  const t = e.getAttribute("href") || "";
  return !(t.startsWith("mailto:") || t.startsWith("tel:") || t.startsWith("javascript:") || t.startsWith("#"));
}
async function D(e, t = {}) {
  const { pushState: o = !0, scroll: s = !0 } = t;
  B == null || B.abort(), B = new AbortController();
  const l = B.signal;
  x("navigate:start", e), w("Router", `navigating to ${e}`);
  try {
    se();
    let d = fe(e);
    if (!d) {
      const A = await fetch(e, {
        headers: { "X-MangoFlow-SPA": "true" },
        credentials: "same-origin",
        signal: l
      });
      if (!A.ok) {
        location.href = e;
        return;
      }
      d = await A.text();
    }
    if (l.aborted) return;
    await ue(() => {
      const A = document.querySelector("main") || document.body;
      re(A, d);
    }), o && history.pushState({ _mangoflow: !0 }, "", e), s && ce(e), x("navigate:end", e), de(), w("Router", `navigation complete: ${e}`);
  } catch (d) {
    if (d.name === "AbortError") {
      w("Router", "navigation aborted");
      return;
    }
    w("Router", `navigation failed, falling back: ${d}`), location.href = e;
  }
}
function ve(e) {
  const t = location.href;
  w("Router", `popstate: ${t}`), D(t, { pushState: !1, scroll: !1 }).then(() => {
    ae();
  });
}
const I = /* @__PURE__ */ new Map();
function Y(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const o of t)
    I.has(o) || ye(o);
  w("Reactive", `initialized ${t.length} scope(s)`);
}
function Oe(e = document.body) {
  const t = e.querySelectorAll("[x-data]");
  for (const o of t)
    Se(o);
}
function G(e = document.body) {
  for (const [t, o] of I)
    document.contains(t) || (Q(o), I.delete(t));
  Y(e);
}
te("navigate:end", () => G());
function ye(e) {
  const t = e.getAttribute("x-data") || "{}";
  let o;
  const s = e.id ? oe(e.id) : null;
  try {
    o = s ?? ee(t, {});
  } catch (N) {
    j("Reactive", `Error evaluating x-data="${t}":`, N), o = {};
  }
  let l = e.parentElement, d = null;
  for (; l; ) {
    if (I.has(l)) {
      d = I.get(l);
      break;
    }
    l = l.parentElement;
  }
  const A = {}, H = [], T = Ae(o, () => {
    He(L);
  }), L = { el: e, data: o, proxy: T, refs: A, cleanups: H, parent: d };
  I.set(e, L), Ie(e, A), Z(e, L);
  const O = e.getAttribute("x-init");
  if (O)
    try {
      $(O, L);
    } catch (N) {
      j("Reactive", `Error in x-init="${O}":`, N);
    }
  return L;
}
function Se(e) {
  const t = I.get(e);
  t && (Q(t), I.delete(e));
}
function Q(e) {
  for (const t of e.cleanups)
    try {
      t();
    } catch {
    }
  e.cleanups.length = 0;
}
function Ae(e, t) {
  return new Proxy(e, {
    set(o, s, l) {
      const d = o[s];
      return o[s] = l, d !== l && queueMicrotask(t), !0;
    },
    get(o, s) {
      return o[s];
    }
  });
}
function Z(e, t) {
  const o = document.createTreeWalker(e, NodeFilter.SHOW_ELEMENT);
  let s = e;
  for (; s; ) {
    if (s instanceof HTMLElement) {
      if (s !== e && s.hasAttribute("x-data")) {
        s = o.nextSibling();
        continue;
      }
      Me(s, t);
    }
    s = o.nextNode();
  }
}
function Me(e, t) {
  for (const o of Array.from(e.attributes)) {
    const s = o.name, l = o.value;
    if (s === "x-text")
      we(e, l, t);
    else if (s === "x-html.trusted")
      Te(e, l, t);
    else if (s === "x-show")
      Ee(e, l, t);
    else if (s === "x-model")
      Re(e, l, t);
    else if (s === "x-ref")
      t.refs[l] = e;
    else if (s.startsWith("x-bind:") || s.startsWith(":")) {
      const d = s.startsWith(":") ? s.slice(1) : s.slice(7);
      ke(e, d, l, t);
    } else if (s.startsWith("x-on:") || s.startsWith("@")) {
      const d = s.startsWith("@") ? s.slice(1) : s.slice(5);
      Le(e, d, l, t);
    }
  }
}
function we(e, t, o) {
  const s = () => {
    try {
      e.textContent = String($(t, o) ?? "");
    } catch {
    }
  };
  o.cleanups.push(W()), s();
}
function Te(e, t, o) {
  const s = () => {
    try {
      e.innerHTML = String($(t, o) ?? "");
    } catch {
    }
  };
  o.cleanups.push(W()), s();
}
function Ee(e, t, o) {
  const s = e.style.display, l = () => {
    try {
      const d = $(t, o);
      e.style.display = d ? s : "none";
    } catch {
    }
  };
  o.cleanups.push(W()), l();
}
function ke(e, t, o, s) {
  const l = () => {
    try {
      const d = $(o, s);
      if (t === "class" && typeof d == "object" && d !== null)
        for (const [A, H] of Object.entries(d))
          e.classList.toggle(A, !!H);
      else typeof d == "boolean" ? d ? e.setAttribute(t, "") : e.removeAttribute(t) : e.setAttribute(t, String(d ?? ""));
    } catch {
    }
  };
  s.cleanups.push(W()), l();
}
function Le(e, t, o, s) {
  const l = t.split("."), d = l[0], A = new Set(l.slice(1)), H = (T) => {
    if (A.has("prevent") && T.preventDefault(), A.has("stop") && T.stopPropagation(), !(T instanceof KeyboardEvent && (A.has("enter") && T.key !== "Enter" || A.has("escape") && T.key !== "Escape" || A.has("space") && T.key !== " ")))
      try {
        $(o, s, { $event: T, $el: e });
      } catch (L) {
        j("Reactive", `Error in @${t}="${o}":`, L);
      }
  };
  e.addEventListener(d, H), s.cleanups.push(() => e.removeEventListener(d, H));
}
function Re(e, t, o) {
  const s = () => {
    try {
      const A = $(t, o);
      e.type === "checkbox" ? e.checked = !!A : e.value = String(A ?? "");
    } catch {
    }
  }, l = () => {
    try {
      const A = e.type === "checkbox" ? e.checked : e.value;
      o.proxy[t] = A;
    } catch {
    }
  }, d = e.type === "checkbox" || e.tagName === "SELECT" ? "change" : "input";
  e.addEventListener(d, l), o.cleanups.push(() => e.removeEventListener(d, l)), o.cleanups.push(W()), s();
}
function He(e) {
  Z(e.el, e);
}
function W(e, t) {
  return () => {
  };
}
function Ie(e, t) {
  const o = e.querySelectorAll("[x-ref]");
  for (const s of o) {
    const l = s.getAttribute("x-ref");
    t[l] = s;
  }
}
function $(e, t, o = {}) {
  const s = $e(t, o);
  return ee(e, s);
}
function $e(e, t = {}) {
  const o = [];
  let s = e;
  for (; s; )
    o.unshift(s), s = s.parent;
  const l = {};
  for (const d of o)
    Object.assign(l, d.proxy);
  return l.$el = e.el, l.$refs = e.refs, l.$dispatch = (d, A) => {
    e.el.dispatchEvent(new CustomEvent(d, { detail: A, bubbles: !0 }));
  }, l.$nextTick = (d) => queueMicrotask(d), Object.assign(l, t), l;
}
function ee(e, t) {
  if (/\b(eval|Function|import|require|fetch|XMLHttpRequest|document\.|window\.)\b/.test(e))
    throw new Error(`Blocked expression: "${e}" contains forbidden patterns`);
  const s = Object.keys(t), l = Object.values(t);
  try {
    return new Function(...s, `return (${e})`)(...l);
  } catch {
    try {
      new Function(...s, e)(...l);
      return;
    } catch (d) {
      throw new Error(
        `Expression error: "${e}" — ${d.message}`
      );
    }
  }
}
function P() {
  const e = document.querySelector(
    "script[data-mangoflow-config]"
  );
  if (e)
    try {
      const t = JSON.parse(e.textContent || "{}");
      z(t);
    } catch {
    }
  w("Core", `MangoFlow runtime v0.1.0 (debug=${R.debug})`), me(), Y(), le(), w("Core", "all modules initialized");
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", P) : P();
const Ne = {
  navigate: D,
  refresh: G,
  config: R,
  configure: z,
  get debug() {
    return R.debug;
  },
  set debug(e) {
    R.debug = !!e;
  }
};
window.MangoFlow = Ne;
export {
  Ne as MangoFlow,
  Oe as destroyReactive,
  Y as initReactive,
  D as navigateTo,
  G as refreshReactive
};
//# sourceMappingURL=mangoflow.esm.js.map

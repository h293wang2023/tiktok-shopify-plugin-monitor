/* dc-lite: renders the prototype's template (a JSON tree made by src/build_site.py) with React.
 *
 * It supports what the final prototype uses: {{ path }} holes in text and attributes, <sc-if value>,
 * <sc-for list as> with $index, whole-value event handlers and refs, string styles, and a component
 * class with renderVals() / setState() (class Component extends DCLogic). Written for this site only.
 */
(function () {
  var h = React.createElement;
  var HOLE = /\{\{\s*([^}]*?)\s*\}\}/g;
  var WHOLE = /^\s*\{\{\s*([^}]*?)\s*\}\}\s*$/;
  var EVENTS = { onclick: "onClick", onchange: "onChange", oninput: "onInput", onkeydown: "onKeyDown",
    onkeyup: "onKeyUp", onmouseenter: "onMouseEnter", onmouseleave: "onMouseLeave", onfocus: "onFocus",
    onblur: "onBlur", onsubmit: "onSubmit", onscroll: "onScroll", onpointerdown: "onPointerDown" };
  var RENAME = { "class": "className", "for": "htmlFor", tabindex: "tabIndex", readonly: "readOnly",
    maxlength: "maxLength", colspan: "colSpan", rowspan: "rowSpan", autocomplete: "autoComplete",
    autofocus: "autoFocus", spellcheck: "spellCheck", crossorigin: "crossOrigin", srcset: "srcSet",
    referrerpolicy: "referrerPolicy", viewbox: "viewBox", preserveaspectratio: "preserveAspectRatio",
    enctype: "encType", novalidate: "noValidate" };

  function lookup(path, scope) {
    if (path === "true") return true;
    if (path === "false") return false;
    if (path === "null") return null;
    if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
    if (/^(['"]).*\1$/.test(path)) return path.slice(1, -1);
    var parts = path.split("."), v = scope;
    for (var i = 0; i < parts.length; i++) {
      if (v === null || v === undefined) return undefined;
      v = v[parts[i]];
    }
    return v;
  }
  function str(v) { return v === null || v === undefined || v === false ? "" : String(v); }
  function interp(s, scope) {
    var m = WHOLE.exec(s);
    if (m) return lookup(m[1], scope);
    if (s.indexOf("{{") < 0) return s;
    return s.replace(HOLE, function (_, p) { return str(lookup(p, scope)); });
  }
  var styleCache = {};
  function styleObj(css) {
    if (typeof css !== "string") return css;
    if (styleCache[css]) return styleCache[css];
    var o = {};
    css.split(";").forEach(function (decl) {
      var i = decl.indexOf(":");
      if (i < 0) return;
      var k = decl.slice(0, i).trim(), v = decl.slice(i + 1).trim();
      if (!k) return;
      if (k.indexOf("--") !== 0) {
        // -webkit-line-clamp -> WebkitLineClamp (React's vendor-prefixed style names)
        if (k.indexOf("-webkit-") === 0) k = "Webkit-" + k.slice(8);
        else if (k.indexOf("-moz-") === 0) k = "Moz-" + k.slice(5);
        k = k.replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); });
      }
      o[k] = v;
    });
    return (styleCache[css] = o);
  }
  var BOOL_ATTRS = { disabled: 1, readonly: 1, checked: 1, hidden: 1, required: 1, multiple: 1, selected: 1,
    autofocus: 1, open: 1, novalidate: 1, inert: 1 };
  function camel(name) { return name.replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); }); }

  function props(tag, attrs, scope, key) {
    var p = { key: key };
    for (var name in attrs) {
      if (name.indexOf("hint-") === 0) continue;
      var raw = attrs[name], v = interp(raw, scope);
      if (EVENTS[name]) { if (typeof v === "function") p[EVENTS[name]] = v; continue; }
      if (name === "ref") { if (typeof v === "function" || (v && typeof v === "object")) p.ref = v; continue; }
      if (name === "style") { p.style = styleObj(v); continue; }
      var n = RENAME[name] || ((name.indexOf("aria-") === 0 || name.indexOf("data-") === 0) ? name : (name.indexOf("-") > 0 ? camel(name) : name));
      if (n === "value" && (tag === "select" || tag === "textarea" || tag === "input")) {
        p.value = v === undefined || v === null ? "" : v;
        if (!attrs.onchange && !attrs.oninput) p.readOnly = true;
        continue;
      }
      if (raw === "" && BOOL_ATTRS[name]) { p[n] = true; continue; }  // bare attribute, e.g. <textarea disabled>
      if (v === undefined || v === null) continue;
      if (typeof v === "boolean" && n.indexOf("aria-") !== 0 && n.indexOf("data-") !== 0) { if (v) p[n] = true; continue; }
      p[n] = v;
    }
    if (tag === "input" && (attrs.type === "checkbox" || attrs.type === "radio") && !("checked" in attrs)) p.defaultChecked = false;
    return p;
  }

  function renderList(nodes, scope, prefix) {
    var out = [];
    for (var i = 0; i < nodes.length; i++) {
      var r = renderNode(nodes[i], scope, prefix + "." + i);
      if (r === null || r === undefined) continue;
      if (Array.isArray(r)) out.push.apply(out, r); else out.push(r);
    }
    return out;
  }
  function renderNode(node, scope, key) {
    if (typeof node === "string") {
      var t = interp(node, scope);
      return typeof t === "string" ? t : str(t);
    }
    var tag = node[0], attrs = node[1], kids = node[2];
    if (tag === "sc-if") {
      return lookup(WHOLE.exec(attrs.value)[1], scope) ? h(React.Fragment, { key: key }, renderList(kids, scope, key)) : null;
    }
    if (tag === "sc-for") {
      var list = lookup(WHOLE.exec(attrs.list)[1], scope) || [], as = attrs.as || "item";
      return list.map(function (item, i) {
        var s = Object.create(scope);
        s[as] = item; s.$index = i;
        return h(React.Fragment, { key: key + ":" + i }, renderList(kids, s, key + ":" + i));
      });
    }
    var p = props(tag, attrs, scope, key);
    if (tag === "textarea" || VOIDS[tag]) return h(tag, p);
    return h(tag, p, kids.length ? renderList(kids, scope, key) : undefined);
  }
  var VOIDS = { area: 1, base: 1, br: 1, col: 1, embed: 1, hr: 1, img: 1, input: 1, link: 1, meta: 1, source: 1, track: 1, wbr: 1 };

  function DCLogic(props) { React.Component.call(this, props); }
  DCLogic.prototype = Object.create(React.Component.prototype);
  DCLogic.prototype.constructor = DCLogic;
  DCLogic.prototype.renderVals = function () { return {}; };
  DCLogic.prototype.render = function () {
    return renderNode(DCLite.tree, Object.assign({}, this.renderVals()), "r");
  };
  Object.setPrototypeOf(DCLogic, React.Component);

  window.DCLogic = DCLogic;
  window.DCLite = {
    tree: null,
    mount: function (el, Component, tree) {
      DCLite.tree = tree;
      ReactDOM.createRoot(el).render(h(Component, {}));
    }
  };
})();

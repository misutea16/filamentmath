/* Wires each calculator form to calc-core.js: live results, saved inputs, copy and reset. */
(function () {
  "use strict";
  var form = document.querySelector("form.calc");
  if (!form || !window.FM) return;
  var id = form.getAttribute("data-calc");
  var fn = FM.calc[id];
  var key = "fm:" + id;
  var out = document.getElementById("result");

  function values() {
    var v = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (el.name) v[el.name] = el.value;
    });
    return v;
  }

  function showModes() {
    var mode = form.elements.mode ? form.elements.mode.value : null;
    form.querySelectorAll("[data-mode]").forEach(function (el) {
      el.hidden = mode !== null && el.getAttribute("data-mode") !== mode;
    });
    var mat = form.elements.material, dens = form.elements.density;
    if (mat && dens) dens.placeholder = FM.DENSITY[mat.value] + " (default)";
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function render() {
    showModes();
    var r = fn(values());
    if (r.error) {
      out.innerHTML = '<p class="err">' + esc(r.error) + "</p>";
      return;
    }
    var html = '<p class="main">' + esc(r.main) + "</p><table>";
    r.rows.forEach(function (row) {
      html += "<tr><th>" + esc(row[0]) + "</th><td>" + esc(row[1]) + "</td></tr>";
    });
    out.innerHTML = html + "</table>";
    out.setAttribute("data-text", r.main + "\n" + r.rows.map(function (x) { return x[0] + ": " + x[1]; }).join("\n"));
  }

  function save() {
    try { localStorage.setItem(key, JSON.stringify(values())); } catch (e) { /* private mode */ }
  }

  function restore() {
    try {
      var saved = JSON.parse(localStorage.getItem(key) || "null");
      if (!saved) return;
      Object.keys(saved).forEach(function (n) {
        if (form.elements[n]) form.elements[n].value = saved[n];
      });
    } catch (e) { /* ignore broken storage */ }
  }

  form.addEventListener("input", function () { render(); save(); });
  form.addEventListener("change", function () { render(); save(); });
  form.addEventListener("submit", function (e) { e.preventDefault(); });

  var copy = document.getElementById("copy");
  if (copy) copy.addEventListener("click", function () {
    var text = out.getAttribute("data-text") || "";
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () {
      copy.textContent = "Copied";
      setTimeout(function () { copy.textContent = "Copy result"; }, 1500);
    });
  });

  var reset = document.getElementById("reset");
  if (reset) reset.addEventListener("click", function () {
    try { localStorage.removeItem(key); } catch (e) { /* ignore */ }
    form.reset();
    render();
  });

  restore();
  render();
})();

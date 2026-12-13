/* FilamentMath calculator core.
 * Pure functions only: each takes an object of input values and returns
 * { rows: [[label, value], ...], main: "headline", note: "optional" }
 * or { error: "message" }. Works in the browser and in Node (for tests).
 */
(function (root) {
  "use strict";

  var DENSITY = {
    pla: 1.24, petg: 1.27, abs: 1.04, asa: 1.07,
    tpu: 1.21, nylon: 1.14, pc: 1.20
  };

  function num(x) { var n = parseFloat(x); return isFinite(n) ? n : NaN; }
  function fix(n, d) { return Number(n).toFixed(d); }
  function money(n, cur) { return (cur || "") + fix(n, 2); }
  function bad() {
    for (var i = 0; i < arguments.length; i++) {
      if (!isFinite(arguments[i])) return true;
    }
    return false;
  }
  function crossArea(d) { return Math.PI * d * d / 4; } // mm²
  function densityOf(v) {
    var custom = num(v.density);
    if (isFinite(custom) && custom > 0) return custom;
    return DENSITY[v.material] || DENSITY.pla;
  }
  // grams of filament -> metres, for diameter in mm and density in g/cm³
  function gramsToMetres(g, d, rho) { return g / (rho * crossArea(d)); }
  function metresToGrams(m, d, rho) { return m * rho * crossArea(d); }

  var calc = {};

  calc.cost = function (v) {
    var g = num(v.grams), spoolPrice = num(v.spoolPrice), spoolG = num(v.spoolGrams),
        h = num(v.hours), w = num(v.watts), kwh = num(v.kwhPrice),
        pp = num(v.printerPrice), life = num(v.lifeHours), fail = num(v.failRate),
        lm = num(v.laborMinutes), rate = num(v.laborRate), markup = num(v.markup);
    if (bad(g, spoolPrice, spoolG, h, w, kwh, pp, life, fail, lm, rate, markup)) return { error: "Fill in every field with a number." };
    if (spoolG <= 0 || life <= 0) return { error: "Spool weight and printer lifetime must be above zero." };
    var cur = v.currency || "";
    var filament = g * spoolPrice / spoolG;
    var electricity = h * w / 1000 * kwh;
    var wear = pp / life * h;
    var material = filament + electricity + wear;
    var withFail = material * (1 + fail / 100);
    var labor = lm / 60 * rate;
    var cost = withFail + labor;
    var price = cost * (1 + markup / 100);
    return {
      main: "Total cost: " + money(cost, cur),
      rows: [
        ["Filament", money(filament, cur)],
        ["Electricity", money(electricity, cur)],
        ["Printer wear", money(wear, cur)],
        ["Failed print allowance (" + fix(fail, 0) + "%)", money(withFail - material, cur)],
        ["Labor", money(labor, cur)],
        ["Total cost", money(cost, cur)],
        ["Price with " + fix(markup, 0) + "% markup", money(price, cur)]
      ],
      bar: [["Filament", filament], ["Power + wear", electricity + wear],
            ["Failures", withFail - material], ["Labor", labor]],
      values: { filament: filament, electricity: electricity, wear: wear, cost: cost, price: price }
    };
  };

  calc.filamentLength = function (v) {
    var d = num(v.diameter), rho = densityOf(v), amount = num(v.amount);
    if (bad(d, amount) || d <= 0) return { error: "Enter an amount and a diameter above zero." };
    if (v.mode === "length") {
      var g = metresToGrams(amount, d, rho);
      return {
        main: fix(amount, 1) + " m ≈ " + fix(g, 1) + " g",
        rows: [["Weight", fix(g, 1) + " g (" + fix(g / 28.3495, 2) + " oz)"],
               ["Density used", fix(rho, 2) + " g/cm³"]],
        values: { grams: g }
      };
    }
    var m = gramsToMetres(amount, d, rho);
    return {
      main: fix(amount, 0) + " g ≈ " + fix(m, 1) + " m",
      rows: [["Length", fix(m, 1) + " m (" + fix(m * 3.28084, 0) + " ft)"],
             ["Density used", fix(rho, 2) + " g/cm³"]],
      values: { metres: m }
    };
  };

  calc.spoolRemaining = function (v) {
    var weighed = num(v.weighed), empty = num(v.emptySpool), d = num(v.diameter),
        rho = densityOf(v), need = num(v.needed);
    if (bad(weighed, empty, d)) return { error: "Enter the spool weight, the empty spool weight and a diameter." };
    var left = weighed - empty;
    if (left < 0) return { error: "The weighed spool is lighter than the empty spool weight. Check both numbers." };
    var m = gramsToMetres(left, d, rho);
    var rows = [["Filament left", fix(left, 0) + " g (" + fix(left / 28.3495, 1) + " oz)"],
                ["Length left", fix(m, 1) + " m (" + fix(m * 3.28084, 0) + " ft)"]];
    if (isFinite(need) && need > 0) {
      rows.push(["Enough for a " + fix(need, 0) + " g print?",
        left >= need ? "Yes, " + fix(left - need, 0) + " g to spare" : "No, " + fix(need - left, 0) + " g short"]);
    }
    return { main: fix(left, 0) + " g ≈ " + fix(m, 1) + " m left", rows: rows, values: { grams: left, metres: m } };
  };

  calc.electricity = function (v) {
    var w = num(v.watts), h = num(v.hours), price = num(v.kwhPrice), monthly = num(v.monthlyHours);
    if (bad(w, h, price)) return { error: "Enter power, print time and electricity price." };
    var cur = v.currency || "";
    var kwh = w * h / 1000;
    var rows = [["Energy used", fix(kwh, 2) + " kWh"], ["Cost of this print", money(kwh * price, cur)],
                ["Cost per hour", money(w / 1000 * price, cur)]];
    if (isFinite(monthly) && monthly > 0) {
      var mc = w * monthly / 1000 * price;
      rows.push(["Per month (" + fix(monthly, 0) + " h)", money(mc, cur)]);
      rows.push(["Per year", money(mc * 12, cur)]);
    }
    return { main: "This print: " + money(kwh * price, cur), rows: rows, values: { kwh: kwh, cost: kwh * price } };
  };

  calc.resin = function (v) {
    var ml = num(v.volume), bp = num(v.bottlePrice), bml = num(v.bottleMl),
        fail = num(v.failRate), extra = num(v.consumables);
    if (bad(ml, bp, bml, fail, extra) || bml <= 0) return { error: "Fill in every field with a number." };
    var cur = v.currency || "";
    var resin = ml * bp / bml;
    var total = resin * (1 + fail / 100) * (1 + extra / 100);
    return {
      main: "Total: " + money(total, cur),
      rows: [["Resin", money(resin, cur)],
             ["Failed print allowance", money(resin * fail / 100, cur)],
             ["IPA, gloves and other consumables", money(total - resin * (1 + fail / 100), cur)],
             ["Total", money(total, cur)],
             ["Cost per ml", money(bp / bml, cur)]],
      bar: [["Resin", resin], ["Failures", resin * fail / 100],
            ["Consumables", total - resin * (1 + fail / 100)]],
      values: { total: total }
    };
  };

  calc.esteps = function (v) {
    var old = num(v.current), mark = num(v.markDistance), req = num(v.requested), rem = num(v.remaining);
    if (bad(old, mark, req, rem)) return { error: "Fill in every field with a number." };
    var actual = mark - rem;
    if (actual <= 0) return { error: "The remaining distance must be shorter than the mark distance." };
    var nv = old * req / actual;
    return {
      main: "New E-steps: " + fix(nv, 2),
      rows: [["Filament actually moved", fix(actual, 1) + " mm"],
             ["New E-steps value", fix(nv, 2) + " steps/mm"],
             ["Marlin command", "M92 E" + fix(nv, 2) + " then M500"]],
      values: { esteps: nv }
    };
  };

  calc.rotationDistance = function (v) {
    if (v.mode === "calibrate") {
      var old = num(v.oldRd), actual = num(v.actual), req = num(v.requested);
      if (bad(old, actual, req) || req <= 0) return { error: "Fill in the current value and both distances." };
      var nv = old * actual / req;
      return { main: "New rotation_distance: " + fix(nv, 3),
               rows: [["New rotation_distance", fix(nv, 3)], ["printer.cfg line", "rotation_distance: " + fix(nv, 3)]],
               values: { rd: nv } };
    }
    var full = num(v.fullSteps), micro = num(v.microsteps), spm = num(v.stepsPerMm);
    if (bad(full, micro, spm) || spm <= 0) return { error: "Fill in full steps, microsteps and steps/mm." };
    var rd = full * micro / spm;
    return { main: "rotation_distance: " + fix(rd, 3),
             rows: [["rotation_distance", fix(rd, 3)], ["printer.cfg line", "rotation_distance: " + fix(rd, 3)]],
             values: { rd: rd } };
  };

  calc.flow = function (v) {
    var old = num(v.currentFlow), expected = num(v.expected);
    var ms = [v.m1, v.m2, v.m3, v.m4].map(num).filter(function (x) { return isFinite(x) && x > 0; });
    if (bad(old, expected) || ms.length === 0) return { error: "Enter the current flow, the expected wall and at least one measurement." };
    var avg = ms.reduce(function (a, b) { return a + b; }, 0) / ms.length;
    var nv = old * expected / avg;
    return {
      main: "New flow: " + fix(nv, 2) + "%",
      rows: [["Average wall", fix(avg, 3) + " mm (" + ms.length + " measurements)"],
             ["New flow rate", fix(nv, 2) + "%"],
             ["As extrusion multiplier", fix(nv / 100, 4)]],
      values: { flow: nv }
    };
  };

  calc.volumetric = function (v) {
    var h = num(v.layer), w = num(v.width), q = num(v.maxFlow), s = num(v.speed);
    if (bad(h, w) || h <= 0 || w <= 0) return { error: "Enter layer height and line width." };
    var rows = [];
    var main = "";
    if (isFinite(q) && q > 0) {
      var vmax = q / (h * w);
      rows.push(["Max speed for " + fix(q, 1) + " mm³/s", fix(vmax, 0) + " mm/s"]);
      main = "Max speed: " + fix(vmax, 0) + " mm/s";
    }
    if (isFinite(s) && s > 0) {
      var need = s * h * w;
      rows.push(["Flow needed at " + fix(s, 0) + " mm/s", fix(need, 1) + " mm³/s"]);
      if (!main) main = "Needed flow: " + fix(need, 1) + " mm³/s";
      if (isFinite(q) && q > 0) rows.push(["Within your hotend's limit?", need <= q ? "Yes" : "No, slow down or lower the layer height"]);
    }
    if (!rows.length) return { error: "Enter your hotend's max flow, a print speed, or both." };
    return { main: main, rows: rows };
  };

  calc.layerHeight = function (v) {
    var d = num(v.nozzle), lead = num(v.lead), steps = num(v.motorSteps);
    if (bad(d) || d <= 0) return { error: "Enter a nozzle diameter." };
    var lo = 0.25 * d, hi = 0.75 * d;
    var rows = [["Layer height range", fix(lo, 2) + " – " + fix(hi, 2) + " mm"],
                ["Line width range", fix(d, 2) + " – " + fix(1.2 * d, 2) + " mm"],
                ["Balanced starting point", fix(0.5 * d, 2) + " mm layers, " + fix(1.125 * d, 2) + " mm lines"]];
    var list = [];
    if (isFinite(lead) && isFinite(steps) && lead > 0 && steps > 0) {
      var step = lead / steps;
      for (var k = 1; k * step <= hi + 1e-9; k++) {
        var hk = k * step;
        if (hk >= lo - 1e-9) list.push(Math.round(hk * 10000) / 10000);
      }
      rows.push(["One full step of Z", fix(step, 4) + " mm"]);
      rows.push(["Full-step layer heights", list.length ? list.map(function (x) { return fix(x, 2); }).join(", ") + " mm" : "None in range"]);
    }
    return { main: "Layers " + fix(lo, 2) + " – " + fix(hi, 2) + " mm", rows: rows, values: { fullSteps: list } };
  };

  calc.shrinkage = function (v) {
    var design = num(v.design);
    if (bad(design) || design <= 0) return { error: "Enter the size you designed." };
    var rows = [], first = null;
    [["X", v.mx], ["Y", v.my], ["Z", v.mz]].forEach(function (p) {
      var m = num(p[1]);
      if (isFinite(m) && m > 0) {
        var s = design / m * 100;
        if (first === null) first = s;
        rows.push([p[0] + " scale", fix(s, 2) + "% (shrank " + fix((design - m) / design * 100, 2) + "%)"]);
      }
    });
    if (!rows.length) return { error: "Enter at least one measured size." };
    return { main: "Scale: " + fix(first, 2) + "%", rows: rows, values: { scale: first } };
  };

  calc.sellingPrice = function (v) {
    var c = num(v.cost), comm = num(v.commission), proc = num(v.processing),
        fixed = num(v.fixedFees), margin = num(v.margin);
    if (bad(c, comm, proc, fixed, margin)) return { error: "Fill in every field with a number." };
    var k = (comm + proc) / 100, m = margin / 100;
    if (k + m >= 1) return { error: "Fees plus margin must be under 100%." };
    var cur = v.currency || "";
    var price = (c + fixed) / (1 - k - m);
    var fees = price * k + fixed;
    var profit = price - fees - c;
    return {
      main: "Sell for " + money(price, cur),
      rows: [["Selling price", money(price, cur)],
             ["Marketplace fees", money(fees, cur)],
             ["Your cost", money(c, cur)],
             ["Profit", money(profit, cur) + " (" + fix(profit / price * 100, 1) + "% of price)"]],
      bar: [["Your cost", c], ["Fees", fees], ["Profit", profit]],
      values: { price: price, profit: profit }
    };
  };

  var api = { calc: calc, DENSITY: DENSITY, gramsToMetres: gramsToMetres };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.FM = api;
})(this);

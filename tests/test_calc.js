// Run: node tests/test_calc.js  — checks every calculator against the plan's worked examples.
const assert = require("assert");
const { calc } = require("../static/calc-core.js");
const near = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol, `${msg}: got ${a}, expected ${b}`);

// 1. Cost: 85 g at $20/kg, 5 h at 120 W and $0.17/kWh, $400 printer over 5000 h, 10% fails, 10 min at $15/h
let r = calc.cost({ grams: 85, spoolPrice: 20, spoolGrams: 1000, hours: 5, watts: 120, kwhPrice: 0.17,
  printerPrice: 400, lifeHours: 5000, failRate: 10, laborMinutes: 10, laborRate: 15, markup: 0 });
near(r.values.filament, 1.70, 0.001, "filament");
near(r.values.electricity, 0.10, 0.005, "electricity");
near(r.values.wear, 0.40, 0.001, "wear");
near(r.values.cost, 4.92, 0.005, "total cost");

// 2. Filament length per 1 kg at 1.75 mm
const expected = { pla: 335, petg: 327, abs: 400, asa: 389, tpu: 344, nylon: 365, pc: 347 };
for (const [mat, m] of Object.entries(expected)) {
  r = calc.filamentLength({ mode: "weight", amount: 1000, diameter: 1.75, material: mat });
  near(r.values.metres, m, 0.6, mat);
}
r = calc.filamentLength({ mode: "weight", amount: 1000, diameter: 2.85, material: "pla" });
near(r.values.metres, 126, 0.6, "PLA 2.85");
r = calc.filamentLength({ mode: "length", amount: 335.3, diameter: 1.75, material: "pla" });
near(r.values.grams, 1000, 1, "length to weight");

// 3. Spool remaining
r = calc.spoolRemaining({ weighed: 450, emptySpool: 200, diameter: 1.75, material: "pla", needed: 100 });
near(r.values.grams, 250, 0.001, "spool grams");
assert.ok(r.rows[2][1].startsWith("Yes"));

// 4. Electricity
r = calc.electricity({ watts: 120, hours: 5, kwhPrice: 0.17, monthlyHours: 100 });
near(r.values.kwh, 0.6, 1e-9, "kwh");

// 5. Resin: 50 ml from a $30 / 1000 ml bottle, 10% fails, 5% consumables
r = calc.resin({ volume: 50, bottlePrice: 30, bottleMl: 1000, failRate: 10, consumables: 5 });
near(r.values.total, 1.5 * 1.1 * 1.05, 1e-9, "resin");

// 6. E-steps: 93, mark 120, remaining 23, requested 100 -> 95.88
r = calc.esteps({ current: 93, markDistance: 120, requested: 100, remaining: 23 });
near(r.values.esteps, 95.88, 0.005, "esteps");

// 7. Rotation distance: 200 x 16 / 93 = 34.41 ; 33.5 x 97 / 100 = 32.50
r = calc.rotationDistance({ mode: "convert", fullSteps: 200, microsteps: 16, stepsPerMm: 93 });
near(r.values.rd, 34.41, 0.005, "rd convert");
r = calc.rotationDistance({ mode: "calibrate", oldRd: 33.5, actual: 97, requested: 100 });
near(r.values.rd, 32.495, 1e-9, "rd calibrate"); // plan rounds to 32.50

// 8. Flow: 100% x 0.45 / 0.48 = 93.75%
r = calc.flow({ currentFlow: 100, expected: 0.45, m1: 0.48, m2: 0.48, m3: "", m4: "" });
near(r.values.flow, 93.75, 1e-9, "flow");

// 9. Volumetric: 15 / (0.2 x 0.45) = 167 mm/s
r = calc.volumetric({ layer: 0.2, width: 0.45, maxFlow: 15, speed: "" });
assert.strictEqual(r.main, "Max speed: 167 mm/s");

// 10. Layer heights: 0.4 nozzle, 8 mm lead, 200 steps -> 0.12 ... 0.28
r = calc.layerHeight({ nozzle: 0.4, lead: 8, motorSteps: 200 });
assert.deepStrictEqual(r.values.fullSteps, [0.12, 0.16, 0.2, 0.24, 0.28]);

// 11. Shrinkage: 100 / 99.3 = 100.70%
r = calc.shrinkage({ design: 100, mx: 99.3, my: "", mz: "" });
near(r.values.scale, 100.70, 0.005, "shrinkage");

// 12. Selling price: F = (C + U) / (1 - k - m); profit must equal margin share of price
r = calc.sellingPrice({ cost: 4.92, commission: 6.5, processing: 0, fixedFees: 0.20, margin: 30 });
near(r.values.price, (4.92 + 0.20) / (1 - 0.065 - 0.30), 1e-9, "price");
near(r.values.profit / r.values.price, 0.30, 1e-9, "margin");

// Errors are reported, not thrown
assert.ok(calc.esteps({ current: 93, markDistance: 120, requested: 100, remaining: 130 }).error);
assert.ok(calc.sellingPrice({ cost: 1, commission: 50, processing: 10, fixedFees: 0, margin: 50 }).error);

console.log("All calculator tests passed.");

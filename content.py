"""Page content for the site. Each calculator page is a dict; build.py turns them into HTML.

Field helpers:
  F(name, label, default, unit, help)   number input
  S(name, label, options, default)      select; options are (value, text) pairs
  T(name, label, default)               short text input
  G(mode, fields)                       fields shown only when the "mode" select equals mode
"""


def F(name, label, default="", unit="", help="", full=False, step="any"):
    return {"kind": "number", "name": name, "label": label, "default": default,
            "unit": unit, "help": help, "full": full, "step": step}


def S(name, label, options, default=None, full=False):
    return {"kind": "select", "name": name, "label": label, "options": options,
            "default": default if default is not None else options[0][0], "full": full}


def T(name, label, default="", help=""):
    return {"kind": "text", "name": name, "label": label, "default": default, "help": help, "full": False}


def G(mode, fields):
    return {"kind": "group", "mode": mode, "fields": fields}


MATERIALS = [("pla", "PLA"), ("petg", "PETG"), ("abs", "ABS"), ("asa", "ASA"),
             ("tpu", "TPU"), ("nylon", "Nylon (PA)"), ("pc", "Polycarbonate (PC)")]
DIAMETERS = [("1.75", "1.75 mm"), ("2.85", "2.85 mm")]
CURRENCY = T("currency", "Currency symbol", "$", "Any symbol: $, €, £, ₺")

# Typical values from common manufacturer ranges. Always defer to the spool label.
MATERIAL_TABLE = [
    # name, density, nozzle °C, bed °C, enclosure, dry °C / hours, typical use
    ("PLA", "1.24", "190–220", "50–60", "No", "45–50 °C, 4–6 h", "Prototypes, decor, most everyday prints"),
    ("PETG", "1.27", "220–250", "70–85", "No", "60–65 °C, 4–6 h", "Functional parts, outdoor-ish use, food-contact containers*"),
    ("ABS", "1.04", "230–260", "95–110", "Yes", "65–80 °C, 4 h", "Heat-resistant parts, post-processing with acetone"),
    ("ASA", "1.07", "235–260", "90–110", "Recommended", "65–80 °C, 4 h", "Outdoor parts, UV-stable housings"),
    ("TPU", "1.21", "210–235", "30–60", "No", "50–55 °C, 4–8 h", "Flexible parts, gaskets, phone cases"),
    ("Nylon (PA)", "1.14", "240–270", "70–90", "Recommended", "70–80 °C, 8–12 h", "Gears, hinges, tough wear parts"),
    ("Polycarbonate (PC)", "1.20", "260–310", "100–120", "Yes", "70–80 °C, 6–8 h", "Strong, heat-resistant engineering parts"),
]

CALCULATORS = [
    {
        "slug": "3d-print-cost",
        "calc": "cost",
        "name": "3D Print Cost Calculator",
        "seo_title": "3D Print Cost Calculator – Filament, Electricity and Labor",
        "description": "Work out the true cost of a 3D print: filament, electricity, printer wear, failed prints and your time. Free, no sign-up.",
        "card": "Filament, power, wear, failures and labor in one number.",
        "lead": "Most people only count the filament. This calculator adds electricity, printer wear, failed prints and your own time, so you know what a print really costs before you price it.",
        "fields": [
            F("grams", "Filament used", 85, "g", "From your slicer's print summary"),
            F("hours", "Print time", 5, "hours"),
            F("spoolPrice", "Spool price", 20),
            F("spoolGrams", "Spool weight", 1000, "g", "Net filament, not the spool"),
            F("watts", "Average printer power", 120, "W", "Measure with a smart plug if you can"),
            F("kwhPrice", "Electricity price", 0.17, "per kWh"),
            F("printerPrice", "Printer price", 400),
            F("lifeHours", "Expected printer life", 5000, "hours"),
            F("failRate", "Failed print allowance", 10, "%"),
            F("laborMinutes", "Hands-on time", 10, "minutes", "Setup, removal, cleanup"),
            F("laborRate", "Your hourly rate", 15, "per hour", "Use 0 for a hobby print"),
            F("markup", "Markup", 0, "%", "Optional, for a quick price"),
            CURRENCY,
        ],
        "how": """<p>The calculator adds five parts:</p>
<div class="formula">filament    = grams × spool price ÷ spool grams
electricity = hours × watts ÷ 1000 × price per kWh
wear        = printer price ÷ printer life × hours
cost        = (filament + electricity + wear) × (1 + failure %) + labor</div>
<p>Wear spreads the price of the printer over its working life. It is a rough number, but leaving it out makes every print look cheaper than it is. The failure allowance covers the prints that go in the bin.</p>""",
        "example": """<p>An 85 g PLA print from a $20 / 1 kg spool takes 5 hours on a 120 W printer, with electricity at $0.17 per kWh:</p>
<ul><li>Filament: 85 × 20 ÷ 1000 = <strong>$1.70</strong></li>
<li>Electricity: 5 × 120 ÷ 1000 × 0.17 = <strong>$0.10</strong></li>
<li>Wear on a $400 printer that lasts 5,000 hours: 400 ÷ 5000 × 5 = <strong>$0.40</strong></li>
<li>With a 10% failure allowance: 2.20 × 1.1 = <strong>$2.42</strong></li>
<li>Plus 10 minutes of work at $15/hour: <strong>$4.92 total</strong></li></ul>
<p>Labor is the biggest part. That is normal for small prints and the reason hobby prints feel cheap while sold prints need a real price.</p>""",
        "faq": [
            ("How much does it cost to 3D print?", "Material alone is usually a few cents to a few dollars for a typical FDM print. Once you add power, wear and failures, expect roughly 30–50% on top of the filament. Your own time is usually the largest cost if you sell prints."),
            ("Does electricity add much?", "Not much for most FDM printers. A printer averaging 120 W for 5 hours uses 0.6 kWh, about 10 cents at $0.17/kWh. Heated chambers and large beds use more."),
            ("Where do I find how many grams a print uses?", "Every common slicer (PrusaSlicer, Cura, OrcaSlicer, Bambu Studio) shows the filament weight in grams after slicing, usually in the print summary or preview panel."),
        ],
        "related": ["selling-price", "electricity-cost", "filament-length"],
    },
    {
        "slug": "filament-length",
        "calc": "filamentLength",
        "name": "Filament Weight to Length Converter",
        "seo_title": "Filament Weight to Length Converter (g to m, all materials)",
        "description": "Convert filament grams to metres and back for PLA, PETG, ABS, ASA, TPU, nylon and PC at 1.75 mm or 2.85 mm.",
        "card": "Grams to metres and back, for every common material.",
        "lead": "Slicers and spool labels don't always use the same unit. Convert between weight and length for any common filament.",
        "fields": [
            S("mode", "Convert", [("weight", "Weight → length"), ("length", "Length → weight")]),
            F("amount", "Amount", 1000, "g or m", "Grams for weight → length, metres for the reverse"),
            S("material", "Material", MATERIALS),
            S("diameter", "Diameter", DIAMETERS),
            F("density", "Custom density", "", "g/cm³", "Leave empty to use the material's default"),
        ],
        "how": """<p>Filament is a long cylinder, so its length is its volume divided by its cross-section:</p>
<div class="formula">length (m) = grams ÷ (density × π × d² ÷ 4)
with density in g/cm³ and d in mm</div>
<p>Different materials have different densities, which is why 1 kg of ABS is about 65 m longer than 1 kg of PLA.</p>""",
        "example": """<p>1 kg of 1.75 mm PLA: the cross-section is π × 1.75² ÷ 4 = 2.405 mm². So 1000 ÷ (1.24 × 2.405) = <strong>335 m</strong>.</p>""",
        "extra": """<h2>Metres per 1 kg spool</h2>
<div class="table-scroll"><table class="data"><tr><th>Material</th><th>Density (g/cm³)</th><th>1.75 mm</th><th>2.85 mm</th></tr>
{rows}</table></div>
<p class="note">Densities are typical values. Brands vary by a few percent, so use the custom density field if your spool lists one.</p>""",
        "faq": [
            ("How many metres are in 1 kg of PLA?", "About 335 m for 1.75 mm PLA and about 126 m for 2.85 mm PLA, using a typical density of 1.24 g/cm³."),
            ("Why do different materials give different lengths?", "Length depends on density. Lighter materials such as ABS (about 1.04 g/cm³) give more metres per kilogram than denser ones such as PETG (about 1.27 g/cm³)."),
            ("Is 3 mm filament the same as 2.85 mm?", "In practice, yes. Filament sold as 3 mm is almost always 2.85 mm, so use the 2.85 mm option."),
        ],
        "related": ["spool-remaining", "3d-print-cost"],
    },
    {
        "slug": "spool-remaining",
        "calc": "spoolRemaining",
        "name": "Spool Remaining Calculator",
        "seo_title": "How Much Filament Is Left on My Spool? – Calculator",
        "description": "Weigh your spool and find out how many grams and metres of filament are left, and whether it is enough for your next print.",
        "card": "Weigh the spool, know if the next print will finish.",
        "lead": "Running out mid-print wastes hours. Put the spool on a kitchen scale and check whether what's left is enough.",
        "fields": [
            F("weighed", "Spool weight on the scale", 450, "g"),
            F("emptySpool", "Empty spool weight", 200, "g", "Weigh an empty spool of the same brand"),
            S("material", "Material", MATERIALS),
            S("diameter", "Diameter", DIAMETERS),
            F("needed", "Next print needs", 100, "g", "Optional, from your slicer"),
            F("density", "Custom density", "", "g/cm³", "Leave empty for the default"),
        ],
        "how": """<div class="formula">filament left (g) = weighed spool − empty spool
length left (m)   = grams ÷ (density × π × d² ÷ 4)</div>
<p>The weak point is the empty spool weight. Plastic and cardboard spools differ a lot between brands, so the best number is an empty spool of the same brand on the same scale. Keep one empty spool of each brand you use.</p>""",
        "example": """<p>A PLA spool weighs 450 g and an empty spool of that brand weighs 200 g. That leaves <strong>250 g</strong>, about <strong>84 m</strong> at 1.75 mm, which is enough for a 100 g print with 150 g to spare.</p>""",
        "faq": [
            ("How much does an empty filament spool weigh?", "It depends on the brand and material. Plastic spools are often around 150–250 g and cardboard spools are lighter. Weigh an empty one of the same brand for an exact figure."),
            ("Should I leave a safety margin?", "Yes. Leave 5–10% extra for purging, skirts and the filament left in the tube and extruder."),
            ("Can I swap spools mid-print?", "Most printers can pause for a filament change, but the seam may show. It is easier to check the spool before you start."),
        ],
        "related": ["filament-length", "3d-print-cost"],
    },
    {
        "slug": "electricity-cost",
        "calc": "electricity",
        "name": "3D Printer Electricity Cost Calculator",
        "seo_title": "3D Printer Electricity Cost Calculator – Per Print, Month and Year",
        "description": "See how much electricity your 3D printer uses per print, per month and per year. Enter real power, print time and your price per kWh.",
        "card": "Power cost per print, month and year.",
        "lead": "Electricity is usually a small part of a print's cost, but long prints and heated enclosures add up. Find out what yours costs.",
        "fields": [
            F("watts", "Average power", 120, "W", "Average while printing, not the PSU rating"),
            F("hours", "Print time", 5, "hours"),
            F("kwhPrice", "Electricity price", 0.17, "per kWh"),
            F("monthlyHours", "Printing per month", 100, "hours", "Optional"),
            CURRENCY,
        ],
        "how": """<div class="formula">energy (kWh) = watts × hours ÷ 1000
cost         = energy × price per kWh</div>
<p>The number on the power supply label is its maximum, not what the printer uses. A printer draws the most while heating the bed, then much less. The most accurate figure comes from a cheap smart plug with energy monitoring left on for a full print.</p>""",
        "example": """<p>A printer averaging 120 W for a 5-hour print uses 120 × 5 ÷ 1000 = <strong>0.6 kWh</strong>. At $0.17 per kWh that's <strong>$0.10</strong>. Printing 100 hours a month costs about $2.04 a month, or $24.48 a year.</p>""",
        "faq": [
            ("How many watts does a 3D printer use?", "It varies by printer, bed size and temperatures. Use a smart plug to measure your own average instead of trusting a typical figure."),
            ("Does the heated bed use most of the power?", "Usually, yes. Heating the bed takes the most power, and it keeps cycling during the print. Higher bed temperatures for ABS or PC use noticeably more than PLA."),
            ("Does an enclosure save electricity?", "It can, because the bed and hotend lose less heat. It also helps ABS and ASA prints, which like a warm chamber."),
        ],
        "related": ["3d-print-cost", "selling-price"],
    },
    {
        "slug": "resin-cost",
        "calc": "resin",
        "name": "Resin Print Cost Calculator",
        "seo_title": "Resin 3D Print Cost Calculator (MSLA / SLA)",
        "description": "Calculate what a resin print costs from your slicer's volume, the bottle price, failed prints and consumables such as IPA and gloves.",
        "card": "Resin, failures, IPA and gloves per print.",
        "lead": "Resin printing has hidden costs: supports, failed plates, IPA and gloves. Include them to get a real cost per model.",
        "fields": [
            F("volume", "Resin volume", 50, "ml", "From your slicer, including supports"),
            F("bottlePrice", "Bottle price", 30),
            F("bottleMl", "Bottle size", 1000, "ml"),
            F("failRate", "Failed print allowance", 10, "%"),
            F("consumables", "Consumables", 5, "%", "IPA, gloves, paper towels, FEP wear"),
            CURRENCY,
        ],
        "how": """<div class="formula">resin = ml × bottle price ÷ bottle ml
total = resin × (1 + failure %) × (1 + consumables %)</div>
<p>Use the volume your slicer reports after supports are added. Resin slicers such as Lychee and Chitubox show it in the print summary.</p>""",
        "example": """<p>A 50 ml model from a $30 / 1000 ml bottle uses $1.50 of resin. With a 10% failure allowance and 5% for consumables, the print costs 1.50 × 1.10 × 1.05 = <strong>$1.73</strong>.</p>""",
        "faq": [
            ("Is resin printing more expensive than FDM?", "Per gram of plastic, usually yes, and you also pay for IPA, gloves and screen or FEP film replacements. For small detailed models the difference is often small."),
            ("Does hollowing save resin?", "Yes. Hollowing a solid model with drain holes can cut resin use a lot. Recalculate with the hollowed volume from your slicer."),
            ("Do I include supports?", "Yes. Supports are resin you pay for. Use the slicer's volume after supports are generated."),
        ],
        "related": ["3d-print-cost", "selling-price"],
    },
    {
        "slug": "e-steps",
        "calc": "esteps",
        "name": "E-steps Calibration Calculator",
        "seo_title": "E-steps Calculator – Calibrate Your Extruder in 5 Minutes",
        "description": "Calibrate your extruder's E-steps: mark the filament, extrude 100 mm, measure what's left and get the new value with the Marlin command.",
        "card": "Mark, extrude 100 mm, measure, done.",
        "lead": "If your extruder pushes too much or too little filament, every print suffers. Calibrate E-steps once and fix it at the source.",
        "fields": [
            F("current", "Current E-steps", 93, "steps/mm", "Send M503 and look for M92 E…"),
            F("markDistance", "Mark distance", 120, "mm", "How far above the extruder you marked"),
            F("requested", "Extruded", 100, "mm", "What you told the printer to push"),
            F("remaining", "Distance left to the mark", 23, "mm", "Measure after extruding"),
        ],
        "steps": [
            "Heat the hotend to your normal printing temperature.",
            "Mark the filament 120 mm above where it enters the extruder.",
            "Send M83 (relative extrusion), then G1 E100 F100 to extrude 100 mm slowly.",
            "Measure from the extruder entry to your mark and enter it above.",
            "Send the M92 command shown in the result, then M500 to save it.",
        ],
        "how": """<div class="formula">actual = mark distance − distance left
new E-steps = current × extruded ÷ actual</div>
<p>On printers running Klipper there are no E-steps. Use the <a href="/calculators/rotation-distance/">rotation distance calculator</a> instead.</p>""",
        "example": """<p>The printer is set to 93 steps/mm. You mark at 120 mm, extrude 100 mm, and 23 mm is left. The extruder actually moved 97 mm, so the new value is 93 × 100 ÷ 97 = <strong>95.88</strong>.</p>""",
        "faq": [
            ("Should I calibrate E-steps or flow first?", "E-steps first. E-steps fixes the extruder hardware. Flow rate then fine-tunes each filament."),
            ("Why extrude slowly?", "A slow feed (F100, about 1.7 mm/s) avoids slipping and pressure in the hotend, so you measure the extruder itself."),
            ("Do I need to redo it for every filament?", "No. E-steps belong to the extruder. Redo it only after changing the extruder, gears or motor."),
        ],
        "related": ["flow-rate", "rotation-distance"],
    },
    {
        "slug": "rotation-distance",
        "calc": "rotationDistance",
        "name": "Klipper Rotation Distance Calculator",
        "seo_title": "Klipper Rotation Distance Calculator (from steps/mm or calibration)",
        "description": "Convert Marlin steps/mm to Klipper rotation_distance, or correct rotation_distance from a measured extrusion test.",
        "card": "Steps/mm to rotation_distance, or fix it by measuring.",
        "lead": "Klipper uses rotation_distance instead of steps/mm. Convert your old Marlin value, or correct it with a measured test.",
        "fields": [
            S("mode", "Method", [("convert", "Convert from steps/mm"), ("calibrate", "Correct by measurement")]),
            G("convert", [
                F("stepsPerMm", "Steps per mm", 93),
                F("fullSteps", "Full steps per rotation", 200, "", "200 for a 1.8° motor, 400 for 0.9°"),
                F("microsteps", "Microsteps", 16),
            ]),
            G("calibrate", [
                F("oldRd", "Current rotation_distance", 33.5),
                F("requested", "Requested length", 100, "mm"),
                F("actual", "Measured length", 97, "mm"),
            ]),
        ],
        "how": """<p>These are the formulas from Klipper's own documentation:</p>
<div class="formula">rotation_distance = full_steps × microsteps ÷ steps_per_mm
new rotation_distance = old × actual ÷ requested</div>
<p>Note that the correction runs the opposite way to E-steps: if the extruder pushes too little, rotation_distance goes <em>down</em>.</p>""",
        "example": """<p>Converting: a Marlin extruder at 93 steps/mm with a 200-step motor and 16 microsteps gives 200 × 16 ÷ 93 = <strong>34.41</strong>.</p>
<p>Correcting: with rotation_distance 33.5 you ask for 100 mm and measure 97 mm. The new value is 33.5 × 97 ÷ 100 = <strong>32.50</strong>.</p>""",
        "faq": [
            ("Where do I put the value?", "In printer.cfg, under the [extruder] section (or the axis stepper section), as rotation_distance: followed by the number. Then restart Klipper."),
            ("Does the microstep setting change rotation_distance?", "No. In Klipper rotation_distance is independent of microsteps, so you can change microsteps without recalculating."),
            ("Why does my value differ from the manufacturer's?", "Gear wear and filament grip vary between units. The measured value is the one that matches your printer."),
        ],
        "related": ["e-steps", "flow-rate"],
    },
    {
        "slug": "flow-rate",
        "calc": "flow",
        "name": "Flow Rate (Extrusion Multiplier) Calculator",
        "seo_title": "Flow Rate Calculator – Fix Over- and Under-Extrusion",
        "description": "Measure a single-wall cube and get the corrected flow rate or extrusion multiplier for your filament.",
        "card": "Measure a thin wall, get the right flow.",
        "lead": "Every filament flows a little differently. A single-wall test and a pair of calipers give you the right flow rate in a few minutes.",
        "fields": [
            F("currentFlow", "Current flow", 100, "%"),
            F("expected", "Line width in slicer", 0.45, "mm"),
            F("m1", "Measurement 1", 0.48, "mm"),
            F("m2", "Measurement 2", "", "mm"),
            F("m3", "Measurement 3", "", "mm"),
            F("m4", "Measurement 4", "", "mm"),
        ],
        "steps": [
            "Calibrate E-steps or rotation distance first.",
            "Print a 20 mm cube in vase or spiral mode with one perimeter and no top layers.",
            "Measure the wall with calipers on all four sides, away from the corners.",
            "Enter the measurements. Empty fields are ignored.",
        ],
        "how": """<div class="formula">new flow = current flow × line width ÷ average measured wall</div>
<p>If the wall is thicker than the line width, the printer pushes too much plastic and flow goes down.</p>""",
        "example": """<p>Line width is 0.45 mm, flow is 100%, and the walls measure 0.48 mm. The new flow is 100 × 0.45 ÷ 0.48 = <strong>93.75%</strong>.</p>""",
        "faq": [
            ("Flow rate or extrusion multiplier?", "They are the same setting. Cura calls it flow (%), PrusaSlicer calls it extrusion multiplier (1.0 = 100%)."),
            ("Do I calibrate flow for every spool?", "Per filament type and brand is usually enough. A new brand or a very different color can need a quick check."),
            ("My walls are uneven. What now?", "Average several measurements. Very uneven walls point to a mechanical issue, such as a partial clog or a loose extruder, rather than flow."),
        ],
        "related": ["e-steps", "volumetric-flow"],
    },
    {
        "slug": "volumetric-flow",
        "calc": "volumetric",
        "name": "Max Print Speed (Volumetric Flow) Calculator",
        "seo_title": "Max Print Speed Calculator from Volumetric Flow",
        "description": "Find the fastest speed your hotend can actually melt, or the flow a speed needs, from layer height, line width and max volumetric flow.",
        "card": "How fast your hotend can really print.",
        "lead": "Your hotend can only melt so much plastic per second. Past that limit, faster settings only cause under-extrusion.",
        "fields": [
            F("layer", "Layer height", 0.2, "mm"),
            F("width", "Line width", 0.45, "mm"),
            F("maxFlow", "Hotend max flow", 15, "mm³/s", "Measured or from the hotend maker"),
            F("speed", "Planned speed", "", "mm/s", "Optional"),
        ],
        "how": """<div class="formula">flow (mm³/s) = speed × layer height × line width
max speed    = max flow ÷ (layer height × line width)</div>
<p>Max flow depends on the hotend, nozzle, temperature and material. To measure it, print a test with slowly rising speed and note where the walls start to thin, or use your slicer's built-in max flow test.</p>""",
        "example": """<p>A hotend that melts 15 mm³/s, printing 0.2 mm layers with 0.45 mm lines: 15 ÷ (0.2 × 0.45) = <strong>167 mm/s</strong>. Setting 200 mm/s would need 18 mm³/s, which this hotend can't keep up with.</p>""",
        "faq": [
            ("What is a typical max flow?", "It varies widely between standard and high-flow hotends. Measure your own or use the hotend maker's figure."),
            ("Does temperature change the limit?", "Yes. Hotter printing usually raises max flow, up to the point where the material starts to suffer."),
            ("Where do I set it in the slicer?", "PrusaSlicer, OrcaSlicer and Bambu Studio have a max volumetric speed setting in the filament settings. The slicer then slows down automatically."),
        ],
        "related": ["layer-height", "flow-rate"],
    },
    {
        "slug": "layer-height",
        "calc": "layerHeight",
        "name": "Layer Height and Line Width Calculator",
        "seo_title": "Best Layer Height and Line Width for Your Nozzle (with Z full steps)",
        "description": "Find the right layer height and line width for any nozzle, plus 'magic number' layer heights that match your Z axis full steps.",
        "card": "Good layer heights for your nozzle and lead screw.",
        "lead": "Get a sensible range for your nozzle, plus layer heights that line up with full steps of your Z motor for more even layers.",
        "fields": [
            F("nozzle", "Nozzle diameter", 0.4, "mm"),
            F("lead", "Z lead screw lead", 8, "mm", "Travel per turn; 8 mm is common. Leave empty to skip"),
            S("motorSteps", "Z motor", [("200", "1.8° (200 steps)"), ("400", "0.9° (400 steps)")]),
        ],
        "how": """<p>A common rule of thumb:</p>
<div class="formula">layer height ≈ 25–75% of nozzle diameter
line width   ≈ 100–120% of nozzle diameter
one Z full step = lead ÷ motor steps per turn</div>
<p>Microstepping lets the motor stop between full steps, but those positions are less precise. Layer heights that are whole multiples of a full step can give more even layers on lead-screw printers.</p>""",
        "example": """<p>A 0.4 mm nozzle suits layers from 0.10 to 0.30 mm. With an 8 mm lead screw and a 200-step motor, one full step is 8 ÷ 200 = 0.04 mm, so <strong>0.12, 0.16, 0.20, 0.24 and 0.28 mm</strong> fall on full steps.</p>""",
        "faq": [
            ("What layer height is best for a 0.4 mm nozzle?", "0.2 mm is the usual balance of speed and quality. Go to 0.12–0.16 mm for detail, or 0.28 mm for fast drafts."),
            ("Do magic number layer heights matter?", "They matter most on printers with lead screws and visible layer banding. Many modern printers show little difference, but it costs nothing to use them."),
            ("Can I use a wider line than the nozzle?", "Yes, up to about 120% is common and makes stronger walls. Much wider lines need more flow, so check the max speed calculator."),
        ],
        "related": ["volumetric-flow", "flow-rate"],
    },
    {
        "slug": "shrinkage",
        "calc": "shrinkage",
        "name": "Shrinkage Compensation Calculator",
        "seo_title": "3D Print Shrinkage Calculator – Get Exact Dimensions",
        "description": "Measure a test print and get the scale percentage that makes your parts come out the size you designed.",
        "card": "Scale factor for parts that come out the right size.",
        "lead": "Plastic shrinks as it cools, some materials more than others. Print a test, measure it and scale your parts to come out the size you designed.",
        "fields": [
            F("design", "Designed size", 100, "mm"),
            F("mx", "Measured X", 99.3, "mm"),
            F("my", "Measured Y", "", "mm", "Optional"),
            F("mz", "Measured Z", "", "mm", "Optional"),
        ],
        "steps": [
            "Calibrate E-steps and flow first, so you measure shrinkage and not over-extrusion.",
            "Print a 100 mm test bar or cube in the material you want to correct.",
            "Let it cool fully to room temperature, then measure it with calipers.",
            "Enter the scale in your slicer's scale or shrinkage compensation setting.",
        ],
        "how": """<div class="formula">scale % = designed size ÷ measured size × 100</div>
<p>Longer test parts give more accurate results, because a 0.1 mm caliper error matters less on 100 mm than on 20 mm.</p>""",
        "example": """<p>A 100 mm test bar measures 99.3 mm. The scale is 100 ÷ 99.3 × 100 = <strong>100.70%</strong>.</p>""",
        "faq": [
            ("Which materials shrink the most?", "Generally ABS, ASA, nylon and PC shrink more than PLA and PETG. Measure each material you use for precise parts."),
            ("Should X, Y and Z use the same scale?", "Not always. Z often behaves differently from X and Y, so measure all three if exact height matters."),
            ("My holes are too small. Is that shrinkage?", "Partly, but small holes also close up for other reasons. Many slicers have a separate hole or XY compensation setting for that."),
        ],
        "related": ["flow-rate", "e-steps"],
    },
    {
        "slug": "selling-price",
        "calc": "sellingPrice",
        "name": "3D Print Selling Price Calculator",
        "seo_title": "How to Price 3D Prints – Selling Price Calculator (Etsy and local)",
        "description": "Turn your print cost into a selling price that covers marketplace fees and leaves the profit margin you want. Etsy fees pre-filled.",
        "card": "A price that covers fees and keeps your margin.",
        "lead": "Marketplace fees are taken from the selling price, not your cost, so adding them on top doesn't work. This calculator gets the price that leaves you the margin you want.",
        "fields": [
            F("cost", "Cost per print", 4.92, "", "From the cost calculator"),
            F("margin", "Profit margin", 30, "% of price"),
            F("commission", "Marketplace commission", 6.5, "%", "Etsy's transaction fee is 6.5%"),
            F("processing", "Payment processing", 0, "%", "Varies by country; check your marketplace"),
            F("fixedFees", "Fixed fees per sale", 0.20, "", "Etsy listing fee is $0.20"),
            CURRENCY,
        ],
        "how": """<div class="formula">price = (cost + fixed fees) ÷ (1 − fee % − margin %)</div>
<p>Because the percentage fees and your margin both come out of the price, they are subtracted from 1 instead of added to the cost. Check your marketplace's current fee page before you publish a price, since fees change.</p>""",
        "example": """<p>A print costs $4.92. On Etsy with a 6.5% transaction fee, a $0.20 listing fee and a 30% margin: (4.92 + 0.20) ÷ (1 − 0.065 − 0.30) = <strong>$8.06</strong>. You keep $2.42 profit after $0.72 in fees.</p>""",
        "faq": [
            ("How do I price 3D prints?", "Start from your full cost, including your time, then use a price that covers marketplace fees and leaves a margin. Check similar listings to make sure the price is realistic."),
            ("What margin should I use?", "Many small sellers aim for 30–50% of the price, but it depends on competition and how unique the design is."),
            ("Do I need a license to sell prints of someone else's model?", "Often yes. Many models on sharing sites are free for personal use only. Check the model's license before selling prints."),
        ],
        "related": ["3d-print-cost", "resin-cost"],
    },
]

HOME_POPULAR = ["3d-print-cost", "filament-length", "e-steps", "rotation-distance", "flow-rate", "selling-price"]

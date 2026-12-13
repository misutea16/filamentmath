"""Inline SVG art: one icon per page (coloured by the theme through CSS classes) and a hero drawing per theme."""

def icon(slug, cls=""):
    body = ICONS.get(slug, ICONS["default"])
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true"><circle class="ibg" cx="24" cy="24" r="24"/>{body}</svg>'


ICONS = {
    # coin stack
    "3d-print-cost": '<ellipse class="i2" cx="24" cy="33" rx="13" ry="5"/><rect class="i2" x="11" y="27" width="26" height="6"/>'
                     '<ellipse class="i1" cx="24" cy="27" rx="13" ry="5"/><rect class="i1" x="11" y="19" width="26" height="8"/>'
                     '<ellipse class="i3" cx="24" cy="19" rx="13" ry="5"/>',
    # spool
    "filament-length": '<circle class="i1" cx="24" cy="24" r="15"/><circle class="i3" cx="24" cy="24" r="10"/>'
                       '<circle class="ibg" cx="24" cy="24" r="4"/><path class="l1" d="M38 30c4 3 4 8 0 10" fill="none" stroke-width="2.5" stroke-linecap="round"/>',
    # spool on a scale
    "spool-remaining": '<circle class="i1" cx="24" cy="19" r="10"/><circle class="ibg" cx="24" cy="19" r="3.5"/>'
                       '<rect class="i2" x="10" y="31" width="28" height="5" rx="2"/><rect class="i3" x="14" y="36" width="20" height="4" rx="1"/>',
    # lightning bolt
    "electricity-cost": '<path class="i1" d="M27 8 14 27h9l-3 13 14-20h-9z"/>',
    # resin bottle and drop
    "resin-cost": '<rect class="i2" x="14" y="16" width="14" height="22" rx="3"/><rect class="i3" x="17" y="11" width="8" height="6" rx="1"/>'
                  '<path class="i1" d="M35 20c3 5 5 8 5 11a5 5 0 0 1-10 0c0-3 2-6 5-11z"/>',
    # extruder block and nozzle
    "e-steps": '<rect class="i2" x="13" y="10" width="22" height="15" rx="3"/><path class="i1" d="M18 25h12l-4 9h-4z"/>'
               '<rect class="i3" x="23" y="34" width="2.5" height="7"/>',
    # gear with arrow
    "rotation-distance": '<circle class="i2" cx="24" cy="24" r="11"/><circle class="ibg" cx="24" cy="24" r="4"/>'
                         '<path class="l1" d="M10 18a15 15 0 0 1 24-7" fill="none" stroke-width="3" stroke-linecap="round"/><path class="i1" d="M35 6l1 9-8-2z"/>',
    # nozzle and three lines
    "flow-rate": '<path class="i2" d="M16 8h16v10l-5 8h-6l-5-8z"/><rect class="i1" x="10" y="31" width="28" height="3.5" rx="1.5"/>'
                 '<rect class="i3" x="10" y="36.5" width="28" height="3.5" rx="1.5"/>',
    # speedometer
    "volumetric-flow": '<path class="i2" d="M9 32a15 15 0 0 1 30 0z"/><path class="ibg" d="M15 32a9 9 0 0 1 18 0z"/>'
                       '<path class="l1" d="M24 32 32 20" stroke-width="3.5" stroke-linecap="round"/><circle class="i1" cx="24" cy="32" r="3"/>',
    # stacked layers
    "layer-height": '<rect class="i3" x="11" y="31" width="26" height="5" rx="1.5"/><rect class="i1" x="13" y="25" width="22" height="5" rx="1.5"/>'
                    '<rect class="i2" x="15" y="19" width="18" height="5" rx="1.5"/><rect class="i1" x="17" y="13" width="14" height="5" rx="1.5"/>',
    # square with arrows in
    "shrinkage": '<rect class="i2" x="16" y="16" width="16" height="16" rx="2"/>'
                 '<path class="l1" d="M7 24h6M35 24h6M24 7v6M24 35v6" stroke-width="3" stroke-linecap="round"/>',
    # price tag
    "selling-price": '<path class="i1" d="M10 22V11h11l17 17-11 11z"/><circle class="ibg" cx="16" cy="17" r="2.8"/>'
                     '<path class="l3" d="M22 28l6-6" stroke-width="3" stroke-linecap="round"/>',
    # table
    "materials": '<rect class="i2" x="10" y="12" width="28" height="24" rx="3"/><rect class="i1" x="10" y="12" width="28" height="6" rx="2"/>'
                 '<path class="l3" d="M10 24h28M10 30h28M20 18v18" stroke-width="2"/>',
    "default": '<circle class="i1" cx="24" cy="24" r="10"/>',
}

LOGO = ('<svg viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="13" style="fill:var(--acc)"/>'
        '<circle cx="14" cy="14" r="8" style="fill:var(--head-bg)"/><circle cx="14" cy="14" r="3" style="fill:var(--acc)"/></svg>')

HERO = {
    "atolye": """<svg viewBox="0 0 320 260" role="img" aria-label="A 3D printer printing an orange part">
<rect x="40" y="20" width="240" height="220" rx="10" fill="none" stroke="#3a3f48" stroke-width="10"/>
<rect x="40" y="70" width="240" height="10" fill="#4a505b"/>
<rect x="138" y="58" width="46" height="34" rx="5" fill="#5c636f"/>
<path d="M152 92h18l-5 16h-8z" fill="#c8ccd2"/>
<path d="M162 20 C 200 -10, 290 10, 300 60" fill="none" stroke="#ff6a1f" stroke-width="3"/>
<circle cx="300" cy="62" r="18" fill="#ff6a1f"/><circle cx="300" cy="62" r="6" fill="#16181c"/>
<rect x="70" y="212" width="180" height="10" rx="3" fill="#4a505b"/>
<g fill="#ff6a1f"><rect x="120" y="198" width="82" height="14"/><rect x="124" y="184" width="74" height="14" opacity=".92"/><rect x="128" y="170" width="66" height="14" opacity=".84"/><rect x="132" y="156" width="58" height="14" opacity=".76"/><rect x="136" y="142" width="50" height="14" opacity=".68"/><rect x="140" y="128" width="42" height="14" opacity=".6"/></g>
<rect x="157" y="108" width="8" height="20" fill="#ffb27f"/>
</svg>""",
    "makara": """<svg viewBox="0 0 320 240" role="img" aria-label="Colourful filament spools">
<g transform="translate(95 120)"><circle r="78" fill="#e23d8a"/><circle r="62" fill="#f06aa7"/><circle r="62" fill="none" stroke="#c52c72" stroke-width="3" stroke-dasharray="2 5"/><circle r="26" fill="#1c1b29"/><circle r="14" fill="#ffe45c"/></g>
<g transform="translate(220 90)"><circle r="58" fill="#18b5a5"/><circle r="46" fill="#4fd1c3"/><circle r="46" fill="none" stroke="#0f8d80" stroke-width="3" stroke-dasharray="2 5"/><circle r="19" fill="#1c1b29"/><circle r="10" fill="#ffe45c"/></g>
<g transform="translate(250 190)"><circle r="40" fill="#5b4bdb"/><circle r="31" fill="#8a7ef0"/><circle r="13" fill="#1c1b29"/><circle r="7" fill="#ffe45c"/></g>
<path d="M150 170 C 190 215, 240 235, 300 232" fill="none" stroke="#e23d8a" stroke-width="4" stroke-linecap="round"/>
</svg>""",
}

# Material swatch colours, per theme, for the materials chart.
SWATCH = {
    "atolye": ["#ff6a1f", "#ff8a4c", "#d9541a", "#b8521a", "#ffb27f", "#ffd2b8", "#7a828e"],
    "makara": ["#e23d8a", "#18b5a5", "#5b4bdb", "#ff9f1c", "#ffe45c", "#4fd1c3", "#8a7ef0"],
}

FONTS = {
    "atolye": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600;700&display=swap",
    "makara": "https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap",
}

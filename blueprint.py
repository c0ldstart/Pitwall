"""Schematic race car blueprint artwork."""

def get_f1_blueprint_svg(light_mode: bool = False) -> str:
    """Return an interactive multi-zone Formula 1 engineering CAD blueprint SVG."""
    grid_minor = "rgba(76, 154, 255, 0.08)" if not light_mode else "rgba(29, 78, 216, 0.07)"
    grid_major = "rgba(76, 154, 255, 0.17)" if not light_mode else "rgba(29, 78, 216, 0.14)"
    line_primary = "#E2E8F0" if not light_mode else "#0F172A"
    line_secondary = "#94A3B8" if not light_mode else "#475569"
    line_dim = "rgba(148, 163, 184, 0.42)" if not light_mode else "rgba(71, 85, 105, 0.42)"
    accent_cyan = "#4C9AFF" if not light_mode else "#1D4ED8"
    accent_red = "#E10600" if not light_mode else "#D40500"
    chassis_fill = "rgba(76, 154, 255, 0.05)" if not light_mode else "rgba(29, 78, 216, 0.04)"

    svg_raw = f"""
<svg class="pitwall-bp-svg" viewBox="0 0 1120 320" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Interactive Formula 1 Car Engineering Blueprint">
<defs>
<pattern id="pitwall-bp-minor" width="20" height="20" patternUnits="userSpaceOnUse">
<path d="M 20 0 L 0 0 0 20" fill="none" stroke="{grid_minor}" stroke-width="0.8"/>
</pattern>
<pattern id="pitwall-bp-major" width="100" height="100" patternUnits="userSpaceOnUse">
<rect width="100" height="100" fill="url(#pitwall-bp-minor)"/>
<path d="M 100 0 L 0 0 0 100" fill="none" stroke="{grid_major}" stroke-width="1.1"/>
</pattern>
<radialGradient id="pitwall-bp-spot" cx="50%" cy="50%" r="55%">
<stop offset="0%" stop-color="{accent_cyan}" stop-opacity="0.22"/>
<stop offset="55%" stop-color="{accent_red}" stop-opacity="0.06"/>
<stop offset="100%" stop-color="transparent" stop-opacity="0"/>
</radialGradient>
</defs>
<rect x="0" y="0" width="1120" height="320" fill="url(#pitwall-bp-major)"/>
<g stroke="{line_dim}" stroke-width="1" fill="none">
<path d="M 24 20 H 46 M 35 9 V 31"/>
<path d="M 1074 20 H 1096 M 1085 9 V 31"/>
<path d="M 24 298 H 46 M 35 287 V 309"/>
<path d="M 1074 298 H 1096 M 1085 287 V 309"/>
<line x1="70" y1="268" x2="1050" y2="268" stroke-dasharray="6 5"/>
</g>
<g class="pitwall-bp-dims" stroke="{line_dim}" stroke-width="0.9" fill="{line_secondary}" font-family="'IBM Plex Mono', monospace" font-size="10">
<line x1="258" y1="286" x2="848" y2="286"/>
<line x1="258" y1="274" x2="258" y2="294"/>
<line x1="848" y1="274" x2="848" y2="294"/>
<text x="553" y="302" text-anchor="middle" stroke="none">WHEELBASE 3600 MM · 5 M PCHIP TELEMETRY DATUM</text>
<text x="84" y="34" stroke="none">ELEVATION · CAD CHASSIS REV-26</text>
<text x="1036" y="34" text-anchor="end" stroke="none">TRACK SCALE 1:18</text>
</g>
<g class="pitwall-bp-aero" fill="none" stroke="{accent_cyan}" stroke-width="1.15" stroke-dasharray="10 7" opacity="0.58">
<path d="M 38 228 C 110 226, 170 202, 240 162 C 325 112, 430 74, 575 74 C 710 74, 815 92, 955 76 C 1015 70, 1060 66, 1090 64"/>
<path d="M 48 248 C 130 245, 210 224, 290 198 C 390 166, 480 154, 620 156 C 750 158, 860 154, 980 132 C 1035 122, 1068 118, 1094 116" opacity="0.45"/>
<path d="M 60 264 C 240 262, 540 262, 810 262 C 895 262, 965 244, 1076 218" stroke="{accent_red}" opacity="0.45"/>
</g>
<g class="pitwall-bp-zone" data-bp-zone="front-wing" data-bp-title="FRONT WING ASSEMBLY" data-bp-spec="3-ELEMENT CARBON CASCADE · ~28% AERO BALANCE · RIDE HEIGHT 18 MM">
<rect x="88" y="160" width="188" height="106" rx="10" fill="transparent" class="pitwall-bp-hit"/>
<path d="M 108 242 L 122 214 L 166 204 L 222 198 L 228 246 L 114 252 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.8" stroke-linejoin="round"/>
<path d="M 116 238 Q 168 232 220 226 M 120 228 Q 172 219 222 212" fill="none" stroke="{accent_cyan}" stroke-width="1.35"/>
<path d="M 132 204 C 195 190, 260 176, 336 168 L 336 196 C 272 204, 200 212, 140 214 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.9" stroke-linejoin="round"/>
<line x1="126" y1="176" x2="126" y2="210" stroke="{accent_red}" stroke-width="1.2" stroke-dasharray="3 3"/>
<circle cx="126" cy="176" r="3" fill="{accent_red}"/>
<text x="126" y="169" text-anchor="middle" class="pitwall-bp-tag" fill="{accent_red}">FW-01</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="front-axle" data-bp-title="FRONT AXLE &amp; BRAKE DUCT" data-bp-spec="DOUBLE-WISHBONE PUSHROD · 328 MM CARBON-CARBON ROTOR · 18&quot; RIM">
<circle cx="258" cy="216" r="56" fill="transparent" class="pitwall-bp-hit"/>
<g stroke="{line_secondary}" stroke-width="1.4" fill="none">
<line x1="258" y1="216" x2="342" y2="178"/>
<line x1="258" y1="216" x2="352" y2="210"/>
<line x1="258" y1="200" x2="338" y2="166" stroke="{accent_cyan}"/>
</g>
<circle cx="258" cy="216" r="50" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="2.4"/>
<circle cx="258" cy="216" r="34" fill="none" stroke="{accent_cyan}" stroke-width="1.3" stroke-dasharray="14 6" class="pitwall-bp-wheel"/>
<circle cx="258" cy="216" r="20" fill="none" stroke="{line_secondary}" stroke-width="1.2"/>
<circle cx="258" cy="216" r="6" fill="none" stroke="{accent_red}" stroke-width="1.8"/>
<text x="258" y="152" text-anchor="middle" class="pitwall-bp-tag" fill="{line_secondary}">FA-18</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="cockpit" data-bp-title="MONOCOQUE, HALO &amp; DRIVER CELL" data-bp-spec="TITANIUM HALO · 100 HZ THROTTLE / BRAKE / STEERING TELEMETRY">
<rect x="336" y="102" width="212" height="128" rx="10" fill="transparent" class="pitwall-bp-hit"/>
<path d="M 336 168 L 418 158 L 456 156 L 526 118 L 568 118 L 568 188 L 336 206 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.9" stroke-linejoin="round"/>
<path d="M 412 158 C 430 132, 474 128, 514 146" fill="none" stroke="{accent_cyan}" stroke-width="2.6" stroke-linecap="round"/>
<line x1="454" y1="138" x2="444" y2="158" stroke="{accent_cyan}" stroke-width="2"/>
<circle cx="486" cy="147" r="11" fill="none" stroke="{line_primary}" stroke-width="1.5"/>
<path d="M 477 146 L 494 148" stroke="{accent_red}" stroke-width="1.6"/>
<path d="M 544 118 V 98 M 534 100 H 554" stroke="{accent_red}" stroke-width="1.6"/>
<text x="458" y="108" text-anchor="middle" class="pitwall-bp-tag" fill="{accent_cyan}">HALO-CELL</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="aero-floor" data-bp-title="SIDEPOD &amp; VENTURI FLOOR" data-bp-spec="GROUND-EFFECT TUNNELS · ~62% TOTAL DOWNFORCE · LOW-DRAG UNDERCUT">
<rect x="380" y="182" width="386" height="84" rx="10" fill="transparent" class="pitwall-bp-hit"/>
<path d="M 412 192 C 470 184, 580 184, 718 198 L 760 226 L 760 250 L 386 250 L 386 226 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.8" stroke-linejoin="round"/>
<path d="M 386 248 H 768 L 814 234" fill="none" stroke="{accent_red}" stroke-width="2"/>
<path d="M 426 210 C 495 206, 610 210, 720 226" fill="none" stroke="{accent_cyan}" stroke-width="1.3" stroke-dasharray="5 4"/>
<line x1="576" y1="250" x2="576" y2="274" stroke="{accent_red}" stroke-width="1.1" stroke-dasharray="3 3"/>
<text x="576" y="238" text-anchor="middle" class="pitwall-bp-tag" fill="{accent_red}">VENTURI FLOOR</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="power-unit" data-bp-title="1.6L V6 HYBRID POWER UNIT" data-bp-spec="15,000 RPM ICE · 120 KW MGU-K · 8-SPEED SEAMLESS SHIFT">
<rect x="556" y="110" width="234" height="114" rx="10" fill="transparent" class="pitwall-bp-hit"/>
<path d="M 568 118 C 618 118, 675 138, 764 156 L 792 178 L 780 210 L 568 190 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.9" stroke-linejoin="round"/>
<path d="M 578 120 L 702 128 L 748 152" fill="none" stroke="{accent_cyan}" stroke-width="1.5"/>
<rect x="614" y="156" width="84" height="34" rx="5" fill="none" stroke="{accent_red}" stroke-width="1.3" stroke-dasharray="4 3"/>
<circle cx="634" cy="173" r="8" fill="none" stroke="{accent_cyan}" stroke-width="1.3"/>
<circle cx="658" cy="173" r="8" fill="none" stroke="{accent_cyan}" stroke-width="1.3"/>
<circle cx="682" cy="173" r="8" fill="none" stroke="{accent_cyan}" stroke-width="1.3"/>
<text x="665" y="148" text-anchor="middle" class="pitwall-bp-tag" fill="{accent_cyan}">PU · 15K RPM</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="rear-axle" data-bp-title="REAR AXLE &amp; DIFFUSER" data-bp-spec="PULLROD SUSPENSION · STEPPED DIFFUSER RAMP · TRACTION DELIVERY">
<circle cx="848" cy="214" r="58" fill="transparent" class="pitwall-bp-hit"/>
<g stroke="{line_secondary}" stroke-width="1.4" fill="none">
<line x1="766" y1="186" x2="848" y2="214"/>
<line x1="774" y1="226" x2="848" y2="214"/>
</g>
<circle cx="848" cy="214" r="52" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="2.5"/>
<circle cx="848" cy="214" r="36" fill="none" stroke="{accent_cyan}" stroke-width="1.35" stroke-dasharray="15 6" class="pitwall-bp-wheel"/>
<circle cx="848" cy="214" r="21" fill="none" stroke="{line_secondary}" stroke-width="1.2"/>
<circle cx="848" cy="214" r="6.5" fill="none" stroke="{accent_red}" stroke-width="1.8"/>
<text x="848" y="148" text-anchor="middle" class="pitwall-bp-tag" fill="{line_secondary}">RA-18</text>
</g>
<g class="pitwall-bp-zone" data-bp-zone="rear-wing" data-bp-title="REAR WING &amp; DRS ACTUATOR" data-bp-spec="SWAN-NECK PYLON · HYDRAULIC DRS FLAP · +14 KM/H STRAIGHT DELTA">
<rect x="884" y="88" width="126" height="148" rx="10" fill="transparent" class="pitwall-bp-hit"/>
<path d="M 792 178 C 845 160, 890 132, 920 118" fill="none" stroke="{line_primary}" stroke-width="2"/>
<path d="M 898 188 L 952 178 L 948 194 L 898 200 Z" fill="{chassis_fill}" stroke="{line_secondary}" stroke-width="1.4"/>
<path d="M 910 104 L 986 98 L 976 196 L 916 202 Z" fill="{chassis_fill}" stroke="{line_primary}" stroke-width="1.8" stroke-linejoin="round"/>
<path d="M 914 134 C 942 132, 962 122, 982 108" fill="none" stroke="{accent_cyan}" stroke-width="2.2"/>
<path d="M 926 112 C 950 106, 970 102, 994 102" fill="none" stroke="{accent_red}" stroke-width="1.8" stroke-dasharray="4 3"/>
<circle cx="954" cy="112" r="3" fill="{accent_red}"/>
<text x="954" y="86" text-anchor="middle" class="pitwall-bp-tag" fill="{accent_red}">DRS WING</text>
</g>
<circle class="pitwall-bp-spot-circle" cx="560" cy="170" r="135" fill="url(#pitwall-bp-spot)"/>
<g class="pitwall-bp-crosshair" stroke="{accent_red}" stroke-width="0.9" stroke-dasharray="4 4" opacity="0">
<line class="pitwall-bp-xh-v" x1="560" y1="0" x2="560" y2="320"/>
<line class="pitwall-bp-xh-h" x1="0" y1="160" x2="1120" y2="160"/>
<circle class="pitwall-bp-xh-dot" cx="560" cy="160" r="4" fill="none" stroke="{accent_red}" stroke-width="1.4"/>
</g>
</svg>
"""
    return " ".join(line.strip() for line in svg_raw.splitlines() if line.strip())



"""Three-dimensional Pitwall car showcase."""

import html
import json
import re

from styles import get_palette


def build_f1_car_3d_html(
    primary_color: str,
    accent_color: str,
    driver_a_label: str,
    driver_b_label: str,
    gp_label: str,
    light_mode: bool = False,
    height_px: int = 475,
    three_script: str | None = None,
) -> str:
    """Return a self-contained theme-synced Three.js 3D CAD Blueprint F1 showcase with raycasted hover/click parts."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", primary_color):
        primary_color = "#4C9AFF"
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", accent_color):
        accent_color = "#E10600"
    height_px = max(200, min(int(height_px), 1200))
    safe_driver_a = html.escape(driver_a_label)
    safe_driver_b = html.escape(driver_b_label)
    safe_gp = html.escape(gp_label)
    pal = get_palette(light_mode)
    cad_base = "#0F172A" if light_mode else "#67E8F9"
    cad_grid_major = "#CBD5E1" if light_mode else "#1E3A5F"
    cad_grid_minor = "#E2E8F0" if light_mode else "#112238"
    payload = {
        "primaryColor": primary_color,
        "accentColor": accent_color,
        "driverALabel": driver_a_label,
        "driverBLabel": driver_b_label,
        "gpLabel": gp_label,
        "lightMode": bool(light_mode),
        "bgMain": pal["bg_main"],
        "bgPanel": pal["bg_panel"],
        "bgSecondary": pal["bg_secondary"],
        "textPrimary": pal["text_primary"],
        "textSecondary": pal["text_secondary"],
        "border": pal["border"],
        "borderStrong": pal["border_strong"],
        "red": pal["racing_red"],
        "blue": pal["telemetry_blue"],
        "cadBase": cad_base,
        "cadGridMajor": cad_grid_major,
        "cadGridMinor": cad_grid_minor,
    }
    data_json = json.dumps(payload).replace("</", "<\\/")

    # Inline the trusted bundled library in desktop views so no file-to-file
    # access is required. Escape closing script tags before embedding.
    if three_script is None:
        script_tag = '<script src="three_pitwall.js"></script>'
    else:
        safe_script = re.sub(r"</script", lambda m: "<\\/" + m.group()[2:], three_script, flags=re.I)
        script_tag = f"<script>{safe_script}</script>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: {height_px}px;
    overflow: hidden;
    background: {pal["bg_main"]};
    color: {pal["text_primary"]};
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    user-select: none;
  }}
  #viewport {{
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }}
  #canvas-mount {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    cursor: grab;
  }}
  #canvas-mount:active {{ cursor: grabbing; }}
  #cad-labels {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    z-index: 6;
  }}
  .cad-tag {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    letter-spacing: 0.04em;
    color: {"#0F172A" if light_mode else "#A5F3FC"};
    background: {"rgba(250, 250, 250, 0.90)" if light_mode else "rgba(9, 11, 14, 0.84)"};
    border: 1px solid {"rgba(15, 23, 42, 0.22)" if light_mode else "rgba(103, 232, 249, 0.35)"};
    border-radius: 4px;
    padding: 1px 6px;
    white-space: nowrap;
  }}
  .hud-top {{
    position: absolute;
    top: 12px;
    left: 14px;
    right: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    pointer-events: none;
    z-index: 10;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-variant-numeric: tabular-nums;
    color: {pal["text_secondary"]};
  }}
  .hud-top-item {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 10px;
    border-radius: 8px;
    background: {"rgba(255, 255, 255, 0.90)" if light_mode else "rgba(16, 19, 24, 0.84)"};
    border: 1px solid {pal["border"]};
    pointer-events: auto;
  }}
  .swatch {{
    width: 10px;
    height: 10px;
    border-radius: 3px;
    display: inline-block;
    flex-shrink: 0;
  }}
  .dock-wrap {{
    position: absolute;
    left: 50%;
    bottom: 12px;
    transform: translateX(-50%);
    width: min(960px, calc(100% - 24px));
    z-index: 12;
    display: flex;
    flex-direction: column;
    align-items: center;
    transition: transform 180ms cubic-bezier(0.16, 1, 0.3, 1);
  }}
  .dock-wrap.collapsed {{
    transform: translate(-50%, calc(100% - 28px));
  }}
  .dock-toggle {{
    background: transparent;
    color: {pal["text_secondary"]};
    border: 0;
    border-radius: 6px;
    padding: 5px 12px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    cursor: pointer;
    transition: color 140ms ease, border-color 140ms ease;
  }}
  .dock-toggle:hover {{
    color: {pal["text_primary"]};
    background: {pal["table_hover"]};
  }}
  .dock-bar {{
    width: 100%;
    background: {"rgba(255, 255, 255, 0.94)" if light_mode else "rgba(16, 19, 24, 0.92)"};
    border: 1px solid {pal["border"]};
    border-radius: 10px;
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .dock-readout {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-variant-numeric: tabular-nums;
    border-bottom: 1px solid {pal["border"]};
    padding-bottom: 5px;
  }}
  .dock-readout strong {{
    color: {pal["text_primary"]};
    font-weight: 600;
  }}
  .dock-spec {{
    color: {pal["text_secondary"]};
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .dock-controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }}
  .btn-group {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    flex-wrap: wrap;
  }}
  .cam-btn {{
    background: transparent;
    color: {pal["text_secondary"]};
    border: 0;
    border-radius: 6px;
    height: 32px;
    padding: 0 12px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    cursor: pointer;
    white-space: nowrap;
    transition: background-color 140ms ease, color 140ms ease, border-color 140ms ease;
  }}
  .cam-btn:hover {{
    color: {pal["text_primary"]};
    background: {pal["table_hover"]};
  }}
  .cam-btn:focus-visible, .dock-toggle:focus-visible, input[type="range"]:focus-visible {{
    outline: 2px solid {pal["telemetry_blue"]};
    outline-offset: 2px;
  }}
  .cam-btn.active {{
    background: {pal["table_hover"]};
    color: {pal["text_primary"]};
    font-weight: 600;
  }}
  .cam-btn.toggle-on {{
    color: {pal["text_primary"]};
    background: {pal["table_hover"]};
    font-weight: 600;
  }}
  .slider-wrap {{
    display: inline-flex;
    align-items: center;
    height: 32px;
    gap: 6px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    color: {pal["text_secondary"]};
    font-variant-numeric: tabular-nums;
  }}
  input[type="range"] {{
    accent-color: {pal["racing_red"]};
    width: 96px;
    margin: 0;
    cursor: pointer;
  }}
  #fallback {{
    position: absolute;
    inset: 0;
    display: none;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    gap: 8px;
    padding: 24px;
    text-align: center;
    background: {pal["bg_main"]};
    color: {pal["text_secondary"]};
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
  }}
  @media (prefers-reduced-motion: reduce) {{
    .dock-wrap, .cam-btn, .dock-toggle {{ transition: none !important; }}
  }}
</style>
</head>
<body>
<div id="viewport">
  <div id="canvas-mount"></div>
  <div id="cad-labels"></div>
  <div class="hud-top">
    <div class="hud-top-item">
      <span class="swatch" style="background:{primary_color};"></span>
      <span style="color:{pal['text_primary']};font-weight:600;">{safe_driver_a}</span>
      <span>vs</span>
      <span class="swatch" style="background:{accent_color};"></span>
      <span>{safe_driver_b}</span>
    </div>
    <div class="hud-top-item" id="hud-hint">{safe_gp} · 3D Ground-Effect CAD Blueprint · Hover or click any subsystem</div>
  </div>

  <div class="dock-wrap" id="dock-wrap">
    <button type="button" class="dock-toggle" id="dock-toggle" aria-expanded="true">▾ Hide Controls</button>
    <div class="dock-bar">
      <div class="dock-readout">
        <span class="dock-spec" id="zone-readout"><strong>3D CAD CHASSIS BLUEPRINT</strong> · Modern Ground-Effect Spec (3,600 mm Wheelbase · 2,000 mm Width) — Hover or click any aero zone</span>
        <span id="zone-state" style="color:{pal['text_secondary']};flex-shrink:0;">CAD READY</span>
      </div>
      <div class="dock-controls">
        <div class="btn-group" id="cam-presets">
          <button type="button" class="cam-btn active" data-cam="hero">3/4 Hero</button>
          <button type="button" class="cam-btn" data-cam="front">Front Aero</button>
          <button type="button" class="cam-btn" data-cam="side">Side Elevation</button>
          <button type="button" class="cam-btn" data-cam="top">Top Plan</button>
          <button type="button" class="cam-btn" data-cam="rear">Rear DRS</button>
        </div>
        <div class="btn-group">
          <button type="button" class="cam-btn" id="aero-flow-btn">Aero Flow</button>
          <button type="button" class="cam-btn toggle-on" id="dims-btn">Dimensions</button>
          <label class="slider-wrap">
            <span>Explode</span>
            <input type="range" id="explode-slider" min="0" max="100" value="0" />
            <span id="explode-val">0%</span>
          </label>
          <button type="button" class="cam-btn" id="auto-orbit-btn">Auto-Orbit</button>
          <button type="button" class="cam-btn" id="reset-btn">Reset</button>
        </div>
      </div>
    </div>
  </div>
  <div id="fallback">
    <strong style="color:{pal['text_primary']};">3D CAD Blueprint Viewport Unavailable</strong>
    <span>WebGL2 context could not be initialized in this browser environment.</span>
  </div>
</div>

{script_tag}
<script>
(function() {{
  const CFG = {data_json};
  const mount = document.getElementById('canvas-mount');
  const cadLabelsLayer = document.getElementById('cad-labels');
  const fallback = document.getElementById('fallback');
  const zoneReadout = document.getElementById('zone-readout');
  const zoneState = document.getElementById('zone-state');
  const dockWrap = document.getElementById('dock-wrap');
  const dockToggle = document.getElementById('dock-toggle');
  const explodeSlider = document.getElementById('explode-slider');
  const explodeVal = document.getElementById('explode-val');
  const aeroFlowBtn = document.getElementById('aero-flow-btn');
  const dimsBtn = document.getElementById('dims-btn');
  const autoOrbitBtn = document.getElementById('auto-orbit-btn');
  const resetBtn = document.getElementById('reset-btn');
  const camButtons = Array.from(document.querySelectorAll('#cam-presets .cam-btn'));

  if (!window.PITWALL_THREE || !window.THREE) {{
    fallback.style.display = 'flex';
    return;
  }}

  const {{ THREE, OrbitControls, RoomEnvironment }} = window.PITWALL_THREE;
  const prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const isSoftwareGl = (() => {{
    try {{
      const testCanvas = document.createElement('canvas');
      const gl = testCanvas.getContext('webgl2') || testCanvas.getContext('webgl');
      if (!gl) return true;
      const ext = gl.getExtension('WEBGL_debug_renderer_info');
      const param = ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER;
      const gpu = String(gl.getParameter(param) || '');
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      return /SwiftShader|llvmpipe|softpipe|Software|Basic Render/i.test(gpu);
    }} catch (e) {{
      return true;
    }}
  }})();

  let renderer;
  try {{
    renderer = new THREE.WebGLRenderer({{
      antialias: !isSoftwareGl,
      powerPreference: 'high-performance',
      alpha: false,
    }});
  }} catch (e) {{
    fallback.style.display = 'flex';
    return;
  }}

  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = CFG.lightMode ? 1.08 : 1.12;
  renderer.setPixelRatio(isSoftwareGl ? 1 : Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = !isSoftwareGl;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setSize(mount.clientWidth || 960, mount.clientHeight || {height_px});
  mount.appendChild(renderer.domElement);

  renderer.domElement.addEventListener('webglcontextlost', (ev) => {{
    ev.preventDefault();
    fallback.style.display = 'flex';
  }});
  renderer.domElement.addEventListener('webglcontextrestored', () => {{
    fallback.style.display = 'none';
    requestRender();
  }});

  const scene = new THREE.Scene();
  const bgHex = new THREE.Color(CFG.bgMain);
  scene.background = bgHex;
  scene.fog = new THREE.FogExp2(bgHex, 0.028);

  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(35, (mount.clientWidth || 960) / (mount.clientHeight || {height_px}), 0.1, 100);
  camera.position.set(4.55, 1.92, 4.35);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0.42, 0.02);
  controls.enableDamping = !isSoftwareGl;
  controls.dampingFactor = 0.07;
  controls.minDistance = 2.4;
  controls.maxDistance = 11.2;
  controls.minPolarAngle = 0.08;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.enablePan = false;
  controls.autoRotate = !prefersReducedMotion && !isSoftwareGl;
  controls.autoRotateSpeed = 0.58;
  if (controls.autoRotate) autoOrbitBtn.classList.add('active');

  // Balanced Studio Lighting
  const hemi = new THREE.HemisphereLight(
    CFG.lightMode ? 0xf8fafc : 0xe0f2fe,
    CFG.lightMode ? 0xcbd5e1 : 0x09111e,
    CFG.lightMode ? 0.95 : 0.78
  );
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight(0xfff7ed, CFG.lightMode ? 1.85 : 2.15);
  keyLight.position.set(5.8, 7.6, 5.4);
  keyLight.castShadow = !isSoftwareGl;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.camera.near = 1;
  keyLight.shadow.camera.far = 22;
  keyLight.shadow.camera.left = -4.2;
  keyLight.shadow.camera.right = 4.2;
  keyLight.shadow.camera.top = 4.2;
  keyLight.shadow.camera.bottom = -4.2;
  keyLight.shadow.bias = -0.0005;
  keyLight.shadow.normalBias = 0.02;
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(new THREE.Color(CFG.cadBase), CFG.lightMode ? 0.65 : 1.10);
  rimLight.position.set(-5.2, 3.8, -5.8);
  scene.add(rimLight);

  // Team-accented CAD blueprint palette
  const colCadBase = new THREE.Color(CFG.cadBase);
  const colTeamA = new THREE.Color(CFG.primaryColor);
  const colTeamB = new THREE.Color(CFG.accentColor);
  const colRed = new THREE.Color(CFG.red);

  // Blend team colors slightly toward CAD base in Dark mode so dark liveries (e.g. Alpine/Haas) glow crisply
  const colPrimaryEdge = colTeamA.clone().lerp(colCadBase, CFG.lightMode ? 0.22 : 0.32);
  const colAccentEdge = colTeamB.clone().lerp(colCadBase, CFG.lightMode ? 0.14 : 0.22);
  const colStructEdge = colCadBase.clone();

  function createBlueprintFloorTexture() {{
    const c = document.createElement('canvas');
    c.width = 1024; c.height = 1024;
    const ctx = c.getContext('2d');
    ctx.clearRect(0, 0, 1024, 1024);

    // Subtle 500mm major + 250mm minor architectural blueprint grid
    ctx.strokeStyle = CFG.lightMode ? 'rgba(15, 23, 42, 0.055)' : 'rgba(103, 232, 249, 0.055)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 1024; i += 32) {{
      ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 1024); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(1024, i); ctx.stroke();
    }}
    ctx.strokeStyle = CFG.lightMode ? 'rgba(29, 78, 216, 0.13)' : 'rgba(103, 232, 249, 0.14)';
    ctx.lineWidth = 1.5;
    for (let i = 0; i <= 1024; i += 128) {{
      ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 1024); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(1024, i); ctx.stroke();
    }}

    // Soft radial vignette mask so floor grid dissolves seamlessly (zero square edge)
    ctx.globalCompositeOperation = 'destination-in';
    const mask = ctx.createRadialGradient(512, 512, 110, 512, 512, 500);
    mask.addColorStop(0, 'rgba(255,255,255,1)');
    mask.addColorStop(0.58, 'rgba(255,255,255,0.65)');
    mask.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = mask;
    ctx.fillRect(0, 0, 1024, 1024);

    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    if (renderer.capabilities.getMaxAnisotropy) tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    return tex;
  }}

  function createContactShadowTexture() {{
    const c = document.createElement('canvas');
    c.width = 256; c.height = 256;
    const ctx = c.getContext('2d');
    const g = ctx.createRadialGradient(128, 128, 18, 128, 128, 124);
    g.addColorStop(0, CFG.lightMode ? 'rgba(15,23,42,0.22)' : 'rgba(2,6,23,0.75)');
    g.addColorStop(0.55, CFG.lightMode ? 'rgba(15,23,42,0.06)' : 'rgba(6,182,212,0.08)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 256);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }}

  const blueprintGridTex = createBlueprintFloorTexture();
  const contactTex = createContactShadowTexture();

  // Radial-Faded Blueprint Floor Grid + Centerline Axis & Axle Datums
  const gridDisc = new THREE.Mesh(
    new THREE.CircleGeometry(7.6, 64),
    new THREE.MeshBasicMaterial({{
      map: blueprintGridTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    }})
  );
  gridDisc.rotation.x = -Math.PI / 2;
  gridDisc.position.set(0, 0.002, 0);
  scene.add(gridDisc);

  const datumMat = new THREE.LineBasicMaterial({{
    color: colStructEdge,
    transparent: true,
    opacity: CFG.lightMode ? 0.34 : 0.30,
  }});
  // Longitudinal centerline axis (front wing to rear wing wake)
  scene.add(new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, 0.005, 3.35),
      new THREE.Vector3(0, 0.005, -3.15),
    ]),
    datumMat
  ));
  // Front & rear axle datum cross-lines
  for (const az of [1.82, -1.78]) {{
    scene.add(new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(-1.26, 0.005, az),
        new THREE.Vector3(1.26, 0.005, az),
      ]),
      datumMat
    ));
  }}

  const shadowPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(2.55, 6.2),
    new THREE.MeshBasicMaterial({{
      map: contactTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    }})
  );
  shadowPlane.rotation.x = -Math.PI / 2;
  shadowPlane.position.set(0, 0.008, 0.0);
  scene.add(shadowPlane);

  // Shaded Inner Car Core Materials (opaque depthWrite -> natural hidden-line occlusion!)
  function makeCoreMat(hexColor, roughness = 0.56, metalness = 0.22) {{
    return new THREE.MeshStandardMaterial({{
      color: new THREE.Color(hexColor),
      roughness,
      metalness,
      polygonOffset: true,
      polygonOffsetFactor: 2,
      polygonOffsetUnits: 2,
      side: THREE.FrontSide,
    }});
  }}

  const coreBaseHex = CFG.lightMode
    ? new THREE.Color(0xdbe3ee).lerp(colTeamA, 0.14)
    : new THREE.Color(0x0f1726).lerp(colTeamA, 0.20);
  const coreAccentHex = CFG.lightMode
    ? new THREE.Color(0xcbd5e1).lerp(colTeamB, 0.24)
    : new THREE.Color(0x162032).lerp(colTeamB, 0.26);
  const coreFloorHex = CFG.lightMode ? 0xcbd5e1 : 0x0b121e;
  const coreTyreHex = CFG.lightMode ? 0x334155 : 0x111722;
  const coreCockpitHex = CFG.lightMode ? 0x1e293b : 0x06090f;

  const coreBodyMat = makeCoreMat(coreBaseHex, 0.50, 0.24);
  const coreAccentMat = makeCoreMat(coreAccentHex, 0.44, 0.28);
  const coreFloorMat = makeCoreMat(coreFloorHex, 0.72, 0.15);
  const coreTyreMat = makeCoreMat(coreTyreHex, 0.78, 0.08);
  const coreCockpitMat = makeCoreMat(coreCockpitHex, 0.85, 0.05);
  const coreHelmetMat = makeCoreMat(colAccentEdge, 0.26, 0.35);

  function makeEdgeMat(colorObj, opacity = 0.90) {{
    return new THREE.LineBasicMaterial({{
      color: colorObj.clone(),
      transparent: true,
      opacity,
    }});
  }}

  const edgePrimaryMat = makeEdgeMat(colPrimaryEdge, CFG.lightMode ? 0.92 : 0.94);
  const edgeAccentMat = makeEdgeMat(colAccentEdge, CFG.lightMode ? 0.92 : 0.95);
  const edgeStructMat = makeEdgeMat(colStructEdge, CFG.lightMode ? 0.70 : 0.76);
  const edgeSubtleMat = makeEdgeMat(colStructEdge, CFG.lightMode ? 0.36 : 0.40);
  const edgeTyreMat = makeEdgeMat(colStructEdge, CFG.lightMode ? 0.74 : 0.72);

  // Helper: Build shaded hidden-line core mesh + crisp blueprint edges
  function addCadMesh(parent, geometry, coreMat, edgeMat, thresholdDeg = 22) {{
    const mesh = new THREE.Mesh(geometry, coreMat.clone());
    mesh.userData.baseColor = coreMat.color.clone();
    mesh.renderOrder = 1;
    parent.add(mesh);

    if (edgeMat) {{
      const edgesGeo = new THREE.EdgesGeometry(geometry, thresholdDeg);
      const lines = new THREE.LineSegments(edgesGeo, edgeMat.clone());
      lines.userData.baseColor = edgeMat.color.clone();
      lines.userData.baseOpacity = edgeMat.opacity;
      lines.renderOrder = 3;
      mesh.add(lines);
    }}
    return mesh;
  }}

  function addContourLine(parent, pts3, edgeMat, closed = false) {{
    const g = new THREE.BufferGeometry().setFromPoints(pts3);
    const l = closed ? new THREE.LineLoop(g, edgeMat.clone()) : new THREE.Line(g, edgeMat.clone());
    l.userData.baseColor = edgeMat.color.clone();
    l.userData.baseOpacity = edgeMat.opacity;
    l.renderOrder = 3;
    parent.add(l);
    return l;
  }}

  function makeExtrude(pts, depth, bevel = 0.008) {{
    const s = new THREE.Shape();
    s.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
    s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {{
      depth,
      bevelEnabled: bevel > 0,
      bevelThickness: bevel,
      bevelSize: bevel,
      bevelSegments: 2,
    }});
    g.center();
    return g;
  }}

  // Lofted smooth F1 bodywork helper with optional station rib extraction
  function evalHullPoint(sl, ang) {{
    const yMid = 0.5 * (sl.yBottom + sl.yTop);
    const yHalf = Math.max(0.008, 0.5 * (sl.yTop - sl.yBottom));
    const xHalf = Math.max(0.008, sl.halfW);
    const cos = Math.cos(ang);
    const sin = Math.sin(ang);
    const sx = Math.sign(cos) * Math.pow(Math.abs(cos), sl.sideExp || 0.78) * xHalf;
    const sy = Math.sign(sin) * Math.pow(Math.abs(sin), sin > 0 ? (sl.topCrown || 0.85) : 0.42) * yHalf + yMid;
    if (sin < -0.20 && sl.undercut) {{
      const pinch = Math.min(1, (-sin - 0.20) / 0.80) * sl.undercut;
      return new THREE.Vector3(sx * (1 - pinch), sy, sl.z);
    }}
    return new THREE.Vector3(sx, sy, sl.z);
  }}

  function makeLoftedHullGeometry(slices, radialSegs = 28) {{
    const positions = [];
    const indices = [];
    const rings = slices.length;
    for (let r = 0; r < rings; r++) {{
      const sl = slices[r];
      for (let s = 0; s <= radialSegs; s++) {{
        const ang = (s / radialSegs) * Math.PI * 2;
        const p = evalHullPoint(sl, ang);
        positions.push(p.x, p.y, p.z);
      }}
    }}
    const stride = radialSegs + 1;
    for (let r = 0; r < rings - 1; r++) {{
      for (let s = 0; s < radialSegs; s++) {{
        const a = r * stride + s;
        const b = a + 1;
        const c = (r + 1) * stride + s;
        const d = c + 1;
        indices.push(a, c, b, b, c, d);
      }}
    }}
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    g.setIndex(indices);
    g.computeVertexNormals();
    return g;
  }}

  // Add clean longitudinal + station CAD contour splines directly hugging lofted geometry
  function addLoftContours(parent, slices, offsetX = 0, ribIndices = [], longMat = edgePrimaryMat, ribMat = edgeSubtleMat) {{
    const angles = [Math.PI * 0.5, 0.12, Math.PI - 0.12, -0.35, -Math.PI + 0.35];
    for (let ai = 0; ai < angles.length; ai++) {{
      const ang = angles[ai];
      const pts = slices.map(sl => {{
        const p = evalHullPoint(sl, ang);
        p.x += offsetX;
        p.y += 0.002;
        return p;
      }});
      addContourLine(parent, new THREE.CatmullRomCurve3(pts).getPoints(28), ai === 0 ? longMat : edgeStructMat, false);
    }}
    for (const ri of ribIndices) {{
      const sl = slices[ri];
      if (!sl) continue;
      const rPts = [];
      for (let s = 0; s <= 28; s++) {{
        const p = evalHullPoint(sl, (s / 28) * Math.PI * 2);
        p.x += offsetX;
        rPts.push(p);
      }}
      addContourLine(parent, rPts, ribMat, true);
    }}
  }}

  // Composite 7-Zone Seamless Ground-Effect Formula 1 Blueprint (Wheelbase = 3,600 mm)
  const carRoot = new THREE.Group();
  scene.add(carRoot);

  const zones = [];
  const raycastMeshes = [];

  function registerZone(group, spec) {{
    group.userData = {{
      ...spec,
      basePos: group.position.clone(),
      explodeVec: new THREE.Vector3(...spec.explode),
    }};
    group.traverse((obj) => {{
      if (obj.isMesh) {{
        obj.layers.enable(1);
        obj.userData.zoneGroup = group;
        raycastMeshes.push(obj);
      }}
    }});
    zones.push(group);
    carRoot.add(group);
  }}

  // Helper: 18" Pirelli-Proportioned Wheel Assembly (720mm outer dia -> r=0.36m)
  function buildCadWheel(width, isFront, side) {{
    const wg = new THREE.Group();
    const rOuter = 0.36;
    const rRim = 0.23;
    const pts = [
      new THREE.Vector2(rRim, -width * 0.45),
      new THREE.Vector2(rOuter - 0.028, -width * 0.48),
      new THREE.Vector2(rOuter, -width * 0.34),
      new THREE.Vector2(rOuter, width * 0.34),
      new THREE.Vector2(rOuter - 0.028, width * 0.48),
      new THREE.Vector2(rRim, width * 0.45),
      new THREE.Vector2(rRim, -width * 0.45),
    ];
    const tyreGeo = new THREE.LatheGeometry(pts, 40);
    tyreGeo.rotateZ(Math.PI / 2);
    addCadMesh(wg, tyreGeo, coreTyreMat, edgeTyreMat, 36);

    // Sculpted 18" Aero Wheel Cover + Rim Edge
    const coverGeo = new THREE.CylinderGeometry(rRim, rRim, width * 0.90, 32);
    coverGeo.rotateZ(Math.PI / 2);
    addCadMesh(wg, coverGeo, coreBodyMat, edgePrimaryMat, 40);

    // Center-lock nut
    const nutGeo = new THREE.CylinderGeometry(0.048, 0.048, width * 0.96, 16);
    nutGeo.rotateZ(Math.PI / 2);
    addCadMesh(wg, nutGeo, coreAccentMat, edgeAccentMat, 34);

    // Outer tyre compound stripe + rim shoulder ring
    const outerX = side * (width * 0.475);
    const stripePts = [];
    for (let i = 0; i < 40; i++) {{
      const a = (i / 40) * Math.PI * 2;
      stripePts.push(new THREE.Vector3(outerX, Math.cos(a) * 0.292, Math.sin(a) * 0.292));
    }}
    addContourLine(wg, stripePts, edgeAccentMat, true);
    return wg;
  }}

  // =========================================================================
  // 1. SWEPT 4-ELEMENT FRONT WING & SEAMLESS NOSE CONE (Z: +0.85..+2.80)
  // =========================================================================
  const gFrontWing = new THREE.Group();

  const noseSlices = [
    {{ z: 0.85, halfW: 0.24, yBottom: 0.21, yTop: 0.60, topCrown: 0.86 }},
    {{ z: 1.38, halfW: 0.205, yBottom: 0.19, yTop: 0.52, topCrown: 0.88 }},
    {{ z: 1.92, halfW: 0.155, yBottom: 0.165, yTop: 0.41, topCrown: 0.92 }},
    {{ z: 2.38, halfW: 0.105, yBottom: 0.135, yTop: 0.28, topCrown: 0.98 }},
    {{ z: 2.68, halfW: 0.055, yBottom: 0.115, yTop: 0.19, topCrown: 1.0 }},
    {{ z: 2.79, halfW: 0.024, yBottom: 0.112, yTop: 0.145, topCrown: 1.0 }},
  ];
  addCadMesh(gFrontWing, makeLoftedHullGeometry(noseSlices, 30), coreBodyMat, null, 45);
  addLoftContours(gFrontWing, noseSlices, 0, [1, 3], edgePrimaryMat, edgeSubtleMat);

  // Twin nose-to-mainplane mounting pylons
  for (const side of [-1, 1]) {{
    const pylon = addCadMesh(gFrontWing, makeExtrude([[0, 0], [0.24, 0], [0.20, 0.07], [0.02, 0.06]], 0.014, 0.002), coreFloorMat, edgeStructMat, 25);
    pylon.rotation.y = Math.PI / 2;
    pylon.position.set(side * 0.042, 0.125, 2.58);
  }}

  // 4 Swept Cambered Front Wing Elements (2,000 mm overall span)
  const fwSpecs = [
    {{ z0: 2.66, sweep: 0.20, y: 0.095, chord: 0.19, pitch: 0.06, core: coreFloorMat, edge: edgeStructMat }},
    {{ z0: 2.52, sweep: 0.22, y: 0.126, chord: 0.16, pitch: 0.16, core: coreBodyMat, edge: edgePrimaryMat }},
    {{ z0: 2.39, sweep: 0.25, y: 0.164, chord: 0.14, pitch: 0.26, core: coreBodyMat, edge: edgePrimaryMat }},
    {{ z0: 2.27, sweep: 0.28, y: 0.206, chord: 0.12, pitch: 0.36, core: coreAccentMat, edge: edgeAccentMat }},
  ];
  for (const side of [-1, 1]) {{
    for (const el of fwSpecs) {{
      const wingPts = [
        [0, -el.chord * 0.48],
        [0.014, el.chord * 0.48],
        [-0.010, el.chord * 0.48],
        [-0.016, -el.chord * 0.48],
      ];
      const fGeo = makeExtrude(wingPts, 0.94, 0.003);
      fGeo.rotateY(Math.PI / 2);
      const pos = fGeo.attributes.position;
      for (let i = 0; i < pos.count; i++) {{
        const px = pos.getX(i);
        const spanT = Math.abs(px + 0.47) / 0.94;
        pos.setZ(i, pos.getZ(i) - spanT * el.sweep);
        pos.setY(i, pos.getY(i) + Math.sin(spanT * Math.PI) * 0.018);
      }}
      fGeo.computeVertexNormals();
      const flap = addCadMesh(gFrontWing, fGeo, el.core, el.edge, 26);
      flap.position.set(side * 0.49, el.y, el.z0);
      flap.rotation.x = el.pitch;
    }}

    // Sculpted Curved Front Wing Endplate
    const fwEpGeo = makeExtrude(
      [[0.0, 0.0], [0.58, 0.02], [0.50, 0.30], [0.16, 0.33], [0.02, 0.16]],
      0.016,
      0.004
    );
    fwEpGeo.rotateY(Math.PI / 2);
    const fwEp = addCadMesh(gFrontWing, fwEpGeo, coreBodyMat, edgePrimaryMat, 22);
    fwEp.position.set(side * 0.975, 0.22, 2.24);
    fwEp.rotation.y = side * 0.10;
  }}

  registerZone(gFrontWing, {{
    id: 'front-wing',
    title: 'FRONT WING & NOSE CONE',
    spec: '4-Element Swept Cascade · Outwash Endplates · 2,000 mm Span · ~28% Front Aero',
    camPos: [2.25, 1.05, 4.35],
    targetPos: [0, 0.20, 2.38],
    explode: [0, 0.08, 0.56],
  }});

  // =========================================================================
  // 2. 18" FRONT AXLE, WHEEL-WAKE DEFLECTORS & WISHBONE SUSPENSION (Z: +1.82)
  // =========================================================================
  const gFrontAxle = new THREE.Group();
  for (const side of [-1, 1]) {{
    const fw = buildCadWheel(0.325, true, side);
    fw.position.set(side * 0.835, 0.36, 1.82);
    gFrontAxle.add(fw);

    // Over-Wheel Wake Deflector curving flush beside inner tyre shoulder
    const wakeCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(side * 0.64, 0.40, 2.02),
      new THREE.Vector3(side * 0.635, 0.66, 1.94),
      new THREE.Vector3(side * 0.63, 0.70, 1.66),
      new THREE.Vector3(side * 0.62, 0.48, 1.50),
    ]);
    addCadMesh(gFrontAxle, new THREE.TubeGeometry(wakeCurve, 24, 0.016, 8, false), coreBodyMat, null, 45);
    addContourLine(gFrontAxle, wakeCurve.getPoints(24), edgePrimaryMat, false);

    // Clean Aero Brake Scoop Fairing
    const scoop = addCadMesh(gFrontAxle, makeExtrude([[0, 0], [0.22, 0.02], [0.20, 0.22], [0.04, 0.20]], 0.06, 0.005), coreFloorMat, edgeStructMat, 26);
    scoop.rotation.y = Math.PI / 2;
    scoop.position.set(side * 0.64, 0.36, 1.82);

    // Twin-arm Carbon Wishbones + Pullrod
    const wishbones = [
      [new THREE.Vector3(side * 0.66, 0.44, 1.82), new THREE.Vector3(side * 0.16, 0.46, 1.96)],
      [new THREE.Vector3(side * 0.66, 0.44, 1.82), new THREE.Vector3(side * 0.18, 0.45, 1.56)],
      [new THREE.Vector3(side * 0.66, 0.24, 1.82), new THREE.Vector3(side * 0.15, 0.23, 1.98)],
      [new THREE.Vector3(side * 0.66, 0.24, 1.82), new THREE.Vector3(side * 0.18, 0.23, 1.54)],
      [new THREE.Vector3(side * 0.64, 0.44, 1.80), new THREE.Vector3(side * 0.16, 0.25, 1.76)],
    ];
    for (let wi = 0; wi < wishbones.length; wi++) {{
      const [pA, pB] = wishbones[wi];
      const len = pA.distanceTo(pB);
      const rod = addCadMesh(
        gFrontAxle,
        new THREE.CylinderGeometry(0.013, 0.013, len, 8),
        wi === 4 ? coreAccentMat : coreFloorMat,
        null,
        45
      );
      rod.position.copy(pA).add(pB).multiplyScalar(0.5);
      rod.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), pB.clone().sub(pA).normalize());
      addContourLine(gFrontAxle, [pA, pB], wi === 4 ? edgeAccentMat : edgeStructMat, false);
    }}
  }}
  registerZone(gFrontAxle, {{
    id: 'front-axle',
    title: '18" FRONT AXLE & WAKE DEFLECTORS',
    spec: '720 mm Pirelli Slick · Aero Wheel Cover · Over-Wheel Deflector · Carbon Wishbones',
    camPos: [2.75, 1.15, 2.85],
    targetPos: [0.42, 0.36, 1.82],
    explode: [0, 0.14, 0.24],
  }});

  // =========================================================================
  // 3. SURVIVAL MONOCOQUE, TITANIUM HALO & FLUSH DRIVER CELL (Z: -0.18..+0.85)
  // =========================================================================
  const gCockpit = new THREE.Group();
  const monoSlices = [
    {{ z: -0.18, halfW: 0.28, yBottom: 0.15, yTop: 0.88, topCrown: 0.88 }},
    {{ z: 0.08, halfW: 0.29, yBottom: 0.16, yTop: 0.64, topCrown: 0.72 }},
    {{ z: 0.48, halfW: 0.28, yBottom: 0.18, yTop: 0.62, topCrown: 0.76 }},
    {{ z: 0.85, halfW: 0.24, yBottom: 0.21, yTop: 0.60, topCrown: 0.86 }},
  ];
  addCadMesh(gCockpit, makeLoftedHullGeometry(monoSlices, 30), coreBodyMat, null, 45);
  addLoftContours(gCockpit, monoSlices, 0, [1, 2], edgePrimaryMat, edgeSubtleMat);

  // Dark cockpit opening depression + subtle driver helmet
  const pitWell = addCadMesh(gCockpit, new THREE.CylinderGeometry(0.20, 0.18, 0.46, 20), coreCockpitMat, edgeStructMat, 36);
  pitWell.rotation.x = Math.PI / 2;
  pitWell.scale.set(1.0, 1.0, 0.28);
  pitWell.position.set(0, 0.59, 0.22);

  const helmet = addCadMesh(gCockpit, new THREE.SphereGeometry(0.128, 22, 16), coreHelmetMat, edgeAccentMat, 36);
  helmet.position.set(0, 0.60, 0.15);

  // Flush Grade-5 Titanium Halo Arch + Front V-Strut anchored directly into tub
  const haloCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.23, 0.64, -0.04),
    new THREE.Vector3(-0.23, 0.73, 0.30),
    new THREE.Vector3(0.0, 0.76, 0.64),
    new THREE.Vector3(0.23, 0.73, 0.30),
    new THREE.Vector3(0.23, 0.64, -0.04),
  ]);
  addCadMesh(gCockpit, new THREE.TubeGeometry(haloCurve, 36, 0.025, 10, false), coreAccentMat, null, 45);
  addContourLine(gCockpit, haloCurve.getPoints(36), edgeAccentMat, false);

  const stemCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0.76, 0.64),
    new THREE.Vector3(0, 0.59, 0.76),
  ]);
  addCadMesh(gCockpit, new THREE.TubeGeometry(stemCurve, 8, 0.020, 10, false), coreAccentMat, null, 45);
  addContourLine(gCockpit, stemCurve.getPoints(8), edgeAccentMat, false);

  // Flush Aero Wing Mirrors & Twin Stalks
  for (const side of [-1, 1]) {{
    const mirror = addCadMesh(gCockpit, makeExtrude([[0, 0], [0.11, 0.01], [0.10, 0.05], [0.01, 0.045]], 0.13, 0.008), coreBodyMat, edgePrimaryMat, 26);
    mirror.position.set(side * 0.42, 0.65, 0.44);
    mirror.rotation.y = side * -0.22;
    const stalk = addCadMesh(gCockpit, new THREE.BoxGeometry(0.17, 0.014, 0.028), coreFloorMat, edgeStructMat, 26);
    stalk.position.set(side * 0.33, 0.61, 0.44);
    stalk.rotation.z = side * 0.18;
  }}

  // Integrated Roll-Hoop Airbox Intake + Flush T-Cam
  const airbox = addCadMesh(gCockpit, new THREE.CylinderGeometry(0.125, 0.145, 0.18, 20), coreCockpitMat, edgePrimaryMat, 32);
  airbox.rotation.x = Math.PI / 2;
  airbox.position.set(0, 0.80, -0.17);
  const tCamMast = addCadMesh(gCockpit, new THREE.BoxGeometry(0.030, 0.08, 0.055), coreFloorMat, edgeStructMat, 22);
  tCamMast.position.set(0, 0.90, -0.17);
  const tCam = addCadMesh(gCockpit, new THREE.BoxGeometry(0.24, 0.022, 0.068), coreFloorMat, edgePrimaryMat, 22);
  tCam.position.set(0, 0.95, -0.17);

  registerZone(gCockpit, {{
    id: 'cockpit',
    title: 'MONOCOQUE, TITANIUM HALO & COCKPIT',
    spec: 'Carbon Survival Tub · Grade-5 Titanium Halo · Roll Hoop 950 mm · 100 Hz Telemetry Bus',
    camPos: [2.35, 1.72, 1.45],
    targetPos: [0, 0.58, 0.32],
    explode: [0, 0.44, 0.0],
  }});

  // =========================================================================
  // 4. UNDERCUT DOWNWASH SIDEPODS & VENTURI FLOOR (Z: -1.85..+0.64)
  // =========================================================================
  const gAeroFloor = new THREE.Group();

  const floorPts = [
    [-0.78, 0.62], [0.78, 0.62],
    [0.82, 0.25], [0.80, -0.85],
    [0.74, -1.42], [0.56, -1.85],
    [-0.56, -1.85], [-0.74, -1.42],
    [-0.80, -0.85], [-0.82, 0.25],
  ];
  const floorShape = new THREE.Shape();
  floorShape.moveTo(floorPts[0][0], floorPts[0][1]);
  for (let i = 1; i < floorPts.length; i++) floorShape.lineTo(floorPts[i][0], floorPts[i][1]);
  floorShape.closePath();
  const floorSlabGeo = new THREE.ExtrudeGeometry(floorShape, {{
    depth: 0.036,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.008,
    bevelSegments: 2,
  }});
  floorSlabGeo.rotateX(Math.PI / 2);
  const floorSlab = addCadMesh(gAeroFloor, floorSlabGeo, coreFloorMat, edgeStructMat, 24);
  floorSlab.position.set(0, 0.095, 0);

  for (const side of [-1, 1]) {{
    // Twin Venturi inlet fences seated flush under sidepod leading edge
    for (let fi = 0; fi < 2; fi++) {{
      const fence = addCadMesh(
        gAeroFloor,
        new THREE.BoxGeometry(0.014, 0.12, 0.36 - fi * 0.06),
        coreFloorMat,
        edgeSubtleMat,
        24
      );
      fence.position.set(side * (0.46 + fi * 0.18), 0.12, 0.46 - fi * 0.04);
      fence.rotation.y = side * (0.14 + fi * 0.07);
    }}

    // Sculpted Floor Edge Wing
    const edgeWing = addCadMesh(gAeroFloor, new THREE.BoxGeometry(0.065, 0.022, 1.48), coreAccentMat, edgeAccentMat, 22);
    edgeWing.position.set(side * 0.835, 0.09, -0.44);
    edgeWing.rotation.z = side * 0.12;

    // Seamless Undercut Downwash Sidepod merging directly into tub & rear coke-bottle
    const podSlices = [
      {{ z: 0.46, halfW: 0.27, yBottom: 0.29, yTop: 0.56, topCrown: 0.70, undercut: 0.28 }},
      {{ z: 0.12, halfW: 0.32, yBottom: 0.23, yTop: 0.55, topCrown: 0.72, undercut: 0.46 }},
      {{ z: -0.45, halfW: 0.29, yBottom: 0.19, yTop: 0.48, topCrown: 0.75, undercut: 0.48 }},
      {{ z: -1.05, halfW: 0.22, yBottom: 0.16, yTop: 0.38, topCrown: 0.80, undercut: 0.40 }},
      {{ z: -1.62, halfW: 0.13, yBottom: 0.14, yTop: 0.26, topCrown: 0.88, undercut: 0.22 }},
    ];
    const pod = addCadMesh(gAeroFloor, makeLoftedHullGeometry(podSlices, 28), coreBodyMat, null, 45);
    pod.position.set(side * 0.39, 0.0, 0.0);
    addLoftContours(gAeroFloor, podSlices, side * 0.39, [1, 3], edgePrimaryMat, edgeSubtleMat);

    // Overbite Sidepod Inlet Cavity + Lip
    const inletLip = addCadMesh(gAeroFloor, new THREE.BoxGeometry(0.42, 0.026, 0.13), coreAccentMat, edgeAccentMat, 22);
    inletLip.position.set(side * 0.40, 0.545, 0.49);
    const inletHole = addCadMesh(gAeroFloor, new THREE.BoxGeometry(0.36, 0.15, 0.08), coreCockpitMat, edgeStructMat, 22);
    inletHole.position.set(side * 0.40, 0.44, 0.45);
  }}

  registerZone(gAeroFloor, {{
    id: 'aero-floor',
    title: 'UNDERCUT SIDEPODS & VENTURI FLOOR',
    spec: 'Ground-Effect Venturi Tunnels · Inlet Strakes · Downwash Gullies · ~62% Total Downforce',
    camPos: [3.25, 1.32, 0.65],
    targetPos: [0.32, 0.25, -0.35],
    explode: [0, 0.0, 0.0],
  }});

  // =========================================================================
  // 5. 1.6L V6 TURBO-HYBRID ENGINE COVER & COKE-BOTTLE TAIL (Z: -0.18..-2.28)
  // =========================================================================
  const gPowerUnit = new THREE.Group();

  const coverSlices = [
    {{ z: -0.18, halfW: 0.28, yBottom: 0.15, yTop: 0.88, topCrown: 0.88 }},
    {{ z: -0.75, halfW: 0.25, yBottom: 0.18, yTop: 0.83, topCrown: 0.94 }},
    {{ z: -1.35, halfW: 0.175, yBottom: 0.18, yTop: 0.64, topCrown: 0.94 }},
    {{ z: -1.92, halfW: 0.10, yBottom: 0.18, yTop: 0.42, topCrown: 0.96 }},
    {{ z: -2.28, halfW: 0.055, yBottom: 0.20, yTop: 0.34, topCrown: 1.0 }},
  ];
  addCadMesh(gPowerUnit, makeLoftedHullGeometry(coverSlices, 30), coreBodyMat, null, 45);
  addLoftContours(gPowerUnit, coverSlices, 0, [1, 2, 3], edgePrimaryMat, edgeSubtleMat);

  // Integrated Dorsal Shark Fin anchored flush along engine cover spine
  const finGeo = makeExtrude([[0.0, 0.0], [1.46, 0.0], [1.38, 0.25], [0.10, 0.13]], 0.015, 0.003);
  finGeo.rotateY(Math.PI / 2);
  const sharkFin = addCadMesh(gPowerUnit, finGeo, coreAccentMat, edgeAccentMat, 22);
  sharkFin.position.set(0, 0.64, -1.06);

  // Exhaust Tailpipe + Rear Crash Structure & FIA Rain Light
  const exhaustGeo = new THREE.CylinderGeometry(0.048, 0.058, 0.42, 18);
  exhaustGeo.rotateX(Math.PI / 2);
  const exhaust = addCadMesh(gPowerUnit, exhaustGeo, coreFloorMat, edgeAccentMat, 32);
  exhaust.position.set(0, 0.34, -2.14);

  const rainLight = addCadMesh(gPowerUnit, new THREE.BoxGeometry(0.042, 0.105, 0.05), coreAccentMat, edgeAccentMat, 20);
  rainLight.position.set(0, 0.27, -2.36);

  registerZone(gPowerUnit, {{
    id: 'power-unit',
    title: '1.6L V6 HYBRID POWER UNIT & AIRBOX',
    spec: '15,000 RPM V6 Turbo · 120 kW MGU-K · Coke-Bottle Spine · 8-Speed Gearbox',
    camPos: [2.85, 1.55, -1.05],
    targetPos: [0, 0.52, -0.92],
    explode: [0, 0.44, -0.16],
  }});

  // =========================================================================
  // 6. 18" REAR AXLE, PULL-ROD SUSPENSION & STEPPED DIFFUSER (Z: -1.78)
  // =========================================================================
  const gRearAxle = new THREE.Group();
  for (const side of [-1, 1]) {{
    const rw = buildCadWheel(0.40, false, side);
    rw.position.set(side * 0.80, 0.36, -1.78);
    gRearAxle.add(rw);

    const rBones = [
      [new THREE.Vector3(side * 0.60, 0.32, -1.78), new THREE.Vector3(side * 0.12, 0.28, -1.62)],
      [new THREE.Vector3(side * 0.60, 0.32, -1.78), new THREE.Vector3(side * 0.12, 0.26, -1.94)],
      [new THREE.Vector3(side * 0.60, 0.45, -1.78), new THREE.Vector3(side * 0.12, 0.44, -1.82)],
      [new THREE.Vector3(side * 0.58, 0.44, -1.76), new THREE.Vector3(side * 0.12, 0.22, -1.76)],
    ];
    for (let ri = 0; ri < rBones.length; ri++) {{
      const [pA, pB] = rBones[ri];
      const len = pA.distanceTo(pB);
      const rod = addCadMesh(
        gRearAxle,
        new THREE.CylinderGeometry(0.014, 0.014, len, 8),
        ri === 3 ? coreAccentMat : coreFloorMat,
        null,
        45
      );
      rod.position.copy(pA).add(pB).multiplyScalar(0.5);
      rod.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), pB.clone().sub(pA).normalize());
      addContourLine(gRearAxle, [pA, pB], ri === 3 ? edgeAccentMat : edgeStructMat, false);
    }}
  }}

  const diffRamp = addCadMesh(gRearAxle, new THREE.BoxGeometry(1.06, 0.030, 0.58), coreFloorMat, edgeStructMat, 22);
  diffRamp.position.set(0, 0.18, -2.14);
  diffRamp.rotation.x = -0.32;
  for (const sx of [-0.46, -0.18, 0.18, 0.46]) {{
    const strake = addCadMesh(gRearAxle, new THREE.BoxGeometry(0.012, 0.16, 0.50), coreFloorMat, edgeSubtleMat, 22);
    strake.position.set(sx, 0.15, -2.15);
  }}

  registerZone(gRearAxle, {{
    id: 'rear-axle',
    title: '18" REAR AXLE & STEPPED DIFFUSER',
    spec: '405 mm Rear Slick · Pull-Rod Suspension · 4-Strake Venturi Diffuser Exit',
    camPos: [2.75, 1.18, -2.95],
    targetPos: [0.25, 0.32, -1.88],
    explode: [0, 0.14, -0.30],
  }});

  // =========================================================================
  // 7. SWAN-NECK REAR WING, TWIN BEAM WING & DRS ACTUATOR (Z: -2.42)
  // =========================================================================
  const gRearWing = new THREE.Group();

  const swanCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0.34, -2.02),
    new THREE.Vector3(0, 0.64, -2.22),
    new THREE.Vector3(0, 0.92, -2.28),
    new THREE.Vector3(0, 0.90, -2.38),
  ]);
  const swanGeo = new THREE.TubeGeometry(swanCurve, 24, 0.024, 8, false);
  swanGeo.scale(0.55, 1.0, 1.0);
  addCadMesh(gRearWing, swanGeo, coreFloorMat, null, 45);
  addContourLine(gRearWing, swanCurve.getPoints(24), edgeStructMat, false);

  for (let bi = 0; bi < 2; bi++) {{
    const bw = addCadMesh(gRearWing, new THREE.BoxGeometry(0.90, 0.022, 0.15), coreFloorMat, edgeStructMat, 22);
    bw.position.set(0, 0.44 + bi * 0.075, -2.30 - bi * 0.09);
    bw.rotation.x = -0.22 - bi * 0.14;
  }}

  const rwMain = addCadMesh(gRearWing, new THREE.BoxGeometry(1.04, 0.036, 0.25), coreBodyMat, edgePrimaryMat, 22);
  rwMain.position.set(0, 0.83, -2.38);
  rwMain.rotation.x = -0.24;

  const drsFlap = addCadMesh(gRearWing, new THREE.BoxGeometry(1.02, 0.026, 0.17), coreAccentMat, edgeAccentMat, 22);
  drsFlap.position.set(0, 0.95, -2.49);
  drsFlap.rotation.x = -0.44;

  const drsPod = addCadMesh(gRearWing, new THREE.BoxGeometry(0.052, 0.08, 0.22), coreAccentMat, edgeAccentMat, 22);
  drsPod.position.set(0, 0.92, -2.38);

  for (const side of [-1, 1]) {{
    const rwEpGeo = makeExtrude([[0.0, 0.0], [0.46, 0.04], [0.46, 0.54], [0.06, 0.50], [0.0, 0.30]], 0.016, 0.004);
    rwEpGeo.rotateY(Math.PI / 2);
    const ep = addCadMesh(gRearWing, rwEpGeo, coreBodyMat, edgePrimaryMat, 22);
    ep.position.set(side * 0.53, 0.72, -2.39);
  }}

  registerZone(gRearWing, {{
    id: 'rear-wing',
    title: 'SWAN-NECK REAR WING & DRS ACTUATOR',
    spec: 'Single Swan-Neck Pylon · Twin Beam Wing · Slotted DRS Flap (+14 km/h Top Speed)',
    camPos: [2.35, 1.38, -3.85],
    targetPos: [0, 0.78, -2.38],
    explode: [0, 0.34, -0.56],
  }});

  // =========================================================================
  // 8. CLEAN FOREGROUND BLUEPRINT CALLOUTS (WHEELBASE 3,600 mm · LENGTH 5,630 mm)
  // =========================================================================
  const dimsGroup = new THREE.Group();
  scene.add(dimsGroup);

  const dimLineMat = new THREE.LineBasicMaterial({{
    color: colStructEdge,
    transparent: true,
    opacity: CFG.lightMode ? 0.65 : 0.68,
  }});

  function addDimensionLine(pA, pB, tickVec) {{
    const g = new THREE.BufferGeometry().setFromPoints([pA, pB]);
    dimsGroup.add(new THREE.Line(g, dimLineMat));
    if (tickVec) {{
      dimsGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([pA.clone().sub(tickVec), pA.clone().add(tickVec)]), dimLineMat));
      dimsGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([pB.clone().sub(tickVec), pB.clone().add(tickVec)]), dimLineMat));
    }}
  }}

  // Wheelbase 3,600 mm (Z = +1.82 to -1.78 along foreground floor datum)
  addDimensionLine(new THREE.Vector3(1.24, 0.02, 1.82), new THREE.Vector3(1.24, 0.02, -1.78), new THREE.Vector3(0.11, 0, 0));
  // Overall Length 5,630 mm (Z = +2.80 to -2.80 outer foreground floor datum)
  addDimensionLine(new THREE.Vector3(1.58, 0.02, 2.80), new THREE.Vector3(1.58, 0.02, -2.80), new THREE.Vector3(0.11, 0, 0));

  const cadTagsData = [
    {{ text: 'WHEELBASE · 3,600 mm', pos: new THREE.Vector3(1.26, 0.08, 0.55) }},
    {{ text: 'LENGTH · 5,630 mm', pos: new THREE.Vector3(1.64, 0.08, -1.45) }},
  ];
  const cadTagEls = cadTagsData.map((d) => {{
    const el = document.createElement('div');
    el.className = 'cad-tag';
    el.textContent = d.text;
    cadLabelsLayer.appendChild(el);
    return {{ el, pos: d.pos }};
  }});

  // =========================================================================
  // 9. CFD AERODYNAMIC FLOW STREAMLINES (FRONT OUTWASH -> SIDEPOD -> DIFFUSER)
  // =========================================================================
  const aeroGroup = new THREE.Group();
  scene.add(aeroGroup);

  function addAeroStreamline(pts, colorObj, opacity = 0.62) {{
    const curve = new THREE.CatmullRomCurve3(pts);
    const sampled = curve.getPoints(48);
    const g = new THREE.BufferGeometry().setFromPoints(sampled);
    const m = new THREE.LineDashedMaterial({{
      color: colorObj,
      dashSize: 0.22,
      gapSize: 0.11,
      transparent: true,
      opacity,
    }});
    const line = new THREE.Line(g, m);
    line.computeLineDistances();
    aeroGroup.add(line);
  }}

  for (const side of [-1, 1]) {{
    // 1. Front wing outwash curving cleanly around front tyre
    addAeroStreamline([
      new THREE.Vector3(side * 0.56, 0.16, 2.95),
      new THREE.Vector3(side * 0.72, 0.20, 2.35),
      new THREE.Vector3(side * 1.12, 0.28, 1.80),
      new THREE.Vector3(side * 1.06, 0.24, 0.65),
      new THREE.Vector3(side * 0.96, 0.19, -1.25),
    ], colAccentEdge, 0.62);

    // 2. Sidepod downwash gully feeding lower beam wing & diffuser wake
    addAeroStreamline([
      new THREE.Vector3(side * 0.34, 0.28, 2.55),
      new THREE.Vector3(side * 0.42, 0.60, 0.65),
      new THREE.Vector3(side * 0.44, 0.50, -0.25),
      new THREE.Vector3(side * 0.28, 0.36, -1.35),
      new THREE.Vector3(side * 0.24, 0.58, -2.75),
    ], colPrimaryEdge, 0.68);

    // 3. Underfloor Venturi tunnel upwash through rear diffuser
    addAeroStreamline([
      new THREE.Vector3(side * 0.26, 0.06, 1.45),
      new THREE.Vector3(side * 0.32, 0.07, 0.20),
      new THREE.Vector3(side * 0.28, 0.08, -1.25),
      new THREE.Vector3(side * 0.24, 0.32, -2.25),
      new THREE.Vector3(side * 0.26, 0.72, -3.05),
    ], colStructEdge, 0.56);
  }}
  // Centerline nose -> Halo -> airbox -> DRS rear wing wake
  addAeroStreamline([
    new THREE.Vector3(0, 0.18, 3.05),
    new THREE.Vector3(0, 0.56, 1.25),
    new THREE.Vector3(0, 0.88, 0.25),
    new THREE.Vector3(0, 1.08, -0.35),
    new THREE.Vector3(0, 0.98, -2.55),
    new THREE.Vector3(0, 1.12, -3.15),
  ], colStructEdge, 0.58);

  // Camera Presets & Interaction State
  const CAM_PRESETS = {{
    hero: {{ pos: [4.55, 1.92, 4.35], target: [0, 0.42, 0.02] }},
    front: {{ pos: [0.0, 1.12, 5.45], target: [0, 0.36, 1.15] }},
    side: {{ pos: [6.05, 1.05, 0.0], target: [0, 0.42, -0.05] }},
    top: {{ pos: [0.01, 6.65, 0.18], target: [0, 0.25, -0.05] }},
    rear: {{ pos: [1.75, 1.42, -5.25], target: [0, 0.56, -1.55] }},
  }};

  const targetCamPos = new THREE.Vector3(...CAM_PRESETS.hero.pos);
  const targetOrbitCenter = new THREE.Vector3(...CAM_PRESETS.hero.target);
  let camTransitioning = false;
  let targetExplode = 0;
  let currentExplode = 0;
  let hoveredZone = null;
  let lockedZone = null;
  let showAeroFlow = false;
  let showDims = true;
  dimsGroup.visible = true;
  aeroGroup.visible = false;
  cadLabelsLayer.style.display = 'block';

  function setZoneHighlight(zone, active) {{
    if (!zone) return;
    zone.traverse((obj) => {{
      if (obj.isMesh && obj.material) {{
        if (active) {{
          obj.material.color.copy(colRed).lerp(obj.userData.baseColor, 0.55);
        }} else {{
          obj.material.color.copy(obj.userData.baseColor);
        }}
      }} else if (obj.isLine && obj.material) {{
        if (active) {{
          obj.material.color.copy(colRed);
          obj.material.opacity = 1.0;
        }} else {{
          obj.material.color.copy(obj.userData.baseColor);
          obj.material.opacity = obj.userData.baseOpacity || 0.85;
        }}
      }}
    }});
  }}

  function updateReadout() {{
    const active = hoveredZone || lockedZone;
    if (active) {{
      const prefix = lockedZone === active ? 'LOCKED · ' : '';
      zoneReadout.innerHTML = '<strong>' + prefix + active.userData.title + '</strong> · ' + active.userData.spec;
      zoneState.textContent = lockedZone === active ? 'CLICK TO UNLOCK' : 'HOVERING · CLICK TO FOCUS';
    }} else {{
      zoneReadout.innerHTML = '<strong>3D CAD CHASSIS BLUEPRINT</strong> · Modern Ground-Effect Spec (3,600 mm Wheelbase · 5,630 mm Length) — Hover or click any aero zone';
      zoneState.textContent = 'CAD READY';
    }}
  }}

  function activateCameraPreset(key) {{
    const p = CAM_PRESETS[key] || CAM_PRESETS.hero;
    targetCamPos.set(...p.pos);
    targetOrbitCenter.set(...p.target);
    camTransitioning = !prefersReducedMotion;
    if (prefersReducedMotion) {{
      camera.position.copy(targetCamPos);
      controls.target.copy(targetOrbitCenter);
      controls.update();
    }}
    camButtons.forEach((b) => b.classList.toggle('active', b.dataset.cam === key));
    requestRender();
  }}

  camButtons.forEach((btn) => {{
    btn.addEventListener('click', () => {{
      lockedZone = null;
      zones.forEach((z) => setZoneHighlight(z, false));
      updateReadout();
      activateCameraPreset(btn.dataset.cam);
    }});
  }});

  aeroFlowBtn.addEventListener('click', () => {{
    showAeroFlow = !showAeroFlow;
    aeroGroup.visible = showAeroFlow;
    aeroFlowBtn.classList.toggle('toggle-on', showAeroFlow);
    requestRender();
  }});

  dimsBtn.addEventListener('click', () => {{
    showDims = !showDims;
    dimsGroup.visible = showDims;
    cadLabelsLayer.style.display = showDims ? 'block' : 'none';
    dimsBtn.classList.toggle('toggle-on', showDims);
    requestRender();
  }});

  explodeSlider.addEventListener('input', () => {{
    const val = Number(explodeSlider.value) || 0;
    explodeVal.textContent = val + '%';
    targetExplode = val / 100.0;
    if (prefersReducedMotion) {{
      currentExplode = targetExplode;
      applyExplode(currentExplode);
    }}
    requestRender();
  }});

  autoOrbitBtn.addEventListener('click', () => {{
    if (prefersReducedMotion) return;
    controls.autoRotate = !controls.autoRotate;
    autoOrbitBtn.classList.toggle('active', controls.autoRotate);
    requestRender();
  }});

  resetBtn.addEventListener('click', () => {{
    lockedZone = null;
    hoveredZone = null;
    zones.forEach((z) => setZoneHighlight(z, false));
    explodeSlider.value = '0';
    explodeVal.textContent = '0%';
    targetExplode = 0;
    showAeroFlow = false;
    showDims = true;
    aeroGroup.visible = false;
    dimsGroup.visible = true;
    cadLabelsLayer.style.display = 'block';
    aeroFlowBtn.classList.remove('toggle-on');
    dimsBtn.classList.add('toggle-on');
    updateReadout();
    activateCameraPreset('hero');
  }});

  dockToggle.addEventListener('click', () => {{
    const collapsed = dockWrap.classList.toggle('collapsed');
    dockToggle.setAttribute('aria-expanded', String(!collapsed));
    dockToggle.textContent = collapsed ? '▴ Show Controls' : '▾ Hide Controls';
  }});

  controls.addEventListener('start', () => {{
    camTransitioning = false;
    controls.autoRotate = false;
    autoOrbitBtn.classList.remove('active');
  }});
  controls.addEventListener('change', () => requestRender());

  // Throttled Raycasting for Hover & Click Focus
  const raycaster = new THREE.Raycaster();
  raycaster.layers.set(1);
  const pointerNdc = new THREE.Vector2();
  let lastRayTs = 0;
  let pointerDownXY = [0, 0];

  function updatePointerNdc(ev) {{
    const rect = renderer.domElement.getBoundingClientRect();
    pointerNdc.x = ((ev.clientX - rect.left) / Math.max(1, rect.width)) * 2 - 1;
    pointerNdc.y = -((ev.clientY - rect.top) / Math.max(1, rect.height)) * 2 + 1;
  }}

  renderer.domElement.addEventListener('pointerdown', (ev) => {{
    pointerDownXY = [ev.clientX, ev.clientY];
  }});

  renderer.domElement.addEventListener('pointermove', (ev) => {{
    const now = performance.now();
    if (now - lastRayTs < 32) return;
    lastRayTs = now;
    updatePointerNdc(ev);
    raycaster.setFromCamera(pointerNdc, camera);
    const hits = raycaster.intersectObjects(raycastMeshes, false);
    const nextZone = hits.length > 0 ? hits[0].object.userData.zoneGroup : null;
    if (nextZone !== hoveredZone) {{
      if (hoveredZone && hoveredZone !== lockedZone) setZoneHighlight(hoveredZone, false);
      hoveredZone = nextZone;
      if (hoveredZone) setZoneHighlight(hoveredZone, true);
      renderer.domElement.style.cursor = hoveredZone ? 'pointer' : 'grab';
      updateReadout();
      requestRender();
    }}
  }});

  renderer.domElement.addEventListener('pointerleave', () => {{
    if (hoveredZone && hoveredZone !== lockedZone) {{
      setZoneHighlight(hoveredZone, false);
    }}
    hoveredZone = null;
    renderer.domElement.style.cursor = 'grab';
    updateReadout();
    requestRender();
  }});

  renderer.domElement.addEventListener('pointerup', (ev) => {{
    const dist = Math.hypot(ev.clientX - pointerDownXY[0], ev.clientY - pointerDownXY[1]);
    if (dist > 6) return;
    updatePointerNdc(ev);
    raycaster.setFromCamera(pointerNdc, camera);
    const hits = raycaster.intersectObjects(raycastMeshes, false);
    const clickedZone = hits.length > 0 ? hits[0].object.userData.zoneGroup : null;
    if (clickedZone && clickedZone !== lockedZone) {{
      if (lockedZone) setZoneHighlight(lockedZone, false);
      lockedZone = clickedZone;
      setZoneHighlight(lockedZone, true);
      targetCamPos.set(...lockedZone.userData.camPos);
      targetOrbitCenter.set(...lockedZone.userData.targetPos);
      camTransitioning = !prefersReducedMotion;
      if (prefersReducedMotion) {{
        camera.position.copy(targetCamPos);
        controls.target.copy(targetOrbitCenter);
        controls.update();
      }}
      camButtons.forEach((b) => b.classList.remove('active'));
    }} else {{
      if (lockedZone) setZoneHighlight(lockedZone, false);
      lockedZone = null;
      if (!clickedZone) activateCameraPreset('hero');
    }}
    updateReadout();
    requestRender();
  }});

  function applyExplode(f) {{
    for (const z of zones) {{
      z.position.copy(z.userData.basePos).addScaledVector(z.userData.explodeVec, f);
    }}
  }}

  const _proj = new THREE.Vector3();
  function updateCadLabels() {{
    if (!showDims) return;
    const w = mount.clientWidth || 960;
    const h = mount.clientHeight || {height_px};
    for (const item of cadTagEls) {{
      _proj.copy(item.pos).project(camera);
      if (_proj.z > 1 || _proj.z < -1) {{
        item.el.style.display = 'none';
      }} else {{
        const px = (_proj.x * 0.5 + 0.5) * w;
        const py = (-_proj.y * 0.5 + 0.5) * h;
        item.el.style.display = (px >= 20 && px <= w - 20 && py >= 42 && py <= h - 92) ? 'block' : 'none';
        item.el.style.left = px.toFixed(1) + 'px';
        item.el.style.top = py.toFixed(1) + 'px';
      }}
    }}
  }}

  // Coalesced On-Demand & Software-WebGL Paced Render Loop
  let renderBusy = false;
  let renderDirty = false;
  let frameTimer = 0;
  let lastFrameTs = performance.now();

  function afterDraw(cb) {{
    try {{
      const gl = renderer.getContext();
      if (gl && gl.fenceSync) {{
        const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
        gl.flush();
        const poll = () => {{
          const status = sync && gl.getSyncParameter(sync, gl.SYNC_STATUS);
          if (status === gl.UNSIGNALED) {{
            frameTimer = window.setTimeout(poll, 5);
          }} else {{
            if (sync) gl.deleteSync(sync);
            frameTimer = window.setTimeout(cb, 80);
          }}
        }};
        frameTimer = window.setTimeout(poll, 5);
        return;
      }}
    }} catch (e) {{}}
    frameTimer = window.setTimeout(cb, 80);
  }}

  function requestRender() {{
    if (renderBusy) {{
      renderDirty = true;
      return;
    }}
    renderBusy = true;
    requestAnimationFrame((now) => {{
      renderDirty = false;
      const dt = Math.min(0.05, Math.max(0.001, (now - lastFrameTs) / 1000));
      lastFrameTs = now;

      let needsMore = false;
      if (Math.abs(currentExplode - targetExplode) > 0.0015) {{
        currentExplode = THREE.MathUtils.damp(currentExplode, targetExplode, 7.5, dt);
        applyExplode(currentExplode);
        needsMore = true;
      }} else if (currentExplode !== targetExplode) {{
        currentExplode = targetExplode;
        applyExplode(currentExplode);
      }}

      if (camTransitioning) {{
        camera.position.x = THREE.MathUtils.damp(camera.position.x, targetCamPos.x, 6.2, dt);
        camera.position.y = THREE.MathUtils.damp(camera.position.y, targetCamPos.y, 6.2, dt);
        camera.position.z = THREE.MathUtils.damp(camera.position.z, targetCamPos.z, 6.2, dt);
        controls.target.x = THREE.MathUtils.damp(controls.target.x, targetOrbitCenter.x, 7.2, dt);
        controls.target.y = THREE.MathUtils.damp(controls.target.y, targetOrbitCenter.y, 7.2, dt);
        controls.target.z = THREE.MathUtils.damp(controls.target.z, targetOrbitCenter.z, 7.2, dt);
        if (camera.position.distanceToSquared(targetCamPos) < 0.0005 && controls.target.distanceToSquared(targetOrbitCenter) < 0.0005) {{
          camTransitioning = false;
        }} else {{
          needsMore = true;
        }}
      }}

      if (controls.autoRotate && !prefersReducedMotion && !isSoftwareGl) {{
        needsMore = true;
      }}

      controls.update();
      updateCadLabels();
      renderer.render(scene, camera);

      const done = () => {{
        renderBusy = false;
        if (renderDirty || needsMore) requestRender();
      }};
      if (isSoftwareGl) afterDraw(done);
      else done();
    }});
  }}

  window.addEventListener('resize', () => {{
    const w = mount.clientWidth || 960;
    const h = mount.clientHeight || {height_px};
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    requestRender();
  }});

  requestRender();
}})();
</script>
</body>
</html>"""


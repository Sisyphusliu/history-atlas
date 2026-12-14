/* 历史地图（history-atlas）：场景播放器（无构建步骤，直接在浏览器运行）
 * 读取 scenes/<id>.json → 地名、政权、归属、事件、底图，
 * 按时间轴计算每个地点的归属，并显示当前事件。
 */
(async function () {
  const params = new URLSearchParams(location.search);
  const getJSON = (p) => fetch(p).then((r) => { if (!r.ok) throw new Error(p); return r.json(); });
  // 每个节目一个页面：index.html 是《史记》，med.html 是《文明摇篮地中海》。页面在加载本文件前设 window.ATLAS，
  // 没设时一切按《史记》的默认值，行为与原来相同。
  const CFG = Object.assign({
    sceneDir: "scenes/",                       // 场景文件所在目录（含 index.json）
    pmtiles: "basemap/modern.pmtiles",         // 今地底图
    cities: "basemap/modern-cities.geojson",   // 今地城市点
    maxDataZoom: 8,
    siteTitle: "历史地图",
  }, window.ATLAS || {});
  const index = await getJSON(CFG.sceneDir + "index.json");
  // ?ep=NNN：按节目期号找场景（期号只在本页面的节目里查，两个节目互不干扰）
  const epParam = params.get("ep") ? String(params.get("ep")).padStart(3, "0") : null;
  const sceneId = params.get("scene") || (epParam && index.episodes[epParam]) || index.default;
  const scene = await getJSON(`${CFG.sceneDir}${sceneId}.json`);
  const empty = { polities: [], assertions: [] };
  const [places, polities, control, events] = await Promise.all([
    getJSON(scene.places), scene.polities ? getJSON(scene.polities) : empty,
    scene.control ? getJSON(scene.control) : empty, getJSON(scene.events)]);
  const MODE = scene.time.mode || "month"; // month 按月 / year 按年 / sequence 按事件顺序（传说时代无确年）

  // ---------- 时间 ----------
  const SEASON = { 春: 2, 夏: 5, 秋: 8, 冬: 11 };
  const tOf = (d) => {
    if (!d) return Infinity;
    const m = d.month || SEASON[d.season] || 6.5;
    return -d.bce + (m - 0.5) / 12;
  };
  const NUM = "〇一二三四五六七八九十";
  const cn = (n) => n <= 10 ? NUM[n] : n < 20 ? "十" + (n % 10 ? NUM[n % 10] : "")
    : NUM[Math.floor(n / 10)] + "十" + (n % 10 ? NUM[n % 10] : "");
  // 鲁国纪年：只在场景 time.calendar 以"鲁"开头时显示（吴楚之争场景）
  const luYear = (bce) => bce >= 510 && bce <= 541 ? `鲁昭公${cn(542 - bce) === "一" ? "元" : cn(542 - bce)}年`
    : bce >= 495 && bce <= 509 ? `鲁定公${cn(510 - bce) === "一" ? "元" : cn(510 - bce)}年` : "";
  const fmtDate = (d) => (d.bce != null ? `${d.approx ? "约" : ""}前${d.bce}年` : "") + (d.text ? `　${d.text}` : "");

  // 事件（sequence 模式按文件顺序，其余按日期）
  const evs = events.events.map((e, i) => ({ ...e, t: tOf(e.date), _o: i }))
    .sort((a, b) => MODE === "sequence" ? a._o - b._o : (a.t - b.t) || (a._o - b._o));

  let steps, tAt, iAt, label;
  if (MODE === "sequence") {
    steps = Math.max(0, evs.length - 1);
    tAt = (i) => evs[i] ? evs[i].t : 0;
    iAt = (t) => Math.max(0, evs.findIndex((e) => e.t >= t - 1e-6));
    label = () => { const e = evs[cur]; return e ? `${cur + 1} / ${evs.length} <small>${fmtDate(e.date)}</small>` : ""; };
  } else if (MODE === "year") {
    const y0 = scene.time.from.bce, y1 = scene.time.to.bce;
    steps = y0 - y1;
    tAt = (i) => -y0 + i + 11.9 / 12; // 当年末，当年事件都已发生
    iAt = (t) => Math.max(0, Math.min(steps, Math.floor(t + y0 + 1e-9)));
    label = (t) => `前${Math.ceil(-t + 1e-9)}年`;
  } else {
    const t0 = tOf({ bce: scene.time.from.bce, month: scene.time.from.month || 1 });
    const t1 = tOf({ bce: scene.time.to.bce, month: scene.time.to.month || 12 });
    steps = Math.round((t1 - t0) * 12);
    tAt = (i) => t0 + i / 12;
    iAt = (t) => Math.max(0, Math.min(steps, Math.round((t - t0) * 12)));
    const cal = scene.time.calendar || "";
    label = (t) => {
      const bce = Math.ceil(-t + 1e-9);
      const m = Math.floor((t + bce) * 12 + 1e-9) + 1;
      return `前${bce}年 <small>${cal.startsWith("鲁") ? luYear(bce) + "　" : ""}${cn(m)}月${cal ? `（${cal.replace(/（.*）/, "")}）` : ""}</small>`;
    };
  }

  // ---------- 数据索引 ----------
  const polity = Object.fromEntries(polities.polities.map((p) => [p.id, p]));
  const byPlace = {};
  for (const a of control.assertions) (byPlace[a.place] ||= []).push(a);
  const placeById = Object.fromEntries(places.features.map((f) => [f.id, f]));

  const evIndex = Object.fromEntries(evs.map((e, i) => [e.id, i]));
  // 当前位置 = (时间 t, 当前事件序号 k)。挂了事件的边界，按事件先后判断。
  const reached = (d, ev, t, k) => {
    if (ev && ev in evIndex) {
      const i = evIndex[ev];
      return Math.abs(evs[i].t - t) < 1e-6 ? k >= i : evs[i].t < t;
    }
    return tOf(d) <= t + 1e-6;
  };
  // 背景归属的起点早于这一年时，视为场景开始前就已成立。默认 530 是为吴楚场景写的阈值，其他场景可在 time.background_bce 里另设。
  const BG_BCE = scene.time.background_bce ?? 530;
  const ownerAt = (pid, t, k) => {
    for (const a of byPlace[pid] || []) {
      const started = a.certainty === "background" && a.from.bce >= BG_BCE ? true : reached(a.from, a.from_event, t, k);
      const ended = a.to ? reached(a.to, a.to_event, t, k) : false;
      if (started && !ended) return a;
    }
    return null;
  };
  const validAt = (f, t, k) => !f.properties.valid || !reached(f.properties.valid.to, f.properties.valid.to_event, t, k);

  // ---------- 地图（Leaflet，不依赖 WebGL） ----------
  document.getElementById("scene-title").textContent = scene.title;
  document.getElementById("scene-desc").textContent = scene.description;
  document.title = `${CFG.siteTitle} · ${scene.short || scene.title}`;
  // 场景切换、按期跳转
  const sel = document.getElementById("scene-select");
  sel.innerHTML = index.scenes.map((x) => `<option value="${x.id}" ${x.id === sceneId ? "selected" : ""} ${x.ready ? "" : "disabled"}>${x.range}　${x.title}${x.ready ? "" : "（待做）"}</option>`).join("");
  sel.onchange = () => { location.search = `?scene=${sel.value}`; };

  const map = L.map("map", { zoomSnap: 0.25, attributionControl: true })
    .setView([scene.view.center[1], scene.view.center[0]], scene.view.zoom);
  map.attributionControl.setPrefix("").addAttribution("Natural Earth · history-atlas");
  const [coast, rivers, lakes] = await Promise.all(scene.basemap.map(getJSON));
  L.geoJSON(lakes, { style: { color: "#9db8c6", weight: 0.8, fillColor: "#cfe0e8", fillOpacity: 1 }, interactive: false }).addTo(map);
  L.geoJSON(rivers, { style: { color: "#8fb3c9", weight: 1.6 }, interactive: false }).addTo(map);
  L.geoJSON(coast, { style: { color: "#7fa2b8", weight: 1.2 }, interactive: false }).addTo(map);

  // 今地对照层：只用于显示，不从中提取数据（OSM 数据为 ODbL，与本项目数据授权不同）。
  // 两种样式：简洁（CARTO 浅灰，底图与标注分两层，标注压在最上面）、详细（OSM 标准图转灰度）。
  // 正式部署时改用自托管瓦片（如 Protomaps），第三方瓦片只适合少量访问。
  map.createPane("modernLabels");
  Object.assign(map.getPane("modernLabels").style, { zIndex: 410, pointerEvents: "none" }); // 压在误差圈上、古地名圆点下
  map.createPane("dots"); map.getPane("dots").style.zIndex = 420;
  const OSM_ATTR = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> 贡献者';
  const CARTO_ATTR = OSM_ATTR + ' &copy; <a href="https://carto.com/attributions">CARTO</a>';
  // 自托管底图：basemap/modern.pmtiles（Protomaps，OpenStreetMap 数据，见 tools/build_modern.sh）。
  // 同一份样式拆成两层：底色（去掉国界省界）在最下，地名标注（只留居民点和水体名）压在误差圈之上。
  const PM_URL = CFG.pmtiles;
  const PM_ATTR = '<a href="https://protomaps.com">Protomaps</a> ' + OSM_ATTR;
  const selfHosted = () => {
    if (typeof protomapsL === "undefined") return [];
    const probe = protomapsL.leafletLayer({ url: PM_URL, flavor: "light", lang: "zh" });
    const paint = probe.paintRules.filter((r) => ["earth", "water"].includes(r.dataLayer)); // 只留陆地和水体，不画绿地、道路、国界省界
    // 现代地名：只显示地级以上的市（Protomaps 的 capital 字段：2 首都、4 省会、5 地级市；6 县区、8 乡镇不显示），不显示省名。
    // 浅黑普通字体；古地名用黑粗体（见 style.css .lbl），两者一眼可分。
    const lbl = probe.labelRules.filter((r) => r.dataLayer === "water"); // 底图只留水体名；城市名用 modern-cities.geojson 自己画
    return [
      protomapsL.leafletLayer({ url: PM_URL, paintRules: paint, labelRules: [], backgroundColor: probe.backgroundColor, maxDataZoom: CFG.maxDataZoom, attribution: "今地对照：" + PM_ATTR }),
      protomapsL.leafletLayer({ url: PM_URL, paintRules: [], labelRules: lbl, maxDataZoom: CFG.maxDataZoom, pane: "modernLabels", attribution: "" }),
    ];
  };
  // 陆地、海洋底色（页面配置 landSea: true 时常驻，不随“今地对照”开关）：地中海页面今地对照关掉时，
  // 只剩海岸线，陆地和海一个颜色，看不清。用同一份自托管底图只画陆地和水体，不画地名、道路、国界。
  // 放在单独的最底层窗格（低于瓦片窗格 200），否则会盖住“详细”的 OSM 瓦片。
  if (CFG.landSea && typeof protomapsL !== "undefined") {
    map.createPane("landSea").style.zIndex = 150;
    const probe = protomapsL.leafletLayer({ url: PM_URL, flavor: "light", lang: "zh" });
    protomapsL.leafletLayer({ url: PM_URL, paintRules: probe.paintRules.filter((r) => ["earth", "water"].includes(r.dataLayer)),
      labelRules: [], backgroundColor: probe.backgroundColor, maxDataZoom: CFG.maxDataZoom, pane: "landSea", attribution: "陆地与海洋：" + PM_ATTR })
      .addTo(map);
  }
  // 现代城市：地级以上市（basemap/modern-cities.geojson，ODbL），浅黑普通字体，任何缩放都显示
  const cityData = await getJSON(CFG.cities).catch(() => null);
  const cities = L.layerGroup(cityData ? cityData.features.map((f) => L.marker([f.geometry.coordinates[1], f.geometry.coordinates[0]], {
    pane: "modernLabels", interactive: false, keyboard: false,
    icon: L.divIcon({ className: "modern-lbl", html: `<i></i>${f.properties.name}`, iconSize: null }),
  })) : []);
  const MODERN = {
    clean: [...selfHosted(), cities],
    detail: [
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, className: "osm-gray", attribution: "今地对照：" + OSM_ATTR }),
    ],
  };
  let modernStyle = params.get("modern");
  if (modernStyle === "1") modernStyle = "clean";
  const modernOn = () => !!modernStyle && modernStyle in MODERN;
  let modernOpacity = 0.85;
  const applyModern = () => {
    for (const ls of Object.values(MODERN)) for (const l of ls) map.removeLayer(l);
    if (!modernOn()) return;
    MODERN[modernStyle].forEach((l, i) => { if (l.setOpacity) l.setOpacity(i === 0 ? modernOpacity : 1); l.addTo(map); if (i === 0 && l.bringToBack) l.bringToBack(); });
  };
  const ModernCtl = L.Control.extend({
    onAdd() {
      const box = L.DomUtil.create("div", "modern-ctl");
      box.innerHTML = `<div class="hd">今地对照</div>
        <label><input type="radio" name="mod" value=""> 关</label>
        <label><input type="radio" name="mod" value="clean"> 简洁</label>
        <label><input type="radio" name="mod" value="detail"> 详细</label>
        <input type="range" min="0.2" max="1" step="0.05" value="${modernOpacity}" title="底图浓淡">`;
      const radios = box.querySelectorAll("input[type=radio]");
      const rng = box.querySelector("input[type=range]");
      radios.forEach((r) => { r.checked = (r.value || null) === (modernOn() ? modernStyle : null); r.onchange = () => { modernStyle = r.value || null; rng.disabled = !modernOn(); applyModern(); render(); }; });
      rng.disabled = !modernOn();
      rng.oninput = () => { modernOpacity = +rng.value; if (modernOn()) MODERN[modernStyle][0].setOpacity(modernOpacity); };
      L.DomEvent.disableClickPropagation(box);
      return box;
    },
  });
  new ModernCtl({ position: "topright" }).addTo(map);
  applyModern();

  const routeLayer = L.polyline([], { color: "#b5403a", weight: 3, dashArray: "8 6" }).addTo(map);
  const marks = {};
  for (const f of places.features) {
    const [lon, lat] = f.geometry.coordinates;
    const p = f.properties;
    const halo = L.circle([lat, lon], { radius: (p.uncertainty_km || 10) * 1000, weight: 1, dashArray: "4 4",
      color: "#999", fillColor: "#999", fillOpacity: 0.06, opacity: 0.4, interactive: false }).addTo(map);
    const dot = L.circleMarker([lat, lon], { pane: "dots", radius: 5, weight: 1, color: "#fff", fillColor: "#fff", fillOpacity: 1 })
      .bindTooltip(p.title + (p.certainty === "disputed" ? "?" : ""), { permanent: true, direction: "right", offset: [6, 0], className: "lbl" })
      .addTo(map);
    dot.on("click", () => showInfo(f));
    marks[f.id] = { halo, dot };
  }

  const fly = (e) => {
    const pts = e.places.map((p) => { const c = placeById[p].geometry.coordinates; return [c[1], c[0]]; });
    if (!pts.length) return;
    map.flyToBounds(L.latLngBounds(pts).pad(0.4), { maxZoom: 8, duration: 0.8 });
  };

  // ---------- 图例 ----------
  // 没有归属数据的场景（如传说时代），按地点类别着色
  // 场景可在 categories 里增改类别（如地中海节目的"地区""文献出土地"）
  const CATEGORY = Object.assign({ archaeology: ["#a0743c", "考古遗址"], legend: ["#ffffff", "传说地名"], city: ["#5f6f7f", "都邑"] }, scene.categories || {});
  const catColor = (f) => (CATEGORY[f.properties.category] || [null])[0];
  const legend = document.getElementById("legend");
  const shown = new Set(control.assertions.map((a) => a.polity));
  const cats = new Set(places.features.map((f) => f.properties.category).filter((c) => c in CATEGORY));
  legend.innerHTML = polities.polities.filter((p) => shown.has(p.id))
    .map((p) => `<span><i style="background:${p.color}"></i>${p.name}</span>`).join("")
    + [...cats].map((c) => `<span><i style="background:${CATEGORY[c][0]};border:1px solid #999"></i>${CATEGORY[c][1]}</span>`).join("")
    + (shown.size ? `<span><i style="background:#fff;border:1px solid #999"></i>战场、地区</span>` : "");

  // 按期跳转
  const epSel = document.getElementById("ep-select");
  const epTitles = Object.fromEntries((scene.episodes || []).map((e) => [e.no, e.title]));
  const eps = [...new Set(evs.flatMap((e) => e.episodes || []))].sort();
  epSel.innerHTML = `<option value="">按节目跳转…</option>` + eps.map((n) => `<option value="${n}">第${+n}期　${epTitles[n] || ""}</option>`).join("");
  // 按期跳转：时间轴停在本期第一个事件，视野框住本期所有事件涉及的地点（不只第一个事件）
  const gotoEp = (n, initial) => {
    const k = evs.findIndex((e) => (e.episodes || []).includes(n));
    if (k < 0) return;
    setI(MODE === "sequence" ? k : iAt(evs[k].t), k);
    const ids = [...new Set(evs.filter((e) => (e.episodes || []).includes(n)).flatMap((e) => e.places))];
    const pts = ids.filter((id) => placeById[id]).map((id) => { const c = placeById[id].geometry.coordinates; return [c[1], c[0]]; });
    if (!pts.length) return fly(evs[k]);
    const b = L.latLngBounds(pts).pad(pts.length > 1 ? 0.15 : 0.4);
    if (initial) map.fitBounds(b, { maxZoom: 8 }); else map.flyToBounds(b, { maxZoom: 8, duration: 0.8 });
  };
  epSel.onchange = () => { if (epSel.value) gotoEp(epSel.value); };

  // ---------- 事件列表 ----------
  const list = document.getElementById("events");
  list.innerHTML = evs.map((e, k) => `<div class="ev" data-k="${k}">
      <div class="d">${fmtDate(e.date)}</div><div class="t">${e.title}</div>
      <div class="s">${e.summary}</div>
      <div class="q">${e.sources.map((s) => s.quote ? `${s.text}：<b>${s.quote}</b>` : s.text).join("<br>")}
      ${e.episodes && e.episodes.length ? `<br>节目：第${e.episodes.join("、")}期` : ""}</div></div>`).join("");
  list.addEventListener("click", (ev) => {
    const el = ev.target.closest(".ev"); if (!el) return;
    const e = evs[+el.dataset.k];
    setI(MODE === "sequence" ? +el.dataset.k : iAt(e.t), +el.dataset.k); fly(e);
  });



  // ---------- 渲染某一时刻 ----------
  const slider = document.getElementById("slider");
  slider.max = steps;
  let cur = 0, pick = null; // pick：用按钮或列表选中的事件（同月多事时用）
  function render() {
    const t = tAt(cur);
    document.getElementById("now").innerHTML = label(t);
    // 当前事件：最近一个已发生、且在 12 个月以内的事件
    let k = -1;
    if (MODE === "sequence") k = cur;
    else {
      for (let j = 0; j < evs.length; j++) if (evs[j].t <= t + 1e-6) k = j;
      if (pick !== null && Math.abs(evs[pick].t - t) < 1e-6) k = pick;
    }
    const active = k >= 0 && (MODE === "sequence" || t - evs[k].t < 1) ? evs[k] : null;
    const focus = new Set(active ? active.places : []);
    for (const f of places.features) {
      const a = ownerAt(f.id, t, k);
      const color = a ? polity[a.polity].color : (catColor(f) || "#ffffff");
      const fw = f.properties.names.find((n) => n.when);
      const hidden = !validAt(f, t, k) || (fw && !reached(fw.when.from, fw.when.from_event, t, k) && !a);
      const on = focus.has(f.id);
      const { halo, dot } = marks[f.id];
      if (hidden) { map.removeLayer(halo); map.removeLayer(dot); continue; }
      if (!map.hasLayer(dot)) { halo.addTo(map); dot.addTo(map); }
      dot.setStyle({ fillColor: color, color: on ? "#2b2a26" : (a ? "#fff" : "#777"), weight: on ? 2.5 : 1, radius: on ? 8 : 5 });
      const area = f.properties.area;
      halo.setStyle({ color: a ? color : "#999", fillColor: a ? color : "#999",
        fillOpacity: area ? (on ? 0.08 : 0) : (on ? 0.2 : 0.05), opacity: area ? (on ? 0.5 : 0.15) : 0.4 });
      const tt = dot.getTooltip().getElement();
      if (tt) tt.classList.toggle("on", on);
      if (on) dot.bringToFront();
    }
    const route = active && active.route ? active.route.map((p) => { const c = placeById[p].geometry.coordinates; return [c[1], c[0]]; }) : [];
    routeLayer.setLatLngs(route);
    document.querySelectorAll(".ev").forEach((el) => el.classList.toggle("active", active && +el.dataset.k === k));
    const ae = document.querySelector(".ev.active");
    if (ae) ae.scrollIntoView({ block: "nearest" });
    slider.value = cur;
    history.replaceState(null, "", `?scene=${sceneId}&t=${cur}` + (modernOn() ? `&modern=${modernStyle}` : ""));
  }
  const setI = (i, k = null) => { cur = Math.max(0, Math.min(steps, i)); pick = k; render(); };
  slider.addEventListener("input", () => setI(+slider.value));
  const curK = () => { const a = document.querySelector(".ev.active"); return a ? +a.dataset.k : -1; };
  const jump = (dir) => {
    const t = tAt(cur);
    let k = curK();
    if (MODE === "sequence") k = cur + dir;
    else if (k < 0 || Math.abs(evs[k].t - t) > 1e-6) {
      k = dir > 0 ? evs.findIndex((x) => x.t > t + 1e-6) : evs.map((x) => x.t < t - 1e-6).lastIndexOf(true);
    } else k += dir;
    if (k >= 0 && k < evs.length) { setI(MODE === "sequence" ? k : iAt(evs[k].t), k); fly(evs[k]); }
  };
  document.getElementById("next").onclick = () => jump(1);
  document.getElementById("prev").onclick = () => jump(-1);
  let timer = null;
  document.getElementById("play").onclick = (ev) => {
    if (timer) { clearInterval(timer); timer = null; ev.target.textContent = "▶ 播放"; return; }
    ev.target.textContent = "❚❚ 暂停";
    const ms = MODE === "sequence" ? 2500 : MODE === "year" ? 400 : 180;
    timer = setInterval(() => { if (cur >= steps) { clearInterval(timer); timer = null; ev.target.textContent = "▶ 播放"; } else { setI(cur + 1); if (MODE === "sequence") fly(evs[cur]); } }, ms);
  };

  // ---------- 点击地点 ----------
  const info = document.getElementById("info");
  function showInfo(f) {
    const p = f.properties;
    const hist = (byPlace[f.id] || []).map((a) =>
      `<li>${a.from.bce >= BG_BCE ? "（起点前）" : fmtDate(a.from)} — ${a.to ? fmtDate(a.to) : "…"}：${(polity[a.polity] || { name: a.polity }).name}` +
      `${a.certainty === "inferred" ? "（推定）" : ""}${a.source && a.source !== "—" ? `<br><span style="color:#6d675c">${a.source}</span>` : ""}</li>`).join("");
    info.innerHTML = `<span class="x">✕</span><h2>${p.title}</h2>
      <div>${p.types.join("、")}｜${p.modern}</div>
      <div style="color:#6d675c">定位：${{ good: "今地明确", approx: "大致位置", disputed: "有争议" }[p.certainty]}，误差约 ${p.uncertainty_km} 公里</div>
      ${p.basis ? `<div>依据：${p.basis}</div>` : ""}
      ${p.alternatives ? `<div>其他说法：${p.alternatives.map((a) => a.label).join("；")}</div>` : ""}
      ${p.period ? `<div>年代：${p.period}</div>` : ""}
      ${hist ? `<div style="margin-top:6px">归属：</div><ul>${hist}</ul>` : (shown.size ? `<div style="margin-top:6px;color:#6d675c">战场或地区，不记归属。</div>` : "")}`;
    info.hidden = false;
    info.querySelector(".x").onclick = () => (info.hidden = true);
  }

  if (epParam && eps.includes(epParam)) gotoEp(epParam, true);
  else setI(params.has("t") ? +params.get("t") : 0);
})().catch((err) => {
  document.body.insertAdjacentHTML("beforeend", `<pre style="position:fixed;top:8px;left:8px;background:#fff;padding:8px">加载失败：${err.message}</pre>`);
  console.error(err);
});

const KINDS = [
  ["items", "Items", "item"],
  ["fluids", "Fluids", "fluid"],
  ["buildings", "Buildings", "building"],
  ["equipment", "Equipment", "equipment"],
  ["technologies", "Technologies", "technology"],
];

const state = {
  catalog: null,
  view: "gates",
  mode: "player",
  gateIndex: 0,
  query: "",
  selected: null,
  realSize: false,
};

function byId(kind, id) {
  return state.catalog[kind].find((entry) => entry.id === id);
}

function asset(src) {
  if (!src) return src;
  const stamp = state.catalog && state.catalog.built;
  return stamp ? `${src}?v=${stamp}` : src;
}

function recordsForGate(gate) {
  return KINDS.map(([kind, title, css]) => ({
    kind,
    title,
    css,
    records: gate[kind].map((id) => byId(kind, id)).filter(Boolean),
  }));
}

function matchesQuery(record) {
  const q = state.query.trim().toLowerCase();
  if (!q) return true;
  return record.name.toLowerCase().includes(q) || record.id.toLowerCase().includes(q);
}

function catalogKey(record) {
  return {
    item: "items",
    fluid: "fluids",
    building: "buildings",
    equipment: "equipment",
    technology: "technologies",
  }[record.kind];
}

function tile(record) {
  return `
    <button class="tile" type="button" data-kind="${catalogKey(record)}" data-id="${record.id}">
      <img src="${asset(record.icon.src)}" alt="">
      <span>${record.name}</span>
    </button>
  `;
}

function lane(title, css, records) {
  const body = records.length
    ? `<div class="tiles">${records.map(tile).join("")}</div>`
    : `<div class="empty">No ${title.toLowerCase()} in this view.</div>`;
  return `
    <section class="lane">
      <div class="lane-head">
        <div class="label"><span class="swatch ${css}"></span>${title}</div>
        <div class="count">${records.length}</div>
      </div>
      ${body}
    </section>
  `;
}

function renderSpine() {
  document.getElementById("spine").innerHTML =
    `<h2>Gates</h2>` +
    state.catalog.gates.map((gate, i) => `
      <button class="gate-btn${i === state.gateIndex ? " active" : ""}" data-index="${i}" type="button">
        <img src="${asset(gate.icon)}" alt="">
        <div>
          <strong>${String(gate.step).padStart(2, "0")} ${gate.name}</strong>
          <span>${gate.trigger}</span>
        </div>
      </button>
    `).join("");
}

function totals() {
  return KINDS.map(([kind, title]) => [title, state.catalog[kind].length]);
}

function renderInspector() {
  const gate = state.catalog.gates[state.gateIndex];
  const next = state.catalog.gates[state.gateIndex + 1];
  const counts = totals();
  document.getElementById("player-inspector").innerHTML = `
    <h2>This view</h2>
    <div class="card">
      <h3>Vanilla catalog</h3>
      ${counts.map(([title, count]) => `<div class="stat"><span>${title}</span><strong>${count}</strong></div>`).join("")}
    </div>
    <div class="card">
      <h3>Opens next</h3>
      <p>${next ? next.name : "Satellite launch. Base game complete."}</p>
    </div>
    <div class="card">
      <h3>Review tip</h3>
      <p>Click any icon to open it. Scan size stays uniform. Real size shows the native icon, and buildings open to the placed sprite.</p>
    </div>
  `;
  const gateCounts = KINDS.map(([kind, title]) => [title, gate[kind].length]);
  document.getElementById("modder-inspector").innerHTML = `
    <h2>Modder checklist</h2>
    <div class="card">
      <h3>${state.view === "catalog" ? "Full catalog" : gate.name}</h3>
      ${(state.view === "catalog" ? counts : gateCounts).map(([title, count]) => `<div class="stat"><span>${title}</span><strong>${count}</strong></div>`).join("")}
    </div>
    <div class="card">
      <h3>Authoring work</h3>
      <ul>
        <li>Item, fluid, and equipment icons</li>
        <li>Building icons and placed sprites</li>
        <li>Technology icons, prerequisites, and unlocks</li>
        <li>Check that new art sits cleanly beside vanilla</li>
      </ul>
    </div>
  `;
}

function renderStage() {
  const catalog = state.catalog;
  if (state.view === "catalog") {
    document.getElementById("stage-kicker").textContent = "Full catalog";
    document.getElementById("stage-title").textContent = "Vanilla base";
    document.getElementById("stage-summary").textContent =
      "Every player-facing item, fluid, building, equipment piece, and technology in Factorio 2.1 base.";
    document.getElementById("stage-step").textContent = `${countsLabel()} prototypes`;
    document.getElementById("lanes").innerHTML = KINDS.map(([kind, title, css]) =>
      lane(title, css, catalog[kind].filter(matchesQuery))
    ).join("");
    return;
  }

  const gate = catalog.gates[state.gateIndex];
  document.getElementById("stage-kicker").textContent = state.mode === "modder" ? "Mod gate" : "Play gate";
  document.getElementById("stage-title").textContent = gate.name;
  document.getElementById("stage-summary").textContent = gate.summary;
  document.getElementById("stage-step").textContent = `Step ${gate.step} / ${catalog.gates.length}`;
  document.getElementById("lanes").innerHTML = recordsForGate(gate)
    .map((group) => lane(group.title, group.css, group.records.filter(matchesQuery)))
    .join("");
}

function countsLabel() {
  return KINDS.reduce((sum, [kind]) => sum + state.catalog[kind].length, 0);
}

function render() {
  document.body.classList.toggle("catalog", state.view === "catalog");
  document.body.classList.toggle("modder", state.mode === "modder");
  renderSpine();
  renderStage();
  renderInspector();
}

function openRecord(kind, id) {
  const record = byId(kind, id);
  if (!record) return;
  state.selected = record;
  state.realSize = false;
  renderLightbox();
}

function renderLightbox() {
  const box = document.getElementById("lightbox");
  const record = state.selected;
  if (!record) {
    box.classList.remove("open");
    return;
  }
  const native = record.icon;
  const scan = 56;
  const iconSize = state.realSize ? native.width : scan;
  let preview = `
    <div>
      <img src="${asset(native.src)}" alt="" style="width:${iconSize}px;height:${iconSize}px">
      <div class="caption">${state.realSize ? `Native icon ${native.width}×${native.height}` : "Scan size"}</div>
    </div>
  `;
  if (record.kind === "building" && record.sprite) {
    const sprite = record.sprite;
    const width = state.realSize ? sprite.width : Math.min(160, sprite.width);
    const height = state.realSize ? sprite.height : Math.round(sprite.height * (width / sprite.width));
    preview = `
      <div class="preview-row">
        <div>
          <img src="${asset(native.src)}" alt="" style="width:${iconSize}px;height:${iconSize}px">
          <div class="caption">Inventory icon</div>
        </div>
        <div>
          <img src="${asset(sprite.src)}" alt="" style="width:${width}px;height:${height}px">
          <div class="caption">${state.realSize ? `Placed sprite ${sprite.width}×${sprite.height}` : "Placed sprite preview"}</div>
        </div>
      </div>
    `;
  }
  document.getElementById("lightbox-body").innerHTML = `
    <div class="lightbox-head">
      <div>
        <h3>${record.name}</h3>
        <p>${record.kind} · ${record.id} · ${record.gate}</p>
      </div>
      <div class="toolbar">
        <button type="button" id="toggle-size">${state.realSize ? "Scan size" : "Real size"}</button>
        <button type="button" id="close-lightbox">Close</button>
      </div>
    </div>
    <div class="preview">${preview}</div>
  `;
  box.classList.add("open");
}

async function boot() {
  const response = await fetch("data/catalog.json", { cache: "no-store" });
  state.catalog = await response.json();
  const brand = document.querySelector(".brand img");
  if (brand) brand.src = asset(brand.getAttribute("src"));
  render();
}

document.getElementById("view-modes").addEventListener("click", (event) => {
  const button = event.target.closest("[data-view]");
  if (!button) return;
  state.view = button.dataset.view;
  document.querySelectorAll("#view-modes button").forEach((el) => {
    el.classList.toggle("active", el === button);
  });
  render();
});

document.getElementById("role-modes").addEventListener("click", (event) => {
  const button = event.target.closest("[data-mode]");
  if (!button) return;
  state.mode = button.dataset.mode;
  document.querySelectorAll("#role-modes button").forEach((el) => {
    el.classList.toggle("active", el === button);
  });
  render();
});

document.getElementById("spine").addEventListener("click", (event) => {
  const button = event.target.closest("[data-index]");
  if (!button) return;
  state.gateIndex = Number(button.dataset.index);
  render();
});

document.getElementById("lanes").addEventListener("click", (event) => {
  const button = event.target.closest("[data-id]");
  if (!button) return;
  openRecord(button.dataset.kind, button.dataset.id);
});

document.getElementById("search").addEventListener("input", (event) => {
  state.query = event.target.value;
  renderStage();
});

document.getElementById("lightbox").addEventListener("click", (event) => {
  if (event.target.id === "lightbox" || event.target.id === "close-lightbox") {
    state.selected = null;
    renderLightbox();
  }
  if (event.target.id === "toggle-size") {
    state.realSize = !state.realSize;
    renderLightbox();
  }
});

document.getElementById("prev").addEventListener("click", () => {
  state.gateIndex = Math.max(0, state.gateIndex - 1);
  render();
});
document.getElementById("next").addEventListener("click", () => {
  state.gateIndex = Math.min(state.catalog.gates.length - 1, state.gateIndex + 1);
  render();
});

window.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    state.selected = null;
    renderLightbox();
  }
  if (state.selected || state.view !== "gates") return;
  if (event.key === "ArrowRight" || event.key === "ArrowDown") {
    state.gateIndex = Math.min(state.catalog.gates.length - 1, state.gateIndex + 1);
    render();
  }
  if (event.key === "ArrowLeft" || event.key === "ArrowUp") {
    state.gateIndex = Math.max(0, state.gateIndex - 1);
    render();
  }
});

boot();

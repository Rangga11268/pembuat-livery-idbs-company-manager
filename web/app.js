const state = {
  presets: [],
  blueprints: [],
  rosters: [],
  lastImage: null,
  lastCrops: null,
  lastMode: "RGB",
  cropMode: "full",
  zoomMode: "fit",
};

const els = {
  tabs: document.querySelectorAll(".tab-btn"),
  panels: {
    single: document.getElementById("panel-single"),
    batch: document.getElementById("panel-batch"),
    prepare: document.getElementById("panel-prepare"),
  },
  metaReadout: document.getElementById("metaReadout"),
  singlePreset: document.getElementById("singlePreset"),
  presetDesc: document.getElementById("presetDesc"),
  singleCode: document.getElementById("singleCode"),
  singleHotline: document.getElementById("singleHotline"),
  singleTitle: document.getElementById("singleTitle"),
  singleQuote: document.getElementById("singleQuote"),
  singleTransparent: document.getElementById("singleTransparent"),
  singleUniversal: document.getElementById("singleUniversal"),
  singleBpWrap: document.getElementById("singleBpWrap"),
  singleBlueprint: document.getElementById("singleBlueprint"),
  btnPreview: document.getElementById("btnPreview"),
  btnExportSingle: document.getElementById("btnExportSingle"),
  batchRosterSelect: document.getElementById("batchRosterSelect"),
  batchZipName: document.getElementById("batchZipName"),
  batchTransparent: document.getElementById("batchTransparent"),
  batchBpWrap: document.getElementById("batchBpWrap"),
  batchBlueprint: document.getElementById("batchBlueprint"),
  batchTableBody: document.getElementById("batchTableBody"),
  btnBuildBatch: document.getElementById("btnBuildBatch"),
  prepPreset: document.getElementById("prepPreset"),
  prepFile: document.getElementById("prepFile"),
  prepOutName: document.getElementById("prepOutName"),
  prepBlueprint: document.getElementById("prepBlueprint"),
  btnPrepareBase: document.getElementById("btnPrepareBase"),
  downloadArea: document.getElementById("downloadArea"),
  downloadLink: document.getElementById("downloadLink"),
  downloadLabel: document.getElementById("downloadLabel"),
  cropBtns: document.querySelectorAll("[data-crop]"),
  zoomBtns: document.querySelectorAll("[data-zoom]"),
  canvas: document.getElementById("previewCanvas"),
  statusText: document.getElementById("statusText"),
  auditStatus: document.getElementById("auditStatus"),
};

function setStatus(msg, auditMsg = null, auditTone = "") {
  els.statusText.textContent = msg;
  if (auditMsg !== null) {
    els.auditStatus.textContent = auditMsg;
    els.auditStatus.className = "status-audit mono" + (auditTone ? ` ${auditTone}` : "");
  }
}

function showDownload(url, label) {
  els.downloadLink.href = url;
  els.downloadLabel.textContent = label;
  els.downloadArea.hidden = false;
}

function drawPreview() {
  const img = state.lastImage;
  const canvas = els.canvas;
  const ctx = canvas.getContext("2d");
  if (!img) return;

  canvas.classList.toggle("is-rgba", state.lastMode === "RGBA");

  let sx = 0, sy = 0, sw = img.width, sh = img.height;
  if (state.cropMode !== "full" && state.lastCrops && state.lastCrops[state.cropMode]) {
    const [x0, y0, x1, y1] = state.lastCrops[state.cropMode];
    sx = Math.max(0, x0);
    sy = Math.max(0, y0);
    sw = Math.max(1, x1 - x0);
    sh = Math.max(1, y1 - y0);
  }

  canvas.width = sw;
  canvas.height = sh;
  ctx.clearRect(0, 0, sw, sh);
  ctx.drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh);

  if (state.zoomMode === "fit") {
    canvas.style.width = "";
    canvas.style.height = "";
    canvas.style.maxWidth = "100%";
    canvas.style.maxHeight = "100%";
  } else {
    const scale = Number(state.zoomMode) / 100;
    canvas.style.maxWidth = "none";
    canvas.style.maxHeight = "none";
    canvas.style.width = `${Math.round(sw * scale)}px`;
    canvas.style.height = `${Math.round(sh * scale)}px`;
  }
}

function loadImageToCanvas(dataUrl, mode, crops) {
  const img = new Image();
  img.onload = () => {
    state.lastImage = img;
    state.lastMode = mode;
    state.lastCrops = crops;
    els.metaReadout.textContent = `${img.width} × ${img.height} · ${mode}`;
    drawPreview();
  };
  img.src = dataUrl;
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const json = await res.json();
  if (!res.ok) {
    const detail = json.audit_errors ? json.audit_errors.join("; ") : json.error;
    throw new Error(detail || "Request failed");
  }
  return json;
}

function getSinglePayload() {
  return {
    preset: els.singlePreset.value,
    code: els.singleCode.value.trim(),
    title: els.singleTitle.value.trim(),
    quote: els.singleQuote.value.trim(),
    hotline: els.singleHotline.value.trim(),
    universal: els.singleUniversal.checked,
    transparent_glass: els.singleTransparent.checked,
    blueprint: els.singleTransparent.checked ? els.singleBlueprint.value : "",
  };
}

async function runSinglePreview() {
  els.btnPreview.disabled = true;
  setStatus("Rendering 2048 × 2048 preview...");
  try {
    const res = await apiPost("/api/preview", getSinglePayload());
    loadImageToCanvas(res.image, res.mode, res.crops);
    const warns = [...res.audit_errors, ...res.duplicate_warnings];
    if (warns.length === 0) {
      setStatus("Preview updated", "Audit passed (0 issues)", "is-ok");
    } else {
      setStatus("Preview updated with warnings", warns[0], res.audit_errors.length ? "is-err" : "is-warn");
    }
  } catch (err) {
    setStatus("Preview failed", err.message, "is-err");
  } finally {
    els.btnPreview.disabled = false;
  }
}

async function runSingleExport() {
  els.btnExportSingle.disabled = true;
  setStatus("Exporting PNG...");
  try {
    const res = await apiPost("/api/export-single", getSinglePayload());
    const kb = (res.bytes / (1024 * 1024)).toFixed(2);
    setStatus(`Saved ${res.saved_path} (${kb} MB)`, "Export ready", "is-ok");
    showDownload(res.download_url, `Download ${res.saved_path.split("/").pop()}`);
  } catch (err) {
    setStatus("Export failed", err.message, "is-err");
  } finally {
    els.btnExportSingle.disabled = false;
  }
}

function renderRosterTable() {
  const r = state.rosters.find((x) => x.name === els.batchRosterSelect.value);
  els.batchTableBody.innerHTML = "";
  if (!r) return;
  for (const row of r.rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td class="mono">${row.code || ""}</td><td class="mono">${row.preset || ""}</td><td>${row.title || ""}</td>`;
    tr.addEventListener("click", () => {
      els.singlePreset.value = row.preset;
      els.singleCode.value = row.code || "";
      els.singleTitle.value = row.title || "";
      els.singleQuote.value = row.quote || "";
      els.singleHotline.value = row.hotline || "";
      els.singleUniversal.checked = String(row.universal).toLowerCase() === "true";
      switchMode("single");
      runSinglePreview();
    });
    els.batchTableBody.appendChild(tr);
  }
}

async function runBatchBuild() {
  els.btnBuildBatch.disabled = true;
  setStatus("Building batch and packaging ZIP...");
  try {
    const res = await apiPost("/api/build-batch", {
      roster_name: els.batchRosterSelect.value,
      zip_name: els.batchZipName.value.trim(),
      transparent_glass: els.batchTransparent.checked,
      blueprint: els.batchTransparent.checked ? els.batchBlueprint.value : "",
    });
    setStatus(`Packaged ${res.count} liveries into ${res.zip_name} (${res.zip_mb} MB)`, "Batch audit passed", "is-ok");
    showDownload(res.download_url, `Download ${res.zip_name} (${res.zip_mb} MB)`);
  } catch (err) {
    setStatus("Batch build failed", err.message, "is-err");
  } finally {
    els.btnBuildBatch.disabled = false;
  }
}

async function runPrepareBase() {
  const file = els.prepFile.files[0];
  if (!file) {
    setStatus("Select a source livery image first", "Missing source file", "is-warn");
    return;
  }
  els.btnPrepareBase.disabled = true;
  setStatus("Cleaning source image into blank base...");
  try {
    const b64 = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
    const res = await apiPost("/api/prepare-base", {
      preset: els.prepPreset.value,
      source_base64: b64,
      output_name: els.prepOutName.value.trim(),
      blueprint: els.prepBlueprint.value,
    });
    const p = state.presets.find((x) => x.name === els.prepPreset.value);
    loadImageToCanvas(res.image, "RGB", p ? p.crops : null);
    setStatus(`Saved blank base to ${res.saved_path}`, "Base ready", "is-ok");
  } catch (err) {
    setStatus("Prepare base failed", err.message, "is-err");
  } finally {
    els.btnPrepareBase.disabled = false;
  }
}

function switchMode(mode) {
  els.tabs.forEach((b) => b.classList.toggle("is-active", b.dataset.mode === mode));
  Object.entries(els.panels).forEach(([k, el]) => {
    el.hidden = k !== mode;
  });
}

async function init() {
  const [pData, rData] = await Promise.all([
    fetch("/api/presets").then((r) => r.json()),
    fetch("/api/rosters").then((r) => r.json()),
  ]);

  state.presets = pData.presets;
  state.blueprints = pData.blueprints;
  state.rosters = rData.rosters;

  for (const p of state.presets) {
    const opt1 = new Option(`${p.name} — ${p.chassis}`, p.name);
    const opt2 = new Option(`${p.name} — ${p.chassis}`, p.name);
    els.singlePreset.add(opt1);
    els.prepPreset.add(opt2);
  }
  const updateDesc = () => {
    const p = state.presets.find((x) => x.name === els.singlePreset.value);
    els.presetDesc.textContent = p ? p.variant : "";
  };
  els.singlePreset.addEventListener("change", () => {
    updateDesc();
    runSinglePreview();
  });
  updateDesc();

  els.prepBlueprint.add(new Option("None (keep original edges)", ""));
  for (const bp of state.blueprints) {
    els.singleBlueprint.add(new Option(bp.label, bp.path));
    els.batchBlueprint.add(new Option(bp.label, bp.path));
    els.prepBlueprint.add(new Option(bp.label, bp.path));
  }

  for (const r of state.rosters) {
    els.batchRosterSelect.add(new Option(`${r.name} (${r.count} units)`, r.name));
  }
  els.batchRosterSelect.addEventListener("change", renderRosterTable);
  renderRosterTable();

  els.tabs.forEach((btn) => btn.addEventListener("click", () => switchMode(btn.dataset.mode)));
  els.cropBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.cropMode = btn.dataset.crop;
      els.cropBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      drawPreview();
    });
  });
  els.zoomBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.zoomMode = btn.dataset.zoom;
      els.zoomBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      drawPreview();
    });
  });

  els.singleTransparent.addEventListener("change", () => {
    els.singleBpWrap.hidden = !els.singleTransparent.checked;
  });
  els.batchTransparent.addEventListener("change", () => {
    els.batchBpWrap.hidden = !els.batchTransparent.checked;
  });

  els.btnPreview.addEventListener("click", runSinglePreview);
  els.btnExportSingle.addEventListener("click", runSingleExport);
  els.btnBuildBatch.addEventListener("click", runBatchBuild);
  els.btnPrepareBase.addEventListener("click", runPrepareBase);

  runSinglePreview();
}

init();

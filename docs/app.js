(() => {
  "use strict";

  const EPSILON = 1e-6;
  const KNOWN_VEHICLES = {
    ArduCopter: "Copter",
    ArduPlane: "Plane",
    ArduRover: "Rover",
    Rover: "Rover",
    ArduSub: "Sub",
    AntennaTracker: "Tracker",
    Tracker: "Tracker",
    Blimp: "Blimp",
  };
  const PDEF_DIR = {
    Copter: "ArduCopter",
    Plane: "ArduPlane",
    Rover: "Rover",
    Sub: "ArduSub",
    Tracker: "AntennaTracker",
    Blimp: "Blimp",
  };

  const dropZone = document.getElementById("drop-zone");
  const fileInput = document.getElementById("file-input");
  const controls = document.getElementById("controls");
  const vehicleSelect = document.getElementById("vehicle-select");
  const snapshotInfo = document.getElementById("snapshot-info");
  const downloadBtn = document.getElementById("download-csv");
  const resetBtn = document.getElementById("reset");
  const results = document.getElementById("results");

  let currentValues = null;
  let currentEntries = [];
  let currentDesc = {};

  for (const vehicle of Object.keys(window.APDIFF_DEFAULTS)) {
    const opt = document.createElement("option");
    opt.value = vehicle;
    opt.textContent = `${vehicle} (${window.APDIFF_DEFAULTS[vehicle].version})`;
    vehicleSelect.appendChild(opt);
  }

  function parseParamFile(text) {
    const values = {};
    let vehicleHint = null;

    for (const rawLine of text.split(/\r?\n/)) {
      const line = rawLine.trim();
      if (!line) continue;
      if (line.startsWith("#")) {
        for (const [name, canonical] of Object.entries(KNOWN_VEHICLES)) {
          if (line.toLowerCase().includes(name.toLowerCase())) {
            vehicleHint = canonical;
            break;
          }
        }
        continue;
      }

      let parts;
      if (line.includes(",")) {
        parts = line.split(",").map((p) => p.trim());
      } else {
        parts = line.split(/\s+/);
      }
      if (parts.length < 2) continue;

      let [name, value] = parts;
      if (name.includes(":")) {
        const [prefix, short] = name.split(":");
        if (KNOWN_VEHICLES[prefix]) vehicleHint = KNOWN_VEHICLES[prefix];
        name = short;
      }

      const num = Number(value);
      if (Number.isNaN(num)) continue;
      values[name] = num;
    }

    return { values, vehicleHint };
  }

  function formatNumber(value) {
    let text = value.toFixed(6).replace(/0+$/, "").replace(/\.$/, "");
    return text === "" || text === "-" ? "0" : text;
  }

  function diffAgainstDefaults(values, defaults) {
    const entries = [];
    for (const [name, value] of Object.entries(values)) {
      if (!(name in defaults)) continue;
      const def = defaults[name];
      if (Math.abs(value - def) > EPSILON) {
        entries.push({ name, current: value, default: def });
      }
    }
    entries.sort((a, b) => a.name.localeCompare(b.name));
    return entries;
  }

  async function fetchDescriptions(vehicle) {
    const dir = PDEF_DIR[vehicle] || vehicle;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const resp = await fetch(`https://autotest.ardupilot.org/Parameters/${dir}/apm.pdef.json`, {
        signal: controller.signal,
      });
      if (!resp.ok) return {};
      const payload = await resp.json();
      const desc = {};
      for (const group of Object.values(payload)) {
        if (typeof group !== "object" || group === null) continue;
        for (const [name, meta] of Object.entries(group)) {
          if (meta && typeof meta === "object") {
            const d = meta.DisplayName || meta.Description || "";
            if (d) desc[name] = String(d).split(".")[0].trim();
          }
        }
      }
      return desc;
    } catch (e) {
      return {};
    } finally {
      clearTimeout(timeout);
    }
  }

  function renderResults(entries, desc) {
    if (entries.length === 0) {
      results.innerHTML = `<p>No differences from default -- this file matches stock.</p>`;
      downloadBtn.hidden = true;
      return;
    }

    const rows = entries
      .map(
        (e) => `
        <tr>
          <td class="name">${e.name}</td>
          <td class="current">${formatNumber(e.current)}</td>
          <td class="default">${formatNumber(e.default)}</td>
          <td class="desc">${desc[e.name] || ""}</td>
        </tr>`
      )
      .join("");

    results.innerHTML = `
      <table>
        <thead><tr><th>Parameter</th><th>Current</th><th>Default</th><th>Description</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
      <p class="summary">${entries.length} parameter(s) differ from default.</p>
    `;
    downloadBtn.hidden = false;
  }

  function toCSV(entries, desc) {
    const lines = ["Parameter,Current,Default,Description"];
    for (const e of entries) {
      const d = (desc[e.name] || "").replace(/"/g, '""');
      lines.push(`${e.name},${formatNumber(e.current)},${formatNumber(e.default)},"${d}"`);
    }
    return lines.join("\n");
  }

  async function runDiff() {
    if (!currentValues) return;
    const vehicle = vehicleSelect.value;
    const snapshot = window.APDIFF_DEFAULTS[vehicle];
    snapshotInfo.textContent = `Comparing against bundled ${vehicle} ${snapshot.version} defaults`;

    currentEntries = diffAgainstDefaults(currentValues, snapshot.defaults);
    currentDesc = {};
    renderResults(currentEntries, currentDesc);

    currentDesc = await fetchDescriptions(vehicle);
    renderResults(currentEntries, currentDesc);
  }

  function handleFile(file) {
    const reader = new FileReader();
    reader.onload = () => {
      const { values, vehicleHint } = parseParamFile(reader.result);
      if (Object.keys(values).length === 0) {
        results.innerHTML = `<p class="error">Couldn't find any NAME,VALUE parameter lines in that file.</p>`;
        return;
      }
      currentValues = values;
      controls.hidden = false;
      if (vehicleHint && window.APDIFF_DEFAULTS[vehicleHint]) {
        vehicleSelect.value = vehicleHint;
      }
      runDiff();
    };
    reader.onerror = () => {
      results.innerHTML = `<p class="error">Couldn't read that file.</p>`;
    };
    reader.readAsText(file);
  }

  dropZone.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", () => {
    if (fileInput.files[0]) handleFile(fileInput.files[0]);
  });

  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("dragover");
  });
  dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });

  vehicleSelect.addEventListener("change", runDiff);

  downloadBtn.addEventListener("click", () => {
    const blob = new Blob([toCSV(currentEntries, currentDesc)], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "param_diff.csv";
    a.click();
    URL.revokeObjectURL(url);
  });

  resetBtn.addEventListener("click", () => {
    currentValues = null;
    currentEntries = [];
    currentDesc = {};
    fileInput.value = "";
    controls.hidden = true;
    downloadBtn.hidden = true;
    results.innerHTML = "";
  });
})();

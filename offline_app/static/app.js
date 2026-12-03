(function () {
  const $ = (id) => document.getElementById(id);

  const inputData = $("inputData");
  const outputData = $("outputData");
  const inputFormat = $("inputFormat");
  const outputFormat = $("outputFormat");
  const asn1Schema = $("asn1Schema");
  const asn1Object = $("asn1Object");
  const objectFilter = $("objectFilter");
  const tlv = $("tlv");
  const reparse = $("reparse");
  const status = $("status");
  const errorBox = $("errorBox");
  const outLen = $("outLen");
  const sampleSelect = $("sampleSelect");
  const btnSubmit = $("btnSubmit");
  const btnCopy = $("btnCopy");
  const btnDownload = $("btnDownload");

  let objectNames = [];
  let busy = false;

  function setStatus(msg, isErr) {
    status.textContent = msg || "";
    status.className = "status" + (isErr ? " err" : "");
  }

  function setError(msg) {
    if (!msg) {
      errorBox.classList.add("hidden");
      errorBox.textContent = "";
      return;
    }
    errorBox.classList.remove("hidden");
    errorBox.textContent = msg;
  }

  function setBusy(on) {
    busy = on;
    [btnSubmit, $("btnLoadSample"), $("btnLoadSubmit"), $("btnReset"), $("btnSwap")].forEach((btn) => {
      if (btn) btn.disabled = on;
    });
    btnSubmit.classList.toggle("busy", on);
    btnSubmit.textContent = on ? "Converting…" : "Submit";
  }

  function updateOutputActions() {
    const has = Boolean(outputData.value);
    btnCopy.disabled = !has;
    btnDownload.disabled = !has;
  }

  function renderObjects(selected) {
    const q = (objectFilter.value || "").trim().toLowerCase();
    const filtered = q
      ? objectNames.filter((name) => name.toLowerCase().includes(q))
      : objectNames.slice();

    asn1Object.innerHTML = "";
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = objectNames.length
      ? filtered.length
        ? "— Select —"
        : "(no matches)"
      : "— Select schema first —";
    asn1Object.appendChild(placeholder);

    filtered.forEach((name) => {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name;
      asn1Object.appendChild(opt);
    });

    if (selected && filtered.includes(selected)) {
      asn1Object.value = selected;
    }
  }

  async function refreshObjects(preferred) {
    const schema = asn1Schema.value;
    objectNames = [];
    objectFilter.value = "";
    if (!schema) {
      renderObjects();
      return;
    }
    asn1Object.innerHTML = '<option value="">Loading…</option>';
    try {
      const res = await fetch("/api/objects?schema=" + encodeURIComponent(schema));
      const list = await res.json();
      objectNames = Array.isArray(list) ? list : [];
      renderObjects(preferred || "");
    } catch (e) {
      objectNames = [];
      asn1Object.innerHTML = '<option value="">(failed to load objects)</option>';
    }
  }

  async function loadSample(andSubmit) {
    if (busy) return;
    const id = sampleSelect.value;
    if (!id) {
      setStatus("Pick a sample first.", true);
      return;
    }
    setStatus("Loading sample…");
    const res = await fetch("/api/samples/" + encodeURIComponent(id));
    if (!res.ok) {
      setStatus("Failed to load sample.", true);
      return;
    }
    const s = await res.json();
    inputData.value = s.input_data || "";
    if (s.input_format) inputFormat.value = s.input_format;
    if (s.output_format) outputFormat.value = s.output_format;
    if (s.asn1_schema) {
      asn1Schema.value = s.asn1_schema;
      await refreshObjects(s.asn1_object || "");
    } else {
      asn1Schema.value = "";
      await refreshObjects();
    }
    tlv.checked = !!s.tlv_parsing_of_output;
    setStatus("Sample loaded.");
    if (andSubmit) await submit();
  }

  async function submit() {
    if (busy) return;
    if (!(inputData.value || "").trim()) {
      setStatus("Paste input data first.", true);
      return;
    }
    setError("");
    setBusy(true);
    setStatus("Converting…");
    outputData.value = "";
    outLen.textContent = "";
    updateOutputActions();
    const body = {
      input_data: inputData.value,
      input_format: inputFormat.value,
      output_format: outputFormat.value,
      asn1_schema: asn1Schema.value || null,
      asn1_object: asn1Object.value || null,
      tlv_parsing_of_output: tlv.checked,
      re_parse_output: reparse.checked,
    };
    try {
      const res = await fetch("/api/convert", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      outputData.value = data.output || "";
      outLen.textContent = "(len " + outputData.value.length + ")";
      updateOutputActions();
      if (data.error) {
        setError(data.error);
        setStatus("Completed with errors.", true);
      } else {
        setStatus("Done.");
      }
    } catch (e) {
      setError(String(e));
      setStatus("Request failed.", true);
    } finally {
      setBusy(false);
    }
  }

  function resetForm() {
    if (busy) return;
    inputData.value = "";
    outputData.value = "";
    outLen.textContent = "";
    tlv.checked = false;
    reparse.checked = false;
    sampleSelect.value = "";
    objectFilter.value = "";
    setError("");
    setStatus("");
    updateOutputActions();
  }

  function swapFormats() {
    if (busy) return;
    const a = inputFormat.value;
    inputFormat.value = outputFormat.value;
    outputFormat.value = a;
    if (outputData.value) {
      inputData.value = outputData.value;
      outputData.value = "";
      outLen.textContent = "";
      updateOutputActions();
    }
  }

  async function copyOutput() {
    const text = outputData.value;
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      setStatus("Copied to clipboard.");
    } catch (e) {
      outputData.focus();
      outputData.select();
      setStatus("Select output and copy manually (Ctrl/⌘+C).", true);
    }
  }

  function downloadOutput() {
    const text = outputData.value;
    if (!text) return;
    const ext = (outputFormat.value || "txt").replace(/[^a-z0-9_]+/gi, "_");
    const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "asn1play_output." + ext;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    setStatus("Download started.");
  }

  asn1Schema.addEventListener("change", () => refreshObjects());
  objectFilter.addEventListener("input", () => renderObjects(asn1Object.value));
  btnSubmit.addEventListener("click", submit);
  $("btnReset").addEventListener("click", resetForm);
  $("btnSwap").addEventListener("click", swapFormats);
  $("btnLoadSample").addEventListener("click", () => loadSample(false));
  $("btnLoadSubmit").addEventListener("click", () => loadSample(true));
  btnCopy.addEventListener("click", copyOutput);
  btnDownload.addEventListener("click", downloadOutput);

  document.addEventListener("keydown", (ev) => {
    if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") {
      ev.preventDefault();
      submit();
    }
  });

  // Prefill object list when a default schema is selected in the template.
  if (asn1Schema.value) {
    refreshObjects();
  }
  updateOutputActions();
})();

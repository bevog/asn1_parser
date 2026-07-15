(function () {
  const $ = (id) => document.getElementById(id);

  const inputData = $("inputData");
  const outputData = $("outputData");
  const inputFormat = $("inputFormat");
  const outputFormat = $("outputFormat");
  const asn1Schema = $("asn1Schema");
  const asn1Object = $("asn1Object");
  const tlv = $("tlv");
  const reparse = $("reparse");
  const status = $("status");
  const errorBox = $("errorBox");
  const outLen = $("outLen");
  const sampleSelect = $("sampleSelect");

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

  async function refreshObjects() {
    const schema = asn1Schema.value;
    asn1Object.innerHTML = "";
    if (!schema) {
      asn1Object.innerHTML = '<option value="">— Select schema first —</option>';
      return;
    }
    asn1Object.innerHTML = '<option value="">Loading…</option>';
    try {
      const res = await fetch("/api/objects?schema=" + encodeURIComponent(schema));
      const list = await res.json();
      asn1Object.innerHTML = '<option value="">— Select —</option>';
      (list || []).forEach((name) => {
        const opt = document.createElement("option");
        opt.value = name;
        opt.textContent = name;
        asn1Object.appendChild(opt);
      });
    } catch (e) {
      asn1Object.innerHTML = '<option value="">(failed to load objects)</option>';
    }
  }

  async function loadSample(andSubmit) {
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
      await refreshObjects();
      if (s.asn1_object) asn1Object.value = s.asn1_object;
    } else {
      asn1Schema.value = "";
      await refreshObjects();
    }
    tlv.checked = !!s.tlv_parsing_of_output;
    setStatus("Sample loaded.");
    if (andSubmit) await submit();
  }

  async function submit() {
    setError("");
    setStatus("Converting…");
    outputData.value = "";
    outLen.textContent = "";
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
      outLen.textContent = "(len " + (outputData.value.length) + ")";
      if (data.error) {
        setError(data.error);
        setStatus("Completed with errors.", true);
      } else {
        setStatus("Done.");
      }
    } catch (e) {
      setError(String(e));
      setStatus("Request failed.", true);
    }
  }

  function resetForm() {
    inputData.value = "";
    outputData.value = "";
    outLen.textContent = "";
    tlv.checked = false;
    reparse.checked = false;
    sampleSelect.value = "";
    setError("");
    setStatus("");
  }

  function swapFormats() {
    const a = inputFormat.value;
    inputFormat.value = outputFormat.value;
    outputFormat.value = a;
    if (outputData.value) {
      inputData.value = outputData.value;
      outputData.value = "";
    }
  }

  asn1Schema.addEventListener("change", refreshObjects);
  $("btnSubmit").addEventListener("click", submit);
  $("btnReset").addEventListener("click", resetForm);
  $("btnSwap").addEventListener("click", swapFormats);
  $("btnLoadSample").addEventListener("click", () => loadSample(false));
  $("btnLoadSubmit").addEventListener("click", () => loadSample(true));
})();

/**
 * Bone Edge Analysis - Frontend Application Logic
 */

(function () {
    "use strict";

    // DOM Elements
    const uploadArea = document.getElementById("upload-area");
    const imageInput = document.getElementById("image-input");
    const previewImage = document.getElementById("preview-image");
    const algorithmSelect = document.getElementById("algorithm-select");
    const parametersContainer = document.getElementById("parameters-container");
    const processBtn = document.getElementById("process-btn");
    const statusText = document.getElementById("status-text");
    const resultsSection = document.getElementById("results-section");
    const originalDisplay = document.getElementById("original-display");
    const resultImage = document.getElementById("result-image");
    const measurementsTable = document.getElementById("measurements-table").querySelector("tbody");
    const metadataText = document.getElementById("metadata-text");
    const downloadBtn = document.getElementById("download-btn");
    const errorContainer = document.getElementById("error-container");
    const errorText = document.getElementById("error-text");

    // State
    let currentFile = null;
    let algorithms = [];
    let currentResultBase64 = null;

    // Initialize
    fetchAlgorithms();
    setupEventListeners();

    function setupEventListeners() {
        uploadArea.addEventListener("click", () => imageInput.click());
        uploadArea.addEventListener("dragover", (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = "#0d6efd";
        });
        uploadArea.addEventListener("dragleave", () => {
            uploadArea.style.borderColor = "";
        });
        uploadArea.addEventListener("drop", (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = "";
            if (e.dataTransfer.files.length > 0) {
                handleFile(e.dataTransfer.files[0]);
            }
        });
        imageInput.addEventListener("change", () => {
            if (imageInput.files.length > 0) {
                handleFile(imageInput.files[0]);
            }
        });
        algorithmSelect.addEventListener("change", renderParameters);
        processBtn.addEventListener("click", runAnalysis);
        downloadBtn.addEventListener("click", downloadResult);
    }

    function handleFile(file) {
        // Validate type
        const validTypes = ["image/png", "image/jpeg"];
        if (!validTypes.includes(file.type)) {
            showError("Please upload a PNG or JPEG image.");
            return;
        }

        // Validate size (10 MB)
        if (file.size > 10 * 1024 * 1024) {
            showError("Image must be smaller than 10 MB.");
            return;
        }

        currentFile = file;
        hideError();

        // Show preview
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            previewImage.classList.remove("hidden");
            uploadArea.classList.add("has-image");
            uploadArea.querySelector(".upload-text").textContent = file.name;
        };
        reader.readAsDataURL(file);

        // Enable algorithm selection
        algorithmSelect.disabled = false;
        if (algorithms.length > 0 && algorithmSelect.value) {
            processBtn.disabled = false;
        }
    }

    async function fetchAlgorithms() {
        try {
            const response = await fetch("/api/algorithms");
            algorithms = await response.json();
            populateAlgorithmSelect();
        } catch (e) {
            showError("Failed to load algorithms. Please refresh the page.");
        }
    }

    function populateAlgorithmSelect() {
        algorithmSelect.innerHTML = '<option value="">Select an algorithm...</option>';

        // Group by category
        const categories = {};
        for (const algo of algorithms) {
            if (!categories[algo.category]) {
                categories[algo.category] = [];
            }
            categories[algo.category].push(algo);
        }

        for (const [category, algos] of Object.entries(categories).sort()) {
            const group = document.createElement("optgroup");
            group.label = formatCategory(category);
            for (const algo of algos) {
                const option = document.createElement("option");
                option.value = algo.identifier;
                option.textContent = algo.display_name;
                option.title = algo.description;
                group.appendChild(option);
            }
            algorithmSelect.appendChild(group);
        }
    }

    function renderParameters() {
        const algoId = algorithmSelect.value;
        const algo = algorithms.find((a) => a.identifier === algoId);

        parametersContainer.innerHTML = "";

        if (!algo || algo.parameters.length === 0) {
            parametersContainer.classList.add("hidden");
            processBtn.disabled = !currentFile || !algoId;
            return;
        }

        parametersContainer.classList.remove("hidden");

        for (const param of algo.parameters) {
            const group = document.createElement("div");
            group.className = "param-group";

            const label = document.createElement("label");
            label.textContent = formatParamName(param.name);
            label.setAttribute("for", `param-${param.name}`);
            group.appendChild(label);

            let input;

            if (param.param_type === "choice" && param.choices) {
                input = document.createElement("select");
                for (const choice of param.choices) {
                    const opt = document.createElement("option");
                    opt.value = choice;
                    opt.textContent = choice;
                    if (choice === param.default) opt.selected = true;
                    input.appendChild(opt);
                }
            } else if (param.param_type === "bool") {
                input = document.createElement("input");
                input.type = "checkbox";
                input.checked = param.default;
            } else if (param.param_type === "int" || param.param_type === "float") {
                input = document.createElement("input");
                input.type = "range";
                input.min = param.min_value ?? 0;
                input.max = param.max_value ?? 100;
                // Step before value: a range input snaps its value to the current step
                // (default 1), which turned float defaults like 0.015 into 0.
                input.step = param.param_type === "float" ? "0.001" : "1";
                input.value = param.default;

                const valueDisplay = document.createElement("span");
                valueDisplay.className = "param-value";
                // Show what will be sent, not the schema default.
                valueDisplay.textContent = input.value;
                input.addEventListener("input", () => {
                    valueDisplay.textContent = input.value;
                });
                group.appendChild(valueDisplay);
            } else {
                input = document.createElement("input");
                input.type = "text";
                input.value = param.default;
            }

            input.id = `param-${param.name}`;
            input.dataset.paramName = param.name;
            input.dataset.paramType = param.param_type;
            group.appendChild(input);

            if (param.description) {
                const desc = document.createElement("span");
                desc.className = "param-description";
                desc.textContent = param.description;
                group.appendChild(desc);
            }

            parametersContainer.appendChild(group);
        }

        processBtn.disabled = !currentFile;
    }

    async function runAnalysis() {
        if (!currentFile || !algorithmSelect.value) return;

        hideError();
        resultsSection.classList.add("hidden");
        processBtn.disabled = true;
        statusText.textContent = "Processing...";
        statusText.className = "status processing";

        const formData = new FormData();
        formData.append("image", currentFile);
        formData.append("algorithm", algorithmSelect.value);
        formData.append("parameters", JSON.stringify(getParameters()));

        try {
            const response = await fetch("/api/process", {
                method: "POST",
                body: formData,
            });

            const data = await response.json();

            if (!response.ok) {
                showError(data.error || "Processing failed.");
                return;
            }

            displayResults(data);
        } catch (e) {
            showError("Network error. Please try again.");
        } finally {
            processBtn.disabled = false;
            statusText.textContent = "";
            statusText.className = "status";
        }
    }

    function getParameters() {
        const params = {};
        const inputs = parametersContainer.querySelectorAll("[data-param-name]");

        for (const input of inputs) {
            const name = input.dataset.paramName;
            const type = input.dataset.paramType;

            if (type === "bool") {
                params[name] = input.checked;
            } else {
                params[name] = input.value;
            }
        }

        return params;
    }

    function displayResults(data) {
        currentResultBase64 = data.image_base64;

        // Show original
        originalDisplay.src = URL.createObjectURL(currentFile);

        // Show processed
        resultImage.src = `data:image/png;base64,${data.image_base64}`;

        // Measurements table
        measurementsTable.innerHTML = "";
        for (const [key, value] of Object.entries(data.measurements || {})) {
            const row = document.createElement("tr");
            row.innerHTML = `<td>${formatParamName(key)}</td><td>${typeof value === "number" ? value.toFixed(2) : value}</td>`;
            measurementsTable.appendChild(row);
        }

        // Metadata
        const meta = data.metadata || {};
        const metaParts = [];
        if (meta.algorithm) metaParts.push(`Algorithm: ${meta.algorithm}`);
        if (meta.duration_ms) metaParts.push(`Duration: ${meta.duration_ms}ms`);
        metadataText.textContent = metaParts.join(" | ");

        resultsSection.classList.remove("hidden");
    }

    function downloadResult() {
        if (!currentResultBase64) return;
        const link = document.createElement("a");
        link.href = `data:image/png;base64,${currentResultBase64}`;
        link.download = `result_${algorithmSelect.value}.png`;
        link.click();
    }

    function showError(message) {
        errorText.textContent = message;
        errorContainer.classList.remove("hidden");
    }

    function hideError() {
        errorContainer.classList.add("hidden");
    }

    function formatCategory(cat) {
        return cat.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
    }

    function formatParamName(name) {
        return name.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
    }
})();

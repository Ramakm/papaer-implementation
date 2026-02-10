document.addEventListener("DOMContentLoaded", () => {
    const apiKeyInput = document.getElementById("api-key-input");
    const toggleKeyBtn = document.getElementById("toggle-key");
    const dropZone = document.getElementById("drop-zone");
    const fileInput = document.getElementById("file-input");
    const fileInfo = document.getElementById("file-info");
    const fileName = document.getElementById("file-name");
    const removeFileBtn = document.getElementById("remove-file");
    const generateBtn = document.getElementById("generate-btn");
    const progressSection = document.getElementById("progress-section");
    const progressBar = document.getElementById("progress-bar");
    const progressMessage = document.getElementById("progress-message");
    const downloadSection = document.getElementById("download-section");
    const downloadBtn = document.getElementById("download-btn");
    const resetBtn = document.getElementById("reset-btn");
    const errorSection = document.getElementById("error-section");
    const errorMessage = document.getElementById("error-message");
    const retryBtn = document.getElementById("retry-btn");
    const generateSection = document.getElementById("generate-section");
    const uploadSection = document.getElementById("upload-section");
    const apiKeySection = document.getElementById("api-key-section");

    let selectedFile = null;

    // Toggle API key visibility
    toggleKeyBtn.addEventListener("click", () => {
        const isPassword = apiKeyInput.type === "password";
        apiKeyInput.type = isPassword ? "text" : "password";
        toggleKeyBtn.textContent = isPassword ? "Hide" : "Show";
    });

    // Update generate button state
    function updateGenerateBtn() {
        generateBtn.disabled = !(apiKeyInput.value.trim() && selectedFile);
    }

    apiKeyInput.addEventListener("input", updateGenerateBtn);

    // Drag and drop
    dropZone.addEventListener("click", () => fileInput.click());

    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("drag-over");
    });

    dropZone.addEventListener("dragleave", () => {
        dropZone.classList.remove("drag-over");
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("drag-over");
        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].type === "application/pdf") {
            selectFile(files[0]);
        }
    });

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            selectFile(fileInput.files[0]);
        }
    });

    function selectFile(file) {
        selectedFile = file;
        fileName.textContent = file.name;
        fileInfo.classList.remove("hidden");
        dropZone.style.display = "none";
        updateGenerateBtn();
    }

    removeFileBtn.addEventListener("click", () => {
        selectedFile = null;
        fileInput.value = "";
        fileInfo.classList.add("hidden");
        dropZone.style.display = "";
        updateGenerateBtn();
    });

    // Generate notebook
    generateBtn.addEventListener("click", async () => {
        if (!selectedFile || !apiKeyInput.value.trim()) return;

        const formData = new FormData();
        formData.append("file", selectedFile);
        formData.append("api_key", apiKeyInput.value.trim());

        // Hide input sections, show progress
        generateSection.classList.add("hidden");
        uploadSection.classList.add("hidden");
        apiKeySection.classList.add("hidden");
        errorSection.classList.add("hidden");
        downloadSection.classList.add("hidden");
        progressSection.classList.remove("hidden");
        progressBar.style.width = "0%";
        progressMessage.textContent = "Uploading PDF...";

        try {
            const uploadRes = await fetch("/api/upload", {
                method: "POST",
                body: formData,
            });

            if (!uploadRes.ok) {
                const err = await uploadRes.json();
                throw new Error(err.detail || "Upload failed");
            }

            const { task_id } = await uploadRes.json();

            // Start SSE
            const evtSource = new EventSource(`/api/generate/${task_id}`);

            evtSource.addEventListener("progress", (e) => {
                const data = JSON.parse(e.data);
                progressBar.style.width = data.progress + "%";
                progressMessage.textContent = data.message;
            });

            evtSource.addEventListener("complete", (e) => {
                evtSource.close();
                const data = JSON.parse(e.data);
                progressSection.classList.add("hidden");
                downloadSection.classList.remove("hidden");
                downloadBtn.href = `/api/download/${data.task_id}`;
            });

            evtSource.addEventListener("error", (e) => {
                evtSource.close();
                if (e.data) {
                    const data = JSON.parse(e.data);
                    showError(data.message);
                } else {
                    showError("Connection lost. Please try again.");
                }
            });

        } catch (err) {
            showError(err.message);
        }
    });

    function showError(msg) {
        progressSection.classList.add("hidden");
        downloadSection.classList.add("hidden");
        errorSection.classList.remove("hidden");
        errorMessage.textContent = msg;
    }

    function resetUI() {
        selectedFile = null;
        fileInput.value = "";
        apiKeyInput.value = "";
        fileInfo.classList.add("hidden");
        dropZone.style.display = "";
        progressBar.style.width = "0%";
        progressMessage.textContent = "Starting...";
        generateBtn.disabled = true;

        progressSection.classList.add("hidden");
        downloadSection.classList.add("hidden");
        errorSection.classList.add("hidden");
        apiKeySection.classList.remove("hidden");
        uploadSection.classList.remove("hidden");
        generateSection.classList.remove("hidden");
    }

    resetBtn.addEventListener("click", resetUI);
    retryBtn.addEventListener("click", resetUI);
});

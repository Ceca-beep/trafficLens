// Upload form: refuse a file that is too large before sending it, and prevent double clicks.
const form = document.getElementById("upload");
if (form) {
  const updateStart = () => {
    form.elements.recording_start.required = form.elements.count_type.value === "line";
  };
  form.addEventListener("change", updateStart);
  updateStart();

  form.addEventListener("submit", (event) => {
    const error = document.getElementById("upload-error");
    error.hidden = true;
    if (form.elements.video.files[0].size > Number(form.dataset.maxBytes)) {
      event.preventDefault();
      error.textContent = form.dataset.tooLarge;
      error.hidden = false;
      return;
    }
    const button = form.querySelector("button");
    button.disabled = true;
    button.textContent = "Uploading…";
  });
  // The browser's Back button can restore the page with the button still disabled.
  window.addEventListener("pageshow", (event) => { if (event.persisted) location.reload(); });
}

// Job page: reload when the status changes.
const job = document.querySelector("[data-status-url]");
if (job) {
  setInterval(async () => {
    try {
      const response = await fetch(job.dataset.statusUrl);
      if (response.ok && (await response.json()).status !== job.dataset.status) location.reload();
    } catch {
      // The platform may be restarting. Try again next time.
    }
  }, 2000);
}

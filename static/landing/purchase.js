document.querySelectorAll(".quantity").forEach((form) => {
  const input = form.elements.quantity;
  const save = form.querySelector(".save");
  save.hidden = input.validity.valid;
  input.addEventListener("input", () => {
    save.hidden = false;
  });
  form.querySelectorAll("[data-step]").forEach((button) => {
    button.hidden = false;
    button.addEventListener("click", () => {
      if (button.dataset.step === "1") input.stepUp();
      else input.stepDown();
      form.requestSubmit();
    });
  });
});

const copy = document.querySelector(".transfer .copy");
if (copy) {
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    const digits = document.querySelector(".digits");
    const result = document.getElementById("copy-result");
    try {
      await navigator.clipboard.writeText(digits.textContent.trim());
      result.textContent = "شماره کپی شد.";
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(digits);
      result.textContent = "شماره رو دستی کپی کن.";
    }
  });
}

const file = document.querySelector(".upload input");
if (file) {
  file.addEventListener("change", () => {
    document.getElementById("filename").textContent =
      file.files[0]?.name || "انتخاب تصویر رسید";
  });
}

for (const form of document.querySelectorAll(".photo-editor")) {
  const input = form.elements.photo;
  const image = form.querySelector("img");
  const placeholder = form.querySelector(".photo-preview span");
  const original = image.getAttribute("src");
  let preview;
  input.addEventListener("change", () => {
    if (preview) URL.revokeObjectURL(preview);
    const file = input.files[0];
    const oversized = file && file.size > 5 * 1024 * 1024;
    input.setCustomValidity(oversized ? "حجم تصویر نباید بیشتر از ۵ مگابایت باشد." : "");
    if (oversized) input.reportValidity();
    preview = file && !oversized && ["image/jpeg", "image/png", "image/webp"].includes(file.type)
      ? URL.createObjectURL(file) : null;
    if (preview || original) image.src = preview || original;
    image.hidden = !(preview || original);
    placeholder.hidden = !image.hidden;
  });
}

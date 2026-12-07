const gallery = document.querySelector("[data-gallery]");
if (gallery) {
  const rows = gallery.querySelector("[data-gallery-rows]");
  const template = gallery.querySelector("[data-gallery-template]");
  const add = gallery.querySelector("[data-add-image]");
  const total = gallery.querySelector('[name$="-TOTAL_FORMS"]');
  const maximum = gallery.querySelector('[name$="-MAX_NUM_FORMS"]');

  add.hidden = false;
  add.disabled = Number(total.value) >= Number(maximum.value);
  for (const button of rows.querySelectorAll("[data-discard-image]")) {
    button.hidden = false;
  }
  add.addEventListener("click", () => {
    const index = Number(total.value);
    const fragment = template.content.cloneNode(true);
    for (const element of fragment.querySelectorAll("[name], [id], [for], [aria-describedby]")) {
      for (const attribute of ["name", "id", "for", "aria-describedby"]) {
        const value = element.getAttribute(attribute);
        if (value) element.setAttribute(attribute, value.replaceAll("__prefix__", index));
      }
    }
    const input = fragment.querySelector('input[type="file"]');
    fragment.querySelector("[data-discard-image]").hidden = false;
    rows.append(fragment);
    total.value = index + 1;
    add.disabled = Number(total.value) >= Number(maximum.value);
    input.focus();
  });
  rows.addEventListener("click", (event) => {
    const button = event.target.closest("[data-discard-image]");
    if (!button) return;
    const row = button.closest("[data-gallery-row]");
    row.querySelector('[name$="-DELETE"]').value = "on";
    row.querySelector('input[type="file"]').value = "";
    row.hidden = true;
    add.focus();
  });
  for (const input of rows.querySelectorAll('input[type="hidden"][name$="-DELETE"]')) {
    if (input.value === "True" || input.value === "on") {
      input.closest("[data-gallery-row]").hidden = true;
    }
  }
}

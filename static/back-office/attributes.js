(() => {
  const editor = document.querySelector("[data-attributes]");
  const parents = editor.querySelector("#category-parents");
  if (parents) {
    const mapping = JSON.parse(parents.textContent);
    const category = document.getElementById("id_category");
    function refresh() {
      const current = [category.value, mapping[category.value]];
      for (const group of editor.querySelectorAll("[data-owner]")) {
        group.hidden = group.disabled = !current.includes(group.dataset.owner);
      }
    }
    category.addEventListener("change", refresh);
    window.addEventListener("pageshow", refresh);
    refresh();
  }

  const rows = editor.querySelector("[data-rows]");
  const add = editor.querySelector("[data-add]");
  if (!rows.firstElementChild) return;
  for (const button of rows.querySelectorAll("[data-remove]")) button.hidden = false;
  const blank = rows.firstElementChild.cloneNode(true);
  for (const input of blank.querySelectorAll("input")) input.defaultValue = input.value = "";
  add.hidden = false;
  add.addEventListener("click", () => {
    const row = blank.cloneNode(true);
    rows.append(row);
    row.querySelector("[name=attribute_label]").focus();
  });
  rows.addEventListener("click", (event) => {
    if (!event.target.matches("[data-remove]")) return;
    event.target.closest(".attribute-row").remove();
    if (!rows.children.length) rows.append(blank.cloneNode(true));
    add.focus();
  });
})();

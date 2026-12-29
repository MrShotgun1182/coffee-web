(() => {
  const box = document.querySelector(".comparison-editor");
  const find = selector => box.querySelector(selector);
  const category = document.querySelector("#id_category");
  const action = find("select");
  const target = find("[name=target_id]");
  const search = find("[type=search]");
  const items = find("[data-items]");
  const message = find("[data-result]");
  const selected = find("[data-selection]");
  const warning = find("[data-warning]");
  const more = find("[data-more]");
  let selectedCategory = "";
  let page = 0;
  let request;
  function warn() {
    const leaf = action.value === "keep" ? warning.dataset.category : selectedCategory;
    warning.hidden = !leaf || !category.value || category.value === leaf;
  }
  function resetResults() {
    request?.abort();
    items.replaceChildren();
    more.hidden = true;
    message.textContent = "";
    page = 0;
  }
  async function load(next = 1) {
    if (next === 1) resetResults();
    const q = search.value.trim();
    if (!q) {
      message.textContent = "نام یا کد کالا را وارد کنید.";
      return;
    }
    request?.abort();
    request = new AbortController();
    const {signal} = request;
    const params = new URLSearchParams({q, category: category.value, source: box.dataset.source, page: next});
    message.textContent = "در حال جست‌وجو…";
    try {
      const response = await fetch(box.dataset.lookup + "?" + params, {signal});
      if (!response.ok) throw new Error();
      const data = await response.json();
      if (signal.aborted) return;
      page = next;
      message.textContent = data.items.length ? "محصول پیشنهادی را انتخاب کنید." : "نتیجه‌ای یافت نشد.";
      const start = items.children.length;
      for (const item of data.items) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "product-button secondary";
        button.textContent = item.label;
        button.onclick = () => {
          target.value = item.id;
          selectedCategory = item.category;
          selected.textContent = "انتخاب جدید · " + item.label;
          warn();
          resetResults();
          search.focus();
        };
        items.append(button);
      }
      more.hidden = !data.more;
      if (next > 1) items.children[start]?.focus();
    } catch {
      if (!signal.aborted) message.textContent = "جست‌وجو انجام نشد. دوباره تلاش کنید.";
    }
  }
  function change() {
    resetResults();
    target.value = selectedCategory = selected.textContent = "";
    find("[data-picker]").hidden = action.value !== "set";
    warn();
  }
  find("[data-fallback]").hidden = true;
  find("[name=target_sku]").disabled = true;
  action.onchange = () => {
    change();
    if (action.value === "set") search.focus();
  };
  search.oninput = resetResults;
  search.onkeydown = event => {
    if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      load();
    }
  };
  find("[data-search]").onclick = () => load();
  more.onclick = () => load(page + 1);
  category.addEventListener("change", () => {
    warn();
    if (action.value === "set" && search.value.trim()) load();
  });
  change();
})();

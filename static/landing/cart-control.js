(() => {
  const count = document.querySelector("[data-cart-count]");

  const number = new Intl.NumberFormat("fa-IR");
  if (count) count.textContent = number.format(count.textContent);
  const notice = document.querySelector(".cart-notice");
  function render(form, quantity) {
    const decrease = form.querySelector("[data-decrease]");
    const remove = quantity <= Number(form.dataset.minimum);
    if (form.dataset.limit) {
      const next = quantity ? Math.floor(quantity) + 1 : Number(form.dataset.minimum);
      const limited = Math.round(next * 1000) > Number(form.dataset.limit);
      form.classList.toggle("limited", limited);
      form.classList.toggle("empty", !quantity);
      form.querySelector("button").disabled = limited;
    }
    form.querySelector("[data-quantity]").textContent = quantity ? number.format(quantity) : "";
    decrease.hidden = !quantity;
    decrease.querySelector("svg").toggleAttribute("hidden", !remove);
    decrease.querySelector("span").hidden = remove;
    decrease.setAttribute("aria-label", (remove ? "حذف " : "کاهش تعداد ") + form.dataset.product);
  }
  function initialize(root) {
    for (const form of root.querySelectorAll(".quick-add")) {
      render(form, Number(form.dataset.initial));
    }
  }
  initialize(document);
  document.addEventListener("cards-loaded", event => initialize(event.target));
  let timer;
  document.addEventListener("submit", async (event) => {
    const form = event.target;
    if (!form.matches(".quick-add")) return;
    event.preventDefault();
    if (document.querySelector(".quick-add[aria-busy=true]")) return;
    const body = new FormData(form);
    if (event.submitter?.hasAttribute("data-decrease")) body.set("change", "decrease");
    form.setAttribute("aria-busy", "true");
    const buttons = document.querySelectorAll(".quick-add button");
    buttons.forEach((button) => (button.disabled = true));
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body,
        headers: { Accept: "application/json" },
      });
      if (response.redirected) {
        location.assign(response.url);
        return;
      }
      const data = await response.json();
      if (!response.ok) {
        notice.textContent = data.error || "تغییر سبد انجام نشد";
      } else {
        if (count) count.textContent = number.format(data.count);
        const quantity = Number(data.quantity);
        render(form, quantity);
        form.dispatchEvent(new CustomEvent("cart-updated", { bubbles: true, detail: { quantity } }));
        notice.textContent = quantity
          ? form.dataset.product + " در سبد خرید: " + number.format(quantity)
          : form.dataset.product + " از سبد خرید حذف شد";
      }
    } catch {
      notice.textContent = "ارتباط برقرار نشد. سبد خرید را بررسی کنید.";
    } finally {
      buttons.forEach((button) => (button.disabled = button.matches(".limited button:first-of-type")));
      form.removeAttribute("aria-busy");
      if (event.submitter) {
        (event.submitter.hidden || event.submitter.disabled ? form.querySelector("button:enabled") : event.submitter)?.focus({preventScroll: true});
      }
      clearTimeout(timer);
      timer = setTimeout(() => (notice.textContent = ""), 3500);
    }
  });
})();

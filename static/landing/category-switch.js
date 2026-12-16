(() => {
  const panel = document.querySelector(".category-switch");
  const picker = panel.querySelector(".picker");
  picker.hidden = false;
  picker.onclick = () => document.querySelector(".root-picker").showModal();
  const header = document.querySelector(".storefront-header");
  new ResizeObserver(() => {
    panel.style.top = header.offsetHeight + "px";
  }).observe(header);
  for (const link of panel.querySelectorAll("[aria-current]")) {
    const row = link.parentElement;
    row.scrollBy(
      link.getBoundingClientRect().left -
        row.getBoundingClientRect().left +
        (link.offsetWidth - row.clientWidth) / 2,
      0,
    );
  }

  const count = document.querySelector("[data-cart-count]");
  if (!count) return;
  const number = new Intl.NumberFormat("fa-IR");
  count.textContent = number.format(count.textContent);
  const notice = document.querySelector(".cart-notice");
  let timer;
  document.addEventListener("submit", async (event) => {
    const form = event.target;
    if (!form.matches(".quick-add")) return;
    event.preventDefault();
    const buttons = document.querySelectorAll(".quick-add button");
    buttons.forEach((button) => (button.disabled = true));
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" },
      });
      if (response.redirected) {
        location.assign(response.url);
        return;
      }
      const data = await response.json();
      if (!response.ok) {
        notice.textContent = data.error || "افزودن به سبد انجام نشد";
      } else {
        count.textContent = number.format(data.count);
        form.querySelector("[data-quantity]").textContent =
          "در سبد " + number.format(data.quantity);
        notice.textContent = "به سبد خرید اضافه شد";
      }
    } catch {
      notice.textContent = "ارتباط برقرار نشد. سبد خرید را بررسی کنید.";
    } finally {
      buttons.forEach((button) => (button.disabled = false));
      clearTimeout(timer);
      timer = setTimeout(() => (notice.textContent = ""), 3500);
    }
  });
})();

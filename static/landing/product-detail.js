const form = document.querySelector(".ordering form");
const primaryPhoto = document.querySelector("[data-primary-photo]");
if (primaryPhoto) {
  const thumbnails = [...document.querySelectorAll("[data-gallery-image]")];
  for (const thumbnail of thumbnails) {
    thumbnail.addEventListener("click", () => {
      primaryPhoto.src = thumbnail.dataset.galleryImage;
      primaryPhoto.alt = thumbnail.dataset.galleryAlt;
      for (const item of thumbnails) item.setAttribute("aria-pressed", String(item === thumbnail));
    });
  }
}
if (form) {
  const input = form.elements.quantity;
  const plus = form.querySelector("[data-plus]");
  const minus = form.querySelector("[data-minus]");
  const display = form.querySelector("[data-display]");
  const total = form.querySelector("[data-total]");
  const digits = new Intl.NumberFormat("fa-IR");
  const minimum = BigInt(input.min);
  const price = BigInt(form.dataset.price);
  let quantity = minimum;

  function update() {
    input.value = String(quantity);
    display.textContent = digits.format(quantity);
    const limit = BigInt(form.dataset.limit || 0);
    const eligible = quantity * 1000n < limit ? quantity * 1000n : limit;
    const gross = (eligible * price + 500n) / 1000n;
    const saving = (gross * BigInt(form.dataset.rate || 0) + 5000n) / 10000n;
    total.textContent = digits.format(quantity * price - saving);
    minus.disabled = quantity <= minimum;
    plus.disabled = quantity >= 999999999999999n;
  }
  plus.addEventListener("click", () => { quantity++; update(); });
  minus.addEventListener("click", () => { quantity--; update(); });
  input.type = "hidden";
  for (const element of [plus, minus, display, form.querySelector(".subtotal")]) element.hidden = false;
  update();
}

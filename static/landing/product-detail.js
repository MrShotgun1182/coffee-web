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
  // Quantities have three decimal places in the catalog.
  function thousandths(value) {
    const [whole, fraction = ""] = value.split(".");
    return BigInt(whole + fraction.padEnd(3, "0"));
  }
  const minimum = thousandths(input.min);
  const step = thousandths(input.step);
  const price = BigInt(form.dataset.price);
  let quantity = minimum;

  function update() {
    const fraction = String(quantity % 1000n).padStart(3, "0").replace(/0+$/, "");
    const whole = quantity / 1000n;
    input.value = String(whole) + (fraction ? "." + fraction : "");
    display.textContent = digits.format(whole) + (fraction ? "٫" + fraction.replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]) : "");
    total.textContent = digits.format((quantity * price + 500n) / 1000n);
    minus.disabled = quantity <= minimum;
    plus.disabled = quantity + step > 999999999999999999n;
  }
  plus.addEventListener("click", () => { quantity += step; update(); });
  minus.addEventListener("click", () => { quantity -= step; update(); });
  input.type = "hidden";
  for (const element of [plus, minus, display, form.querySelector(".subtotal")]) element.hidden = false;
  update();
}

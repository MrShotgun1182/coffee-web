(() => {
  function play(node, frames, duration = 360) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    node.getAnimations().filter(a => a.id === "tap").forEach(a => a.cancel());
    node.animate(frames, {id: "tap", duration, easing: "cubic-bezier(.2,.7,.25,1)"});
  }

  document.addEventListener("cart-updated", event => {
    const form = event.target;
    const previous = Number(form.dataset.initial);
    const current = event.detail.quantity;
    form.dataset.initial = current;
    if (!current) {
      play(form.querySelector("button"), {transform: ["rotate(0)", "rotate(-90deg)"]});
      return;
    }
    const offset = current > previous ? 10 : -10;
    play(form.querySelector("[data-quantity]"), {
      opacity: [0, 1, 1],
      transform: [`translateY(${offset}px) scale(.8)`, "scale(1.16)", "none"],
    });
    const minimum = Number(form.dataset.minimum);
    if (!previous || current === minimum || previous === minimum) {
      play(form.querySelector("[data-decrease]"), {
        opacity: [0, 1], transform: ["translateX(15px) rotate(25deg) scale(.6)", "none"],
      });
    }
  });

  document.addEventListener("click", event => {
    const button = event.target.closest(".catalog-card button");
    if (button) play(button, {scale: [".86", "1.07", "1"]}, 280);
  });

  function burst(button) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const rect = button.getBoundingClientRect();
    for (let i = 0; i < 8; i++) {
      const angle = i * Math.PI / 4;
      const dot = document.createElement("i");
      dot.style.cssText = "position:fixed;pointer-events:none;z-index:8;width:5px;height:5px;border-radius:50%;background:#c54360";
      dot.style.top = rect.y + rect.height / 2 - 2 + "px";
      dot.style.left = rect.x + rect.width / 2 - 2 + "px";
      document.body.append(dot);
      dot.animate({
        transform: ["scale(.5)", `translate(${29 * Math.cos(angle)}px,${29 * Math.sin(angle)}px) scale(.1)`],
        opacity: [1, 0],
      }, {duration: 480, easing: "ease-out"}).onfinish = () => dot.remove();
    }
  }

  document.addEventListener("submit", async event => {
    const form = event.target;
    if (!form.matches(".catalog-card .favorite-form")) return;
    event.preventDefault();
    const button = form.querySelector("button");
    if (button.disabled) return;
    button.disabled = true;
    try {
      const response = await fetch(form.action, {
        method: "POST", body: new FormData(form), headers: {Accept: "application/json"}
      });
      if (response.redirected) return location.assign(response.url);
      if (!response.ok) throw new Error();
      const {saved, action} = await response.json();
      form.action = action;
      button.setAttribute("aria-pressed", saved);
      button.setAttribute("aria-label", (saved ? "حذف از" : "افزودن به") + " علاقه‌مندی‌ها، " + form.parentNode.dataset.name);
      play(button.querySelector("svg"), {transform: ["scale(.65)", "scale(1.38)", "scale(.93)", "scale(1)"]}, 490);
      if (saved) burst(button);
      if (!saved && form.closest(".favorite-gallery")) {
        form.dataset.removed = "true";
        setTimeout(() => location.reload(), 350);
        return;
      }
      if (saved) play(button, {boxShadow: ["0 0 0 0 #cf334d88", "0 0 0 9px #cf334d00"]}, 560);
    } catch {
      const notice = document.querySelector(".cart-notice");
      notice.textContent = "تغییر علاقه‌مندی‌ها انجام نشد. دوباره تلاش کنید.";
      setTimeout(() => notice.textContent = "", 3500);
    } finally {
      button.disabled = form.dataset.removed === "true";
    }
  });
})();

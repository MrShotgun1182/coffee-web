(() => {
  function play(node, frames, duration = 360) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    node.getAnimations().filter(a => a.id === "tap").forEach(a => a.cancel());
    node.animate(frames, {id: "tap", duration, easing: "cubic-bezier(.2,.7,.25,1)"});
  }

  for (const bar of document.querySelectorAll(".home-offer .quick-add")) {
    let previous = Number(bar.dataset.initial);
    bar.addEventListener("cart-updated", () => {
      const current = bar.querySelector("[data-quantity]").textContent;
      if (!previous || !current) {
        play(bar.querySelector("button"), {
          clipPath: ["inset(0 0 0 85% round 10px)", "inset(0 round 10px)"]
        }, 420);
      }
      previous = current;
      if (current) {
        play(bar.querySelector(".offer-amount"), {opacity: [0, 1], transform: ["translateY(9px)", "translateY(0)"]});
        play(bar.querySelector("[data-decrease]"), {transform: ["scale(.64)", "scale(1.12)", "scale(1)"]});
        if (bar.classList.contains("limited")) play(bar.querySelector("small"), {opacity: [0, 0, 1]}, 540);
      }
      play(bar, {boxShadow: ["0 0 0 0 #af745c88", "0 0 0 6px #af745c00"]}, 480);
    });
  }

  for (const form of document.querySelectorAll(".home-offer .favorite-form")) {
    form.addEventListener("submit", async event => {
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
        if (saved) play(button, {boxShadow: ["0 0 0 0 #cf334d88", "0 0 0 9px #cf334d00"]}, 560);
      } catch {
        const notice = document.querySelector(".cart-notice");
        notice.textContent = "تغییر علاقه‌مندی‌ها انجام نشد. دوباره تلاش کنید.";
        setTimeout(() => notice.textContent = "", 3500);
      } finally {
        button.disabled = false;
      }
    });
  }
})();

(() => {
  const gallery = document.querySelector(".hero-gallery");
  const slides = gallery.querySelectorAll(".hero-slide");
  if (slides.length < 2) return;

  const controls = gallery.querySelector(".hero-controls");
  const toggle = controls.querySelector("[data-toggle]");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let playing = !motion.matches;
  let index = 0;
  let timer;

  function schedule() {
    clearTimeout(timer);
    if (playing && !document.hidden && !slides[index].matches(":focus")) {
      timer = setTimeout(() => move(1), 5000);
    }
  }

  function move(direction) {
    const current = slides[index];
    index = (index + direction + slides.length) % slides.length;
    const next = slides[index];
    current.hidden = true;
    next.hidden = false;
    if (!motion.matches) {
      next.animate(
        [{ transform: `translateX(${-direction * 12}%)`, opacity: 0.45 },
         { transform: "translateX(0)", opacity: 1 }],
        { duration: 450, easing: "ease-out" },
      );
    }
    schedule();
  }

  function setPlaying(value) {
    playing = value;
    toggle.setAttribute("aria-label", playing ? "توقف پخش خودکار" : "شروع پخش خودکار");
    toggle.querySelector("path").setAttribute("d", playing ? "M8 5v14M16 5v14" : "M6 4v16l13-8Z");
    schedule();
  }

  controls.hidden = false;
  controls.querySelector("[data-prev]").onclick = () => move(-1);
  controls.querySelector("[data-next]").onclick = () => move(1);
  toggle.onclick = () => setPlaying(!playing);
  gallery.addEventListener("focusin", schedule);
  gallery.addEventListener("focusout", schedule);
  document.addEventListener("visibilitychange", schedule);
  motion.addEventListener("change", () => setPlaying(false));
  setPlaying(playing);
})();

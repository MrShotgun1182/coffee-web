(() => {
  const gallery = document.querySelector(".hero-gallery");
  const slides = [...gallery.querySelectorAll(".hero-slide")];
  const count = slides.length;
  if (count < 2) return;

  const playback = gallery.querySelector(".hero-playback");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const ring = document.createElement("div");
  const progress = document.createElement("div");
  ring.className = "hero-ring";
  progress.className = "hero-progress";
  progress.setAttribute("aria-hidden", "true");
  for (const slide of slides) {
    slide.hidden = false;
    slide.draggable = false;
    progress.append(document.createElement("i"));
  }
  // Repeat small collections to keep the cylinder deep enough for a gentle turn.
  while (slides.length < 6) {
    slides.push(...slides.slice(0, count).map(slide => slide.cloneNode(true)));
  }
  ring.append(...slides);
  gallery.append(ring, progress);
  playback.hidden = false;

  const step = 360 / slides.length;
  let radius, active, timer, frame, drag;
  let position = 0;
  let playing = !motion.matches;
  let swiped = false;

  function paint() {
    ring.style.transform = `translateZ(${-radius}px) rotateY(${-position * step}deg)`;
    const index = (Math.round(position) % slides.length + slides.length) % slides.length;
    if (active === index) return;
    active = index;
    slides.forEach((slide, i) => { slide.inert = i !== index; });
    [...progress.children].forEach((bar, i) => bar.classList.toggle("active", i === index % count));
  }

  function resize() {
    const width = gallery.clientWidth;
    radius = width / (2 * Math.tan(Math.PI / slides.length));
    gallery.style.perspective = `${width * 2.7}px`;
    slides.forEach((slide, i) => {
      slide.style.transform = `rotateY(${i * step}deg) translateZ(${radius}px)`;
    });
    paint();
  }

  function schedule() {
    clearTimeout(timer);
    if (playing && !document.hidden && !drag && !frame && !ring.contains(document.activeElement)) {
      timer = setTimeout(() => travel(Math.round(position) + 1, 1450), 2500);
    }
  }

  function travel(target, duration) {
    cancelAnimationFrame(frame);
    clearTimeout(timer);
    const start = performance.now();
    const from = position;
    function tick(now) {
      const t = motion.matches ? 1 : Math.max(0, Math.min(1, (now - start) / duration));
      position = from + (target - from) * (1 - Math.cos(Math.PI * t)) / 2;
      paint();
      if (t < 1) frame = requestAnimationFrame(tick);
      else {
        frame = null;
        schedule();
      }
    }
    frame = requestAnimationFrame(tick);
  }

  function setPlaying(value) {
    playing = value;
    playback.setAttribute("aria-label", playing ? "توقف پخش خودکار" : "شروع پخش خودکار");
    schedule();
  }

  playback.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    frame = null;
    swiped = false;
    drag = { id: event.pointerId, x: event.clientX, start: position };
    playback.setPointerCapture(event.pointerId);
  });
  playback.addEventListener("pointermove", event => {
    if (event.pointerId !== drag?.id) return;
    const dx = drag.x - event.clientX;
    if (Math.abs(dx) > 5) swiped = true;
    if (!swiped || motion.matches) return;
    position = drag.start + dx / gallery.clientWidth;
    paint();
  });
  playback.addEventListener("lostpointercapture", event => {
    if (event.pointerId !== drag?.id) return;
    const delta = (drag.x - event.clientX) / gallery.clientWidth;
    const target = Math.round(drag.start) + (swiped && Math.abs(delta) > .12 ? Math.sign(delta) : 0);
    drag = null;
    travel(target, 550);
  });
  playback.addEventListener("click", event => {
    if (!swiped || event.detail === 0) setPlaying(!playing);
  });
  gallery.addEventListener("keydown", event => {
    if (drag || !["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault();
    playback.focus({ preventScroll: true });
    travel(Math.round(position) + (event.key === "ArrowLeft" ? 1 : -1), 750);
  });
  gallery.addEventListener("focusin", schedule);
  gallery.addEventListener("focusout", () => queueMicrotask(schedule));
  document.addEventListener("visibilitychange", schedule);
  motion.addEventListener("change", () => setPlaying(false));
  new ResizeObserver(resize).observe(gallery);
  resize();
  setPlaying(playing);
})();

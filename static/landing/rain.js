(() => {
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  if (motion.matches) return;

  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  canvas.setAttribute("aria-hidden", "true");
  canvas.className = "landing-rain";
  document.body.append(canvas);

  let drops, frame, width, height;
  function resize() {
    width = innerWidth;
    height = innerHeight;
    const scale = Math.min(devicePixelRatio, 1.5);
    canvas.width = width * scale;
    canvas.height = height * scale;
    ctx.scale(scale, scale);
    ctx.lineCap = "round";
    drops = Array.from({ length: Math.min(450, Math.round(width * 0.26)) }, () => {
      const depth = Math.random() ** 2;
      return {
        x: Math.random() * (width + 70),
        y: Math.random() * (height + 70),
        speed: 480 + 730 * depth,
        thickness: 0.65 + 1.05 * depth,
        opacity: 0.19 + 0.43 * depth,
      };
    });
  }

  function finish() {
    cancelAnimationFrame(frame);
    canvas.remove();
    window.removeEventListener("resize", resize);
    window.removeEventListener("pagehide", finish);
    motion.removeEventListener("change", finish);
  }

  function draw(now) {
    const t = Math.max(0, now - start) / 1000;
    if (t >= 8) return finish();
    const fade = Math.min(1, t / 1.1, (8 - t) / 1.8);
    canvas.style.opacity = Math.sin(fade * Math.PI / 2) ** 2;
    ctx.clearRect(0, 0, width, height);
    for (const drop of drops) {
      const distance = t * drop.speed;
      const span = width + 70;
      const x = ((drop.x - distance * 0.16) % span + span) % span - 35;
      const y = (drop.y + distance) % (height + 70) - 35;
      const length = drop.speed * 0.023;
      ctx.globalAlpha = drop.opacity;
      ctx.beginPath();
      ctx.moveTo(x + length * 0.16, y - length);
      ctx.lineTo(x, y);
      ctx.strokeStyle = "rgba(16, 39, 58, .38)";
      ctx.lineWidth = drop.thickness + 0.8;
      ctx.stroke();
      ctx.strokeStyle = "#e3f6ff";
      ctx.lineWidth = drop.thickness;
      ctx.stroke();
    }
    frame = requestAnimationFrame(draw);
  }

  resize();
  window.addEventListener("resize", resize);
  window.addEventListener("pagehide", finish);
  motion.addEventListener("change", finish);
  const start = performance.now();
  frame = requestAnimationFrame(draw);
})();

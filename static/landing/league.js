const countdown = document.querySelector(".league time[data-end]");
if (countdown) {
  const end = Date.parse(countdown.dataset.end);
  const number = new Intl.NumberFormat("fa-IR");
  function tick() {
    const minutes = Math.ceil((end - Date.now()) / 60000);
    if (minutes <= 0) {
      countdown.textContent = "فصل به پایان رسید";
      return;
    }
    const days = number.format(Math.floor(minutes / 1440));
    const hours = number.format(Math.floor(minutes / 60) % 24);
    countdown.textContent =
      days +
      " روز و " +
      hours +
      " ساعت و " +
      number.format(minutes % 60) +
      " دقیقه تا پایان فصل";
    setTimeout(tick, Math.min(60000, end - Date.now()));
  }
  tick();
}

const invite = document.getElementById("invite-link");
if (invite) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "club-action";
  button.textContent = "کپی لینک دعوت";
  invite.replaceWith(button);
  button.addEventListener("click", async () => {
    const status = document.getElementById("invite-status");
    try {
      await navigator.clipboard.writeText(invite.href);
      status.textContent = "لینک کپی شد.";
    } catch {
      const field = document.getElementById("manual-link");
      field.value = invite.href;
      field.hidden = false;
      field.select();
      status.textContent = "لینک رو دستی کپی کن.";
    }
  });
}

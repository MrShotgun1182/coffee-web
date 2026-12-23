(() => {
  const hint = document.querySelector(".guest-hint");
  if (!hint) return;
  const key = "storefront.loginHintSeen";
  try {
    if (localStorage.getItem(key)) return;
    localStorage.setItem(key, "1");
  } catch {
    // Skip the one-time message if this browser cannot remember it.
    return;
  }
  hint.hidden = false;
  const dismiss = () => { hint.hidden = true; };
  window.setTimeout(dismiss, 6000);
  window.addEventListener("pagehide", dismiss, { once: true });
})();

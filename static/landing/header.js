(() => {
  const header = document.querySelector(".storefront-header");
  const sync = () => header.classList.toggle("floating", window.scrollY > 0);
  sync();
  window.addEventListener("scroll", sync, { passive: true });
  window.addEventListener("pageshow", sync);
})();

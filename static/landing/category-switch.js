(() => {
  const panel = document.querySelector(".category-switch");
  const picker = panel.querySelector(".picker");
  picker.hidden = false;
  picker.onclick = () => document.querySelector(".root-picker").showModal();
  const header = document.querySelector(".storefront-header");
  new ResizeObserver(() => {
    panel.style.top = header.offsetHeight + "px";
  }).observe(header);
  for (const link of panel.querySelectorAll("[aria-current]")) {
    const row = link.parentElement;
    row.scrollBy(
      link.getBoundingClientRect().left -
        row.getBoundingClientRect().left +
        (link.offsetWidth - row.clientWidth) / 2,
      0,
    );
  }
})();

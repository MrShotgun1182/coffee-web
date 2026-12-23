const toggle = document.querySelector('[name="use_rewards"]');
if (toggle) {
  const update = () => {
    const key = toggle.checked ? "discounted" : "regular";
    document.querySelector("#discount").hidden = !toggle.checked;
    for (const value of document.querySelectorAll("[data-regular]")) {
      value.textContent = value.dataset[key];
    }
  };
  toggle.closest("label").hidden = false;
  toggle.addEventListener("change", update);
  window.addEventListener("pageshow", update);
  update();
}

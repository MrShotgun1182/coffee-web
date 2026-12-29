const explorer = document.querySelector(".explorer");
const world = explorer.querySelector(".world");

if (world) {
  const panel = explorer.querySelector("article");
  const coffees = explorer.querySelector(".origin-coffees");
  const controls = explorer.querySelector(".zoom");
  const links = [...explorer.querySelectorAll("[data-country]")];
  let scale = 1;
  let pending;

  function zoom(value) {
    scale = Math.max(1, Math.min(3, value));
    const marker = world.querySelector(".pin[aria-current]");
    const style = getComputedStyle(marker);
    world.style.transformOrigin = style.getPropertyValue("--x") + " " + style.getPropertyValue("--y");
    world.style.transform = "scale(" + scale + ")";
  }

  controls.hidden = false;
  controls.querySelectorAll("button").forEach((button, index) => {
    button.addEventListener("click", () => zoom(index === 1 ? 1 : scale + (index - 1) * .5));
  });

  async function select(url, push) {
    pending?.abort();
    pending = new AbortController();
    const {signal} = pending;
    try {
      const response = await fetch(url, {signal});
      if (!response.ok) throw new Error("Profile unavailable");
      const doc = new DOMParser().parseFromString(await response.text(), "text/html");
      if (signal.aborted) return;
      const next = doc.querySelector(".explorer article");
      const codes = root => [...root.querySelectorAll(".explorer nav a")].map(a => a.dataset.country).join();
      const nextCoffees = doc.querySelector(".origin-coffees");
      if (!next || !nextCoffees || codes(doc) !== codes(document)) {
        location.assign(url);
        return;
      }
      if (push && location.href !== url) history.pushState(null, "", url);
      for (const link of links) {
        if (link.dataset.country === next.dataset.code) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      }
      panel.dataset.code = next.dataset.code;
      panel.replaceChildren(...next.childNodes);
      coffees.replaceChildren(...nextCoffees.childNodes);
      coffees.dispatchEvent(new Event("cards-loaded", { bubbles: true }));
      zoom(world.clientWidth < 480 ? 1 : 1.25);
    } catch (error) {
      if (!signal.aborted) location.assign(url);
    }
  }

  for (const link of links) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      event.preventDefault();
      select(new URL(link.getAttribute("href"), location.href).href, true);
    });
  }
  window.addEventListener("popstate", () => select(location.href, false));
}

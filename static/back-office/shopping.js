document.querySelector("#print").addEventListener("click", () => window.print());
document.querySelector("#filters").addEventListener("change", event => event.currentTarget.requestSubmit());
document.querySelectorAll(".mark").forEach(form => {
  form.addEventListener("submit", () => {
    sessionStorage.setItem("shopping-scroll", String(window.scrollY));
    form.querySelector("button").disabled = true;
  });
});
const scrollPosition = sessionStorage.getItem("shopping-scroll");
if (scrollPosition !== null) {
  sessionStorage.removeItem("shopping-scroll");
  if (!document.querySelector('[role="alert"]')) window.scrollTo(0, Number(scrollPosition));
}

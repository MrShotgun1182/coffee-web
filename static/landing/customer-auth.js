const passwordToggle = document.querySelector(".account-auth-toggle");
const passwordInput = document.getElementById(passwordToggle.getAttribute("aria-controls"));

passwordToggle.hidden = false;
passwordToggle.addEventListener("click", () => {
  const showPassword = passwordInput.type === "password";
  passwordInput.type = showPassword ? "text" : "password";
  passwordToggle.setAttribute("aria-pressed", String(showPassword));
});

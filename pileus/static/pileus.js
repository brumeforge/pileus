// "Show password" buttons, hidden until this script can make them work.
for (const button of document.querySelectorAll("button[data-shows]")) {
  const input = document.getElementById(button.dataset.shows);
  const show = (shown) => {
    input.type = shown ? "text" : "password";
    button.setAttribute("aria-pressed", shown);
  };
  button.hidden = false;
  button.addEventListener("click", () => show(input.type === "password"));
  // Password managers look for a password field when the form is sent.
  input.form.addEventListener("submit", () => show(false));
}

// After a refusal, typing replaces what was refused.
document.querySelector("input[autofocus][aria-invalid=true]")?.select();

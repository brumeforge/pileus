// To copy or download the recovery codes, hidden until this script can make it work.
for (const actions of document.querySelectorAll("[data-codes]")) {
  const lines = [...document.getElementById(actions.dataset.codes).children];
  const text = lines.map((line) => line.textContent).join("\n") + "\n";
  const link = actions.querySelector("a");
  const button = actions.querySelector("button");
  const said = actions.querySelector("[role=status]");
  link.href = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
  button.addEventListener("click", async () => {
    await navigator.clipboard.writeText(text);
    button.textContent = button.dataset.done;
    said.textContent = said.dataset.said;
  });
  actions.hidden = false;
}

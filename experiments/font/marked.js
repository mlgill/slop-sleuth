// Keep only the two choices in this preview's JavaScript context.
(() => {
  const choices = new Map();
  document.addEventListener("change", ({ target }) => {
    if (target.matches("#sleuth-review input[type=radio]")) {
      choices.set(target.name, target.value);
    }
  });
  Marked.hooks.register("update", () => {
    for (const radio of document.querySelectorAll("#sleuth-review input[type=radio]")) {
      if (choices.get(radio.name) === radio.value) radio.checked = true;
    }
  });
})();

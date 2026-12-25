// Marked keeps this context when it replaces the preview after a save.
(() => {
  const choices = new Map();
  const groups = new Map();
  function restoreGroups() {
    for (const section of document.querySelectorAll("#sleuth-review details[data-group]")) {
      const key = section.dataset.group;
      if (groups.has(key)) section.open = groups.get(key);
    }
  }
  document.addEventListener("change", ({ target }) => {
    if (target.matches("#sleuth-review input[type=radio]")) {
      choices.set(target.name, target.value);
      restoreGroups();
    }
  });
  document.addEventListener("click", ({ target }) => {
    const summary = target.closest("#sleuth-review summary");
    if (!summary) return;
    const section = summary.parentElement;
    groups.set(section.dataset.group, !section.open);
  });
  Marked.hooks.register("update", () => {
    for (const radio of document.querySelectorAll("#sleuth-review input[type=radio]")) {
      if (choices.get(radio.name) === radio.value) radio.checked = true;
    }
    restoreGroups();
  });
})();

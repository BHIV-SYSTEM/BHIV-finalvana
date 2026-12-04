/**
 * VANA i18n: Accessible Language Switcher Component
 * Adapted from Gov-Ops (src/components/common/LanguageSwitcher.tsx).
 */
(function (root, factory) {
  const api = factory(root);
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaLanguageSwitcher = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function (root) {
  "use strict";

  function mount(containerOrSelector, options) {
    if (typeof document === "undefined") return null;
    const container =
      typeof containerOrSelector === "string"
        ? document.querySelector(containerOrSelector)
        : containerOrSelector;
    if (!container) return null;

    const i18n = (options && options.i18n) || (root && root.VanaI18n);
    const langsMod = (options && options.languages) || (root && root.VanaLanguages);
    if (!i18n || !langsMod) return null;

    const langs = langsMod.selectableLanguages();
    const wrapper = document.createElement("div");
    wrapper.className = "vana-lang-switcher" + (options && options.className ? " " + options.className : "");

    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "vana-lang-btn";
    trigger.setAttribute("aria-haspopup", "listbox");
    trigger.setAttribute("aria-expanded", "false");

    const globeSvg =
      '<svg class="vana-lang-globe" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">' +
      '<circle cx="12" cy="12" r="10"></circle>' +
      '<line x1="2" y1="12" x2="22" y2="12"></line>' +
      '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>' +
      "</svg>";
    const labelSpan = document.createElement("span");
    labelSpan.className = "vana-lang-current";
    const caretSvg =
      '<svg class="vana-lang-caret" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">' +
      '<polyline points="6 9 12 15 18 9"></polyline>' +
      "</svg>";

    trigger.innerHTML = globeSvg;
    trigger.appendChild(labelSpan);
    trigger.insertAdjacentHTML("beforeend", caretSvg);

    const listbox = document.createElement("div");
    listbox.className = "vana-lang-menu";
    listbox.setAttribute("role", "listbox");
    listbox.hidden = true;

    const optionButtons = [];

    function syncState() {
      const activeCode = i18n.getLanguage();
      const activeMeta = langsMod.languageByCode(activeCode);
      labelSpan.textContent = activeMeta.name;
      labelSpan.setAttribute("lang", activeMeta.code);
      const selectLabel = i18n.t("common.selectLanguage", null, "Select language");
      trigger.setAttribute("aria-label", selectLabel + ": " + activeMeta.name);
      trigger.setAttribute("title", selectLabel + " (" + activeMeta.name + ")");
      listbox.setAttribute("aria-label", selectLabel);

      for (let i = 0; i < optionButtons.length; i++) {
        const btn = optionButtons[i];
        const isSel = btn.getAttribute("data-lang") === activeCode;
        btn.setAttribute("aria-selected", isSel ? "true" : "false");
        btn.classList.toggle("active", isSel);
      }
    }

    function openMenu() {
      listbox.hidden = false;
      trigger.setAttribute("aria-expanded", "true");
      wrapper.classList.add("open");
    }

    function closeMenu(returnFocus) {
      if (listbox.hidden) return;
      listbox.hidden = true;
      trigger.setAttribute("aria-expanded", "false");
      wrapper.classList.remove("open");
      if (returnFocus) {
        trigger.focus();
      }
    }

    for (let i = 0; i < langs.length; i++) {
      const item = langs[i];
      const optBtn = document.createElement("button");
      optBtn.type = "button";
      optBtn.className = "vana-lang-option";
      optBtn.setAttribute("role", "option");
      optBtn.setAttribute("lang", item.code);
      optBtn.setAttribute("data-lang", item.code);
      optBtn.setAttribute("aria-selected", "false");

      const nameEl = document.createElement("span");
      nameEl.className = "vana-lang-opt-name";
      nameEl.textContent = item.name;

      const codeEl = document.createElement("span");
      codeEl.className = "vana-lang-opt-code";
      codeEl.textContent = item.code.toUpperCase();

      optBtn.appendChild(nameEl);
      optBtn.appendChild(codeEl);

      optBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        i18n.setLanguage(item.code);
        closeMenu(true);
      });

      listbox.appendChild(optBtn);
      optionButtons.push(optBtn);
    }

    trigger.addEventListener("click", function (e) {
      e.stopPropagation();
      if (listbox.hidden) {
        openMenu();
      } else {
        closeMenu(false);
      }
    });

    wrapper.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        if (!listbox.hidden) {
          e.preventDefault();
          e.stopPropagation();
          closeMenu(true);
        }
      } else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (listbox.hidden) {
          e.preventDefault();
          openMenu();
          if (optionButtons[0]) optionButtons[0].focus();
          return;
        }
        const currentIndex = optionButtons.indexOf(document.activeElement);
        const delta = e.key === "ArrowDown" ? 1 : -1;
        const nextIndex =
          currentIndex === -1
            ? 0
            : (currentIndex + delta + optionButtons.length) % optionButtons.length;
        e.preventDefault();
        optionButtons[nextIndex].focus();
      }
    });

    function onDocClick(e) {
      if (!wrapper.contains(e.target)) {
        closeMenu(false);
      }
    }
    document.addEventListener("click", onDocClick);

    const unsubscribe = i18n.onChange(function () {
      syncState();
    });

    syncState();
    wrapper.appendChild(trigger);
    wrapper.appendChild(listbox);
    container.innerHTML = "";
    container.appendChild(wrapper);

    return {
      update: syncState,
      destroy: function () {
        document.removeEventListener("click", onDocClick);
        unsubscribe();
        if (wrapper.parentNode === container) {
          container.removeChild(wrapper);
        }
      }
    };
  }

  return { mount };
});

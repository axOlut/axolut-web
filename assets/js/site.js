// axOlut : thème clair/sombre mémorisé, menu mobile, questions fréquentes, apparitions au défilement, formulaire de projet.
(() => {
  const root = document.documentElement;
  const lang = root.lang === "en" ? "en" : "fr";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const T = {
    fr: { light: "☼ Clair", dark: "◐ Sombre", toLight: "Passer au thème clair", toDark: "Passer au thème sombre" },
    en: { light: "☼ Light", dark: "◐ Dark", toLight: "Switch to light theme", toDark: "Switch to dark theme" },
  }[lang];

  // Thème : celui de l'appareil par défaut ; le choix fait avec le bouton est retenu d'une page à l'autre
  const themeBtn = $("#themeBtn");
  const meta = $('meta[name="theme-color"]');
  const paint = () => {
    const dark = root.dataset.theme !== "light";
    if (themeBtn) {
      themeBtn.textContent = dark ? T.light : T.dark;
      themeBtn.setAttribute("aria-label", dark ? T.toLight : T.toDark);
    }
    if (meta) meta.content = dark ? "#101722" : "#f4f7fc";
  };
  themeBtn && themeBtn.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
    try { localStorage.setItem("axolut-theme", root.dataset.theme); } catch (e) { /* stockage indisponible */ }
    paint();
  });
  paint();

  // Tant que le visiteur n'a rien choisi, le site suit le thème de son appareil, même s'il change en cours de visite
  const mq = matchMedia("(prefers-color-scheme: light)");
  const follow = () => {
    let saved = null;
    try { saved = localStorage.getItem("axolut-theme"); } catch (e) { /* stockage indisponible */ }
    if (saved !== "light" && saved !== "dark") { root.dataset.theme = mq.matches ? "light" : "dark"; paint(); }
  };
  mq.addEventListener ? mq.addEventListener("change", follow) : mq.addListener(follow);

  // Menu mobile
  const header = $("header");
  const menuBtn = $("#menuBtn");
  const setMenu = (open) => {
    header.classList.toggle("nav-open", open);
    menuBtn && menuBtn.setAttribute("aria-expanded", String(open));
  };
  menuBtn && menuBtn.addEventListener("click", () => setMenu(!header.classList.contains("nav-open")));
  $$(".nav a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
  addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });

  // Questions fréquentes
  $$(".faq-q").forEach((btn) => btn.addEventListener("click", () => {
    const open = btn.parentElement.classList.toggle("open");
    btn.setAttribute("aria-expanded", String(open));
  }));

  // Apparition douce des blocs au défilement
  const items = $$(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("visible"); io.unobserve(e.target); }
    }), { threshold: 0.12 });
    items.forEach((el) => io.observe(el));
  } else {
    items.forEach((el) => el.classList.add("visible"));
  }

  // Formulaire : prépare un e-mail prérempli dans l'application de messagerie du visiteur
  const form = $("#leadForm");
  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const f = new FormData(form);
      const to = form.dataset.mail;
      const fr = lang === "fr";
      const subject = fr ? "Nouveau projet — axOlut" : "New project — axOlut";
      const body = fr
        ? `Bonjour axOlut,\n\nNom : ${f.get("name")}\nType de projet : ${f.get("type")}\nÉchéance : ${f.get("when")}\n\nMon idée :\n${f.get("idea")}\n\nMerci.`
        : `Hello axOlut,\n\nName: ${f.get("name")}\nProject type: ${f.get("type")}\nTimeline: ${f.get("when")}\n\nMy idea:\n${f.get("idea")}\n\nThank you.`;
      location.href = `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    });
  }
})();

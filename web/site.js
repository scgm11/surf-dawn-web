// Every page of surfdawn.app (tools/site_gen.py writes them): the language, the links that carry it, the menu, the films,
// the numbers and the bits that rise into view. Each page brings window.PAGE = { root, title, desc, words }: its
// title and description in English and Portuguese and the English and Portuguese of the words it uses (data-t: the
// text, data-h: the inner HTML, data-t-label: the aria-label, data-t-alt: the alt); the Spanish is the page itself.
// Whole blocks per language are [data-l] (the CSS shows the one of <html lang>).
(() => {
  const D = document, H = D.documentElement, P = window.PAGE || {};
  const desc = D.querySelector('meta[name="description"]');
  const T = { en: Object.assign({}, P.words && P.words.en), pt: Object.assign({}, P.words && P.words.pt), es: {} };
  T.en._title = P.title && P.title.en; T.pt._title = P.title && P.title.pt;
  T.en._desc = P.desc && P.desc.en; T.pt._desc = P.desc && P.desc.pt;
  const ES = T.es;
  D.querySelectorAll("[data-t]").forEach(e => { if (!(e.dataset.t in ES)) ES[e.dataset.t] = e.textContent; });
  D.querySelectorAll("[data-h]").forEach(e => { ES[e.dataset.h] = e.innerHTML; });
  D.querySelectorAll("[data-t-label]").forEach(e => { ES[e.dataset.tLabel] = e.getAttribute("aria-label"); });
  D.querySelectorAll("[data-t-alt]").forEach(e => { ES[e.dataset.tAlt] = e.alt; });
  Object.assign(ES, { _title: D.title, _desc: desc.content });
  const PDF = { es: "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual.pdf",
                en: "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-en.pdf",
                pt: "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-pt.pdf" };
  // the pictures' alt in each language (web/<name>[-es|-en|-pt].webp)
  const ALTS = P.alts || {};

  // a link inside the site carries the language: garmin.html?lang=en#x
  const withLang = (href, l) => {
    const i = href.indexOf("#"), base = i < 0 ? href : href.slice(0, i), hash = i < 0 ? "" : href.slice(i);
    const clean = base.replace(/([?&])lang=[a-z]+&?/, "$1").replace(/[?&]$/, "");
    return clean + (clean.includes("?") ? "&" : "?") + "lang=" + l + hash;
  };
  const inLinks = [...D.querySelectorAll("a[data-in]")];
  inLinks.forEach(a => { a.dataset.in = a.getAttribute("href"); });
  // Support, Privacy and the testers' page take the language after the #
  const hashLinks = [...D.querySelectorAll("a[data-lh]")];
  hashLinks.forEach(a => { a.dataset.lh = a.getAttribute("href").replace(/#.*/, ""); });

  function setAlts(l) {
    const i = { es: 0, en: 1, pt: 2 }[l] || 0;
    D.querySelectorAll("img").forEach(e => {
      const m = (e.getAttribute("src") || "").match(/web\/([a-z0-9-]+?)(?:-(?:es|en|pt))?\.webp/);
      if (m && ALTS[m[1]] && !e.dataset.tAlt) e.alt = ALTS[m[1]][i];
    });
  }
  const nums = [...D.querySelectorAll("[data-n]")];
  let counted = 1;
  const drawNums = () => nums.forEach(e => { e.textContent = Math.round(e.dataset.n * counted).toLocaleString(H.lang === "en" ? "en-US" : "de-DE"); });

  function setLang(l) {
    if (!T[l]) l = "es";
    const d = T[l];
    H.lang = l;
    D.title = d._title || ES._title;
    desc.content = d._desc || ES._desc;
    D.querySelectorAll("[data-t]").forEach(e => { const s = d[e.dataset.t] || ES[e.dataset.t]; if (s) e.textContent = s; });
    D.querySelectorAll("[data-h]").forEach(e => { const s = d[e.dataset.h] || ES[e.dataset.h]; if (s) e.innerHTML = s; });
    D.querySelectorAll("[data-t-label]").forEach(e => { const s = d[e.dataset.tLabel] || ES[e.dataset.tLabel]; if (s) e.setAttribute("aria-label", s); });
    D.querySelectorAll("[data-t-alt]").forEach(e => { const s = d[e.dataset.tAlt] || ES[e.dataset.tAlt]; if (s) e.alt = s; });
    D.querySelectorAll("[data-img]").forEach(e => { e.src = e.dataset.img.replace("{l}", l); });
    inLinks.forEach(a => { a.setAttribute("href", withLang(a.dataset.in, l)); });
    hashLinks.forEach(a => { a.setAttribute("href", a.dataset.lh + "#" + l); });
    D.querySelectorAll(".pdf-link").forEach(a => { a.href = PDF[l]; });
    D.querySelectorAll(".langs button").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === l));
    setAlts(l);
    drawNums();
    try { localStorage.setItem("lang", l); } catch (e) {}
    D.dispatchEvent(new CustomEvent("sd-lang", { detail: l }));
  }
  D.querySelectorAll(".langs button").forEach(b => b.addEventListener("click", () => {
    setLang(b.dataset.lang);
    const keep = /^#(es|en|pt)(?![a-z])/.test(location.hash) ? "" : location.hash;
    try { history.replaceState(null, "", withLang(location.pathname + location.search, b.dataset.lang) + keep); } catch (e) {}
  }));
  // the language: ?lang=, an old #es / #en / #pt, the one picked before, or the browser's
  let lang = new URLSearchParams(location.search).get("lang");
  if (!T[lang]) { const h = location.hash.match(/^#(es|en|pt)(?![a-z])/); lang = h && h[1]; }
  if (!T[lang]) { try { lang = localStorage.getItem("lang"); } catch (e) { lang = null; } }
  if (!T[lang]) {
    const n = (navigator.languages && navigator.languages[0] || navigator.language || "es").slice(0, 2).toLowerCase();
    lang = n === "pt" ? "pt" : n === "es" ? "es" : "en";
  }
  setLang(lang);

  // the menu on a phone: it closes on a pick, outside it or with Escape
  const menu = D.querySelector("details.menu");
  if (menu) {
    menu.addEventListener("click", e => { if (e.target.closest(".panel a")) menu.open = false; });
    D.addEventListener("click", e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
    D.addEventListener("keydown", e => { if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); } });
  }

  // over a page's top photo (the home page, Fotógrafos) the bar is see-through and turns solid once it scrolls
  const bar = D.getElementById("bar");
  if (!D.body.classList.contains("page")) {
    const solid = () => bar.classList.toggle("solid", window.scrollY > 40);
    addEventListener("scroll", solid, { passive: true }); solid();
  }

  // the numbers count up and the blocks rise as they come into view (not with reduced motion)
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window);
  if (!still) {
    const hours = D.querySelector(".hours");
    if (hours) { hours.querySelectorAll(".cells i").forEach((c, i) => c.style.setProperty("--i", i)); hours.classList.add("wait"); }
    const stats = D.querySelector(".stats");
    if (stats) { counted = 0; drawNums(); }
    const count = () => { const t0 = performance.now(); const tick = t => { const k = Math.min(1, (t - t0) / 1400); counted = 1 - Math.pow(1 - k, 3); drawNums(); if (k < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick); };
    const rise = D.querySelectorAll("main > section > .eyebrow, main > section > h2, main > section > .lead, main > section > .actions, .stats, .step, .hours, .light > div:last-child, .ask h3, .ask > p, .asks article, .feature, .mini, .drill, .safe, .tiles.four .tile, .node, .flow, .faq details, .store, .memoria .card, .tip, .photoband p, .band .copy, .moments li, .clips7 li");
    rise.forEach(e => e.classList.add("rv"));
    const io = new IntersectionObserver(seen => {
      let i = 0;
      seen.forEach(s => {
        if (!s.isIntersecting) return;
        const e = s.target, d = Math.min(i++, 5) * 80;
        io.unobserve(e);
        e.style.setProperty("--d", d + "ms");
        e.classList.add("in");
        setTimeout(() => { e.classList.remove("rv", "in"); e.style.removeProperty("--d"); }, d + 800);
        if (e === hours) setTimeout(() => hours.classList.remove("wait"), d + 250);
        if (e === stats) setTimeout(count, d + 150);
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: .06 });
    rise.forEach(e => io.observe(e));
  }

  // the home page's clips (video[data-clip], one per moment, in the page's language): nothing downloads until a card is
  // on screen, then it plays muted and in a loop over its poster, and pauses when it leaves; with reduced motion or
  // Save-Data they never load, and the poster stays
  const clips = [...D.querySelectorAll("video[data-clip]")];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches || !!(navigator.connection && navigator.connection.saveData);
  if (clips.length && !calm && "IntersectionObserver" in window) {
    const show = v => { v.classList.add("on"); };
    clips.forEach(v => v.addEventListener("playing", () => show(v)));
    const cio = new IntersectionObserver(seen => seen.forEach(s => {
      const v = s.target;
      if (s.isIntersecting) {
        const want = v.dataset.clip.replace("{l}", H.lang);
        if (v.dataset.on !== want) { v.classList.remove("on"); v.src = want; v.dataset.on = want; }
        v.play().catch(() => {});
      } else if (v.dataset.on) {
        v.pause();
      }
    }), { threshold: .5 });
    clips.forEach(v => cio.observe(v));
    // another language: the clips on screen change to that language's (their words are in the picture)
    D.addEventListener("sd-lang", () => clips.forEach(v => { if (v.dataset.on) { cio.unobserve(v); cio.observe(v); } }));
  }

  // an ad's campaign token: a link like surfdawn.app/?ct=meta-video-ios-es carries it to the App Store buttons
  // (ct=web otherwise), so App Store Connect counts the downloads of each ad. Kept for the visit, letters, digits, - and _.
  (() => {
    let ct = new URLSearchParams(location.search).get("ct");
    try { if (ct) sessionStorage.setItem("ct", ct); else ct = sessionStorage.getItem("ct"); } catch (e) {}
    if (!ct || !/^[A-Za-z0-9_-]{1,40}$/.test(ct)) return;
    D.querySelectorAll('a[href*="apps.apple.com"]').forEach(a => { a.href = a.href.replace(/([?&]ct=)[^&]*/, "$1" + ct); });
  })();

  // the films: the launch one and the day wide (tall on a phone held upright), the platform shorts tall, in the page's
  // language
  const dlg = D.getElementById("video");
  if (dlg) {
    const film = dlg.querySelector("video"), root = P.root || "";
    const open = name => {
      const l = H.lang, upright = matchMedia("(max-aspect-ratio: 4/5)").matches;
      const both = name === "lanzamiento" || name === "dia";
      const file = both ? name + "_" + (upright ? "9x16_" : "16x9_") + l : "corto_" + name + "_" + l;
      dlg.classList.toggle("tall", !both || upright);
      film.poster = root + "video/" + file + ".jpg";
      film.src = root + "video/" + file + ".mp4";
      dlg.showModal();
      film.play().catch(() => {});
    };
    D.querySelectorAll("[data-video]").forEach(b => b.addEventListener("click", () => open(b.dataset.video)));
    dlg.querySelector(".x").addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => { film.pause(); film.removeAttribute("src"); film.load(); });
  }
})();

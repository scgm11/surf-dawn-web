// Every page of surfdawn.app (tools/site_gen.py writes them): the language, the menu, the films, the numbers and the
// bits that rise into view. Each language is a page of its own, already written in it (Spanish at the root, en/, pt/);
// window.PAGE = { root } says where the site's files are from this page.
(() => {
  const D = document, H = D.documentElement, P = window.PAGE || {};
  const L = H.lang;

  // the language: ES / EN / PT in the bar lead to this page in that language, and the pick is kept for the next visit
  // (an old ?lang= link and the pick go to their page from the head, before anything shows). The browser's language
  // only offers its page, in a line at the bottom: the page never switches by itself, so a search engine reading in
  // English sees each page in its own language.
  const keep = l => { try { localStorage.setItem("lang", l); } catch (e) {} };
  const there = {};
  D.querySelectorAll(".langs a[hreflang]").forEach(a => {
    there[a.hreflang] = a;
    a.addEventListener("click", () => keep(a.hreflang));
  });
  let picked = null;
  try { picked = localStorage.getItem("lang"); } catch (e) {}
  const nav = (navigator.languages && navigator.languages[0] || navigator.language || "").slice(0, 2).toLowerCase();
  const want = nav === "pt" || nav === "es" ? nav : nav ? "en" : null;
  if (!window.SDGO && !picked && want && want !== L && there[want]) {
    const SAY = { es: ["Ver esta página en español", "Cerrar"], en: ["View this page in English", "Close"],
                  pt: ["Ver esta página em português", "Fechar"] };
    const hint = D.createElement("div");
    hint.className = "langhint";
    hint.lang = want;
    const go = D.createElement("a");
    go.href = there[want].getAttribute("href") + location.hash;
    go.hreflang = want;
    go.textContent = SAY[want][0];
    go.addEventListener("click", () => keep(want));
    const x = D.createElement("button");
    x.type = "button";
    x.setAttribute("aria-label", SAY[want][1]);
    x.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
    x.addEventListener("click", () => { keep(L); hint.remove(); });
    hint.append(go, x);
    D.body.append(hint);
  }

  const nums = [...D.querySelectorAll("[data-n]")];
  let counted = 1;
  const drawNums = () => nums.forEach(e => { e.textContent = Math.round(e.dataset.n * counted).toLocaleString(L === "en" ? "en-US" : "de-DE"); });
  drawNums();

  // the four groups: on a wide screen each opens under its name (the pointer over it, a click, or Enter), one at a
  // time, and Escape, leaving it or a click outside closes it; on a phone the round button opens the menu with the four, which
  // closes on a pick, outside it or with Escape
  const bar = D.getElementById("bar");
  const menuBtn = bar && bar.querySelector("button.menu");
  const groups = bar ? [...bar.querySelectorAll(".grp")] : [];
  const shut = (g, keep) => { g.classList.remove("open"); g.querySelector(".gbt").setAttribute("aria-expanded", "false"); if (keep) g.classList.add("shut"); };
  // on a phone the groups are the menu's headings, all open with it
  const setMenu = on => { bar.classList.toggle("open", on); menuBtn.setAttribute("aria-expanded", on); groups.forEach(g => g.querySelector(".gbt").setAttribute("aria-expanded", on)); };
  groups.forEach(g => {
    const b = g.querySelector(".gbt");
    b.addEventListener("click", () => {
      const on = !g.classList.contains("open");
      groups.forEach(o => o !== g && shut(o));
      g.classList.toggle("open", on); g.classList.remove("shut");
      b.setAttribute("aria-expanded", on);
      if (!on) g.classList.add("shut");
    });
    g.addEventListener("mouseleave", () => { g.classList.remove("shut"); shut(g); });
    g.addEventListener("focusout", e => { if (!g.contains(e.relatedTarget)) { g.classList.remove("shut"); shut(g); } });
  });
  if (menuBtn) {
    menuBtn.addEventListener("click", () => setMenu(!bar.classList.contains("open")));
    bar.querySelector(".nav").addEventListener("click", e => { if (e.target.closest("a")) setMenu(false); });
  }
  D.addEventListener("click", e => {
    if (bar && !bar.contains(e.target)) { groups.forEach(g => shut(g)); if (menuBtn) setMenu(false); }
  });
  D.addEventListener("keydown", e => {
    if (e.key !== "Escape" || !bar) return;
    const g = groups.find(o => o.classList.contains("open") || o.matches(":hover") || o.contains(D.activeElement));
    if (g && matchMedia("(min-width: 1000px)").matches) { shut(g, true); g.querySelector(".gbt").focus(); }
    else if (bar.classList.contains("open")) { setMenu(false); menuBtn.focus(); }
  });

  // Entrenar on a phone: each exercise a row that opens in its place (from 900 px wide the three are open, side by side)
  D.querySelectorAll(".dhead button").forEach(b => b.addEventListener("click", () => {
    const on = b.getAttribute("aria-expanded") !== "true";
    b.setAttribute("aria-expanded", on);
    b.closest(".drill").classList.toggle("on", on);
  }));

  // over a page's top photo (the home page, Fotógrafos) the bar is see-through and turns solid once it scrolls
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
    const rise = D.querySelectorAll("main > section > .eyebrow, main > section > h2, main > section > .lead, main > section > .actions, .stats, .step, .hours, .light > div:last-child, .ask h3, .ask > p, .asks article, .feature, .mini, .drill, .safe, .tiles.four .tile, .node, .flow, .faq details, .store, .memoria .card, .tip, .photoband p, .band .copy, .clips7 li");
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
        const clip = v.dataset.clip;
        if (v.dataset.on !== clip) { v.classList.remove("on"); v.src = clip; v.dataset.on = clip; }
        v.play().catch(() => {});
      } else if (v.dataset.on) {
        v.pause();
      }
    }), { threshold: .5 });
    clips.forEach(v => cio.observe(v));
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
  const dlg = D.querySelector("dialog#video");  // Fotógrafos and the spots with a film have a section#video
  if (dlg) {
    const film = dlg.querySelector("video"), root = P.root || "";
    const open = name => {
      const l = L, upright = matchMedia("(max-aspect-ratio: 4/5)").matches;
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

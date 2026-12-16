// A moment of «Cómo funciona» (como-funciona/<moment>.html): one screen at a time, each on the device picked before for
// watches or phones, else Garmin and this browser's kind of phone. On a wide screen the screens are tabs and the strip of
// the eight moments slides so the one on screen sits in its middle. On a phone (pasos.css, under 900 px) the screens are
// rows that open in place, and none may be open; the eight are in a sheet behind the round button; the bar on top goes
// away going down the page and comes back going up. A number on a picture and its line mark each other. The page never
// scrolls by itself: it opens on top.
(() => {
  const D = document;
  const phone = matchMedia("(max-width: 899px)");
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } };
  const ua = navigator.userAgent;
  // watches open on Garmin, the first (any phone pairs with it); phones on the visitor's kind
  const guess = { watch: "G", phone: /Android/i.test(ua) ? "D" : "I" };
  const kind = d => "ID".includes(d) ? "phone" : "watch";
  // slides a strip so that `el` sits in its middle, without moving the page
  const center = (strip, el, smooth) => {
    if (!strip || !el || strip.scrollWidth <= strip.clientWidth) return;
    strip.scrollTo({ left: el.offsetLeft - (strip.clientWidth - el.offsetWidth) / 2, behavior: smooth ? "smooth" : "auto" });
  };
  function setDevice(scr, d) {
    scr.querySelectorAll(".fig").forEach(f => f.classList.toggle("on", f.dataset.d === d));
    scr.querySelectorAll(".devsel button").forEach(b => b.setAttribute("aria-pressed", b.dataset.d === d));
  }
  function openDevice(scr) {
    const ds = [...scr.querySelectorAll(".fig")].map(f => f.dataset.d);
    const k = kind(ds[0]);
    const want = store("dev-" + k) || guess[k];
    setDevice(scr, ds.includes(want) ? want : ds[0]);
  }
  // a screen open (its tab and its row marked), or none (id null: only on a phone)
  function setScreen(mom, id, smooth) {
    mom.querySelectorAll(".scr").forEach(s => s.classList.toggle("on", s.dataset.s === id));
    mom.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.s === id));
    mom.querySelectorAll(".crow").forEach(b => b.setAttribute("aria-expanded", b.dataset.s === id));
    const scr = id && mom.querySelector('.scr[data-s="' + id + '"]');
    if (scr) openDevice(scr);
    const tab = id && mom.querySelector('.tabs button[data-s="' + id + '"]');
    if (tab) center(tab.parentElement, tab, smooth);
  }
  function open() {
    const want = location.hash.slice(1);
    D.querySelectorAll(".mom").forEach(mom => {
      const ids = [...mom.querySelectorAll(".scr")].map(s => s.dataset.s);
      const on = mom.querySelector(".scr.on");
      if (ids.length) setScreen(mom, ids.includes(want) ? want : on ? on.dataset.s : ids[0], false);
    });
    D.querySelectorAll(".tl ol").forEach(ol => { if (ol.offsetParent) center(ol, ol.querySelector('[aria-current="page"]'), false); });
  }
  // a number and its line, marked together (n as the picture writes it)
  function mark(scr, n) {
    scr.querySelectorAll(".hl").forEach(e => e.classList.remove("hl"));
    const li = [...scr.querySelectorAll(".calls li")].find(l => l.querySelector(":scope > i").textContent === n);
    const fig = scr.querySelector(".fig.on");
    const dot = fig && [...fig.querySelectorAll(".fdot")].find(d => d.textContent === n);
    if (li) li.classList.add("hl");
    if (dot) dot.classList.add("hl");
    return li;
  }
  D.addEventListener("click", e => {
    const tab = e.target.closest(".tabs button");
    if (tab) { setScreen(tab.closest(".mom"), tab.dataset.s, true); return; }
    // a row: opens its screen, or closes it; the row stays where the finger was while the one above closes
    const row = e.target.closest(".crow");
    if (row) {
      const before = row.getBoundingClientRect().top;
      setScreen(row.closest(".mom"), row.getAttribute("aria-expanded") === "true" ? null : row.dataset.s, false);
      window.scrollBy({ top: row.getBoundingClientRect().top - before, behavior: "instant" });
      return;
    }
    const dev = e.target.closest(".devsel button");
    if (dev) { const scr = dev.closest(".scr"); setDevice(scr, dev.dataset.d); store("dev-" + kind(dev.dataset.d), dev.dataset.d); center(dev.parentElement, dev, true); return; }
    const dot = e.target.closest(".fdot");
    if (dot) {
      const li = mark(dot.closest(".scr"), dot.textContent);
      if (li) { const r = li.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) li.scrollIntoView({ block: "center", behavior: "smooth" }); }
      return;
    }
    const li = e.target.closest(".calls li");
    if (li) { mark(li.closest(".scr"), li.querySelector(":scope > i").textContent); return; }
    // «Ver N más»: the rest of «Además»
    const more = e.target.closest(".cmore");
    if (more) { more.previousElementSibling.classList.remove("fold"); more.remove(); return; }
    // the round button: the eight in a sheet (without the sheet, it leads to the way in)
    const fab = e.target.closest(".cfab");
    const dia = fab && D.getElementById(fab.dataset.dia);
    if (dia && dia.showModal) { e.preventDefault(); dia.showModal(); return; }
    // the sheet closes with its button or a touch outside it
    const sheet = e.target.closest(".msheet");
    if (sheet && (e.target === sheet || e.target.closest(".mclose"))) sheet.close();
  });
  // a wide screen always shows one screen of the moment: the first, if a phone left them all closed
  phone.addEventListener("change", () => {
    if (!phone.matches) D.querySelectorAll(".mom").forEach(mom => {
      const first = mom.querySelector(".scr");
      if (first && !mom.querySelector(".scr.on")) setScreen(mom, first.dataset.s, false);
    });
  });
  // the bar on top, on a phone: away going down the page, back going up
  const bar = D.getElementById("bar");
  let lastY = scrollY;
  addEventListener("scroll", () => {
    const y = scrollY;
    if (bar && phone.matches) {
      if (y > lastY + 4 && y > 90 && !bar.classList.contains("open")) bar.classList.add("hid");  // never with the menu open
      else if (y < lastY - 4 || y < 30) bar.classList.remove("hid");
    }
    lastY = y;
  }, { passive: true });
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  open();
  // opened without a screen in the address: on top, on the title
  if (!location.hash) window.scrollTo(0, 0);
})();

// A moment of «Cómo funciona» (como-funciona/<moment>.html): one screen at a time (its tabs), each on the device picked
// before for watches or phones, else Garmin and this browser's kind of phone; the strip of the seven moments slides so the
// one on screen sits in its middle. The page never scrolls by itself: it opens on top.
(() => {
  const D = document;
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
  function setScreen(mom, id, smooth) {
    mom.querySelectorAll(".scr").forEach(s => s.classList.toggle("on", s.dataset.s === id));
    mom.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.s === id));
    const scr = mom.querySelector('.scr[data-s="' + id + '"]');
    if (scr) openDevice(scr);
    const tab = mom.querySelector('.tabs button[data-s="' + id + '"]');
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
  D.addEventListener("click", e => {
    const tab = e.target.closest(".tabs button");
    if (tab) { setScreen(tab.closest(".mom"), tab.dataset.s, true); return; }
    const dev = e.target.closest(".devsel button");
    if (dev) { const scr = dev.closest(".scr"); setDevice(scr, dev.dataset.d); store("dev-" + kind(dev.dataset.d), dev.dataset.d); center(dev.parentElement, dev, true); }
  });
  D.addEventListener("sd-lang", open);
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  open();
  // opened without a screen in the address: on top, on the title
  if (!location.hash) window.scrollTo(0, 0);
})();

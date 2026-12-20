// camaras.html (tools/picos.py, cams()): a dot of the map opens its spot's card, with its cams (each to its owner's
// page, in a new tab) and its page; Escape or × closes it. On a phone the map starts on the Americas, and a country in
// the address (camaras.html#br) opens its row.
(function () {
  var data = document.getElementById("camsdata"), sheet = document.querySelector(".ksheet");
  if (!data || !sheet) return;
  var D = JSON.parse(data.textContent), pan = sheet.querySelector(".pan"), dots = document.querySelectorAll(".dots a");
  var OUT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>';
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function mark(i) {
    for (var j = 0; j < dots.length; j++) dots[j].classList.toggle("on", +dots[j].getAttribute("data-k") === i);
  }
  function close() { sheet.classList.remove("on"); mark(-1); }
  function show(i) {
    var s = D.s[i], top = el("div", "top"), x = el("button", null, "×"), by = el("div", "by"), h = el("h3", null, s.n), go;
    pan.textContent = "";
    top.appendChild(el("span", null, s.f + " " + s.c));
    x.type = "button";
    x.setAttribute("aria-label", D.w.close);
    x.onclick = close;
    top.appendChild(x);
    h.id = "ksheet-h";
    pan.appendChild(top);
    pan.appendChild(h);
    pan.appendChild(el("div", "zone", s.z + " · " + (s.k.length === 1 ? D.w.one : D.w.many).replace("{n}", s.k.length)));
    s.k.forEach(function (c) {
      var a = el("a", null, c[0]);
      a.href = c[1];
      a.target = "_blank";
      a.rel = "noopener";
      a.setAttribute("aria-label", D.w.open.replace("{name}", c[0]));
      a.insertAdjacentHTML("beforeend", OUT);
      by.appendChild(a);
    });
    pan.appendChild(by);
    go = el("a", "go", D.w.go.replace("{name}", s.n) + " →");
    go.href = s.p;
    pan.appendChild(go);
    mark(i);
    sheet.classList.add("on");
    x.focus({ preventScroll: true });
  }
  for (var i = 0; i < dots.length; i++) dots[i].addEventListener("click", function (e) {
    e.preventDefault();
    show(+this.getAttribute("data-k"));
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  var sc = document.querySelector(".kmap .mapscroll");
  if (sc && sc.scrollWidth > sc.clientWidth) sc.scrollLeft = sc.scrollWidth * 0.15;
  function hash() {
    var c = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (c && c.tagName === "DETAILS") c.open = true;
  }
  hash();
  window.addEventListener("hashchange", hash);
})();

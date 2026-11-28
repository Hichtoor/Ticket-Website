/* main.js — behavior only. All content (events, prices, text) lives in home.html.
   Each .ticket carries data-id, data-title, data-category, data-price, data-left.
   Backend hook: window.submitOrder(order) */
(function () {
  "use strict";
  var MAX_PER_ORDER = 6;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var money = function (n) { return n ? n.toLocaleString("en-US") + " تومان" : "رایگان"; };

  /* ---------- read event info from the markup ---------- */
  var info = {}; // id -> {title, price, left}
  $$(".ticket[data-id]").forEach(function (t) {
    if (!info[t.dataset.id]) info[t.dataset.id] = { title: t.dataset.title, price: +t.dataset.price, left: +t.dataset.left };
  });
  var maxFor = function (id) { return Math.min(MAX_PER_ORDER, info[id].left); };
  var cart = {}; // id -> qty

  /* ---------- sync every ticket's button/stepper with the cart ---------- */
  function syncCards() {
    $$(".ticket[data-id]").forEach(function (t) {
      var add = $("[data-add]", t), stepper = $(".stepper", t);
      if (!add || !stepper) return; // sold out
      var q = cart[t.dataset.id] || 0;
      add.hidden = q > 0; stepper.hidden = q === 0;
      $("[data-qty]", t).textContent = q;
      $("[data-inc]", t).disabled = q >= maxFor(t.dataset.id);
    });
  }
  function count() { return Object.keys(cart).reduce(function (n, id) { return n + cart[id]; }, 0); }
  function total() { return Object.keys(cart).reduce(function (s, id) { return s + info[id].price * cart[id]; }, 0); }

  function setQty(id, q) {
    q = Math.max(0, Math.min(q, maxFor(id)));
    if (q) cart[id] = q; else delete cart[id];
    syncCards(); renderCart();
    var badge = $("#cartCount"); badge.textContent = count();
    badge.classList.remove("bump"); void badge.offsetWidth; badge.classList.add("bump");
  }

  function renderCart() {
    var ids = Object.keys(cart), tpl = $("#cartLineTpl"), box = $("#cartLines");
    $("#cartEmpty").hidden = ids.length > 0;
    $("#cartFilled").hidden = ids.length === 0;
    box.textContent = "";
    ids.forEach(function (id) {
      var row = tpl.content.cloneNode(true);
      $("[data-line-title]", row).textContent = info[id].title;
      $("[data-line-sub]", row).textContent = cart[id] + " × " + money(info[id].price);
      $("[data-remove]", row).dataset.remove = id;
      box.appendChild(row);
    });
    $("#cartTotal").textContent = money(total());
  }

  /* ---------- filter chips + search (cards stay in the HTML, just hidden) ---------- */
  var filter = { cat: "all", q: "" };
  function applyFilter() {
    var shown = 0;
    $$("#eventGrid .ticket").forEach(function (t) {
      var ok = (filter.cat === "all" || t.dataset.category === filter.cat) && t.textContent.indexOf(filter.q) !== -1;
      t.hidden = !ok; if (ok) shown++;
    });
    $("#emptyState").hidden = shown > 0;
  }
  $("#search").addEventListener("input", function (e) { filter.q = e.target.value.trim(); applyFilter(); });

  /* ---------- countdown (target comes from data-countdown) ---------- */
  var cd = $("[data-countdown]");
  function tick() {
    if (!cd) return;
    var s = Math.max(0, Math.floor((new Date(cd.dataset.countdown) - Date.now()) / 1000));
    var v = { d: Math.floor(s / 86400), h: Math.floor(s % 86400 / 3600), m: Math.floor(s % 3600 / 60), s: s % 60 };
    Object.keys(v).forEach(function (k) { var el = $("[data-cd='" + k + "']", cd); if (el) el.textContent = String(v[k]).padStart(2, "0"); });
  }

  /* ---------- drawer + toast ---------- */
  var drawer = $("#cartDrawer"), overlay = $("#overlay"), lastFocus;
  function openDrawer() {
    lastFocus = document.activeElement;
    drawer.classList.add("is-open"); overlay.classList.add("is-open");
    $("#cartBtn").setAttribute("aria-expanded", "true"); $("#drawerClose").focus();
  }
  function closeDrawer() {
    drawer.classList.remove("is-open"); overlay.classList.remove("is-open");
    $("#cartBtn").setAttribute("aria-expanded", "false"); if (lastFocus) lastFocus.focus();
  }
  var toastTimer;
  function toast(msg) {
    var t = $("#toast"); t.textContent = msg; t.classList.add("is-show");
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.classList.remove("is-show"); }, 2200);
  }

  /* ---------- clicks ---------- */
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("button"); if (!b) return;
    var card = b.closest(".ticket[data-id]"), id = card && card.dataset.id;
    if (b.hasAttribute("data-add") && card) {
      setQty(id, 1); toast("بلیت به سبد اضافه شد");
      var inc = $("[data-inc]", card); if (inc) inc.focus();
    } else if (b.hasAttribute("data-inc") && card) setQty(id, (cart[id] || 0) + 1);
    else if (b.hasAttribute("data-dec") && card) {
      setQty(id, (cart[id] || 0) - 1);
      var next = cart[id] ? $("[data-dec]", card) : $("[data-add]", card); if (next) next.focus();
    } else if (b.dataset.remove) setQty(b.dataset.remove, 0);
    else if (b.dataset.cat) {
      filter.cat = b.dataset.cat;
      $$("#chips .chip").forEach(function (c) { c.setAttribute("aria-pressed", c === b); });
      applyFilter();
    } else if (b.id === "cartBtn") openDrawer();
    else if (b.id === "drawerClose" || b.id === "successClose") closeDrawer();
  });
  overlay.addEventListener("click", closeDrawer);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeDrawer(); });
  window.addEventListener("scroll", function () { $("#siteHeader").classList.toggle("is-scrolled", window.scrollY > 8); }, { passive: true });

  /* ---------- checkout form (front-end validation only) ---------- */
  var rules = {
    name: function (v) { return v.trim().length >= 3 ? "" : "نام و نام خانوادگی را کامل وارد کنید."; },
    phone: function (v) { return /^09\d{9}$/.test(v.trim()) ? "" : "شماره موبایل باید با ۰۹ شروع شود و ۱۱ رقم باشد."; },
    email: function (v) { return !v.trim() || /^\S+@\S+\.\S+$/.test(v.trim()) ? "" : "ایمیل واردشده معتبر نیست."; }
  };
  function validateField(input) {
    var msg = rules[input.name](input.value);
    input.setAttribute("aria-invalid", msg ? "true" : "false");
    $("#err-" + input.name).textContent = msg;
    return !msg;
  }
  var form = $("#checkoutForm");
  form.addEventListener("blur", function (e) { if (e.target.name) validateField(e.target); }, true);
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var inputs = $$("input", form);
    if (!inputs.map(validateField).every(Boolean)) {
      inputs.filter(function (i) { return i.getAttribute("aria-invalid") === "true"; })[0].focus(); return;
    }
    var order = {
      customer: { name: form.name.value.trim(), phone: form.phone.value.trim(), email: form.email.value.trim() },
      items: Object.keys(cart).map(function (id) { return { id: id, qty: cart[id] }; }),
      total: total()
    };
    if (typeof window.submitOrder === "function") window.submitOrder(order); // backend plug-in point
    $("#orderCode").textContent = "TH-" + Math.random().toString(36).slice(2, 8).toUpperCase();
    $("#cartFilled").hidden = true; $("#orderSuccess").hidden = false;
    cart = {}; $("#cartCount").textContent = 0; syncCards(); form.reset();
  });
  $("#successClose").addEventListener("click", function () { $("#orderSuccess").hidden = true; renderCart(); });

  /* ---------- init ---------- */
  syncCards(); renderCart(); applyFilter(); tick(); setInterval(tick, 1000);
})();

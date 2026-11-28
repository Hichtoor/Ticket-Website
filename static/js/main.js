/* main.js — behavior only. All content (events, prices, text) is rendered by Django.
   Each .ticket carries data-id, data-title, data-category, data-price, data-left.
   One ticket per event: the cart is a list of event ids, kept in localStorage so it
   survives the trip to the login page. The server re-validates every purchase. */
(function () {
  "use strict";
  var STORAGE_KEY = "th_ticket_cart";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var money = function (n) { return n ? n.toLocaleString("en-US") + " تومان" : "رایگان"; };

  /* ---------- read event info from the markup ---------- */
  var info = {}; // id -> {title, price, buyable}
  $$(".ticket[data-id]").forEach(function (t) {
    var id = t.dataset.id;
    if (!info[id]) info[id] = { title: t.dataset.title, price: +t.dataset.price, buyable: false };
    if ($("[data-add]", t)) info[id].buyable = true;
  });

  /* ---------- cart (array of event ids) ---------- */
  function load() {
    try {
      var raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      return Array.isArray(raw) ? raw.map(String) : [];
    } catch (e) { return []; }
  }
  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(cart)); } catch (e) { /* ignore */ }
  }
  // drop stale entries: unknown, sold out, or already purchased events
  var cart = load().filter(function (id, i, all) {
    return info[id] && info[id].buyable && all.indexOf(id) === i;
  });
  save();

  var inCart = function (id) { return cart.indexOf(id) !== -1; };
  function total() { return cart.reduce(function (s, id) { return s + info[id].price; }, 0); }

  /* ---------- sync every ticket's buttons with the cart ---------- */
  function syncCards() {
    $$(".ticket[data-id]").forEach(function (t) {
      var add = $("[data-add]", t), rm = $("[data-remove-from-cart]", t);
      if (!add || !rm) return; // sold out or already purchased
      var on = inCart(t.dataset.id);
      add.hidden = on; rm.hidden = !on;
    });
  }

  function renderCart() {
    var tpl = $("#cartLineTpl"), box = $("#cartLines"), inputs = $("#cartInputs");
    $("#cartEmpty").hidden = cart.length > 0;
    $("#cartFilled").hidden = cart.length === 0;
    box.textContent = "";
    if (inputs) inputs.textContent = "";
    cart.forEach(function (id) {
      var row = tpl.content.cloneNode(true);
      $("[data-line-title]", row).textContent = info[id].title;
      $("[data-line-sub]", row).textContent = money(info[id].price);
      $("[data-remove]", row).dataset.remove = id;
      box.appendChild(row);
      if (inputs) {
        var hidden = document.createElement("input");
        hidden.type = "hidden"; hidden.name = "event_ids"; hidden.value = id;
        inputs.appendChild(hidden);
      }
    });
    $("#cartTotal").textContent = money(total());
    $("#cartCount").textContent = cart.length;
  }

  function setInCart(id, on) {
    var i = cart.indexOf(id);
    if (on && i === -1) cart.push(id);
    if (!on && i !== -1) cart.splice(i, 1);
    save(); syncCards(); renderCart();
    var badge = $("#cartCount"); badge.classList.remove("bump"); void badge.offsetWidth; badge.classList.add("bump");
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
      setInCart(id, true); toast("بلیت به سبد اضافه شد");
      var rm = $("[data-remove-from-cart]", card); if (rm) rm.focus();
    } else if (b.hasAttribute("data-remove-from-cart") && card) {
      setInCart(id, false);
      var add = $("[data-add]", card); if (add) add.focus();
    } else if (b.dataset.remove) setInCart(b.dataset.remove, false);
    else if (b.dataset.cat) {
      filter.cat = b.dataset.cat;
      $$("#chips .chip").forEach(function (c) { c.setAttribute("aria-pressed", c === b); });
      applyFilter();
    } else if (b.id === "cartBtn") openDrawer();
    else if (b.id === "drawerClose") closeDrawer();
  });
  overlay.addEventListener("click", closeDrawer);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeDrawer(); });
  window.addEventListener("scroll", function () { $("#siteHeader").classList.toggle("is-scrolled", window.scrollY > 8); }, { passive: true });

  /* ---------- init ---------- */
  syncCards(); renderCart(); applyFilter(); tick(); setInterval(tick, 1000);
})();

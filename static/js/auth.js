/* auth.js — login and registration pages. Behavior only.
   Front-end checks are a convenience; the server validates everything again. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---- Persian/Arabic digits -> Latin while typing ---- */
  function toLatin(v) {
    return v.replace(/[۰-۹]/g, function (d) { return d.charCodeAt(0) - 1776; })
            .replace(/[٠-٩]/g, function (d) { return d.charCodeAt(0) - 1632; });
  }
  $$("[data-digits]").forEach(function (input) {
    input.addEventListener("input", function () {
      var p = this.selectionStart; this.value = toLatin(this.value); this.setSelectionRange(p, p);
    });
  });

  /* ---- show / hide password ---- */
  $$("[data-pw-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = document.getElementById(btn.getAttribute("aria-controls"));
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "پنهان" : "نمایش";
      btn.setAttribute("aria-pressed", show);
    });
  });

  /* ---- validation ---- */
  var isPhone = function (v) { return /^09\d{9}$/.test(v.trim()); };
  var rules = {
    identifier: function (v) { return isPhone(v) || /^\S+@\S+\.\S+$/.test(v.trim()) ? "" : "شماره موبایل (۰۹…) یا ایمیل معتبر وارد کنید."; },
    password: function (v) { return v.length ? "" : "رمز عبور را وارد کنید."; },
    name: function (v) { return v.trim().length >= 3 ? "" : "نام و نام خانوادگی را کامل وارد کنید."; },
    phone: function (v) { return isPhone(v) ? "" : "شماره موبایل باید با ۰۹ شروع شود و ۱۱ رقم باشد."; },
    email: function (v) { return !v.trim() || /^\S+@\S+\.\S+$/.test(v.trim()) ? "" : "ایمیل واردشده معتبر نیست."; },
    "password-new": function (v) { return v.length >= 8 ? "" : "رمز عبور باید حداقل ۸ کاراکتر باشد."; },
    "password-confirm": function (v, form) { return v === form.elements.password1.value ? "" : "تکرار رمز عبور با رمز عبور یکسان نیست."; }
  };
  function check(input) {
    var rule = rules[input.dataset.rule];
    var msg = rule ? rule(input.value, input.form) : "";
    input.setAttribute("aria-invalid", msg ? "true" : "false");
    var out = document.getElementById("err-" + input.name);
    if (out) out.textContent = msg;
    return !msg;
  }

  $$("form").forEach(function (form) {
    var fields = $$("[data-rule]", form);
    if (!fields.length) return;
    form.addEventListener("blur", function (e) {
      if (e.target.dataset && e.target.dataset.rule) check(e.target);
    }, true);
    form.addEventListener("submit", function (e) {
      var bad = fields.filter(function (f) { return !check(f); });
      if (bad.length) { e.preventDefault(); bad[0].focus(); }
    });
  });
})();

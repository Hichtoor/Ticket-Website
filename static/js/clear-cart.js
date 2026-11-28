/* After a successful purchase the saved cart is no longer needed. */
(function () {
  "use strict";
  try { localStorage.removeItem("th_ticket_cart"); } catch (e) { /* storage unavailable */ }
})();

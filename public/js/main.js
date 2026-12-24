/* ============================================================
   RG Hyderabad Restaurant — interactions
   - WhatsApp ordering (restaurant name in every message)
   - menu category filter
   - mobile nav toggle
   ============================================================ */

(function () {
  "use strict";

  var CONFIG = {
    // TODO: replace with the restaurant's real WhatsApp number
    // (international format, digits only, no +, no spaces)
    whatsappNumber: "966500000000",
    restaurantName: "RG Hyderabad Restaurant",
  };

  function waLink(message) {
    var text = message || "Hello " + CONFIG.restaurantName + "! I'd like to place an order.";
    return (
      "https://wa.me/" + CONFIG.whatsappNumber +
      "?text=" + encodeURIComponent(text)
    );
  }

  /* ----- WhatsApp order buttons ----- */
  document.querySelectorAll("[data-order]").forEach(function (el) {
    var msg;
    if (el.dataset.order === "item") {
      msg =
        "Hello " + CONFIG.restaurantName + "! I'd like to order:\n" +
        "• " + el.dataset.name + " (" + el.dataset.price + ")";
    }
    el.setAttribute("href", waLink(msg));
    el.setAttribute("target", "_blank");
    el.setAttribute("rel", "noopener");
  });

  /* ----- menu category filter ----- */
  var chips = document.querySelectorAll(".chip");
  var dishes = document.querySelectorAll(".dish");

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      chips.forEach(function (c) { c.classList.remove("is-active"); });
      chip.classList.add("is-active");
      var filter = chip.dataset.filter;
      dishes.forEach(function (dish) {
        var show = filter === "all" || dish.dataset.cat === filter;
        dish.classList.toggle("is-hidden", !show);
      });
    });
  });

  /* ----- mobile nav ----- */
  var toggle = document.getElementById("nav-toggle");
  var nav = document.getElementById("site-nav");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });

    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ----- footer year ----- */
  var year = document.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());
})();

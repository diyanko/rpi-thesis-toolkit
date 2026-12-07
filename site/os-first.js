// Setup steps for one system at a time (Get started, "Install LaTeX"): moves
// the visitor's system to the top of the list and labels it. An extra only:
// with JavaScript off, or on an unknown system, every system shows in the
// page's own order.
(function () {
  "use strict";
  var lists = document.querySelectorAll("[data-os-list]");
  if (!lists.length) return;
  var data = navigator.userAgentData;
  var text = (data && data.platform) || navigator.platform || navigator.userAgent || "";
  var os = /android|iphone|ipad|cros/i.test(navigator.userAgent || "") ? ""
    : /win/i.test(text) ? "windows"
    : /mac/i.test(text) ? "mac"
    : /linux|x11/i.test(text) ? "linux" : "";
  if (!os) return;
  Array.prototype.forEach.call(lists, function (list) {
    var item = list.querySelector('[data-os="' + os + '"]');
    if (!item) return;
    list.insertBefore(item, list.firstElementChild);
    item.classList.add("is-yours");
    var first = item.querySelector("p");
    if (!first) return;
    var tag = document.createElement("span");
    tag.className = "tag tag-now";
    tag.textContent = "Your system";
    first.insertBefore(document.createTextNode(" "), first.firstChild);
    first.insertBefore(tag, first.firstChild);
  });
})();

// Setup steps for one system at a time (Get started): shows the visitor's
// system and folds the others away under "On another system?". An extra only:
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
    var others = document.createElement("details");
    var summary = document.createElement("summary");
    summary.textContent = "On another system?";
    others.appendChild(summary);
    Array.prototype.slice.call(list.children).forEach(function (other) {
      if (other !== item) others.appendChild(other);
    });
    list.appendChild(others);
  });
})();

// Checklists remember their ticks, in this browser only (localStorage): nothing
// is sent anywhere. A page whose every box is ticked counts as done, and the
// journey strip and the sidebar show a tick on that stop. An extra only: without JavaScript
// (or storage) the boxes still tick and clear when you leave the page.
(function () {
  "use strict";
  var KEY = "rpi-thesis-toolkit:progress";
  var store;
  try { store = window.localStorage; store.getItem(KEY); } catch (e) { return; }

  function load() {
    try { return JSON.parse(store.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(data) {
    try { store.setItem(KEY, JSON.stringify(data)); } catch (e) { /* full or blocked: ticks just are not kept */ }
  }
  function page(href) {   // one name per page, whatever the folder or host
    return new URL(href, location.href).pathname.split("/").pop().replace(/\.html$/, "") || "index";
  }

  var here = page(location.href);
  var lists = Array.prototype.slice.call(document.querySelectorAll(".guide-content ul.task-list"));
  var boxes = [];
  lists.forEach(function (list) {
    Array.prototype.forEach.call(list.querySelectorAll('input[type="checkbox"]'), function (box) { boxes.push(box); });
  });

  function record() {
    var data = load();
    var ticked = boxes.map(function (box) { return box.checked ? 1 : 0; });
    if (ticked.some(Boolean)) data[here] = { ticked: ticked, done: ticked.every(Boolean) };
    else delete data[here];
    save(data);
    mark();
  }

  // The journey strip and the sidebar's stops: a tick on each stop whose page is done.
  function mark() {
    var data = load();
    Array.prototype.forEach.call(document.querySelectorAll(".journey-strip a, .guide-group:has(.guide-num)"), function (link) {
      var entry = data[page(link.href)];
      link.classList.toggle("is-done", !!(entry && entry.done));
    });
  }

  if (boxes.length) {
    var saved = load()[here];
    if (saved && saved.ticked && saved.ticked.length === boxes.length) {
      boxes.forEach(function (box, i) { box.checked = !!saved.ticked[i]; });
    }
    boxes.forEach(function (box) { box.addEventListener("change", record); });
    // Say once, under the last list, that the ticks are kept here, with a way to clear them.
    var note = document.createElement("p");
    note.className = "task-memory";
    note.textContent = "Your ticks stay in this browser only. ";
    var clear = document.createElement("button");
    clear.type = "button";
    clear.className = "text-button";
    clear.textContent = "Clear them";
    clear.addEventListener("click", function () {
      boxes.forEach(function (box) { box.checked = false; });
      record();
    });
    note.appendChild(clear);
    lists[lists.length - 1].insertAdjacentElement("afterend", note);
  }
  mark();
})();

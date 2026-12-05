// Model pages (tools/model_pages.py): keep the left menu light. The lowest level of the model
// (Low-Level Functions, single User Needs, sub-terminators) stays in the menu, so that its page has the menu,
// but is shown only for the page that is open; the others are reached from the tables on the pages.
(function () {
  function lighten() {
    // sub-terminators only (terminators/esp/b/); a terminator without sub-terminators at the top (terminators/ae/) stays
    var re = /\/model\/[^/]+\/(functions\/|user-needs\/|terminators\/[^/]+\/[^/]+)/;
    document.querySelectorAll('.md-nav--primary .md-nav__item:not(.md-nav__item--nested):not(.md-nav__item--active)')
      .forEach(function (li) {
        var a = li.querySelector(':scope > a.md-nav__link');
        if (a && re.test(a.href)) li.style.display = 'none';
      });
    // a section whose items are all hidden (e.g. a topic with user needs only) loses its expand arrow
    document.querySelectorAll('.md-nav--primary .md-nav__item--nested').forEach(function (li) {
      var items = li.querySelectorAll(':scope > nav > ul > li');
      if (items.length && Array.prototype.every.call(items, function (x) { return x.style.display === 'none'; })) {
        li.querySelectorAll(':scope > .md-nav__container .md-nav__icon, :scope > label .md-nav__icon, :scope > .md-nav__link .md-nav__icon')
          .forEach(function (i) { i.style.visibility = 'hidden'; });
      }
    });
  }
  if (window.document$ && window.document$.subscribe) window.document$.subscribe(lighten);
  else document.addEventListener('DOMContentLoaded', lighten);
})();

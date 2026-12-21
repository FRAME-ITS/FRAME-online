// Report an issue from selected text: select text in a page and a small box offers to open a prefilled
// GitHub issue (or an e-mail for visitors without a GitHub account). Model pages (generated from the FRAME
// model) report to FRAME-ITS/FRAME, because their texts are fixed in the model; other pages to FRAME-ITS/FRAME-online.
(function () {
  var MAX_QUOTE = 1200;            // keeps the issue URL well below the browser / GitHub limits
  var MAIL = 'contact@frame-online.eu';
  var box = null;

  function target() {
    var m = location.pathname.match(/\/model\/(\d+(?:\.\d+)*)\//);
    if (m) return { repo: 'FRAME-ITS/FRAME', labels: 'website,model', prefix: '[Model ' + m[1] + '] ' };
    return { repo: 'FRAME-ITS/FRAME-online', labels: '', prefix: '[Website] ' };
  }

  function pageTitle() {
    var h1 = document.querySelector('.md-content article h1');
    return (h1 ? h1.textContent : document.title).replace(/\s+/g, ' ').replace(/¶$/, '').trim();
  }

  function selectedText() {
    var sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    var article = document.querySelector('.md-content article');
    var range = sel.getRangeAt(0);
    if (!article || !article.contains(range.commonAncestorContainer)) return null;
    var text = sel.toString().replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim();
    return text.length >= 3 ? { text: text, range: range } : null;
  }

  function quote(text) {
    if (text.length > MAX_QUOTE) text = text.slice(0, MAX_QUOTE) + ' […]';
    return text.split('\n').map(function (l) { return '> ' + l; }).join('\n');
  }

  function links(text) {
    var t = target(), title = pageTitle(), url = location.href.split('#')[0];
    var short = text.replace(/\s+/g, ' ');
    if (short.length > 60) short = short.slice(0, 57) + '…';
    var body = 'Page: [' + title + '](' + url + ')\n\nSelected text:\n\n' + quote(text) +
      '\n\nWhat is wrong, or what do you suggest?\n\n';
    var q = new URLSearchParams({ title: t.prefix + title + ': "' + short + '"', body: body });
    if (t.labels) q.set('labels', t.labels);
    return {
      github: 'https://github.com/' + t.repo + '/issues/new?' + q.toString(),
      mail: 'mailto:' + MAIL + '?subject=' + encodeURIComponent('FRAME Online: ' + title) +
        '&body=' + encodeURIComponent(body)
    };
  }

  function hide() { if (box) box.hidden = true; }

  function show() {
    var s = selectedText();
    if (!s) { hide(); return; }
    if (!box) {
      box = document.createElement('div');
      box.className = 'frame-report';
      box.setAttribute('role', 'dialog');
      box.innerHTML = '<a class="frame-report__gh" target="_blank" rel="noopener">Report an issue</a>' +
        '<a class="frame-report__mail" title="No GitHub account? Send it by e-mail">e-mail</a>';
      // keep the selection when the box is pressed
      box.addEventListener('mousedown', function (e) { e.preventDefault(); });
      box.addEventListener('click', function () { setTimeout(hide, 0); });
      document.body.appendChild(box);
    }
    var l = links(s.text);
    box.querySelector('.frame-report__gh').href = l.github;
    box.querySelector('.frame-report__gh').title = 'Opens a prefilled issue in ' + target().repo + ' on GitHub';
    box.querySelector('.frame-report__mail').href = l.mail;
    var rects = s.range.getClientRects();
    var r = rects.length ? rects[rects.length - 1] : s.range.getBoundingClientRect();
    box.hidden = false;
    var left = Math.min(r.right + window.scrollX - box.offsetWidth / 2,
                        window.scrollX + document.documentElement.clientWidth - box.offsetWidth - 8);
    box.style.left = Math.max(window.scrollX + 8, left) + 'px';
    box.style.top = (r.bottom + window.scrollY + 8) + 'px';
  }

  var timer;
  function later() { clearTimeout(timer); timer = setTimeout(show, 250); }
  document.addEventListener('mouseup', later);
  document.addEventListener('keyup', function (e) { if (e.key === 'Escape') hide(); else later(); });
  document.addEventListener('selectionchange', function () {   // touch devices select without mouseup
    clearTimeout(timer); timer = setTimeout(show, 600);
  });
})();

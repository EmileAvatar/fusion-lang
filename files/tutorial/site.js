// The site's one script (files/tutorial/CLAUDE.md rule 3). So far: a reference sheet shown on the right of the
// Reference Sheets page (Task 64) - special/reference.html#sheet=ArrayCube.html puts that sheet in the page's main
// area, at its top, with the index still on the left. Without a #sheet= the page shows its own text.
(function () {
  var SHEET = /^#sheet=([A-Za-z0-9_.-]+\.html)$/;

  function markActive(main, sheet) {
    var links = document.querySelectorAll('.sidebar a');
    for (var i = 0; i < links.length; i++) {
      var href = links[i].getAttribute('href') || '';
      var here = sheet ? href === '../special/reference.html#sheet=' + sheet : href === '../special/reference.html';
      links[i].classList.toggle('active', here);
    }
  }

  function show() {
    var main = document.querySelector('main.content');
    if (!main) {
      return;
    }
    if (main.getAttribute('data-own') === null) {
      main.setAttribute('data-own', main.innerHTML);       // the page's own text, to go back to
    }
    var found = SHEET.exec(window.location.hash);
    var sheet = found ? found[1] : null;
    markActive(main, sheet);
    if (!sheet) {
      if (main.classList.contains('sheet')) {
        main.innerHTML = main.getAttribute('data-own');
        main.classList.remove('sheet');
      }
      return;
    }
    main.classList.add('sheet');
    main.innerHTML = '';
    var frame = document.createElement('iframe');
    frame.className = 'sheet-frame';
    frame.src = sheet;
    frame.title = sheet;
    main.appendChild(frame);
    window.scrollTo(0, 0);
  }

  window.addEventListener('hashchange', show);
  document.addEventListener('DOMContentLoaded', show);
})();

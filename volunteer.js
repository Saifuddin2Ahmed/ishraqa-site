/* إشراقة · زر التطوع: يفتح الاستمارة داخل التطبيق، ومن لا يملك التطبيق يذهب إلى متجر جهازه. */
(function () {
  var ua = navigator.userAgent;
  var ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var android = /Android/i.test(ua);
  var play = 'https://play.google.com/store/apps/details?id=com.taeziz.ishraqa&referrer=utm_source%3Dvolunteer_page';
  var stores = document.getElementById('stores');
  document.querySelectorAll('.vo-go, .vo-go-role').forEach(function (a) {
    if (android) {
      a.href = 'intent://volunteer#Intent;scheme=ishraqa;package=com.taeziz.ishraqa;S.browser_fallback_url=' + encodeURIComponent(play) + ';end';
    } else if (ios) {
      a.href = 'ishraqa://volunteer';
      a.addEventListener('click', function () {
        setTimeout(function () { if (!document.hidden) stores.scrollIntoView(); }, 1800);
      });
    }
  });

  // الضوء الذي ينتقل في خلفية الافتتاحية: نقاط خافتة، وكل واحدة تضيء الأخرى
  var hero = document.querySelector('.vo-hero');
  if (hero) {
    var P = [[120,700],[300,540],[470,640],[610,430],[760,560],[880,330],[700,220],[430,300],[230,250]];
    var ns = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', 'vo-net');
    svg.setAttribute('viewBox', '0 0 1000 1000');
    svg.setAttribute('preserveAspectRatio', 'xMidYMid slice');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = '<defs><radialGradient id="vo-halo"><stop offset="0" stop-color="#FFE7B8" stop-opacity=".9"/><stop offset="1" stop-color="#F59E51" stop-opacity="0"/></radialGradient>' +
      '<linearGradient id="vo-line" x1="0" x2="1"><stop offset="0" stop-color="#F59E51"/><stop offset="1" stop-color="#FFE7B8"/></linearGradient></defs>';
    var step = 1.25, html = '';
    for (var i = 0; i < P.length; i++) {
      var d = (i * step).toFixed(2) + 's';
      if (i > 0) {
        var a = P[i - 1], b = P[i];
        var mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 - 70;
        var l = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) * 1.15);
        html += '<path class="a" style="--l:' + l + ';--d:' + ((i - 1) * step).toFixed(2) + 's" d="M' + a[0] + ' ' + a[1] + ' Q' + mx + ' ' + my + ' ' + b[0] + ' ' + b[1] + '"/>';
      }
      html += '<circle class="h" style="--d:' + d + '" cx="' + P[i][0] + '" cy="' + P[i][1] + '" r="42"/>';
      html += '<circle class="n" style="--d:' + d + '" cx="' + P[i][0] + '" cy="' + P[i][1] + '" r="5"/>';
    }
    svg.innerHTML += html;
    hero.insertBefore(svg, hero.querySelector('.wrap'));
  }
  var items = document.querySelectorAll('.rv');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' });
  items.forEach(function (e) { io.observe(e); });
})();

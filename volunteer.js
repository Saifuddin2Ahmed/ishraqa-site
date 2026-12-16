/* إشراقة · زر التطوع: يفتح الاستمارة داخل التطبيق، ومن لا يملك التطبيق يذهب إلى متجر جهازه. */
(function () {
  var ua = navigator.userAgent;
  var ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var android = /Android/i.test(ua);
  var play = 'https://play.google.com/store/apps/details?id=com.taeziz.ishraqa&referrer=utm_source%3Dvolunteer_page';
  var stores = document.getElementById('stores');
  document.querySelectorAll('.vo-go').forEach(function (a) {
    if (android) {
      a.href = 'intent://volunteer#Intent;scheme=ishraqa;package=com.taeziz.ishraqa;S.browser_fallback_url=' + encodeURIComponent(play) + ';end';
    } else if (ios) {
      a.href = 'ishraqa://volunteer';
      a.addEventListener('click', function () {
        setTimeout(function () { if (!document.hidden) stores.scrollIntoView(); }, 1800);
      });
    }
  });
  var items = document.querySelectorAll('.rv');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' });
  items.forEach(function (e) { io.observe(e); });
})();

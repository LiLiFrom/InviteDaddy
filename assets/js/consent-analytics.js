/*
 * InviteDaddy: cookie consent + Google Analytics 4 (Consent Mode v2, basic mode).
 *
 * Nothing is sent to Google and no analytics cookie is set until the visitor
 * clicks "Accept analytics". "Reject" keeps the site cookie-free. The choice is
 * stored in localStorage and asked again after 6 months.
 *
 * To change the choice later, any element with data-cookie-settings opens the
 * banner again (see privacy-policy.html, section 10).
 */
(function () {
  'use strict';

  // GA4 measurement ID (Admin -> Data streams -> Web). While it is the
  // placeholder, the script does nothing at all.
  var GA_ID = 'G-7QZ1NSE9EP';

  var STORAGE_KEY = 'id_cookie_consent';
  var MAX_AGE_MS = 182 * 24 * 60 * 60 * 1000; // about 6 months

  if (!/^G-[A-Z0-9]+$/.test(GA_ID) || GA_ID === 'G-XXXXXXXXXX') return;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;

  gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied'
  });

  var gaLoaded = false;
  function loadGA() {
    if (gaLoaded) return;
    gaLoaded = true;
    gtag('consent', 'update', { analytics_storage: 'granted' });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_ID);
  }

  function deleteGaCookies() {
    var host = location.hostname.replace(/^www\./, '');
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (name === '_ga' || name.indexOf('_ga_') === 0) {
        ['', '; domain=' + host, '; domain=.' + host].forEach(function (d) {
          document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d;
        });
      }
    });
  }

  function readChoice() {
    try {
      var v = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
      if (v && (v.value === 'granted' || v.value === 'denied') && Date.now() - v.at < MAX_AGE_MS) return v.value;
    } catch (e) { /* storage blocked or corrupt: treat as no choice */ }
    return null;
  }

  function saveChoice(value) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify({ value: value, at: Date.now() })); } catch (e) {}
  }

  var banner = null;

  function hideBanner() {
    if (banner && banner.parentNode) banner.parentNode.removeChild(banner);
    banner = null;
  }

  function choose(value) {
    saveChoice(value);
    hideBanner();
    if (value === 'granted') {
      loadGA();
    } else {
      gtag('consent', 'update', { analytics_storage: 'denied' });
      deleteGaCookies();
    }
  }

  function injectStyles() {
    if (document.getElementById('id-cc-style')) return;
    var st = document.createElement('style');
    st.id = 'id-cc-style';
    st.textContent =
      '.id-cc{position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:640px;margin:0 auto;' +
      'background:#fff;color:#1d1d1f;border:1px solid #d9d9de;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,.15);' +
      'padding:18px 20px;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}' +
      '.id-cc p{margin:0 0 12px}.id-cc a{color:inherit;text-decoration:underline}' +
      '.id-cc-actions{display:flex;gap:10px;flex-wrap:wrap}' +
      '.id-cc button{flex:1 1 160px;padding:10px 14px;border-radius:8px;border:1px solid #1d1d1f;' +
      'font:inherit;font-weight:600;cursor:pointer;background:#fff;color:#1d1d1f}' +
      '.id-cc button:focus-visible{outline:3px solid #2f6fed;outline-offset:2px}';
    document.head.appendChild(st);
  }

  function showBanner() {
    if (banner) return;
    injectStyles();
    banner = document.createElement('div');
    banner.className = 'id-cc';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-live', 'polite');
    banner.setAttribute('aria-label', 'Cookie consent');
    banner.innerHTML =
      '<p>We would like to use Google Analytics cookies to understand how visitors use this site. ' +
      'They are only set if you accept. See our <a href="/privacy-policy.html#cookies">privacy policy</a>.</p>' +
      '<div class="id-cc-actions">' +
      '<button type="button" data-cc="denied">Reject</button>' +
      '<button type="button" data-cc="granted">Accept analytics</button>' +
      '</div>';
    banner.addEventListener('click', function (e) {
      var v = e.target && e.target.getAttribute && e.target.getAttribute('data-cc');
      if (v) choose(v);
    });
    document.body.appendChild(banner);
  }

  document.addEventListener('click', function (e) {
    var el = e.target && e.target.closest ? e.target.closest('[data-cookie-settings]') : null;
    if (el) { e.preventDefault(); showBanner(); }
  });

  var choice = readChoice();
  if (choice === 'granted') {
    loadGA();
  } else if (choice === null) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', showBanner);
    } else {
      showBanner();
    }
  }
})();

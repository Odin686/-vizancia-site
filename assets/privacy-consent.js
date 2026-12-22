/*
 * Vizancia website measurement consent, v8. Google Consent Mode v2.
 * Synchronous denied defaults. Only the listed marketing pages may load
 * Google's tag after a separate adult choice. See scripts/privacy.test.mjs.
 */
(function () {
  'use strict';

  var GA4_ID = 'G-Z5P9FY92DE';
  var ADS_ID = 'AW-18320211414';
  // These destinations share a combined Google tag. Its current installation ID
  // is ADS_ID; the former standalone GA4 loader returns 404 after combination.
  var GTAG_SRC = 'https://www.googletagmanager.com/gtag/js?id=' + ADS_ID;
  var STORAGE_KEY = 'vizancia_consent_v2';
  var CHOICE_MAX_AGE = 180 * 24 * 60 * 60 * 1000;
  var LEGACY_KEY = 'vizancia_google_ads_consent';
  var POLICY_HREF = '/privacy.html#website-measurement';
  var GOOGLE_COOKIES = ['_ga', '_gid', '_gat', '_gcl_au', '_gcl_aw', '_gcl_gs'];
  var ENGAGEMENT_MS = 10000;
  var engagementTimer = null;
  var visibleSince = null;
  var visibleMs = 0;
  var engagementSent = false;
  var NOTICE_TEXT = 'Optional Google Analytics and Google Ads cookies measure visits and store clicks. ' +
    'Google receives page, device and IP information. No personalised ads. ' +
    'Under 18 or sharing a browser? Choose essential only. We remember your choice for 180 days. ';

  // dataLayer, gtag stub and the consent default come before anything else.
  window.dataLayer = window.dataLayer || [];
  if (typeof window.gtag !== 'function') {
    window.gtag = function () { window.dataLayer.push(arguments); };
  }
  function gtag() { window.gtag.apply(window, arguments); }

  gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied',
    functionality_storage: 'denied',
    personalization_storage: 'denied',
    security_storage: 'granted',
    wait_for_update: 500
  });

  // Global Privacy Control is a refusal that overrides everything, including a saved acceptance.
  var gpc = typeof navigator !== 'undefined' && navigator !== null && navigator.globalPrivacyControl === true;

  // The pre-September-13 preference is removed and never reused.
  try { window.localStorage.removeItem(LEGACY_KEY); } catch (error) { /* storage blocked */ }

  var measurementOn = false;
  var tagInjected = false;
  var publicOrigin = /^https:\/\/(?:www\.)?vizancia\.com$/.test(window.location.origin);
  // Use an allowlist so new pages, classroom activities and form pages are private by default.
  var canMeasure = publicOrigin && [
    '/', '/index.html', '/about.html', '/releases.html',
    '/parents/', '/parents/index.html', '/homeschool/', '/homeschool/index.html'
  ].indexOf(window.location.pathname) !== -1;
  var expiryTimer = null;
  window['ga-disable-' + GA4_ID] = true;

  // Stored choice helpers. Blocked storage behaves like "no choice yet".
  function readChoice() {
    if (gpc) return null;
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      if (!parsed || typeof parsed.accepted !== 'boolean') return null;
      // Keep old refusals. An earlier opt-in did not include the adult declaration.
      if (parsed.accepted && parsed.adultChoice !== true) return null;
      if (typeof parsed.savedAt !== 'number' || !isFinite(parsed.savedAt) ||
          parsed.savedAt > Date.now() || Date.now() - parsed.savedAt >= CHOICE_MAX_AGE) return null;
      return parsed;
    } catch (error) {
      return null;
    }
  }

  function saveChoice(accepted) {
    if (gpc || navigator.globalPrivacyControl === true || !canMeasure) return;
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({
        accepted: accepted === true, adultChoice: accepted === true, savedAt: Date.now()
      }));
    } catch (error) {
      // A failed refusal write must not leave an old saved acceptance behind.
      if (!accepted) {
        try { window.localStorage.removeItem(STORAGE_KEY); } catch (ignored) { /* storage blocked */ }
      }
    }
  }

  // Turn measurement on: consent update, then one gtag.js load and both config calls.
  function enableMeasurement() {
    if (!canMeasure || gpc || navigator.globalPrivacyControl === true) return;
    var saved = readChoice();
    if (!saved || !saved.accepted) return;
    scheduleExpiry(saved);
    window['ga-disable-' + GA4_ID] = false;
    measurementOn = true;
    gtag('consent', 'update', {
      ad_storage: 'granted',
      ad_user_data: 'granted',
      ad_personalization: 'denied',
      analytics_storage: 'granted'
    });
    if (tagInjected) { resumeEngagement(); return; }
    tagInjected = true;
    var script = document.createElement('script');
    script.async = true;
    script.src = GTAG_SRC;
    var head = document.head || (document.getElementsByTagName && document.getElementsByTagName('head')[0]) || document.documentElement;
    head.appendChild(script);
    gtag('js', new Date());
    gtag('config', GA4_ID, {
      allow_ad_personalization_signals: false,
      allow_google_signals: false,
      cookie_expires: 33696000,
      cookie_update: false
    });
    gtag('config', ADS_ID, { allow_ad_personalization_signals: false });
    resumeEngagement();
  }

  // Browsers cap individual timers at about 25 days. Re-read storage at
  // each checkpoint, on restore and before sending our own events.
  function scheduleExpiry(saved) {
    window.clearTimeout(expiryTimer);
    var remaining = saved.savedAt + CHOICE_MAX_AGE - Date.now();
    expiryTimer = window.setTimeout(refreshChoice, Math.min(remaining, 2147483647));
  }

  // Qualify an engaged visit after ten consented seconds while the page is visible.
  // Background time and time before consent do not count. Send once per document,
  // only to GA4; the account's custom-event rule supplies the imported Ads event.
  function pauseEngagement() {
    if (engagementTimer !== null) window.clearTimeout(engagementTimer);
    engagementTimer = null;
    if (visibleSince !== null) visibleMs += Math.max(0, Date.now() - visibleSince);
    visibleSince = null;
  }

  function resumeEngagement() {
    if (!measurementOn || engagementSent || document.visibilityState === 'hidden' || visibleSince !== null) return;
    visibleSince = Date.now();
    engagementTimer = window.setTimeout(function () {
      pauseEngagement();
      refreshChoice();
      if (!measurementOn || document.visibilityState === 'hidden') return;
      if (visibleMs < ENGAGEMENT_MS) { resumeEngagement(); return; }
      engagementSent = true;
      gtag('event', 'vizancia_engaged_visit', {
        send_to: GA4_ID,
        engagement_time_msec: visibleMs,
        transport_type: 'beacon'
      });
    }, Math.max(0, ENGAGEMENT_MS - visibleMs));
  }

  document.addEventListener('visibilitychange', function () {
    pauseEngagement();
    if (measurementOn) refreshChoice();
    resumeEngagement();
  });

  // Turn measurement off and expire the first-party Google cookies this site can control.
  function disableMeasurement() {
    pauseEngagement();
    visibleMs = 0;
    window.clearTimeout(expiryTimer);
    measurementOn = false;
    window['ga-disable-' + GA4_ID] = true;
    gtag('consent', 'update', {
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      analytics_storage: 'denied'
    });
    clearGoogleCookies();
    // A denied Consent Mode update alone can still permit cookieless pings.
    // Reload only after a tag was injected so the next document contains no Google code.
    if (tagInjected) window.location.reload();
  }

  function trim(value) { return String(value).replace(/^\s+|\s+$/g, ''); }

  function clearGoogleCookies() {
    var names = GOOGLE_COOKIES.slice();
    var raw = '';
    try { raw = document.cookie || ''; } catch (error) { raw = ''; }
    var parts = raw.split(';');
    for (var i = 0; i < parts.length; i++) {
      var name = trim(parts[i].split('=')[0]);
      if (/^_(?:ga|gat|gcl)_/.test(name) && names.indexOf(name) === -1) names.push(name);
    }
    var host = '';
    try { host = (window.location && window.location.hostname) || ''; } catch (error) { host = ''; }
    var domains = [''];
    if (host && !/^\d+(?:\.\d+){3}$/.test(host) && host !== 'localhost') {
      domains.push(host);
      var labels = host.split('.');
      if (labels.length > 2) domains.push(labels.slice(-2).join('.'));
    }
    var expiry = '; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';
    for (var n = 0; n < names.length; n++) {
      for (var d = 0; d < domains.length; d++) {
        try {
          document.cookie = names[n] + '=' + expiry + (domains[d] ? '; domain=' + domains[d] : '');
        } catch (error) { /* cookie access blocked */ }
      }
    }
  }

  // Store-click measurement. Nothing happens until measurement is on.
  function tagName(node) {
    return node && node.tagName ? String(node.tagName).toLowerCase() : '';
  }

  function closestAnchor(node) {
    while (node && node.nodeType !== 9) {
      if (tagName(node) === 'a' && node.getAttribute && node.getAttribute('href')) return node;
      node = node.parentNode;
    }
    return null;
  }

  function placementFor(anchor) {
    var explicit = anchor.getAttribute('data-placement');
    if (explicit) return explicit;
    var node = anchor.parentNode;
    while (node && node.nodeType !== 9) {
      var tag = tagName(node);
      if ((tag === 'section' || tag === 'header' || tag === 'footer' || tag === 'nav' || tag === 'main') && node.id) return node.id;
      node = node.parentNode;
    }
    return 'unknown';
  }

  // Count only our listings. Landing-page parameters and the store's
  // campaign attribution stay in the link, outside this custom event.
  function storeEventFor(href) {
    var url;
    try { url = new URL(href); } catch (error) { return null; }
    if (url.origin === 'https://apps.apple.com' &&
        /^\/(?:[a-z]{2}\/)?app\/(?:[^/]+\/)?id6759349861\/?$/i.test(url.pathname)) {
      return { name: 'app_store_click', url: 'https://apps.apple.com/ca/app/vizancia/id6759349861' };
    }
    if (url.origin === 'https://play.google.com' && url.pathname === '/store/apps/details' &&
        url.searchParams.get('id') === 'com.vizancia.app') {
      return { name: 'play_store_click', url: 'https://play.google.com/store/apps/details?id=com.vizancia.app' };
    }
    return null;
  }

  document.addEventListener('click', function (event) {
    if (measurementOn) refreshChoice();
    if (!measurementOn) return;
    var anchor = closestAnchor(event.target);
    if (!anchor) return;
    var href = anchor.href || anchor.getAttribute('href') || '';
    var store = storeEventFor(href);
    if (!store) return;
    // Ads imports these actions from GA4. Never dispatch a second conversion.
    gtag('event', store.name, {
      send_to: GA4_ID,
      link_url: store.url,
      placement: placementFor(anchor),
      transport_type: 'beacon'
    });
  }, true);

  // Notice UI. Built with createElement only; never takes focus.
  function removeNotice() {
    var notice = document.getElementById('privacy-notice');
    if (notice && notice.parentNode) notice.parentNode.removeChild(notice);
  }

  function makeButton(className, label, onClick) {
    var button = document.createElement('button');
    button.setAttribute('type', 'button');
    button.className = className;
    button.textContent = label;
    button.addEventListener('click', onClick);
    return button;
  }

  function renderNotice(fromLink) {
    if (gpc || !canMeasure || navigator.globalPrivacyControl === true) return;
    var existing = document.getElementById('privacy-notice');
    if (existing) {
      if (fromLink) {
        document.body.appendChild(existing);
        existing.scrollIntoView({ block: 'nearest' });
      }
      return;
    }
    if (!document.body) return;

    var notice = document.createElement('div');
    notice.id = 'privacy-notice';
    notice.className = 'privacy-notice';
    notice.setAttribute('role', 'region');
    notice.setAttribute('aria-label', 'Website measurement choice');

    var text = document.createElement('p');
    text.className = 'privacy-notice-text';
    text.appendChild(document.createTextNode(NOTICE_TEXT));
    var how = document.createElement('a');
    how.href = POLICY_HREF;
    how.textContent = 'How this works';
    text.appendChild(how);
    text.appendChild(document.createTextNode('.'));

    var actions = document.createElement('div');
    actions.className = 'privacy-notice-actions';
    actions.appendChild(makeButton('privacy-notice-decline', 'Essential only', function () {
      saveChoice(false);
      disableMeasurement();
      removeNotice();
    }));
    actions.appendChild(makeButton('privacy-notice-accept', 'I’m 18+ and accept', function () {
      saveChoice(true);
      enableMeasurement();
      if (!measurementOn) {
        var status = document.getElementById('privacy-status');
        if (!status) {
          status = document.createElement('p');
          status.id = 'privacy-status';
          status.setAttribute('role', 'status');
          notice.appendChild(status);
        }
        status.textContent = 'Measurement stays off because consent could not be confirmed.';
        return;
      }
      removeNotice();
    }));

    notice.appendChild(text);
    notice.appendChild(actions);
    // An in-flow choice never covers a focused control or a small screen.
    var main = document.getElementById('main-content');
    if (!fromLink && main && main.firstElementChild) {
      main.insertBefore(notice, main.firstElementChild.nextSibling);
    } else {
      document.body.appendChild(notice);
      if (fromLink) notice.scrollIntoView({ block: 'nearest' });
    }
  }

  // Persistent "Website privacy" link, appended once.
  function renderPrivacyLink() {
    if (document.getElementById('privacy-choices-button')) return;
    if (!document.body) return;
    var link = document.createElement('a');
    link.id = 'privacy-choices-button';
    link.className = 'privacy-choices-button';
    link.href = POLICY_HREF;
    link.textContent = 'Website privacy';
    if (!gpc && canMeasure) {
      link.addEventListener('click', function (event) {
        event.preventDefault();
        renderNotice(true);
      });
    }
    var choices = document.getElementById('website-choices') || document.createElement('div');
    choices.id = 'website-choices';
    choices.appendChild(link);
    if (!choices.parentNode) document.body.appendChild(choices);
  }

  function renderUi() {
    renderPrivacyLink();
    if (canMeasure && !gpc && !readChoice()) renderNotice(false);
  }

  // Apply a saved acceptance synchronously; defer only the UI.
  var choice = readChoice();
  if (choice && choice.accepted === true) enableMeasurement();
  else if (publicOrigin) clearGoogleCookies();

  // A refusal in another tab, or a restored page, must stop a previously loaded tag too.
  function refreshChoice() {
    gpc = navigator.globalPrivacyControl === true;
    var current = readChoice();
    if (!measurementOn) return;
    if (!current || !current.accepted) disableMeasurement();
    else scheduleExpiry(current);
  }
  window.addEventListener('storage', function (event) {
    if (event.key === STORAGE_KEY || event.key === null) refreshChoice();
  });
  window.addEventListener('pageshow', function (event) {
    if (event.persisted) refreshChoice();
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', renderUi, { once: true });
  } else {
    renderUi();
  }
}());

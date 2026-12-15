# Dual-Mode Browser Adapter (`ik-seo-geo-audit-pack`)

Browser checks are mandatory for:
1. **Live DOM Schema / JSON-LD** (never conclude Schema is missing from `curl` or raw HTML alone).
2. **Trackers × Privacy / Cookie Consent** (confirming active tracking scripts vs live Privacy Policy and consent banners).
3. **Google Search Console & Bing Webmaster UI** (full not-indexed URL lists when MCP/API does not expose them).
4. **SiteBehaviour (`https://web.sitebehaviour.com/a/dashboard`)** — **browser-only** (never invent an API call).
5. **Semdash (`https://seo.semdash.com/`)** and **4-system AI-visibility waves** (in clean guest/temporary mode, web search OFF).

## Select ONE Mode

### Mode A — Built-in Agent Browser
Use when running in **Antigravity** (browser subagent), **Claude Desktop** (built-in browser pane), or **Cursor** (built-in browser).
- Best for: public DOM inspection (JSON-LD, rendered H1/Entity Home, cookie banners, active tracker scripts, public legal pages) and guest/incognito AI-visibility waves.
- Limit: does not carry the user's logged-in cookies for GSC, Bing, Clarity, or SiteBehaviour unless the user logs in inside that pane.

### Mode B — User's Own Browser via Extension / Bridge
Use when the user operates via **Claude in Chrome**, **Codex browser extension**, or **IK Browser Bridge**.
- Best for: authenticated **Google Search Console**, **Bing Webmaster Tools**, **SiteBehaviour (`https://web.sitebehaviour.com/a/dashboard`)**, **Microsoft Clarity**, **GA4**, and **Semdash**.
- Rule: if a dashboard shows a login screen, **stop and ask the user to sign in manually** in that browser tab. Never type or read user passwords.

## Standard Live DOM Snippets (run inside the loaded page)

### 1. Live JSON-LD Schema Inspection
```js
(() => {
  const scripts = [...document.querySelectorAll('script[type="application/ld+json"]')];
  const parsed = scripts.map((s, i) => {
    try { return { index: i, valid: true, data: JSON.parse(s.textContent) }; }
    catch (e) { return { index: i, valid: false, error: String(e), raw: s.textContent.slice(0, 200) }; }
  });
  return { count: scripts.length, items: parsed };
})();
```

### 2. Active Trackers & Legal/Cookie Readiness
```js
(() => {
  const html = document.documentElement.innerHTML;
  const trackers = {
    ga4_gtag: /googletagmanager\.com\/gtag\/js|gtag\(|G-[A-Z0-9]+/i.test(html),
    gtm: /googletagmanager\.com\/gtm\.js|GTM-[A-Z0-9]+/i.test(html),
    clarity: /clarity\.ms\/tag/i.test(html),
    sitebehaviour: /sitebehaviour/i.test(html),
    meta_pixel: /connect\.facebook\.net|fbq\(/i.test(html),
    tiktok_pixel: /analytics\.tiktok\.com/i.test(html),
    hotjar: /static\.hotjar\.com/i.test(html)
  };
  const links = [...document.querySelectorAll('a[href]')].map(a => ({
    text: (a.textContent || '').trim(),
    href: a.href
  })).filter(l => /privacy|policy|cookie|terms|imprint|impressum|конфіденц|політик|оферт|умови/i.test(l.text + ' ' + l.href));
  const banner = !!document.querySelector('[id*="cookie" i], [class*="cookie" i], [id*="consent" i], [class*="consent" i], [aria-label*="cookie" i]');
  return { url: location.href, h1: (document.querySelector('h1')?.textContent || '').trim(), trackers, legal_links: links.slice(0, 15), cookie_banner_detected: banner };
})();
```

## Hard Safety Rules
- **CAPTCHA / Anti-Bot Gate:** NEVER solve, click through, wait out, or bypass any CAPTCHA or proof-of-work challenge. Stop immediately and ask the user.
- **Read-Only:** NEVER click "Request indexing", submit/remove sitemaps, alter DNS/WAF settings, or modify site content.

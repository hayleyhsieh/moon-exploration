import re
#!/usr/bin/env python3
"""Moon Exploration site builder.

Reads content/*.json (words, one file per language), data/events.json and data/site.json,
and writes a complete static website to dist/. Run:  python3 build.py
No third-party packages needed.
"""
import json, html, shutil, math, datetime, pathlib

ROOT = pathlib.Path(__file__).parent
DIST = ROOT / "dist"
import hashlib as _hl
ASSET_V = _hl.md5(b"".join((ROOT / p).read_bytes() for p in ("static/css/site.css", "static/js/site.js"))).hexdigest()[:8]
SITE = json.loads((ROOT / "data/site.json").read_text("utf-8"))
EVENTS = json.loads((ROOT / "data/events.json").read_text("utf-8"))["events"]
LANGS = ["en", "zh-hant", "ja"]
L = {k: json.loads((ROOT / f"content/{k}.json").read_text("utf-8")) for k in LANGS}
PAGES = ["", "story", "coaching", "workshops", "consulting", "speaking", "lego", "testimonials", "strengths", "enneagram", "unstuck", "improv", "breathwork", "dj-ice-bath", "events", "faq"]
KEY = {"": "home", "dj-ice-bath": "dj"}
TESTI = json.loads((ROOT / "data/testimonials.json").read_text("utf-8"))
MUSIC = json.loads((ROOT / "data/music.json").read_text("utf-8"))
TODAY = datetime.date.today().isoformat()
BASE = SITE["url"].rstrip("/")


def e(s):
    t = html.escape(str(s), quote=False)
    return t.replace("[[", '<span class="play">').replace("]]", "</span>")


def ea(s):
    return html.escape(str(s), quote=True)


def prefix(lang):
    return "" if lang == "en" else f"/{lang}"


def path(lang, slug=""):
    return f"{prefix(lang)}/" + (f"{slug}/" if slug else "")


def pkey(slug):
    return KEY.get(slug, slug)


# ---------- footprints on the moon (Hayley's own artwork: empty moon + 6 separate footprints) ----------
PRINTS = json.loads((ROOT / "data/prints.json").read_text("utf-8"))


def moon_art():
    imgs = "".join(
        f'<img class="print" data-i="{i}" src="/assets/print-{i}.png" alt="" '
        f'style="left:{p["left"]}%;top:{p["top"]}%;width:{p["w"]}%;height:{p["h"]}%">'
        for i, p in enumerate(PRINTS))
    return ('<span class="moon-art" role="img" aria-label="Footprints on the moon">'
            '<img class="moon-base" src="/assets/moon-flat.png" width="720" height="720" alt="">' + imgs + '</span>')



ICONS = {
 "LinkedIn": '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="3" width="26" height="26" rx="6" fill="currentColor"/><g fill="#0b0c10"><rect x="8" y="13" width="3.6" height="11"/><circle cx="9.8" cy="9.4" r="2.1"/><path d="M14 13h3.4v1.6c.6-1.1 1.9-1.9 3.6-1.9 3 0 3.7 2 3.7 4.6V24h-3.6v-5.4c0-1.3-.1-2.7-1.7-2.7s-1.8 1.300-1.800 2.700V24H14z"/></g></svg>',
 "Instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"/></svg>',
 "Threads": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M18.263 11.097c-.03-3.486-1.92-5.586-5.111-5.586-2.13 0-3.922.963-4.863 2.499l2.062 1.438c.535-.843 1.272-1.543 2.628-1.543 1.528 0 2.318.85 2.544 2.431a15 15 0 0 0-2.236-.173c-4.125 0-6.068 1.867-6.068 4.336s1.943 3.99 4.804 3.99c3.139 0 5.013-2.115 5.781-4.735.798.361 1.348 1.204 1.348 2.47 0 3.387-3.907 5.232-7.22 5.232-4.885 0-8.077-3.207-8.077-8.424 0-6.392 4.223-10.487 9.9-10.487 3.808 0 5.69 1.671 6.97 3.914l2.108-1.475C21.44 2.078 18.331 0 13.663 0 6.227 0 1.168 5.277 1.168 12.934c0 7 4.953 11.066 10.856 11.066 4.878 0 9.809-2.846 9.809-7.716 0-2.545-1.46-4.231-3.569-5.187m-6.33 4.855c-1.077 0-2.026-.512-2.026-1.453 0-1.483 1.822-1.934 3.606-1.934.678 0 1.34.045 1.927.173-.422 1.927-1.671 3.215-3.508 3.214Z"/></svg>',
 "YouTube": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg>',
 "TikTok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg>',
 "DJ Ice Bath": '<img src="/assets/dj-logo-icon.png" alt="" width="32" height="32">',
 "WhatsApp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>',
 "LINE": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>',
 "WeChat": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8.691 2.188C3.891 2.188 0 5.476 0 9.53c0 2.212 1.17 4.203 3.002 5.55a.59.59 0 0 1 .213.665l-.39 1.48c-.019.07-.048.141-.048.213 0 .163.13.295.29.295a.326.326 0 0 0 .167-.054l1.903-1.114a.864.864 0 0 1 .717-.098 10.16 10.16 0 0 0 2.837.403c.276 0 .543-.027.811-.05-.857-2.578.157-4.972 1.932-6.446 1.703-1.415 3.882-1.98 5.853-1.838-.576-3.583-4.196-6.348-8.596-6.348zM5.785 5.991c.642 0 1.162.529 1.162 1.18a1.17 1.17 0 0 1-1.162 1.178A1.17 1.17 0 0 1 4.623 7.17c0-.651.52-1.18 1.162-1.18zm5.813 0c.642 0 1.162.529 1.162 1.18a1.17 1.17 0 0 1-1.162 1.178 1.17 1.17 0 0 1-1.162-1.178c0-.651.52-1.18 1.162-1.18zm5.34 2.867c-1.797-.052-3.746.512-5.28 1.786-1.72 1.428-2.687 3.72-1.78 6.22.942 2.453 3.666 4.229 6.884 4.229.826 0 1.622-.12 2.361-.336a.722.722 0 0 1 .598.082l1.584.926a.272.272 0 0 0 .14.047c.134 0 .24-.111.24-.247 0-.06-.023-.12-.038-.177l-.327-1.233a.582.582 0 0 1-.023-.156.49.49 0 0 1 .201-.398C23.024 18.48 24 16.82 24 14.98c0-3.21-2.931-5.837-6.656-6.088V8.89c-.135-.01-.27-.027-.407-.03zm-2.53 3.274c.535 0 .969.44.969.982a.976.976 0 0 1-.969.983.976.976 0 0 1-.969-.983c0-.542.434-.982.97-.982zm4.844 0c.535 0 .969.44.969.982a.976.976 0 0 1-.969.983.976.976 0 0 1-.969-.983c0-.542.434-.982.969-.982z"/></svg>',
 "Spotify": '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="#1ed760"/><path d="M8.500 12c5-1.500 10.500-1 15 1.500M9.300 16.300c4.200-1.200 8.500-.8 12.500 1.300M10 20.500c3.400-.9 6.500-.6 9.500 1" fill="none" stroke="#0b0c10" stroke-width="2.200" stroke-linecap="round"/></svg>',
 "Apple Music": '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="#fa2d48"/><path d="M13 22.500V11.500l9-2v10.500" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><circle cx="11.300" cy="22.500" r="2.200" fill="#fff"/><circle cx="20.300" cy="20.500" r="2.200" fill="#fff"/></svg>',
 "YouTube Music": '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="#ff0033"/><circle cx="16" cy="16" r="8" fill="none" stroke="#fff" stroke-width="1.800"/><path d="M14 12.500l5.500 3.500-5.500 3.500z" fill="#fff"/></svg>',
 "Search": '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="14" cy="14" r="8" fill="none" stroke="currentColor" stroke-width="3"/><path d="M20 20l8 8" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
 "Email": '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="3.500" y="7" width="25" height="18" rx="3.500" fill="none" stroke="currentColor" stroke-width="2.800"/><path d="M5 10l11 8 11-8" fill="none" stroke="currentColor" stroke-width="2.800" stroke-linejoin="round"/></svg>',
}


def icon_link(name, url, ext=True):
    t = ' target="_blank" rel="noopener me"' if ext else ""
    return f'<a class="ic-link" href="{ea(url)}"{t} aria-label="{ea(name)}" title="{ea(name)}">{ICONS[name]}</a>'


# ---------- structured data ----------
def org_graph(lang):
    c = L[lang]
    same = [s["url"] for s in SITE["socials"] if s["url"]]
    org = {
        "@type": ["Organization", "ProfessionalService"],
        "@id": f"{BASE}/#org",
        "name": "Moon Exploration",
        "legalName": "Moon Exploration Pte. Ltd.",
        "url": BASE + "/",
        "logo": f"{BASE}/assets/moon-mark.png",
        "image": f"{BASE}/assets/hayley.jpg",
        "description": "Executive coaching, team workshops and business and people strategy consulting for ambitious people, teams and businesses, led by Hayley Hsieh, a former Google, BCG and Sony strategist. Available in English, Mandarin Chinese and Japanese.",
        "foundingDate": SITE["founded"],
        "identifier": SITE["uen"],
        "email": SITE["email"],
        "telephone": "+" + SITE["whatsapp"],
        "founder": {"@id": f"{BASE}/#hayley"},
        "areaServed": ["Singapore", "Taiwan", "Japan", "Worldwide"],
        "availableLanguage": ["English", "Chinese (Traditional, Taiwan)", "Japanese"],
        "knowsAbout": ["Executive coaching", "Leadership coaching", "Career transition coaching", "Team workshops", "LEGO Serious Play facilitation", "CliftonStrengths", "Enneagram", "Business strategy consulting", "Go-to-market strategy", "Overseas expansion for SMEs", "Organization and relationship systems coaching"],
        "sameAs": same,
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "1:1 executive and personal growth coaching", "url": f"{BASE}{path('en','coaching')}"}},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Team workshops and team coaching", "url": f"{BASE}{path('en','workshops')}"}},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Business and people strategy consulting", "url": f"{BASE}{path('en','consulting')}"}}]},
    }
    person = {
        "@type": "Person",
        "@id": f"{BASE}/#hayley",
        "name": "Hayley Hsieh",
        "alternateName": ["謝宛蓉", "シェ・ヘイリー"],
        "jobTitle": "Founder, Executive Coach & Business Consultant",
        "url": BASE + "/",
        "image": f"{BASE}/assets/hayley.jpg",
        "worksFor": {"@id": f"{BASE}/#org"},
        "knowsLanguage": ["en", "zh-TW", "ja"],
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": "National Taiwan University"}, {"@type": "CollegeOrUniversity", "name": "Waseda University"}],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": "ICF Associate Certified Coach (ACC)"}, {"@type": "EducationalOccupationalCredential", "name": "Gallup CliftonStrengths Coach"}, {"@type": "EducationalOccupationalCredential", "name": "Certified Advanced LEGO Serious Play Facilitator"}],
        "description": "Executive coach, facilitator and business consultant with 18+ years across Google, BCG and Sony. Based in Singapore; works in English, Mandarin Chinese and Japanese.",
        "sameAs": same,
    }
    return [org, person]


def event_ld(ev, lang):
    d = {"@type": "Event", "name": ev["title"][lang], "startDate": ev["date"],
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": {"@type": "Place", "name": ev["place"][lang]},
         "description": ev["desc"][lang], "organizer": {"@id": f"{BASE}/#org"}}
    if ev.get("link"):
        d["url"] = ev["link"]
    return d


FONTS = {
    "en": "family=Montserrat:wght@400;500;600;700&family=Allerta+Stencil&family=MuseoModerno:wght@500;600&family=Cinzel:wght@600;700&family=Quicksand:wght@500;700",
    "zh-hant": "family=Montserrat:wght@400;500;600;700&family=Allerta+Stencil&family=MuseoModerno:wght@500;600&family=Cinzel:wght@600;700&family=Quicksand:wght@500;700&family=Noto+Sans+TC:wght@400;500;700",
    "ja": "family=Montserrat:wght@400;500;600;700&family=Allerta+Stencil&family=MuseoModerno:wght@500;600&family=Cinzel:wght@600;700&family=Quicksand:wght@500;700&family=Noto+Sans+JP:wght@400;500;700",
}

def lead_html(sub):
    """Split the hero intro before its last sentence so it reads as two short lines."""
    t = sub.strip()
    if '。' in t[:-1]:
        i = t.rfind('。', 0, len(t) - 1) + 1
    else:
        i = t.rfind('. ', 0, len(t) - 1)
        i = i + 1 if i != -1 else -1
    if i <= 0:
        return e(t)
    a, b = t[:i].strip(), t[i:].strip()
    def keep(x):
        x = e(x)
        for w in ('工作了 18 年多', '信頼をつくる', 'ビジネスコンサルタント', 'コンサルタント', 'チーム', 'お手伝い', '團隊', '公司', '教練', '顧問'):
            x = x.replace(w, f'<span class="nw">{w}</span>')
        return x
    return f'<span class="lead-a">{keep(a)}</span> <span class="lead-b">{keep(b)}</span>'

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='30' fill='%23f6c566'/%3E%3Cg fill='%233b2d1c'%3E%3Cellipse cx='24' cy='40' rx='4' ry='6' transform='rotate(40 24 40)'/%3E%3Cellipse cx='40' cy='24' rx='4' ry='6' transform='rotate(40 40 24)'/%3E%3C/g%3E%3C/svg%3E"


def head(lang, slug, extra_ld=None):
    c = L[lang]
    pg = c["pages"][pkey(slug)]
    url = BASE + path(lang, slug)
    alts = "".join(f'<link rel="alternate" hreflang="{ea(L[x]["htmlLang"].replace("-TW",""))}" href="{BASE}{path(x, slug)}">' for x in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}{path("en", slug)}">'
    graph = org_graph(lang) + [
        {"@type": "WebSite", "@id": f"{BASE}/#website", "url": BASE + "/", "name": "Moon Exploration", "publisher": {"@id": f"{BASE}/#org"}, "inLanguage": ["en", "zh-Hant", "ja"]},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": pg["title"], "description": pg["desc"], "inLanguage": c["htmlLang"], "isPartOf": {"@id": f"{BASE}/#website"}, "about": {"@id": f"{BASE}/#org"}, "primaryImageOfPage": f"{BASE}/assets/hayley.jpg"},
    ]
    if extra_ld:
        graph += extra_ld
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    ogl = "".join(f'<meta property="og:locale:alternate" content="{L[x]["locale"]}">' for x in LANGS if x != lang)
    return f"""<!DOCTYPE html>
<html lang="{c['htmlLang']}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(pg['title'])}</title>
<meta name="description" content="{ea(pg['desc'])}">
<link rel="canonical" href="{url}">
{alts}
<meta name="theme-color" content="#0a0b10">
<meta property="og:type" content="website"><meta property="og:site_name" content="Moon Exploration">
<meta property="og:title" content="{ea(pg['title'])}"><meta property="og:description" content="{ea(pg['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/og-v2.jpg"><meta property="og:locale" content="{c['locale']}">{ogl}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{FONTS[lang]}&display=swap">
<link rel="stylesheet" href="/css/site.css?v={ASSET_V}">
<script>document.documentElement.className='js'</script>
<script type="application/ld+json">{ld}</script>
</head>"""


def _nwt(s):
    for tail in ("LEGO® Coaching", "とレゴ® コーチング", "與樂高®教練對話"):
        s = s.replace(tail, f'<span class="nwb">{tail}</span>')
    return s


def header(lang, slug):
    c = L[lang]
    n = c["nav"]
    p = lambda s: path(lang, s)
    cur = lambda s: ' aria-current="page"' if s == slug else ""
    f_ = c["footer"]
    SUBS = n.get("sub", {})
    def dd(label, items):
        links = "".join(f'<a href="{h}"{(" class=%snav-dj%s" % (chr(34), chr(34))) if cls else ""}{cur(sl) if sl else ""}>{_nwt(e(t))}{(chr(60) + "small class=%sdd-sub%s>" % (chr(34), chr(34)) + e(SUBS[sl]) + chr(60) + "/small>") if sl in SUBS else ""}</a>' for h, t, sl, cls in items)
        return f'<div class="dropdown"><button class="dd-btn" aria-expanded="false" aria-haspopup="true">{e(label)} <span aria-hidden="true">▾</span></button><div class="dd-menu">{links}</div></div>'
    g_story = dd(n["story"], [(p("story"), n["storyWho"], "story", False), (p("story") + "#why", c["story"]["tabWhy"], None, False), (p("story") + "#moons", c["story"]["moonsH"], None, False)])
    g_work = dd(n["services"], [(p(x), n[x], x, False) for x in ("coaching", "workshops", "consulting", "speaking")])
    g_tools = dd(f_["gB"], [(p(x), n[x], x, False) for x in ("lego", "unstuck", "strengths", "enneagram", "improv", "breathwork")])
    g_more = dd(f_["gC"], [(p("testimonials"), n["testimonials"], "testimonials", False), (p("dj-ice-bath"), n["dj"], "dj-ice-bath", True), (p("events"), n["events"], "events", False), (p("faq"), n["faq"], "faq", False), ("#contact", f_["connect"], None, False)])
    langs = "".join(
        f'<a href="{path(x, slug)}" hreflang="{ea(L[x]["htmlLang"])}" lang="{ea(L[x]["htmlLang"])}"{" aria-current=\"true\"" if x == lang else ""}>{e(L[x]["label"])}</a>'
        for x in LANGS)
    _full = {"en": "English", "zh-hant": "繁體中文", "ja": "日本語"}
    langs_full = "".join(
        f'<a href="{path(x, slug)}" hreflang="{ea(L[x]["htmlLang"])}" lang="{ea(L[x]["htmlLang"])}"{" aria-current=\"true\"" if x == lang else ""}>{e(_full[x])}</a>'
        for x in LANGS)
    return f"""<body class="page-{pkey(slug)}">
<a class="skip-link" href="#main">{e(n['skip'])}</a>
<div class="moonrise" aria-hidden="true"></div>
<header class="site-header">
<a class="brand" href="{p('')}" aria-label="Moon Exploration"><img class="brand-logo" src="/assets/logo-wide.png" alt="Moon Exploration" height="44"></a>
<div class="lang-m"><button class="lang-btn" type="button" aria-expanded="false" aria-label="{ea(c['footer']['langs'])}" title="{ea(c['footer']['langs'])}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.8 2.6 4.2 5.8 4.2 9.5s-1.4 6.9-4.2 9.5c-2.8-2.6-4.2-5.8-4.2-9.5S9.2 5.1 12 2.5z"/></svg></button><div class="lang-pop" role="group" aria-label="{ea(c['footer']['langs'])}" hidden>{langs_full}</div></div>
<button class="nav-toggle" aria-expanded="false" aria-controls="nav"><span class="sr-only">{e(n['menu'])}</span><span class="bars"></span></button>
<nav id="nav" class="nav" aria-label="Main">
<div class="nav-head"><a class="nav-home" href="{p('')}" aria-label="Moon Exploration"><img class="nav-logo" src="/assets/logo-wide.png" alt="" height="34"></a><a class="nav-talk" href="{SITE['booking']}" target="_blank" rel="noopener" aria-label="{ea(n['book'])}">{e(n.get('bookShort', n['book']))}</a><button type="button" class="nav-close" aria-label="{ea(n['close'])}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
{g_story}
{g_work}
{g_tools}
{g_more}
<div class="nav-top"><div class="langs" role="group" aria-label="{ea(c['footer']['langs'])}">{langs}</div>
<a class="btn btn-big btn-book nav-book" href="{SITE['booking']}" target="_blank" rel="noopener">{e(n['book'])}</a>
<div class="ts-ctl" role="group" aria-label="{ea(n['textSize'])}">{''.join(f'<button type="button" data-size="{i}" aria-pressed="false" aria-label="{ea(n["textSize"])}: {ea(n["ts"][i])}">A</button>' for i in range(3))}</div>
<button class="ts-cycle" type="button" data-size-cycle aria-label="{ea(n['textSize'])}" title="{ea(n['textSize'])}">Aa</button>
<button class="search-btn" type="button" data-search aria-label="{ea(n['search'])}" title="{ea(n['search'])}">{ICONS['Search']}<span class="search-label">{e(n['search'])}</span></button></div>
</nav>
<div class="nav-scrim" aria-hidden="true"></div>
<a class="btn btn-small btn-book hdr-book" href="{SITE['booking']}" target="_blank" rel="noopener" title="{ea(n['book'])}">{e(n.get('bookShort', n['book']))}</a>
</header>
<main id="main">"""


def footer(lang):
    c = L[lang]
    f = c["footer"]
    n = c["nav"]
    p = lambda s: path(lang, s)
    order = ["LinkedIn", "Instagram", "Threads", "YouTube", "TikTok", "DJ Ice Bath"]
    soc = "".join(icon_link(s["name"], s["url"]) for n_ in order for s in SITE["socials"] if s["name"] == n_ and s["url"])
    con = icon_link("WhatsApp", f"https://wa.me/{SITE['whatsapp']}")
    if SITE.get("line_url"):
        con += icon_link("LINE", SITE["line_url"])
    con += icon_link("WeChat", "/wechat/", False)
    con += icon_link("Email", f"mailto:{SITE['email']}", False)
    return f"""</main>
<footer class="site-footer">
<div class="foot-grid">
<div><a class="brand" href="{p('')}"><img class="brand-logo" src="/assets/logo-wide.png" alt="Moon Exploration" height="44"></a><p class="muted tagline">{e(f['tag'])}</p></div>
<div class="foot-explore"><div><h3>{e(n['story'])}</h3><ul><li><a href="{p('story')}">{e(n['storyWho'])}</a></li><li><a href="{p('story')}#why">{e(c['story']['tabWhy'])}</a></li><li><a href="{p('story')}#moons">{e(c['story']['moonsH'])}</a></li></ul></div><div><h3>{e(f['gA'])}</h3><ul><li><a href="{p('coaching')}">{e(n['coaching'])}</a></li><li><a href="{p('workshops')}">{e(n['workshops'])}</a></li><li><a href="{p('consulting')}">{e(n['consulting'])}</a></li><li><a href="{p('speaking')}">{e(n['speaking'])}</a></li></ul></div><div><h3>{e(f['gB'])}</h3><ul><li><a href="{p('lego')}">{_nwt(e(n['lego']))}</a></li><li><a href="{p('unstuck')}">{e(n['unstuck'])}</a></li><li><a href="{p('strengths')}">{e(n['strengths'])}</a></li><li><a href="{p('enneagram')}">{e(n['enneagram'])}</a></li><li><a href="{p('improv')}">{e(n['improv'])}</a></li><li><a href="{p('breathwork')}">{e(n['breathwork'])}</a></li></ul></div><div><h3>{e(f['gC'])}</h3><ul><li><a href="{p('testimonials')}">{e(n['testimonials'])}</a></li><li><a href="{p('dj-ice-bath')}">{e(n['dj'])}</a></li><li><a href="{p('events')}">{e(n['events'])}</a></li><li><a href="{p('faq')}">{e(n['faq'])}</a></li></ul></div></div>
<div id="contact"><h3>{e(f['connect'])}</h3><div class="soc">{con}</div><h3>{e(f['follow'])}</h3><div class="soc">{soc}</div></div>
</div>
<div class="a11y"><p><b>{e(c['a11y']['h'])}.</b> {e(c['a11y']['p'])}</p><div class="a11y-btns"><button type="button" class="btn btn-ghost btn-small" data-toggle="calm" aria-pressed="false" data-on="{ea(c['a11y']['calmOn'])}" data-off="{ea(c['a11y']['calm'])}">{e(c['a11y']['calm'])}</button><button type="button" class="btn btn-ghost btn-small" data-toggle="bigtext" aria-pressed="false" data-on="{ea(c['a11y']['bigOn'])}" data-off="{ea(c['a11y']['big'])}">{e(c['a11y']['big'])}</button></div></div>
<p class="legal">{e(f['legal'])}<br>{e(f['lego'])}</p>
</footer>
<dialog id="sitesearch" aria-labelledby="ss-h"><form method="dialog" class="ss-top"><h2 id="ss-h">{e(c['nav']['searchH'])}</h2><button class="ss-close" aria-label="{ea(c['nav']['close'])}">✕</button></form><input id="ss-q" type="search" placeholder="{ea(c['nav']['searchPh'])}" aria-label="{ea(c['nav']['searchH'])}" autocomplete="off"><p class="ss-hint">{e(c['nav']['searchHint'])} <button type="button" data-q="{ea(c['nav']['coaching'])}">{e(c['nav']['coaching'])}</button> <button type="button" data-q="{ea(c['nav']['speaking'])}">{e(c['nav']['speaking'])}</button> <button type="button" data-q="LEGO">LEGO®</button> <button type="button" data-q="ADHD">ADHD</button></p><ul id="ss-r" class="ss-r" aria-live="polite"></ul><p id="ss-none" class="ss-none" hidden>{e(c['nav']['searchNone'])} <a class="btn btn-small btn-book" href="{SITE['booking']}" target="_blank" rel="noopener">{e(c['nav']['searchBook'])}</a> <a class="btn btn-ghost btn-small" href="https://wa.me/{SITE['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a></p></dialog>
<script>window.SEARCH_URL="/search-{lang}.json";</script>
<script src="/js/site.js?v={ASSET_V}" defer></script>
</body></html>"""


CUR = [""]
REL = {"improv": ["coaching", "workshops", "lego"], "breathwork": ["coaching", "workshops", "lego"], "coaching": ["lego", "strengths", "testimonials"], "workshops": ["lego", "unstuck", "speaking"], "consulting": ["workshops", "story", "testimonials"], "speaking": ["workshops", "unstuck", "story"], "lego": ["coaching", "workshops", "testimonials"], "strengths": ["enneagram", "coaching", "workshops"], "enneagram": ["strengths", "coaching", "workshops"], "unstuck": ["coaching", "workshops", "lego"], "testimonials": ["coaching", "workshops", "speaking"], "story": ["coaching", "consulting", "dj-ice-bath"], "dj-ice-bath": ["story", "events", "coaching"], "events": ["workshops", "speaking", "lego"], "faq": ["coaching", "workshops", "consulting"], "": ["lego", "speaking", "faq"]}
RELI = {"improv": "🎭", "breathwork": "🧘", "coaching": "🌝", "workshops": "🧱", "consulting": "🚀", "speaking": "🎤", "lego": "🧱", "strengths": "💪", "enneagram": "🔮", "unstuck": "🧭", "testimonials": "⭐", "story": "🌙", "dj-ice-bath": "🎧", "events": "📅", "faq": "💬"}


def related(lang):
    r = L[lang]["related"]
    n = L[lang]["nav"]
    items = ""
    for s in REL.get(CUR[0], []):
        key = {"dj-ice-bath": "dj"}.get(s, s)
        items += f'<a class="brick" href="{path(lang, s)}"><h3 class="ic-t"><span class="ic" aria-hidden="true">{RELI[s]}</span><span class="ic-tx">{e(n[key])}</span></h3><p>{e(r["blurb"][key])}</p><span class="more">{e(n["more"])} →</span></a>'
    return f'<section class="section related"><div class="wrap"><h2 class="reveal">{e(r["h"])}</h2><p class="muted reveal">{e(r["sub"])}</p><div class="grid3">{items}</div></div></section>'


def cta(lang, text=None, sub=None, rel=True):
    c = L[lang]
    t = text or c["nav"]["ctaDefault"]
    _h = e(t)
    _p = t.rsplit(" ", 1)
    if len(_p) == 2 and _p[1] and not _p[1].isalnum() and ord(_p[1][0]) > 0x2190:
        _h = f'{e(_p[0])} <span aria-hidden="true">{_p[1]}</span>'
    return f'<section class="cta-band reveal"><div class="wrap"><h2>{_h}</h2>{f"<p>{e(sub)}</p>" if sub else ""}<a class="btn btn-big btn-book" href="{SITE["booking"]}" target="_blank" rel="noopener">{e(c["nav"]["book"])}</a></div></section>' 


def page_hero(title, lead, kicker="Moon Exploration"):
    return f'<section class="page-hero"><canvas id="stars" aria-hidden="true"></canvas><div class="wrap"><p class="kicker">{e(kicker)}</p><h1>{e(title).replace(chr(10), "<br>")}</h1><p class="lead">{e(lead).replace(chr(10)+chr(10), "<br><br>").replace(chr(10), "<br>")}</p></div></section>'


def upcoming(lang):
    return [x for x in EVENTS if x["date"] >= TODAY]


def fmt_date(d, lang):
    dt = datetime.date.fromisoformat(d)
    if lang == "en":
        return dt.strftime("%-d %b %Y"), dt.strftime("%b").upper(), str(dt.day)
    if lang == "zh-hant":
        return f"{dt.year} 年 {dt.month} 月 {dt.day} 日", f"{dt.month} 月", str(dt.day)
    return f"{dt.year}年{dt.month}月{dt.day}日", f"{dt.month}月", str(dt.day)


def _evnb(h):
    for t in ("遇見新的你", "台北西門町", "（台北・西門町）", "（新年發發發）", "（新年發發）"):
        h = h.replace(t, f'<span class="nwb">{t}</span>')
    return h


def event_card(ev, lang, c, video=False):
    full, mon, day = fmt_date(ev["date"], lang)
    link = f'<a class="more" href="{ea(ev["link"])}" target="_blank" rel="noopener">{e(c["next"]["register"])} →</a>' if ev.get("link") else ""
    if ev.get("status"):
        link += f'<span class="status">{e(ev["status"][lang])}</span>'
    if ev.get("map"):
        link += f'<a class="more" href="{ea(ev["map"])}" target="_blank" rel="noopener">{e(c["events"]["map"])} →</a>'
    link = f'<div class="ev-actions">{link}</div>'
    vid = ""
    if video and ev.get("video"):
        cap = c["events"]["promo"]
        vid = f'<figure class="ev-video"><div class="snap r1"><iframe src="https://www.youtube-nocookie.com/embed/{ev["video"]}?rel=0&amp;playsinline=1" title="{ea(ev["title"][lang])} – {ea(cap)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption>{e(cap)}</figcaption></figure>'
    ida = f' id="{ev["id"]}"' if ev.get("id") else ""
    return f"""<article class="event"{ida} data-date="{ev['date']}"><div class="date" aria-hidden="true"><span>{mon}</span><b>{day}</b></div><div><h3>{_evnb(e(ev['title'][lang]))}</h3><p class="meta"><time datetime="{ev['date']}">{e(full)}</time> · {e(ev['time'])} · {_evnb(e(ev['place'][lang]))}</p><p>{_evnb(e(ev['desc'][lang]))}</p>{link}{vid}</div></article>"""


# ---------- pages ----------
def build_home(lang):
    c = L[lang]
    h, p = c["hero"], lambda s: path(lang, s)
    N = len(PRINTS)
    quest = "".join(f'<a class="card quest-card tilt reveal" href="{p(q["k"])}"><h3 class="ic-t"><span class="ic" aria-hidden="true">{q["icon"]}</span><span class="ic-tx">{e(q["t"])}</span></h3><p>{e(q["d"])}</p><span class="more">{e(q["cta"])} →</span></a>' for q in c["quest"]["cards"])
    stats = "".join(f'<div class="stat reveal"><b>{e(s["n"])}</b><span>{e(s["l"])}</span></div>' for s in c["stats"])
    TG = ["self", "self", "play", "play", "body", "self", "play", "tog", "tog", "play"]  # by toolkit item order
    def _tool(i, t):
        g = t.get("g", "play")
        op = f'<a class="brick tilt reveal tg-{g}" href="{p(t["k"])}">' if t.get("k") else f'<div class="brick tilt reveal tg-{g}">'
        return op + f'<h3 class="ic-t"><span class="ic" aria-hidden="true">{t["e"]}</span><span class="ic-tx">{e(t["t"])}</span></h3><p>{e(t["d"])}</p>' + (f'<span class="more">{e(c["nav"]["more"])} →</span></a>' if t.get("k") else "</div>")
    tools = "".join(_tool(i, t) for i, t in enumerate(c["toolkit"]["items"]))
    _lg = c["toolkit"]["legend"]
    tlegend = '<ul class="tg-legend reveal" aria-label="Colour guide">' + "".join(f'<li class="tg-{g}">{e(x)}</li>' for g, x in zip(["self", "play", "body", "tog"], _lg)) + "</ul>"
    chips = "".join(f"<li>{e(x)}</li>" for x in c["meet"]["chips"])
    creds = "".join(f"<li>{e(x)}</li>" for x in c["intro"]["creds"])
    up = upcoming(lang)[:3]
    ev_html = "".join(event_card(x, lang, c) for x in up) or f'<p class="muted">{e(c["next"]["none"])}</p>'
    _C = TESTI["coaching"]
    _home = {"en": [0, 16, 17, 1], "zh-hant": [17, 0, 1, 2], "ja": [16, 0, 1, 2]}[lang]
    testi = "".join(tcard(_C[i]) for i in _home)
    trust = "".join(f"<li>{e(x)}</li>" for x in c["testi"]["trustList"])
    g = c["glance"]
    grows = "".join(f'<a class="glance-row reveal" href="{p(r["k"])}"><span class="g-main"><b><span class="g-ic" aria-hidden="true">{r["e"]}</span> {e(r["t"])}</b><span>{e(r["d"]).replace("はっきりした計画を、","\u2060".join("はっきりした計画を、"))}</span></span><span class="g-go">{e(g["more"])} →</span></a>' for r in g["rows"])
    glance = f"""<section class="section glance" id="glance"><div class="wrap"><p class="kicker reveal">{e(g['k'])}</p><h2 class="reveal">{e(g['h'])}</h2><div class="glance-list">{grows}</div><p class="glance-cred reveal">{e(g['cred'])}</p><p class="glance-langs reveal">{e(g['langs'])}</p><a class="btn btn-book reveal" href="{SITE['booking']}" target="_blank" rel="noopener">{e(g['cta'])}</a></div></section>"""
    steps = "".join(f'<li class="step reveal"><span class="ic" aria-hidden="true">{s["i"]}</span><div><h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></div></li>' for s in c["how"]["steps"])
    hero = f"""<section class="hero" id="top" data-steps="{N}"><canvas id="stars" aria-hidden="true"></canvas><div class="hero-stage">
<div class="moon" aria-hidden="true">{moon_art()}</div>
<div class="intro">
<p class="hero-quote">“{h['quote']}”<span class="by">{h.get("by","~ Hayley Hsieh ~")}</span></p>
<button class="btn btn-big start" type="button"><span class="play-ic" aria-hidden="true">▶</span> {e(h['start'])}</button>
<p class="hero-hint" aria-live="polite" data-win="{ea(h['win'])}" data-go="{ea(h['go'])}" data-more="{ea(h['more'])}" data-step="{ea(h['stepN'])}"><span class="msg"></span><span class="steps"></span><button type="button" class="btn cont" hidden>{e(h['cont'])}</button></p>
</div>
<div class="hero-copy"><p class="kicker">{e(h['kicker'])}</p><h1>{h['h1']}</h1><p class="lead">{lead_html(h['sub'])}</p>
<div class="cta-row"><a class="btn btn-book" href="{SITE['booking']}" target="_blank" rel="noopener">{e(h['cta1'])}</a><a class="btn btn-ghost" href="#glance">{e(h['cta2'])}</a></div></div>
<a class="skip-intro" href="#iam">{e(h['skipTo'])} ↓</a>
</div></section>"""
    w = c["why"]
    why = f"""<section class="section why" id="why"><div class="wrap narrow"><p class="kicker reveal">{e(w['k'])}</p><h2 class="reveal">{e(w['h'])}</h2><blockquote class="moon-quote reveal">“{e(w['quote'])}” 🌕</blockquote><p class="big reveal">{e(w['short'])}</p><a class="btn btn-ghost reveal" href="{p('story')}#why">{e(w['more'])} →</a></div></section>"""
    _up = upcoming(lang)
    annc = ""
    if _up:
        def _sd(dstr):
            dt = datetime.date.fromisoformat(dstr)
            return {"en": dt.strftime("%b %-d, %Y"), "zh-hant": f"{dt.year}/{dt.month}/{dt.day}", "ja": f"{dt.year}年{dt.month}月{dt.day}日"}[lang]
        _cities = list(dict.fromkeys(x["city"][lang] for x in _up))
        _sep = {"en": " and ", "zh-hant": "與", "ja": "と"}[lang]
        _cl = (", ".join(_cities[:-1]) + _sep + _cities[-1]) if len(_cities) > 1 else _cities[0]
        annc = f'<div class="annc"><div class="wrap"><a class="annc-one" href="{path(lang, "events")}"><span class="ao-k">{e(c["next"]["new"])}</span><span class="ao-t"><span class="ao-l">{e(c["next"]["join"].format(c=_cl))}</span><span class="ao-s">{e(c["next"]["joinShort"].format(c=_cl.replace(" and ", " & "), m={"en": datetime.date.fromisoformat(_up[0]["date"]).strftime("%b"), "zh-hant": f"{datetime.date.fromisoformat(_up[0]['date']).month}月", "ja": f"{datetime.date.fromisoformat(_up[0]['date']).month}月"}[lang]))}</span></span><span class="ao-go"><span class="ao-more">{e(c["next"]["more"])} </span>→</span></a></div></div>'
    body = f"""{hero}
{annc}
<section class="section iam" id="iam"><div class="wrap split"><div class="iam-left"><figure class="snap r1 reveal"><img src="/assets/hayley.jpg" width="900" height="1125" alt="{ea(c['meet']['alt'])}"></figure><div class="namecard reveal"><p class="nc-name">{e(c['iam']['k'].split(' /')[0])}</p><p class="nc-native">{e(c['iam']['k'].split(' /',1)[1].strip() if ' /' in c['iam']['k'] else '')}</p><p class="nc-title">{'<span class="nc-sep"> · </span>'.join(f'<span class="nc-t">{e(x)}</span>' for x in c['iam']['t'].split(' · '))}</p></div></div><div><h2 class="reveal">{e(c['intro']['h2']).replace(chr(10), '<br>')}</h2>{''.join(f'<p class="big reveal">{e(x)}</p>' for x in c['intro']['p'].split(chr(10)*2))}<ul class="pills reveal">{creds}</ul><div class="badges reveal"><img src="/assets/badge-acc.png" width="100" height="100" alt="{ea(c['iam']['alt1'])}" loading="lazy"><img src="/assets/badge-gallup.png" width="100" height="100" alt="{ea(c['iam']['alt2'])}" loading="lazy"></div><p class="reveal"><a class="btn btn-ghost" href="{p('story')}">{e(c['iam']['more'])} →</a></p></div></div></section>
{glance}
<section class="section" id="quest"><div class="wrap"><h2 class="reveal">{e(c['quest']['h2'])}</h2><div class="grid3">{quest}</div></div></section>
<section class="section stats-band"><div class="wrap stats">{stats}</div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['toolkit']['h2'])}</h2><p class="muted reveal">{e(c['toolkit']['sub'])}</p>{tlegend}<div class="bricks">{tools}</div></div></section>
{why}
<section class="section meet"><div class="wrap split"><figure class="snap r2 reveal"><img src="/assets/bowl-lego.jpg" width="675" height="844" loading="lazy" alt="{ea(c['meet']['alt'])}"></figure><div><h2 class="reveal">{e(c['meet']['h2'])}</h2><p class="big reveal">{e(c['meet']['p'])}</p><a class="btn btn-ghost reveal" href="{p('story')}#moons">{e(c['meet']['cta'])} →</a><p class="meet-dj reveal"><a class="more" href="{p('dj-ice-bath')}">{e(c['meet']['dj'])} →</a></p></div></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['testi']['h2'])}</h2><div class="tgrid">{testi}</div><p class="trust reveal"><span>{e(c['testi']['trust'])}</span></p><ul class="trust-list reveal">{trust}</ul><p class="reveal"><a class="btn btn-ghost" href="{p('testimonials')}">{e(c['testi']['more'])} →</a></p></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['how']['h2'])}</h2><ol class="steps">{steps}</ol></div></section>
{cta(lang, c['how']['cta'], rel=False)}"""
    return body, None


def moon_phase_svg(i, size=34):
    """phase 0..4: crescent -> full. Lit part = circle minus a shifted circle."""
    dx = -[0.55, 1.0, 1.4, 1.75, 2.6][i] * 18
    mid = f"mp{i}"
    return (f'<svg class="mp" viewBox="-20 -20 40 40" width="{size}" height="{size}" aria-hidden="true"><defs><mask id="{mid}"><rect x="-20" y="-20" width="40" height="40" fill="#fff"/><circle cx="{dx:.1f}" cy="0" r="18" fill="#000"/></mask></defs>'
            f'<circle r="18" fill="#2a2d3c"/><circle r="18" fill="#f0b347" mask="url(#{mid})"/><circle r="18" fill="none" stroke="#f0b347" stroke-opacity=".5" stroke-width="1.2"/></svg>')


LITTLE_HAYLEY = """<svg class="little-hayley" viewBox="0 0 240 290" role="img" aria-label="{alt}" xmlns="http://www.w3.org/2000/svg">
<circle cx="120" cy="150" r="112" fill="#f0b347" fill-opacity=".22"/>
<ellipse cx="120" cy="272" rx="62" ry="8" fill="#000" fill-opacity=".18"/>
<path d="M66 118Q64 42 120 40Q176 42 174 118L178 196Q166 206 154 196L152 128L88 128L86 196Q74 206 62 196Z" fill="#5a3524"/>
<ellipse cx="74" cy="198" rx="12" ry="9" fill="#b9783f"/><ellipse cx="166" cy="198" rx="12" ry="9" fill="#b9783f"/>
<rect x="110" y="170" width="20" height="26" rx="8" fill="#f6d2b0"/>
<path d="M78 266L84 198Q120 182 156 198L162 266Z" fill="#1d2030"/>
<path d="M104 192L120 224L136 192Z" fill="#f0b347"/>
<rect x="98" y="256" width="15" height="16" rx="5" fill="#14161f"/><rect x="127" y="256" width="15" height="16" rx="5" fill="#14161f"/>
<path d="M156 204L188 176" stroke="#1d2030" stroke-width="13" stroke-linecap="round"/>
<path d="M80 204L72 244" stroke="#1d2030" stroke-width="13" stroke-linecap="round"/>
<circle cx="189" cy="175" r="7" fill="#f6d2b0"/><circle cx="72" cy="246" r="7" fill="#f6d2b0"/>
<path d="M190 172L194 104" stroke="#8a6a3a" stroke-width="3.5" stroke-linecap="round"/>
<path d="M194 106L228 117L193 130Z" fill="#ec7a3c"/>
<ellipse cx="120" cy="118" rx="40" ry="44" fill="#f6d2b0"/>
<path d="M78 112Q82 58 122 58Q160 60 162 112Q142 82 112 86Q92 90 78 112Z" fill="#5a3524"/>
<path d="M98 120Q105 112 112 120" stroke="#2a1a12" stroke-width="3.2" fill="none" stroke-linecap="round"/>
<path d="M130 120Q137 112 144 120" stroke="#2a1a12" stroke-width="3.2" fill="none" stroke-linecap="round"/>
<circle cx="96" cy="136" r="7" fill="#f28b82" fill-opacity=".45"/><circle cx="146" cy="136" r="7" fill="#f28b82" fill-opacity=".45"/>
<path d="M107 137Q121 151 135 137Z" fill="#fff" stroke="#2a1a12" stroke-width="3" stroke-linejoin="round"/>
<circle cx="80" cy="134" r="4" fill="#eee"/><circle cx="160" cy="134" r="4" fill="#eee"/>
</svg>"""


def _moonp(txt, lang):
    out = []
    for x in txt.split("\n\n"):
        cls = ""
        if x.startswith("> "):
            x, cls = x[2:], ' class="moon-note"'
        h = e(x)
        h = h.replace("[dj]", f'<a class="nwb" href="{path(lang, "dj-ice-bath")}">').replace("[/dj]", "</a>")
        h = h.replace("[coach]", f'<a href="{SITE["booking"]}" target="_blank" rel="noopener">').replace("[/coach]", "</a>")
        out.append(f"<p{cls}>{h}</p>")
    return "".join(out)


def build_story(lang):
    c = L[lang]["story"]
    photos = [("moon1-little.jpg", 900, 675), ("moon2-sony.jpg", 1000, 750), ("moon3-bcg.jpg", 1000, 629), ("moon4-google.jpg", 800, 1000), ("moon5-bali.jpg", 800, 1422)]
    moons = "".join(f'<article class="moon-card reveal" data-i="{i}"><figure class="snap r{i%3}"><img src="/assets/{photos[i][0]}" width="{photos[i][1]}" height="{photos[i][2]}" loading="lazy" alt="{ea(m["t"])}"></figure><div><p class="kicker mk">{moon_phase_svg(i, 26)}<span>{e(m["k"])}</span></p><h2>{e(m["t"])}</h2>{_moonp(m["p"], lang)}</div></article>' for i, m in enumerate(c["moons"]))
    w = L[lang]["why"]
    pol = f'<figure class="snap r1 reveal why-snap"><img src="/assets/hayley-moon.jpg" width="720" height="900" loading="lazy" alt="{ea(w["photoAlt"])}"><figcaption>{e(w["photoCap"])}</figcaption></figure>'
    whysec = f"""<section class="section why" id="why"><div class="wrap narrow"><p class="kicker reveal">{e(w['k'])}</p><h2 class="reveal">{e(w['h'])}</h2><p class="big reveal">{e(w['p'][0])}</p><p class="big reveal">{e(w['p'][1])}</p><p class="big reveal">{e(w['p'][2])}</p><blockquote class="moon-quote reveal">“{e(w['quote'])}” 🌕</blockquote><div class="why-grid"><div><p class="big reveal">{e(w['p'][3])}</p><p class="big reveal">{e(w['p'][4])}</p></div>{pol}</div><p class="big reveal">{e(w['p'][5])}</p><p class="why-ask reveal">{e(w['ask'])}</p></div></section>"""
    lv = f'<figure class="layoff-video reveal"><div class="snap r1"><iframe src="https://www.youtube-nocookie.com/embed/lRbYHyjn808?rel=0&amp;playsinline=1" title="{ea(c["layoffVidT"])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption>{e(c["layoffVid"])}</figcaption></figure>'
    rv = f'<figure class="layoff-video rec-video reveal"><div class="snap r2"><iframe src="https://www.youtube-nocookie.com/embed/WCRbHDUCxYI?rel=0&amp;playsinline=1" title="{ea(c["recVidT"])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption>{e(c["recVid"])}</figcaption></figure>'
    vpair = f'<div class="video-pair">{rv}{lv}</div>'
    jump = f'<nav class="jump" aria-label="{ea(c["h1"])}"><a href="#who">{e(L[lang]["nav"]["storyWho"])}</a><a href="#why">{e(c["tabWhy"])}</a><a href="#moons">{e(c["moonsH"])}</a></nav>'
    endpic = f'<section class="section"><div class="wrap narrow end-photo"><figure class="snap r1 reveal"><img src="/assets/hayley.jpg" width="450" height="600" loading="lazy" alt="{ea(L[lang]["meet"]["alt"])}"><figcaption>{e(c["endCap"])}{('<br><span class="cap2">'+e(c["endCap2"])+"</span>") if c["endCap2"] else ""}</figcaption></figure></div></section>'
    facts = "".join(f'<div class="fact fact-open reveal"><h3>{e(f["h"])}</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in f["l"])}</ul></div>' for i, f in enumerate(c["facts"]))
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['story'])}
{jump}
<section class="section" id="who"><div class="wrap narrow"><p class="kicker reveal">{e(c['factsK'])}</p><h2 class="reveal">{e(c['factsH'])}</h2>{facts}</div></section>
{whysec}
<section class="section" id="moons"><div class="wrap timeline-wrap"><h2 class="reveal moons-h">{e(c['moonsH'])}</h2><div class="timeline">{moons}</div>{vpair}</div></section>
{endpic}
{cta(lang, c['cta'])}"""
    return body, None


def _lego_head(x, face, fill="#f8da8d"):
    st = 'stroke="#1d2030" stroke-width="3" stroke-linejoin="round"'
    ln = 'fill="none" stroke="#1d2030" stroke-width="3" stroke-linecap="round"'
    eyes = '<circle cx="18.5" cy="29" r="2.5" fill="#1d2030"/><circle cx="33.5" cy="29" r="2.5" fill="#1d2030"/>'
    faces = {
        "smile": eyes + f'<path d="M15.8 37.5q10.2 12 20.4 0" {ln}/>',
        "wink": '<circle cx="18.5" cy="29" r="2.5" fill="#1d2030"/>' + f'<path d="M29.6 29.4q3.9-4 7.8 0" {ln}/><path d="M15.8 37.5q10.2 12 20.4 0" {ln}/>',
        "grin": eyes + '<path d="M15.5 36.5h21q-1.5 10-10.5 10t-10.5-10z" fill="#1d2030"/>',
    }
    return (f'<g transform="translate({x} 0)"><rect x="16.5" y="4" width="19" height="9" rx="2.5" fill="{fill}" {st}/>'
            f'<rect x="3" y="12" width="46" height="44" rx="11" fill="{fill}" {st}/>{faces[face]}</g>')


def _who_svg(*heads):
    w = 52 + 64 * (len(heads) - 1) + 4
    return (f'<svg class="who-ic" viewBox="0 0 {w} 62" width="{w}" height="62" aria-hidden="true">'
            + "".join(_lego_head(2 + 64 * i, f) for i, (f, c) in enumerate(heads)) + '</svg>')


GOLD, BLUE, PEACH, GREEN, CREAM = "#f8da8d", "#b6daf5", "#f7cdb1", "#bfe4c7", "#fffaf0"
WHO_CARDS = [
    ("individuals", "#b6daf5", _who_svg(("smile", GOLD)), "whoTag1", "whoT1", "whoD1"),
    ("couples", "#f7cdb1", _who_svg(("smile", GOLD), ("wink", CREAM)), "whoTag2", "whoT2", "whoD2"),
    ("teams", "#bfe4c7", _who_svg(("smile", GOLD), ("grin", CREAM), ("wink", PEACH)), "whoTag3", "whoT3", "whoD3"),
]


def _lead(t):
    m = re.match(r"^(.+?[.。])(\s*)(.*)$", t, re.S)
    if not m:
        return e(t)
    return f"<strong>{e(m.group(1))}</strong>" + (" " + e(m.group(3)) if m.group(3) else "")


def build_coaching(lang):
    c = L[lang]["coaching"]
    isl = "".join(f"<li>{e(x)}</li>" for x in c["is"])
    tracks = "".join(f'<div class="card way reveal"><h3>{e(t["t"])}</h3><p>{e(t["d"])}</p><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in t["l"])}</ul></div>' for t in c["tracks"])
    more_l = L[lang]["nav"]["more"]
    _HE = ["🧱", "🪜", "💪", "🔮", "🎭", "🧩", "🦑", "💭", "🚧", "🔥", "💬", "🤝"]
    def _hay(i, h):
        t = f'<h3 class="ic-t"><span class="ic" aria-hidden="true">{_HE[i % len(_HE)]}</span><span class="ic-tx">{e(h[0])}</span></h3>'
        if h[2]:
            href = h[2] if h[2].startswith("#") else path(lang, h[2])
            return f'<a class="brick reveal" href="{href}">{t}<p>{e(h[1])}</p><span class="more">{e(more_l)} →</span></a>'
        return f'<div class="brick reveal">{t}<p>{e(h[1])}</p></div>'
    _hs = [_hay(i, h) for i, h in enumerate(c["hay"])]
    hay = f'<div class="bricks b3">{"".join(_hs[:6])}</div><h3 class="themes-h reveal">{e(c["moreThemes"])}</h3><div class="bricks b3">{"".join(_hs[6:])}</div>'
    what = "".join(f'<div class="card vs reveal{" first-card" if i == 0 else ""}">{(f'<span class="vs-badge">{e(c["whatBadge"])}</span>' if i == 0 else "")}<h3>{e(a)}</h3><p>{_lead(b)}</p></div>' for i, (a, b) in enumerate(c["what"]))
    cpk = "".join(f"<li>{e(x)}</li>" for x in c["couplePk"])
    adhd = "".join(f'<p class="big reveal">{e(x)}</p>' for x in c["adhd"])
    lst = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['coachingK'])}
<nav class="jump jump2" aria-label="{ea(c['jumpAria'])}"><div class="jrow j-main">{"".join(f'<a href="#{i}">{e(c[k])}</a>' for i, k in [("what-is","jWhat"),("need","jNeed")])}</div><div class="jrow j-sub">{"".join(f'<a href="#{i}">{e(c[k])}</a>' for i, k in [("who","jWho"),("hayley","jHay"),("neurodivergent","jNd")])}</div></nav>
<section class="section" id="what-is"><div class="wrap split"><figure class="snap r1 reveal"><img src="/assets/what-is-coaching.jpg" width="772" height="796" loading="lazy" alt="What is coaching? Two LEGO figures: You, and Also you"></figure><div><h2 class="reveal">{e(c['whatIsH'])}</h2><p class="big reveal">{e(c['whatIsP'])}</p><p class="big reveal"><strong>{e(c['whatIsNot'])}</strong></p></div></div></section>
<section class="section" id="vs"><div class="wrap"><h2 class="reveal">{e(c['whatH'])}</h2><div class="grid3 vsgrid">{what}</div></div></section>
<section class="section" id="need"><div class="wrap narrow"><h2 class="reveal">{e(c['isH'])}</h2><ul class="ticks big-list reveal">{isl}</ul><p class="big reveal">{e(c['isClose'])}</p></div></section>
<section class="section" id="who"><div class="wrap"><h2 class="reveal">{e(c['umbH'])}</h2><p class="muted reveal">{e(c['umbP'])}</p><div class="who-grid">{"".join(f'<a class="who-card reveal" href="#{tid}" style="--b:{col}"><span class="who-head">{ic}<span class="who-hd"><span class="who-tag">{e(c[kt])}</span><span class="who-t">{e(c[kh])}</span></span></span><span class="who-d">{e(c[kd]).replace("One-on-one","One\u2011on\u2011one")}</span><span class="who-go">{e(c["umbGo"])} ↓</span></a>' for tid, col, ic, kt, kh, kd in WHO_CARDS)}</div></div></section>
<section class="section" id="individuals"><div class="wrap"><p class="kicker reveal">{e(c['tracksK'])}</p><h2 class="reveal">{e(c['tracksH'])}</h2><p class="muted reveal">{e(c['tracksP'])}</p><div class="grid2">{tracks}</div></div></section>
<section class="section" id="couples"><div class="wrap narrow"><div><p class="kicker reveal">{e(c['coupleK'])}</p><h2 class="reveal">{e(c['coupleH'])}</h2><p class="big reveal">{e(c['coupleP'])}</p><ul class="ticks reveal">{cpk}</ul></div></div></section>
<section class="section" id="teams"><div class="wrap narrow"><div><p class="kicker reveal">{e(c['teamK'])}</p><h2 class="reveal">{e(c['teamH'])}</h2><p class="big reveal">{e(c['teamP'])}</p><ul class="ticks reveal">{lst(c['teamPk'])}</ul><p class="reveal"><a class="more" href="{path(lang,'workshops')}">{e(c['teamSee'])}</a></p></div></div></section>
<section class="section" id="hayley"><div class="wrap"><h2 class="reveal">{e(c['hayH'])}</h2><p class="muted reveal">{e(c['hayS'])}</p>{hay}</div></section>
<section class="section" id="neurodivergent"><div class="wrap split nd-split"><figure class="snap r1 reveal nd-photo"><img src="/assets/adhd-addca.jpg" width="1100" height="1467" loading="lazy" alt="{ea(c['ndPhotoAlt'])}"><figcaption>{e(c['ndPhotoCap'])}</figcaption></figure><div><h2 class="reveal">{e(c['ndH'])}</h2><p class="big reveal">{e(c['ndP'])}</p><h3 class="reveal" style="margin-top:1.6em">{e(c['adhdH'])}</h3>{adhd}<p class="reveal"><a class="btn btn-ghost" href="{ea(c['adhdUrl'])}" target="_blank" rel="noopener">{e(c['adhdCta'])} ↗</a></p></div></div></section>
{cta(lang, c['cta'], c['ctaP'])}"""
    return body, None


def _flag_title(t):
    m = re.match(r"^(Get Unstuck)\s+(.+)$", t)
    return f'<span class="nwb">{e(m[1])}</span><br>{e(m[2])}' if m else e(t)


def build_workshops(lang):
    c = L[lang]["workshops"]
    items = ""
    for it in c["items"]:
        li = f'<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in it["l"])}</ul>' if it.get("l") else ""
        items += f'<article class="card tilt reveal"><h3 class="ws-t"><span class="ic" aria-hidden="true">{it["e"]}</span><span class="ic-tx">{e(it["t"])}</span></h3><p class="meta">{e(it["m"])}</p><p>{e(it["d"])}</p>{li}</article>'
    pick = "".join(f'<article class="card tilt reveal pick"><h3 class="ws-t"><span class="ic" aria-hidden="true">{p["e"]}</span><span class="ic-tx">{e(p["t"])}</span></h3><p class="meta">{e(p["sub"])}</p><dl class="pick-dl"><dt>{e(c["pickWho"])}</dt><dd>{e(p["who"])}</dd><dt>{e(c["pickOut"])}</dt><dd>{e(p["out"])}</dd><dt>{e(c["pickWhen"])}</dt><dd>{e(p["when"])}</dd></dl>{(chr(60)+"a class=more href="+chr(34)+"#new-you"+chr(34)+">"+e(c["pickDates"])+" ↑"+chr(60)+"/a>") if p.get("more") else ""}</article>' for p in c["pick"])
    P, I = c["pick"], c["items"]
    _map = [(1, [1]), (2, [0]), (3, [2, 3]), (4, [4]), (5, [5])]
    wsm = ""
    for pi, ii in _map:
        p = P[pi]; it = I[ii[0]]
        body_p = "".join(f"<p>{e(I[k]['d'])}</p>" for k in ii)
        bl = f'<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in it["l"])}</ul>' if it.get("l") else ""
        wsm += (f'<details class="wsm reveal"><summary><span class="ic" aria-hidden="true">{p["e"]}</span><b class="wsm-t">{e(p["t"])}</b>'
                f'<span class="wsm-sub">{e(p["sub"])}</span><span class="wsm-out">{e(p["out"])}</span><span class="wsm-chev" aria-hidden="true"></span></summary>'
                f'<div class="wsm-body">{body_p}{bl}<dl class="pick-dl"><dt>{e(c["pickWho"])}</dt><dd>{e(p["who"])}</dd><dt>{e(c["pickWhen"])}</dt><dd>{e(p["when"])}</dd></dl>'
                f'<p class="meta">{e(it["m"])}</p></div></details>')
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['workshops'])}
<section class="section"><div class="wrap"><div class="card glow flag reveal"><div><p class="kicker">{e(c['flagK'])}</p><h2>⤴️ {_flag_title(c['flagH'])}</h2><p class="big">{e(c['flagP'])}</p><a class="btn" href="{path(lang,'unstuck')}#workshop">{e(c['flagCta'])} →</a></div></div><div class="card glow flag reveal" id="new-you" style="margin-top:34px"><div><p class="kicker">{e(c['newK'])}</p><h2>✨ {e(c['newH'])}</h2><p class="big">{e(c['newP']).replace('目標は立てず、','<span class="nwb">目標は立てず、</span>').replace('つくります。','<span class="nwb">つくります。</span>')}</p><ul class="nw-dates" aria-label="{ea(c['newK'])}">{"".join("<li>" + e(x) + "</li>" for x in c["newDates"])}</ul><a class="btn" href="{path(lang,'events')}#meet-the-new-you">{e(c['newCta'])} →</a></div></div></div></section>
<section class="section" id="pick"><div class="wrap"><h2 class="reveal">{e(c['menuH'])}</h2><p class="muted reveal">{e(c['menuP'])}</p><div class="wsm-list">{wsm}</div></div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['bespokeH'])}</h2><p class="big reveal">{e(c['bespoke'])}</p><p class="big reveal">{e(c['also']['d'])}</p><p class="big reveal">{e(c['bespoke2'])}</p><p class="big reveal"><a class="more" href="{path(lang,'coaching')}#teams">{e(c['tcLink'])}</a></p></div><figure class="snap r2 reveal"><img src="/assets/workshop-google.jpg" width="1000" height="1250" loading="lazy" alt="Hayley with a room full of people building at a LEGO workshop"></figure></div></section>
{cta(lang, c['cta'])}"""
    return body, None


def build_consulting(lang):
    c = L[lang]["consulting"]
    areas = "".join(f'<div class="card tilt reveal"><h3>{e(a["t"])}</h3><p>{e(a["d"])}</p></div>' for a in c["areas"])
    how = "".join(f'<li class="step reveal"><span class="num" aria-hidden="true">{i+1}</span><div><h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></div></li>' for i, s in enumerate(c["how"]))
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['consulting'])}
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['areasH'])}</h2><div class="grid2">{areas}</div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['whyH'])}</h2><p class="big reveal">{e(c['why'])}</p></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['howH'])}</h2><ol class="steps">{how}</ol></div></section>
{cta(lang, c['cta'])}"""
    return body, None


def build_events(lang):
    c = L[lang]
    ev = c["events"]
    up = upcoming(lang)
    past = [x for x in EVENTS if x["date"] < TODAY][::-1]
    uphtml = "".join(event_card(x, lang, c, True) for x in up) or f'<p class="muted">{e(ev["none"])}</p>'
    pasthtml = f'<h2>{e(ev["past"])}</h2><div class="events past">{"".join(event_card(x, lang, c, True) for x in past)}</div>' if past else ""
    soc = "".join(icon_link(s["name"], s["url"]) for n_ in ["LinkedIn", "Instagram", "Threads", "YouTube", "TikTok", "DJ Ice Bath"] for s in SITE["socials"] if s["name"] == n_ and s["url"])
    body = f"""{page_hero(ev['h1'], ev['lead'], L[lang]['nav']['events'])}
<section class="section"><div class="wrap narrow"><h2>{e(ev['upcoming'])}</h2><div class="events">{uphtml}</div><aside class="hay-note reveal"><p class="hn-h"><span aria-hidden="true">💌</span> {e(ev['noteH'])}</p><p class="hn-b">{e(ev['note'])}</p></aside>{pasthtml}</div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(ev['followH'])}</h2><p class="muted reveal">{e(ev['followP'])}</p><div class="soc">{soc}</div></div></section>
{cta(lang)}"""
    ld = [event_ld(x, lang) for x in up]
    return body, ld


def build_faq(lang):
    c = L[lang]["faq"]
    items = "".join(f'<details class="fact reveal"><summary>{e(q["q"])}</summary>{"".join(f"<p>{e(x)}</p>" for x in q["a"].split(chr(10)*2))}</details>' for q in c["items"])
    conic = icon_link("WhatsApp", f"https://wa.me/{SITE['whatsapp']}")
    if SITE.get("line_url"):
        conic += icon_link("LINE", SITE["line_url"])
    conic += icon_link("WeChat", path(lang, "wechat"), False) + icon_link("Email", f"mailto:{SITE['email']}", False)
    ld = [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in c["items"]]}]
    body = f"""{page_hero(c['h1'], '', L[lang]['nav']['faq'])}
<section class="section"><div class="wrap narrow">{items}<div class="faq-contact reveal"><p>{e(c['contactP'])}</p><div class="soc">{conic}</div></div></div></section>
{cta(lang, L[lang]["nav"]["ctaFaq"])}"""
    return body, ld


def cover_img(t, size=88):
    if t.get("cover"):
        return f'<img class="cov" src="/assets/{t["cover"]}" width="{size}" height="{size}" loading="lazy" alt="{ea(t["title"])} cover">'
    return '<span class="cov nocov" aria-hidden="true">♪</span>'


def build_dj(lang):
    c = L[lang]["dj"]
    sing = "".join(f'<article class="album tilt reveal">{cover_img(t, 320)}<h3>{e(t["title"])}</h3><a class="btn btn-small" href="{ea(t["url"])}" target="_blank" rel="noopener">{e(c["listen"])}</a></article>' for t in MUSIC["singles"])
    albs = "".join(f'<article class="album tilt reveal">{("<span class=badge>" + e(c["latest"]) + "</span>") if t.get("latest") else ""}{cover_img(t, 320)}<h3>{e(t["title"])}</h3><a class="btn btn-small" href="{ea(t["url"])}" target="_blank" rel="noopener">{e(c["listen"])}</a></article>' for t in MUSIC["albums"])
    djsoc = [s for s in SITE["socials"] if s["name"] == "DJ Ice Bath" and s["url"]]
    follow = "".join(f'<a class="btn btn-ghost" href="{ea(s["url"])}" target="_blank" rel="noopener me">{e(c["tree"])}</a>' for s in djsoc)
    listenH = {"en": "Listen to my cool music 👇", "zh-hant": "來聽聽我的音樂 👇", "ja": "私の音楽を聴いてね 👇"}[lang]
    tree = djsoc[0]["url"] if djsoc else MUSIC["playlist"]
    plat = "".join(icon_link(p_["name"], p_["url"] or tree) for p_ in MUSIC.get("platforms", []))
    ig = [s for s in SITE["socials"] if s["name"] == "Instagram" and s["url"]]
    IGC = '<svg viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="igg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#fdc468"/><stop offset=".35" stop-color="#f0553c"/><stop offset=".65" stop-color="#d6249f"/><stop offset="1" stop-color="#6a4fd6"/></linearGradient></defs><rect x="1" y="1" width="30" height="30" rx="8" fill="url(#igg)"/><rect x="7" y="7" width="18" height="18" rx="5.5" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="16" cy="16" r="4.4" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="21.4" cy="10.6" r="1.4" fill="#fff"/></svg>'
    plat += "".join(f'<a class="ic-link ig-color" href="{ea(s["url"])}" target="_blank" rel="noopener me" aria-label="Instagram" title="Instagram">{IGC}</a>' for s in ig)
    order_ = ["LinkedIn", "Instagram", "Threads", "YouTube", "TikTok", "DJ Ice Bath"]
    allsoc = "".join(icon_link(s["name"], s["url"]) for n_ in order_ for s in SITE["socials"] if s["name"] == n_ and s["url"])
    import os as _os
    vinyl = '<figure class="snap r2 reveal"><video controls playsinline preload="metadata" width="540" poster="/assets/dj-vinyl-poster.jpg"><source src="/assets/dj-vinyl.mp4" type="video/mp4"></video></figure>' if (ROOT / "static/assets/dj-vinyl.mp4").exists() else ""
    vinyl = (f'<figure class="vinyl reveal"><video autoplay muted loop playsinline preload="metadata" poster="/assets/dj-vinyl-poster.jpg" width="460" height="530" aria-label="{ea(c["vinylAlt"])}"><source src="/assets/dj-vinyl.mp4" type="video/mp4"></video></figure>' if (ROOT / "static/assets/dj-vinyl.mp4").exists() else "")
    meet = "".join(f'<p class="big reveal">{e(x)}</p>' for x in c["c"])
    body = f"""<section class="page-hero dj-hero"><div class="wrap dj-top"><p class="kicker">Moon Exploration × DJ Ice Bath</p><h1>{e(c['h1'])}</h1><p class="lead">{e(c['lead'])}</p><figure class="snap r0 dj-big"><img src="/assets/dj-alpaca.jpg" width="1600" height="900" alt="{ea(c['photoAlt'])}"></figure><div class="cta-row dj-btns"><a class="btn btn-coral" href="{ea(MUSIC['playlist'])}" target="_blank" rel="noopener">{e(c['yt'])}</a>{follow}<a class="btn btn-ghost" href="{L[lang]['liLinks']['dj']}" target="_blank" rel="noopener">{e(L[lang]['liStory'])} →</a></div></div></section>
<section class="section"><div class="wrap narrow"><p class="big reveal">{e(c['p1'])}</p><p class="big reveal">{e(c['p2'])}</p></div></section>
<section class="section dj-meet"><div class="wrap split"><div><img class="djlogo reveal" src="/assets/dj-avatar.png" width="200" height="200" alt="{ea(c['avatarAlt'])}"><h2 class="reveal">{e(c['meetH'])}</h2>{meet}<p class="big reveal dj-sign">{e(c['sign'])}</p></div><figure class="dj-short reveal"><div class="snap r1"><iframe src="https://www.youtube-nocookie.com/embed/GK_ZzOM1jPM?rel=0&amp;playsinline=1" title="{ea(c['shortT'])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div></figure></div></section>
<section class="section"><div class="wrap narrow listen reveal"><h2>{listenH}</h2><div class="soc big-soc">{plat}</div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['albumsH'])}</h2><div class="albums">{albs}</div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['singlesH'])}</h2><div class="albums singles">{sing}</div></div></section>
{('<section class="section dj-vinyl-end"><div class="wrap narrow">'+vinyl+'</div></section>') if vinyl else ''}
<section class="section"><div class="wrap narrow"><p class="reveal"><a class="more" href="{path(lang,'workshops')}">{e(c['cross'])}</a></p></div></section>
{cta(lang, c['cta'])}"""
    rec = lambda t: {"@type": "MusicRecording", "name": t["title"], "url": t["url"], "byArtist": {"@id": f"{BASE}/#djicebath"}}
    group = {"@type": "MusicGroup", "@id": f"{BASE}/#djicebath", "name": "DJ Ice Bath", "url": path_abs(lang), "founder": {"@id": f"{BASE}/#hayley"}, "sameAs": [s["url"] for s in djsoc], "track": [rec(t) for t in MUSIC["singles"]], "album": [{"@type": "MusicAlbum", "name": t["title"], "url": t["url"], "byArtist": {"@id": f"{BASE}/#djicebath"}} for t in MUSIC["albums"]]}
    return body, [group]



_CHART={"en":("The Enneagram, at a glance","Nine types, nine core needs. The type is the doorway; the work is understanding what sits underneath.","My own CliftonStrengths, as an example","My top 5 are Achiever, Positivity, Learner, Strategic and Woo. Every report is different, and that is the point.","CliftonStrengths 34 report for Hayley Hsieh: all 34 themes in four domains, top five highlighted"),
"zh-hant":("九型人格一覽","九種類型，九種核心需求。類型只是入口，真正的功課是看見底下的動機。","範例：我自己的 CliftonStrengths","我的前五大優勢是成就、正向、學習、戰略與社交。每個人的報告都不一樣，這正是重點。","Hayley Hsieh 的 CliftonStrengths 34 項報告：四大領域，前五大優勢以深色標示"),
"ja":("エニアグラム全体図","9つのタイプと、9つの根本的な欲求。タイプは入口であり、本当の学びはその奥にある動機を知ることです。","例：私自身のCliftonStrengths","私の上位5つは、達成欲、ポジティブ、学習欲、戦略性、社交性です。レポートは人それぞれ違います。","Hayley HsiehのCliftonStrengths 34レポート：4つの領域と上位5つの資質")}


def build_strengths(lang):
    c = L[lang]["strengths"]
    cards = lambda xs: "".join(f'<div class="card tilt reveal"><h3>{e(a)}</h3><p>{e(d)}</p></div>' for a, d in xs)
    pk = "".join(f'<li class="pkg reveal"><span class="pn">{i+1}</span><div><h3>{e(a)}</h3><p>{e(d)}</p></div></li>' for i, (a, d) in enumerate(c["pkgs"]))
    book = f'<a class="btn btn-book" href="{SITE["booking"]}" target="_blank" rel="noopener">{e(L[lang]["nav"]["book"])}</a>'
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['strengths'])}
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['whyH'])}</h2><p class="big reveal">{e(c['whyP'])}</p><div class="grid3">{cards(c['why'])}</div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['bothH'])}</h2><p class="big reveal">{e(c['bothP'])}</p></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['pkgH'])}</h2><p class="muted reveal">{e(c['pkgP'])}</p><ol class="pkgs">{pk}</ol><div class="cta-row reveal"><a class="btn btn-ghost" href="https://store.gallup.com/en-SG/product/CliftonStrengths%20Top%205/01tPa00000QhS6yIAF" target="_blank" rel="noopener">{e(c['top5'])} ↗</a><a class="btn btn-ghost" href="https://store.gallup.com/en-SG/product/CliftonStrengths%2034/01tPa00000QhS6zIAF" target="_blank" rel="noopener">{e(c['full'])} ↗</a></div><p class="reveal"><a class="more" href="https://store.gallup.com/en-SG/category/cliftonstrengths/0ZGPa00000007eDOAQ" target="_blank" rel="noopener">{e(c['store'])} ↗</a></p>{book}</div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(_CHART[lang][2])}</h2><p class="big reveal">{e(_CHART[lang][3])}</p></div><figure class="snap r1 reveal"><img src="/assets/strengths-report.jpg" width="1334" height="1268" loading="lazy" alt="{ea(_CHART[lang][4])}"></figure></div></section>
<section class="section"><div class="wrap split"><figure class="snap r0 reveal"><img src="/assets/gallup-trainer.jpg" width="1000" height="1332" loading="lazy" alt="Hayley with her Gallup CliftonStrengths trainer holding the course certificate"></figure><div><h2 class="reveal">{e(c['journeyH'])}</h2>{"".join(f'<p class="big reveal">{e(x)}</p>' for x in c['journeyP'].split(chr(10)*2))}<a class="btn btn-ghost reveal" href="{L[lang]['liLinks']['en']}" target="_blank" rel="noopener">{e(L[lang]['liStory'])} →</a></div></div></section>
<section class="section"><div class="wrap narrow"><blockquote class="moon-quote reveal">{e(c['quoteZh'])}<small>{e(c['quoteH'])} ~ {e(c['quoteBy'])} ~</small></blockquote></div></section>
{cta(lang, c['ctaH'])}"""
    return body, None


def build_enneagram(lang):
    c = L[lang]["enneagram"]
    cards = "".join(f'<div class="card tilt reveal"><h3>{e(a)}</h3><p>{e(d)}</p></div>' for a, d in c["why"])
    pk = "".join(f'<li class="pkg reveal"><span class="pn">{i+1}</span><div><h3>{e(a)}</h3><p>{e(d)}</p></div></li>' for i, (a, d) in enumerate(c["pkgs"]))
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['enneagram'])}
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['whyH'])}</h2><p class="big reveal">{e(c['whyP'])}</p><div class="grid3">{cards}</div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['pkgH'])}</h2><ol class="pkgs">{pk}</ol><a class="btn btn-book" href="{SITE['booking']}" target="_blank" rel="noopener">{e(L[lang]['nav']['book'])}</a></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(_CHART[lang][0])}</h2><p class="muted reveal">{e(_CHART[lang][1])}</p><figure class="snap r1 reveal"><img src="/assets/enneagram-chart.jpg" width="1324" height="764" loading="lazy" alt="The Enneagram: nine types from 1 The Reformer to 9 The Peacemaker, each with its core need"></figure></div></section>
<section class="section"><div class="wrap split"><figure class="snap r2 reveal"><img src="/assets/enneagram-cindy.jpg" width="1000" height="1335" loading="lazy" alt="Hayley with her Enneagram trainer holding the Certified Enneagram Professional certificate"></figure><div><h2 class="reveal">{e(c['journeyH'])}</h2><p class="big reveal">{e(c['journeyP'])}</p><a class="btn btn-ghost reveal" href="{L[lang]['liLinks']['en']}" target="_blank" rel="noopener">{e(L[lang]['liStory'])} →</a></div></div></section>
<section class="section"><div class="wrap narrow"><blockquote class="moon-quote reveal">“{e(c['quote'])}”<small>~ {e(c['quoteBy'])} ~</small></blockquote></div></section>
{cta(lang, c['ctaH'])}"""
    return body, None


HEAD_SVG = '<svg viewBox="0 0 64 70" aria-hidden="true"><rect x="22" y="4" width="20" height="9" rx="3" fill="none" stroke="currentColor" stroke-width="3"/><rect x="6" y="12" width="52" height="50" rx="14" fill="none" stroke="currentColor" stroke-width="3.500"/><circle cx="23" cy="32" r="3" fill="currentColor"/><circle cx="41" cy="32" r="3" fill="currentColor"/>{mouth}</svg>'


def _ph(s):
    return '</p><p class="big reveal">'.join(e(x.replace("|", "")) for x in s.split("\n\n"))


def build_unstuck(lang):
    c = L[lang]["unstuck"]
    gym_pw = json.dumps([re.sub(r"[\W_]+", "", p_.lower()) for p_ in HB["passwords"]], ensure_ascii=False)
    sad = HEAD_SVG.replace("{mouth}", '<path d="M22 49q10-9 20 0" fill="none" stroke="currentColor" stroke-width="3.500" stroke-linecap="round"/>')
    happy = HEAD_SVG.replace("{mouth}", '<path d="M21 43q11 11 22 0" fill="none" stroke="currentColor" stroke-width="3.500" stroke-linecap="round"/>')
    def _opt(o):
        m = re.match(r"^(.*?)\s*\((.*)\)$", o)
        return f"{e(m[1])} <span class='gl'>({e(m[2])})</span>" if m else e(o)
    opts = "".join(f"<li><span class='cn'>{'①②③'[i]}</span> {_opt(o)}</li>" for i, o in enumerate(c["opts"]))
    obj = "".join(f"<li>{e(x)}</li>" for x in c["obj"])
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['unstuck'])}
<section class="section"><div class="wrap narrow"><div class="chat reveal"><div class="chat-row"><span class="head">{sad}</span><b>: {e(c['faceStuck'])}</b></div><div class="chat-row"><span class="head">{happy}</span><div><b>: {e(c['faceTry']).replace('試してみよう','<span class="nwb">試してみよう</span>')}</b><ol class="opts">{opts}</ol></div></div></div></div></section>
<section class="section"><div class="wrap split"><figure class="snap r1 reveal"><img src="/assets/lego-separator.jpg" width="640" height="720" loading="lazy" alt="{ea(c['holdH'])}"></figure><div><h2 class="reveal">{e(c['holdH'])}</h2><p class="muted reveal">{e(c['holdCap'])}</p><div class="qa reveal"><p><b>Q1: {e(c['qa'][0][0])}</b><br>A1: {e(c['qa'][0][1])} <a href="https://www.lego.com/en-us/service/help-topics/article/lego-classic-brick-separator" target="_blank" rel="noopener">[{e(c['src'])}]</a></p><p><b>Q2: {e(c['qa'][1][0])}</b><br>A2: {e(c['qa'][1][1])}</p></div></div></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['apprH'])}</h2><p class="big reveal">{e(c['apprP'])}</p></div></section>
<section class="section"><div class="wrap split"><figure class="snap r1 reveal"><img src="/assets/unstuck-you-also-you.jpg" width="750" height="678" loading="lazy" alt="Two LEGO figures labelled You and Also you, one stuck and one helping"></figure><div><h2 class="reveal">{e(c['ownH'])}</h2><p class="big reveal">{e(c['ownP'])}</p></div></div></section>
<section class="section" id="workshop"><div class="wrap split"><div class="card glow reveal"><h2 class="ws-h2">{e(c['wsH']).replace('” Workshop','”<br>Workshop').replace(chr(10), '<br>')}</h2><p class="meta">{e(c['meta']).replace('In-person','In\u2011person')}</p><h3>{e(c['wsOver'])}</h3><p>{e(c['wsP']).replace(chr(10), '<br>')}</p><h3>{e(c['objH'])}</h3><ul class="ticks">{obj}</ul><a class="btn" href="{SITE["booking"]}" target="_blank" rel="noopener">{e(c["wsCta"])} →</a></div><figure class="snap r2 reveal"><img src="/assets/lego-head-45.jpg" width="1152" height="1412" loading="lazy" alt="Hayley holding a big LEGO head and inviting the room to try"></figure></div></section>
<section class="section tight"><div class="wrap narrow"><form class="gym-lock reveal" id="gym-lock" novalidate data-pw='{gym_pw}' data-go="{path(lang, HB_SLUG)}"><div class="gl-ico" aria-hidden="true">🔒</div><div class="gl-body"><p class="gl-k" data-open="{ea(c['gymKOpen'])}">{e(c['gymK'])}</p><h3>{e(c['gymH'])}</h3><p>{e(c['gymP'])}</p><p class="gl-hint">{e(c['gymHint'])}</p><div class="gl-row"><label class="sr-only" for="gym-pass">{e(c['gymPh'])}</label><input id="gym-pass" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{ea(c['gymPh'])}"><button class="btn btn-small" type="submit">{e(c['gymCta'])}</button></div><p class="gl-msg" id="gym-msg" role="status" aria-live="polite" data-no="{ea(c['gymNo'])}" data-yes="{ea(c['gymYes'])}"></p><noscript><a href="{path(lang, HB_SLUG)}">{e(c['gymH'])} →</a></noscript></div></form></div></section>
<script>(function(){{var f=document.getElementById('gym-lock');if(!f)return;var PW=JSON.parse(f.dataset.pw),i=document.getElementById('gym-pass'),m=document.getElementById('gym-msg');function n(s){{return s.normalize('NFKC').toLowerCase().replace(/[\\s\\p{{P}}\\p{{S}}]+/gu,'')}}f.addEventListener('submit',function(ev){{ev.preventDefault();if(PW.indexOf(n(i.value))>-1){{try{{localStorage.setItem('unstuck-handbook-open','1')}}catch(e){{}}f.classList.add('open');f.querySelector('.gl-ico').textContent='🔓';var k=f.querySelector('.gl-k');k.textContent=k.dataset.open;m.textContent=m.dataset.yes;setTimeout(function(){{location.href=f.dataset.go}},900)}}else{{f.classList.remove('shake');void f.offsetWidth;f.classList.add('shake');m.textContent='';setTimeout(function(){{m.textContent=m.dataset.no}},30);i.focus()}}}})}})();</script>
{cta(lang, c['cta'])}
"""
    return body, None


def stars_html(n=5):
    return '<span class="stars" role="img" aria-label="5 out of 5">' + "★" * n + "</span>"


def tcard(t):
    role = f"<span>{e(t['r'])}</span>" if t.get("r") else ""
    return f'<figure class="tcard reveal">{stars_html()}<blockquote>{"".join("<p>"+e(x)+"</p>" for x in t["q"].split(chr(10)*2)).replace("<p>","<p>“",1)[:-4]}”</p></blockquote><figcaption><b>{e(t["n"])}</b>{role}</figcaption></figure>'


def build_speaking(lang):
    c = L[lang]["speaking"]
    tp = "".join(f"<li>{e(x)}</li>" for x in c["topics"])
    pf = "".join(f'<li class="raw">{e(x)}</li>' for x in c["perfect"])
    tg = "".join(f"<div class='tg'><h3>{e(gh)}</h3><ul>{''.join(f'<li class="raw">{e(x)}</li>' for x in gi)}</ul></div>" for gh, gi in c["topicGroups"])
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['speaking'])}
<section class="section"><div class="wrap"><figure class="snap r0 reveal wide-fig"><img src="/assets/speak-room.jpg" width="1400" height="790" loading="lazy" alt="Hayley presenting to a hybrid audience in a Singapore auditorium"></figure></div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['topicsH'])}</h2><div class="tgroups reveal">{tg}</div></div><figure class="snap r1 reveal"><img src="/assets/speak-saboteurs.jpg" width="975" height="1300" loading="lazy" alt="Hayley speaking and holding a LEGO skull head"></figure></div></section>
<section class="section yt-sec yt-wide"><div class="wrap"><h2 class="reveal">{e(c['watchH'])}</h2><p class="big reveal yt-lead">{e(c['watchP'])}</p><div class="yt-pair">{"".join(f'<figure class="yt-item reveal"><div class="snap r{k}"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0&amp;playsinline=1" title="{ea(c[kk])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption>{e(c[kk])}</figcaption></figure>' for k, (vid, kk) in enumerate([("J7Ijv8EMPao", "cap1"), ("t_ZqFxorHY0", "cap2")]))}</div></div></section>
<section class="section"><div class="wrap grid2"><div class="card reveal"><h2>{e(c['perfectH'])}</h2><ul class="ticks">{pf}</ul></div><div class="card reveal"><h2>{e(c['formatH'])}</h2><p>{e(c['formatP'])}</p></div></div></section>
{cta(lang, c['ctaH'], c['ctaP'])}"""
    ld = [{"@type": "Service", "name": "Keynote speaking", "provider": {"@id": f"{BASE}/#hayley"}, "serviceType": "Keynote speaker and corporate talks", "description": c["lead"], "areaServed": "Worldwide", "availableLanguage": ["en", "zh-Hant", "ja"]}]
    return body, ld


YT_VIDEOS = [("EIPTOuD50f8", "watchCap1"), ("qulZu-QTcJM", "watchCap2")]  # second id: LET'S GO vs. LET GO (to fill)


def build_lego(lang):
    c = L[lang]["lego"]
    ben = "".join(f'<div class="card reveal"><h3>{e(a)}</h3><p>{e(d)}</p></div>' for a, d in c["ben"])
    how = "".join(f'<div class="card reveal"><h3>{e(a)}</h3><p>{e(d)}</p></div>' for a, d in c["how"])
    imgs = [("cb1.jpg", 1200, 1594), ("cb2.jpg", 1200, 1594), ("cb3.jpg", 1200, 1594), ("cb8.jpg", 1200, 1594)]
    gal = "".join(f'<figure class="snap r{i%3} reveal"><img src="/assets/{f}" width="{w}" height="{h}" loading="lazy" alt="{ea(c["galAlt"][i])}"></figure>' for i, (f, w, h) in enumerate(imgs))
    made = [("made-letgo.jpg", 1080, 1350), ("made-banana.jpg", 1080, 1350), ("made-bridge.jpg", 1200, 1594), ("cb6.jpg", 1242, 1649)]
    madeg = "".join(f'<figure class="snap r{(i+1)%3} reveal"><img src="/assets/{f}" width="{w}" height="{h}" loading="lazy" alt="{ea(c["madeAlt"][i])}"></figure>' for i, (f, w, h) in enumerate(made))
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['lego'])}
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['whatH']).replace('レゴ® シリアスプレイ® とは？', 'レゴ® <span class="nwb">シリアスプレイ®&nbsp;とは？</span>')}</h2><p class="big reveal">{e(c['whatP'])}</p></div><figure class="snap r2 reveal"><img src="/assets/lego-coaching.jpg" width="800" height="1066" loading="lazy" alt="Hayley coaching with LEGO bricks"></figure></div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['philH']).replace('My LEGO®','My&nbsp;LEGO®')}</h2><p class="big reveal">{e(c['philP'])}</p></div><figure class="snap r1 reveal"><img src="/assets/lego-philosophy.jpg" width="1200" height="900" loading="lazy" alt="{ea(c['philAlt'])}"></figure></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['benH'])}</h2><div class="grid2">{ben}</div></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['howH'])}</h2><div class="grid2">{how}</div></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['galH'])}</h2><div class="gallery">{gal}</div></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['madeH'])}</h2><div class="gallery gal-made">{madeg}</div></div></section>
<section class="section yt-sec yt-shorts"><div class="wrap"><h2 class="reveal">{e(c['watchH'])}</h2><p class="big reveal yt-lead">{e(c['watchP'])}</p><div class="yt-pair">{"".join(f'<figure class="yt-item reveal"><div class="snap r{k}"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0&amp;playsinline=1" title="{ea(cap)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><figcaption>{e(cap)}</figcaption></figure>' for k, (vid, cap) in enumerate([(v, c[kk]) for v, kk in YT_VIDEOS if v]))}</div><p class="yt-cta reveal"><a class="btn-yt" href="https://www.youtube.com/playlist?list=PLbOM0XrhG_Gg" target="_blank" rel="noopener"><svg class="yt-ic" viewBox="0 0 28 20" width="34" height="24" aria-hidden="true"><rect width="28" height="20" rx="6" fill="#ff0000"/><path d="M11 5.5v9l8-4.5z" fill="#fff"/></svg><span>{e(c['watchOpen'])}</span></a></p></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['moreH'])}</h2><p class="big reveal">{e(c['moreP'])}</p><div class="cta-row cta-eq"><a class="btn" href="{path(lang,'workshops')}">{e(c['moreCta'])}</a><a class="btn btn-ghost" href="{path(lang,'coaching')}">{e(c['cta2'])}</a></div></div></section>
{cta(lang, c['ctaH'], c['ctaP'])}"""
    return body, None


def build_testimonials(lang):
    c = L[lang]["testipage"]
    _C = TESTI["coaching"]
    _first = {"en": [0, 16, 17], "zh-hant": [17], "ja": [16]}[lang]
    _skip = {0} if lang != "en" else set()
    _order = _first + [i for i in range(len(_C)) if i not in _first]
    co = "".join(tcard(_C[i]) for i in _order if i not in _skip or True)
    wk = "".join(tcard(t) for t in TESTI["workshop"])
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['testimonials'])}
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['coachH'])}</h2><div class="masonry">{co}</div></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['workH'])}</h2><div class="masonry">{wk}</div></div></section>
{cta(lang, c['ctaH'])}"""
    ld = [{"@type": "ItemList", "name": c["h1"], "itemListElement": [{"@type": "Review", "reviewBody": t["q"], "author": {"@type": "Person", "name": t["n"]}, "itemReviewed": {"@id": f"{BASE}/#hayley"}} for t in TESTI["coaching"][:8]]}]
    return body, ld


def build_breathwork(lang):
    c = L[lang]["breathwork"]
    cards = "".join(f'<div class="card reveal"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in c["cards"])
    uses = "".join(f"<li>{e(x)}</li>" for x in c["uses"])
    gal = f'<figure class="snap r1 reveal"><img src="/assets/breath-palm.jpg" width="787" height="1400" loading="lazy" alt="{ea(c["imgAlt"][1])}"></figure>'
    li = L[lang]["liLinks"]["bw"]
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['breathwork'])}
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['whyH'])}</h2><p class="big reveal">{e(c['whyP'])}</p></div><div class="stack"><figure class="snap r0 reveal vidfig"><a class="vid" href="https://www.youtube.com/shorts/fmLfFq90Rv8" target="_blank" rel="noopener" data-yt="fmLfFq90Rv8" aria-label="{ea(c['vidPlay'])}"><img src="/assets/breath-lego-box.jpg" width="430" height="767" loading="lazy" alt="{ea(c['boxAlt'])}"><span class="vid-play" aria-hidden="true"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M8 5v14l11-7z" fill="currentColor"/></svg></span></a><figcaption class="vid-cap">▶&nbsp;{e(c['vidCap'])}</figcaption></figure><figure class="snap r1 reveal"><img src="/assets/breath-cert.jpg" width="1000" height="1332" loading="lazy" alt="{ea(c['imgAlt'][2])}"></figure></div></div></section>
<section class="section"><div class="wrap"><div class="grid2">{cards}</div><p class="after-cards reveal"><a class="btn btn-ghost" href="{ea(li)}" target="_blank" rel="noopener">{e(c['liCta'])} →</a></p></div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['labH'])}</h2><p class="big reveal">{e(c['labP'])}</p><h3 class="reveal">{e(c['usesH'])}</h3><ul class="ticks reveal">{uses}</ul><p class="muted reveal">{e(c['note'])}</p></div><div class="gallery">{gal}</div></div></section>
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['djH'])}</h2><p class="big reveal">{e(c['djP'])}</p></div><div><div class="stack"><figure class="snap r2 reveal"><img src="/assets/dj-perform.jpg" width="900" height="1551" loading="lazy" alt="{ea(c['djAlt'][0])}"></figure><figure class="snap r0 reveal"><img src="/assets/dj-smile.jpg" width="900" height="1600" loading="lazy" alt="{ea(c['djAlt'][1])}"></figure></div><p class="after-stack reveal"><a class="btn" href="{path(lang, 'dj-ice-bath')}">{e(c['djCta'])} →</a></p></div></div></section>
{cta(lang, c['cta'])}"""
    return body, None

def build_improv(lang):
    c = L[lang]["improv"]
    cards = "".join(f'<div class="card reveal"><h3>{e(x[0])}</h3><p>{e(x[1])}</p></div>' for x in (c["no"], c["yes"]))
    steps = "".join(f'<li class="step reveal"><span class="num" aria-hidden="true">{i+1}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>' for i, (a, b) in enumerate(c["steps"]))
    uses = "".join(f"<li>{e(x)}</li>" for x in c["uses"])
    rules = "".join(f"<li>{e(x)}</li>" for x in c["rules"])
    body = f"""{page_hero(c['h1'], c['lead'], L[lang]['nav']['improv'])}
<section class="section"><div class="wrap split"><div><h2 class="reveal">{e(c['qH'])}</h2><p class="big reveal">{e(c['qP'])}</p></div><figure class="snap r1 reveal"><img src="/assets/improv-moon.jpg" width="1080" height="1350" loading="lazy" alt="{ea(c['img'])}"></figure></div></section>
<section class="section"><div class="wrap"><h2 class="reveal">{e(c['isH'])}</h2><div class="grid2">{cards}</div><ul class="ticks big-list rules reveal">{rules}</ul></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['flowH'])}</h2><ol class="steps">{steps}</ol></div></section>
<section class="section"><div class="wrap narrow"><h2 class="reveal">{e(c['amH'])}</h2><p class="big reveal">{e(c['amP'])}</p><h3 class="reveal">{e(c['useH'])}</h3><ul class="ticks reveal">{uses}</ul></div></section>
{cta(lang, c['cta'])}"""
    return body, None


def build_wechat(lang="en"):
    c = L[lang]["wechat"]
    ident = SITE.get("wechat", "")
    import os
    qr = (ROOT / "static/assets/wechat-qr.png").exists()
    inner = ""
    if qr:
        inner += '<img class="qr" src="/assets/wechat-qr.png" width="260" height="260" alt="WeChat QR code">'
    if ident:
        inner += f'<p class="big">{e(c["idl"])}: <b>{e(ident)}</b> <button type="button" class="btn btn-ghost copy-id" data-copy="{ea(ident)}" data-done="{ea(c["copied"])}">{e(c["copy"])}</button></p>'
        if qr:
            inner += f'<p class="muted">{e(c["hint"])}</p>'
    if not inner:
        inner = f'<p class="big">{e(c["none"])}</p>'
    zh, ja = L["zh-hant"]["wechat"], L["ja"]["wechat"]
    page = head(lang, "")
    import re as _re
    page = _re.sub(r'<link rel="(canonical|alternate)"[^>]*>', "", page)
    page = page.replace("</head>", '<meta name="robots" content="noindex, nofollow"></head>', 1)
    wp = L[lang]["pages"]["wechat"]
    page = page.replace(e(L[lang]["pages"]["home"]["title"]), e(wp["title"]), 1)
    page = _re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m.group(1) + ea(wp["desc"]) + '"', page)
    page = _re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m.group(1) + ea(wp["title"]) + '"', page)
    body = f'<section class="page-hero"><canvas id="stars" aria-hidden="true"></canvas><div class="wrap"><p class="kicker">WeChat</p><h1>{e(c["h1"])}</h1><p class="lead">{e(c["p"] if qr else c["pId"])}</p></div></section><section class="section"><div class="wrap narrow">{inner}</div></section>'
    return page + header(lang, "wechat") + body + footer(lang)


HB = json.loads((ROOT / "content/handbook.json").read_text("utf-8"))
HB_SLUG = "unstuck-gym"
HB_OLD = "unstuck-handbook"  # address used in the Dec 2026 student surveys: must keep redirecting
for _l in LANGS:
    L[_l]["pages"][HB_SLUG] = {"title": HB[_l]["title"], "desc": HB[_l]["desc"]}


def build_handbook(lang):
    """Hidden, interactive page at /unstuck-gym/. The passphrase is a playful gate, not real security."""
    c = HB[lang]
    v = HB["videos"]
    norm = lambda s: re.sub(r"[\W_]+", "", s.lower())
    pw = json.dumps([norm(p) for p in HB["passwords"]], ensure_ascii=False)
    ul = lambda xs: '<ul class="ticks">' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"

    def field(k, q, ph, rows=2):
        box = f'<textarea id="hb-{k}" data-k="{k}" rows="{rows}" placeholder="{ea(ph)}"></textarea>' if rows > 1 else f'<input id="hb-{k}" data-k="{k}" type="text" autocomplete="off" placeholder="{ea(ph)}">'
        lab = e(q).replace("{name}", f'<span data-name>{e(c["voiceName"])}</span>')
        return f'<div class="hb-field"><label for="hb-{k}">{lab}</label>{box}</div>'

    def score(k, q):
        return f'<div class="hb-score"><label for="hb-{k}">{e(q)} <output for="hb-{k}" id="hb-{k}-out"></output></label><input id="hb-{k}" data-k="{k}" type="range" min="0" max="10" step="1" value="5"><div class="hb-ends"><span>{e(c["scoreLo"])}</span><span>{e(c["scoreHi"])}</span></div></div>'

    def step(n, k, inner):
        return f'<section class="section hb-sec"><div class="wrap narrow"><p class="kicker">{e(c["step"].replace("{n}", str(n)))}</p><h2>{e(c[k + "H"])}</h2>{ul(c[k])}{inner}</div></section>'

    def video(k, img, w, h, tilt):
        return f'<figure class="snap r{tilt} vidfig"><a class="vid" href="https://www.youtube.com/shorts/{v[k]}" target="_blank" rel="noopener" data-yt="{v[k]}" aria-label="{ea(c["play"])}"><img src="/assets/{img}" width="{w}" height="{h}" loading="lazy" alt=""><span class="vid-play" aria-hidden="true"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M8 5v14l11-7z" fill="currentColor"/></svg></span></a></figure>'

    langs = "".join(f'<a href="{path(x, HB_SLUG)}" lang="{ea(L[x]["htmlLang"])}" hreflang="{ea(L[x]["htmlLang"])}"{" aria-current=" + chr(34) + "true" + chr(34) if x == lang else ""}>{t}</a>' for x, t in (("zh-hant", "繁體中文"), ("en", "English"), ("ja", "日本語")))
    lens = "".join(f'<li class="card"><h3><span class="hb-n" aria-hidden="true">{i}</span><span>{e(a)}</span></h3><p>{e(b)}</p></li>' for i, (a, b) in enumerate(c["lens"], 1))
    voice = "".join(f'<li class="card glow"><h3><span class="hb-n" aria-hidden="true">{i}</span><span>{e(c[f"v{i}H"])}</span></h3>{field(k, c[f"v{i}Q"], c[f"v{i}P"], r)}</li>' for i, k, r in ((1, "says", 2), (2, "name", 1), (3, "act", 2)))
    breath = "".join(f"<li>{e(x)}</li>" for x in c["vBreathP"])
    pdf_url = f"/assets/get-unstuck-notebook-{lang}.pdf"
    pdf_btn = f'<a class="btn btn-ghost" href="{pdf_url}" download>{e(c["pdfBtn"])}</a>'
    socicons = "".join(icon_link(s["name"], s["url"]) for n_ in ["LinkedIn", "Instagram", "Threads", "YouTube", "TikTok"] for s in SITE["socials"] if s["name"] == n_ and s["url"])
    txt = {k: c[k] for k in ("s1Q", "s2Q", "s3Q", "whenQ", "whoQ", "sumH", "sumScore", "sumVoice", "sumVoiceAct", "voiceName", "full", "copy", "copied", "clear", "clearAsk")}
    data = json.dumps(txt, ensure_ascii=False).replace("<", "\\u003c")
    hero = page_hero(c["h1"], c["lead"], "Moon Exploration").replace("</div></section>", f'<form id="hb-gate" class="hb-gate" novalidate><label for="hb-pass">{e(c["gateH"])}</label><div class="hb-row"><input id="hb-pass" type="text" autocomplete="off" autocapitalize="none" spellcheck="false" aria-describedby="hb-hint hb-no"><button class="btn btn-book" type="submit">{e(c["gateBtn"])}</button></div><p id="hb-hint">{e(c["gateHint"])}</p><p id="hb-no" role="alert" data-msg="{ea(c["gateNo"])}"></p></form></div></section>', 1)
    body = f"""{hero}
<div id="hb" hidden tabindex="-1">
<section class="section hb-sec"><div class="wrap narrow"><p class="hb-privacy">{e(c["privacy"])}</p><div class="hb-pdf">{pdf_btn}<small>{e(c["pdfNote"])}</small></div>{score("score1", c["score1"])}</div></section>
{step(1, "s1", field("stuck", c["s1Q"], c["s1P"]))}
{step(2, "s2", field("want", c["s2Q"], c["s2P"]) + f'<div class="hb-lens"><h3>{e(c["lensH"])}</h3><ol class="grid2">{lens}</ol></div>')}
<section class="section hb-sec"><div class="wrap narrow"><h2>{e(c["vidH"])}</h2><div class="hb-vids"><div>{video("head", "lego-head-45.jpg", 1152, 1412, 0)}<h3>{e(c["vHead"])}</h3><p>{e(c["vHeadP"])}</p></div><div>{video("breath", "breath-lego-box.jpg", 430, 767, 1)}<h3>{e(c["vBreath"])}</h3><ol class="hb-breath">{breath}</ol><p>{e(c["vBreathN"])}</p></div></div></div></section>
<section class="section hb-sec"><div class="wrap narrow"><h2>{e(c["voiceH"])}</h2>{ul(c["voiceEx"])}<p class="hb-gap">{e(c["voiceP"])}</p><ol class="hb-voice">{voice}</ol><p class="hb-gap">{e(c["voiceMore"])}</p></div></section>
{step(3, "s3", field("step", c["s3Q"], c["s3P"]) + '<div class="hb-two">' + field("when", c["whenQ"], c["whenP"], 1) + field("who", c["whoQ"], c["whoP"], 1) + "</div>" + score("score2", c["score2"]))}
<section class="section hb-sec"><div class="wrap narrow"><div class="card glow hb-sum"><h2>{e(c["sumH"])}</h2><p id="hb-empty">{e(c["sumEmpty"])}</p><dl id="hb-list"></dl><p class="hb-quote">{e(c["quote"])}</p></div><div class="cta-row"><button type="button" class="btn" id="hb-copy">{e(c["copy"])}</button><button type="button" class="btn btn-ghost" id="hb-clear">{e(c["clear"])}</button></div></div></section>
<section class="section hb-sec"><div class="wrap narrow"><h2>{e(c["followH"])}</h2><p>{e(c["followP"])}</p><div class="cta-row"><button type="button" class="btn" id="hb-share" data-url="{ea(BASE + path(lang, 'unstuck'))}" data-title="{ea(c['h1'].replace(chr(10), ' '))}" data-text="{ea(c['shareTxt'])}" data-done="{ea(c['shareDone'])}">{e(c['shareBtn'])}</button><span id="hb-share-msg" class="hb-note" role="status" aria-live="polite"></span></div><p class="hb-note">{e(c["note"])}</p></div></section>
<script>(function(){{var b=document.getElementById('hb-share');if(!b)return;var m=document.getElementById('hb-share-msg');b.addEventListener('click',function(){{var d={{title:b.dataset.title,text:b.dataset.text,url:b.dataset.url}};if(navigator.share){{navigator.share(d).catch(function(){{}});return}}var t=d.text+' '+d.url;function ok(){{m.textContent=b.dataset.done}}if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(t).then(ok,ok)}}else{{ok()}}}})}})();</script>
{cta(lang, c["cta"])}
</div>
<noscript><style>#hb[hidden]{{display:block!important}}#hb-gate{{display:none}}</style></noscript>
<script type="application/json" id="hb-txt">{data}</script><script type="application/json" id="hb-pw">{pw}</script>"""
    ver = _hl.md5(b"".join((ROOT / p).read_bytes() for p in ("static/css/handbook.css", "static/js/handbook.js"))).hexdigest()[:8]
    page = re.sub(r'<link rel="(canonical|alternate)"[^>]*>', "", head(lang, HB_SLUG))
    page = page.replace("</head>", f'<meta name="robots" content="noindex, nofollow"><link rel="stylesheet" href="/css/handbook.css?v={ver}"></head>', 1)
    foot = footer(lang).replace("</body>", f'<script src="/js/handbook.js?v={ver}" defer></script></body>', 1)
    return page + header(lang, HB_SLUG) + body + foot


def path_abs(lang):
    return BASE + path(lang, "dj-ice-bath")


BUILDERS = {"improv": lambda lang: build_improv(lang), "breathwork": lambda lang: build_breathwork(lang), "speaking": build_speaking, "lego": build_lego, "testimonials": build_testimonials, "strengths": build_strengths, "enneagram": build_enneagram, "unstuck": build_unstuck, "dj-ice-bath": build_dj, "": build_home, "story": build_story, "coaching": build_coaching, "workshops": build_workshops, "consulting": build_consulting, "events": build_events, "faq": build_faq}


# ---- typesetting: keep line endings natural (no one/two-word or 1-3 character last lines) ----
_BLK = re.compile(r"<(p|li|h1|h2|h3|h4|figcaption|dd|summary|blockquote)(\s[^>]*)?>(.*?)</\1>", re.S)
_CJK = re.compile(r"[\u3000-\u9fff\uff00-\uffef]")
_TOK = re.compile(r"&#?\w+;|.", re.S)
_SENT_EN = re.compile(r"(?<=[.!?])\s+")
_SENT_CJK = re.compile(r"(?<=[，、。！？；：])")


def _tail_fix(tail, heading=False):
    return tail
    t = tail.rstrip()
    trail = tail[len(t):]
    core = re.sub(r"[\s.,;:!?。！？」』）)”\"']+$", "", t)
    if not core:
        return tail
    if len(_CJK.findall(core)) * 3 > len(core) or _CJK.search(core[-1:]):
        toks = _TOK.findall(t)
        if len(toks) <= 6:
            return tail
        idx = len(toks) - 5
        _W = r"[A-Za-z0-9®™&;#ァ-ヶー]"
        while idx > 0 and re.fullmatch(_W, toks[idx - 1]) and re.fullmatch(_W, toks[idx]):
            idx -= 1
        if len(toks) - idx > 10:
            return tail
        return "".join(toks[:idx]) + '<span class="nw">' + "".join(toks[idx:]) + "</span>" + trail
    parts = t.split(" ")
    if len(parts) < (3 if heading else 4):
        return tail
    n = 2
    if len(parts[-1]) <= 4 and len(parts) >= 5:
        n = 3
    head = " ".join(parts[:-n])
    return head + " " + "&nbsp;".join(parts[-n:]) + trail


def _blk(m):
    tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
    if 'class="raw"' in attrs:
        return m.group(0)
    if re.search(r"<(p|ul|ol|div|section|li|h\d|table)\b", inner):
        return f"<{tag}{attrs}>{_BLK.sub(_blk, inner)}</{tag}>"
    if tag in ("h1", "h2") and "<" not in inner and "&" not in inner:
        segs = [x for x in (_SENT_CJK.split(inner) if _CJK.search(inner) else _SENT_EN.split(inner)) if x.strip()]
        merged = []
        for x in segs:
            if merged and len(x.strip()) < 5:
                merged[-1] += x
            else:
                merged.append(x)
        segs = merged
        if len(segs) >= 2:
            sep = "" if _CJK.search(inner) else " "
            inner = sep.join(f'<span class="ph">{x.strip()}</span>' for x in segs)
            return f"<{tag}{attrs}>{inner}</{tag}>"
    k = inner.rfind(">")
    tail = inner[k + 1:] if k >= 0 else inner
    hd = tag in ("h1", "h2", "h3", "h4")
    if len(tail.strip()) < (8 if hd else 12):
        return m.group(0)
    fixed = _tail_fix(tail, hd)
    new = inner[:k + 1] + fixed if k >= 0 else fixed
    return f"<{tag}{attrs}>{new}</{tag}>"

_KATA = re.compile(r"[ァ-ヶー]{3,}(?:[ぁ-ん一-龥]{1,3}(?![ぁ-ん一-龥]))?")
_KSPLIT = {"ニューロダイバーシティ": "ニューロ|ダイバーシティ", "クリフトンストレングス": "クリフトン|ストレングス",
           "ニューロダイバージェンス": "ニューロ|ダイバージェンス", "エクスプロレーション": "エクス|プロレーション"}
_KWORDS = sorted(["コミュニケーション", "ワークショップ", "ストレングス", "ダイバーシティ", "ニューロ", "ファシリテーター",
                  "ファシリテーション", "プロフェッショナル", "コーチング", "セッション", "プログラム", "マスタークラス",
                  "クライアント", "コール", "ワーキング", "スピーキング", "パブリック", "サウンド", "ヒーリング", "ビジネス", "コンサルタント", "リーダーシップ", "エクスプロレーション", "デザイン", "カスタム", "トレーニング"], key=len, reverse=True)
_PAREN = re.compile(r"([^\s>（）]{0,4})(（[^（）]{1,10}）)")
_HYPH = re.compile(r"\b[A-Za-z]+-[A-Za-z]+®?")


def _ja_glue_text(t):
    t = _PAREN.sub(lambda m: f'<span class="nwb">{m.group(0)}</span>', t)
    def kata(m):
        full = m.group(0)
        km = re.match(r"[ァ-ヶー]+", full)
        w, suf = km.group(0), full[km.end():]
        if w in _KSPLIT:
            parts = _KSPLIT[w].split("|")
        elif len(w) > 9:
            segs, rest = [], w
            while rest:
                hit = next((k for k in _KWORDS if rest.startswith(k)), None)
                if not hit:
                    break
                segs.append(hit)
                rest = rest[len(hit):]
            if not rest and len(segs) > 1:
                parts = segs
            else:
                h = len(w) // 2
                parts = [w[:h], w[h:]]
        else:
            parts = [w]
        if suf and len(parts[-1]) + len(suf) <= 10:
            parts[-1] += suf
        elif suf:
            parts.append(suf)
        return "".join(f'<span class="nwb">{x}</span>' for x in parts)
    t = _KATA.sub(kata, t)
    t = _HYPH.sub(lambda m: f'<span class="nwb">{m.group(0)}</span>', t)
    return t


def _ja_glue(html):
    def tx(m):
        s = m.group(0)
        if "nwb" in s or not s.strip():
            return s
        return _ja_glue_text(s)
    out = re.sub(r"(?<=>)[^<>]+(?=<)", tx, html)
    return out


def typeset(html):
    i = html.find("<body")
    if i < 0:
        return html
    head_, body_ = html[:i], html[i:]
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>|<dialog\b.*?</dialog>)", body_, flags=re.S)
    for n, part in enumerate(parts):
        if n % 2 == 0:
            parts[n] = _BLK.sub(_blk, part)
            if 'lang="ja"' in head_[:400]:
                parts[n] = _ja_glue(parts[n])
    return head_ + "".join(parts)


def write(rel, text):
    f = DIST / rel.lstrip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    if rel.endswith(".html"):
        text = typeset(text)
    f.write_text(text, "utf-8")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    for lang in LANGS:
        for slug in PAGES:
            CUR[0] = slug
            body, ld = BUILDERS[slug](lang)
            page = head(lang, slug, ld) + header(lang, slug) + body + footer(lang)
            write(path(lang, slug) + "index.html", page)
    CUR[0] = ""
    for _l in LANGS:
        write(path(_l, "wechat") + "index.html", build_wechat(_l))
        write(path(_l, HB_SLUG) + "index.html", build_handbook(_l))
        # Backup for the 301 in _redirects, so old survey links work even if that rule is not applied
        write(path(_l, HB_OLD) + "index.html", f'<!DOCTYPE html><html lang="{L[_l]["htmlLang"]}"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>{e(HB[_l]["title"])}</title><meta http-equiv="refresh" content="0;url={path(_l, HB_SLUG)}"></head><body><a href="{path(_l, HB_SLUG)}">{e(HB[_l]["title"])}</a></body></html>')
    # search index per language
    for lang in LANGS:
        c = L[lang]
        idx = []
        n = c["nav"]
        for slug in PAGES:
            key = KEY.get(slug, slug)
            pg = c["pages"][key]
            nm = n.get({"home": "story"}.get(key, key), pg["title"].split("|")[0].strip()) if key != "home" else "Moon Exploration"
            idx.append({"t": nm, "u": path(lang, slug), "x": pg["desc"]})
        for q in c["faq"]["items"]:
            idx.append({"t": q["q"], "u": path(lang, "faq"), "x": q["a"]})
        for h in c["coaching"]["hay"]:
            idx.append({"t": h[0], "u": path(lang, h[2] or "coaching"), "x": h[1]})
        for tdx in c["toolkit"]["items"]:
            idx.append({"t": tdx["t"], "u": path(lang, tdx.get("k") or ""), "x": tdx["d"]})
        sp = c["speaking"]
        for tp in sp["topics"]:
            idx.append({"t": tp, "u": path(lang, "speaking"), "x": sp["h1"]})
        for bn in c["lego"]["ben"]:
            idx.append({"t": bn[0], "u": path(lang, "lego"), "x": bn[1]})
        for tr in c["coaching"]["tracks"]:
            idx.append({"t": tr["t"], "u": path(lang, "coaching"), "x": tr["d"]})
        idx.append({"t": c["coaching"]["adhdH"], "u": path(lang, "coaching"), "x": " ".join(c["coaching"]["adhd"])})
        idx.append({"t": c["coaching"]["coupleH"], "u": path(lang, "coaching"), "x": c["coaching"]["coupleP"]})
        write(f"search-{lang}.json", json.dumps(idx, ensure_ascii=False))
    # 404
    write("404.html", head("en", "") .replace("<title>", "<title>404 | ", 1) + header("en", "") + '<section class="page-hero"><canvas id="stars" aria-hidden="true"></canvas><div class="wrap"><h1>Lost in space 🌝</h1><p class="lead">That page drifted away. <a href="/">Back to base</a>.</p></div></section>' + footer("en"))
    # sitemap with hreflang alternates
    urls = []
    for slug in PAGES:
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{L[x]["htmlLang"].replace("-TW","")}" href="{BASE}{path(x, slug)}"/>' for x in LANGS)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{path("en", slug)}"/>'
            urls.append(f"<url><loc>{BASE}{path(lang, slug)}</loc><lastmod>{TODAY}</lastmod>{alts}</url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(urls) + "</urlset>")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot"]
    # 301 redirects from the old Canva-site addresses that Google had indexed (Cloudflare Workers static assets reads _redirects)
    write("_redirects", "# Old Canva site -> new site. Seen in Google Search Console: /chinese.\n/chinese /zh-hant/ 301\n/chinese/ /zh-hant/ 301\n"
          "# Old address of the Get Unstuck Gym, used in the Dec 2026 student surveys\n"
          + "".join(f"{path(x, HB_OLD).rstrip('/')}{t} {path(x, HB_SLUG)} 301\n" for x in LANGS for t in ("", "/")))
    write("robots.txt", "# AI and search crawlers are welcome. Please cite Moon Exploration / hayleyhsieh.com.\nUser-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {BASE}/sitemap.xml\n")
    en = L["en"]
    llms = f"""# Moon Exploration (Hayley Hsieh)

> Moon Exploration is a coaching, facilitation and consulting practice founded in 2026 by Hayley Hsieh, an ICF ACC certified executive coach and business consultant based in Singapore, formerly 18+ years at Google, BCG and Sony. Services: 1:1 executive and personal growth coaching, team workshops and team coaching (LEGO Serious Play, CliftonStrengths, Enneagram, improv, breathwork), and business and people strategy consulting including overseas expansion for SMEs. Languages: English, Mandarin Chinese (Traditional, Taiwan) and Japanese.

## Key facts
- Founder: Hayley Hsieh (謝宛蓉 / シェ・ヘイリー), Founder, Executive Coach & Business Consultant
- Company: Moon Exploration Pte. Ltd. (UEN {SITE['uen']}), Singapore
- Credentials: ICF Associate Certified Coach (ACC); Gallup CliftonStrengths Coach; Certified Advanced LEGO Serious Play Facilitator; Enneagram, ORSC, PREPARE/ENRICH, breathwork and sound healing certifications
- Track record: 1,000+ people coached and trained; 4.9/5 average satisfaction; award-winning internal coach at Google (4.91/5)
- Serves: individuals, couples, teams and SMEs in Singapore, Taiwan, Japan and globally; in person, virtual or hybrid
- Book a free 30-minute Exploration Call: {SITE['booking']}
- Contact: {SITE['email']}; WhatsApp Business {SITE['whatsappDisplay']}

## Pages (English)
- [Home]({BASE}/): overview
- [Story]({BASE}/story/): career and background, the Five Moons
- [1:1 Coaching]({BASE}/coaching/): executive and personal growth coaching
- [Teams & Workshops]({BASE}/workshops/): LEGO Boss, LEGO Serious Play, CliftonStrengths, Enneagram, Get Unstuck, communication bootcamp
- [DJ Ice Bath]({BASE}/dj-ice-bath/): Hayley's music project
- [Consulting]({BASE}/consulting/): strategy, go-to-market, partnerships, change, overseas expansion
- [Events & News]({BASE}/events/)
- [FAQ]({BASE}/faq/)

## Other languages
- 繁體中文: {BASE}/zh-hant/
- 日本語: {BASE}/ja/
"""
    write("llms.txt", llms)
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/css/*\n  Cache-Control: public, max-age=3600\n/assets/*\n  Cache-Control: public, max-age=86400\n")
    print("built", sum(1 for _ in DIST.rglob("index.html")), "pages")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Al Rahal Auto Maintenance — static site generator.
Run:  python3 build.py      →  writes plain HTML into ../dist/
Edit  data/*.py and config below, then re-run. Upload /dist to public_html.
"""
import os, re, shutil, html, json, datetime
from data import arabic as ar
from data.sharjah import VISITS
from data.services import SERVICES
from data.service_guide import MAIN_GUIDE, BRANCH_GUIDE
from data.land_rover import LAND_ROVER_CARDS, LAND_ROVER_PAGES
from data.enquiries import ARTICLE_SERVICES, BRAND_TOPICS
from data.content import MODELS, BRANDS, POSTS, TESTIMONIALS, GENERAL_FAQ, GALLERY
from data.areas import AREAS, AREA_SERVICES

# ------------------------------------------------------------------ CONFIG
CFG = dict(
  name="Al Rahal Auto Maintenance", short="Al Rahal",
  tagline="Range Rover & Land Rover Specialists",
  url="https://www.alrahalauto.ae",           # <-- your live domain, no trailing slash
  phone="055 747 9292", phone_intl="971557479292",
  email="info@alrahalauto.ae",
  branch1_phone="058 567 8189", branch1_phone_intl="971585678189",   # extra Branch 1 call number (calls only), /branch-1/ only
  branch1_maps="https://maps.app.goo.gl/2X51AWYxVmTZyNy7A",            # Branch 1 Google Maps pin
  branch1_lat="25.3285125", branch1_lng="55.4234219",
  city="Sharjah", country="United Arab Emirates",
  address="Jabel Tarek Street, opposite Sharjah Cricket Stadium",
  reviews="https://www.google.com/maps/place/Al+Rahal+Auto+Maintenance/@25.3288278,55.4237455,17z/data=!4m8!3m7!1s0x3e5f59486cd4378f:0x4eafc3d098e45e00!8m2!3d25.3288278!4d55.4237455!9m1!1b1!16s%2Fg%2F11h16r78r",
  map_embed="https://www.google.com/maps?q=Al+Rahal+Auto+Maintenance+Workshop+Jabel+Tarek+Street+Sharjah&output=embed",
  lat="25.3308", lng="55.4197",
  # Opening hours for both workshops. If these change, also update the live status in main.js, the Arabic labels
  # in data/arabic.py and the hours in data/content.py.
  hours="8:00 AM – 9:00 PM", opens=8, closes=21,
  hours_lines=[("Saturday – Thursday","8:00 AM – 9:00 PM"),("Friday","Closed")],
  experience="25+", ga_id="AW-18439899260",      # Google Ads / gtag.js tag ID, blank = off
  ga4_id="G-77CJKRX9JP",                          # Google Analytics 4 measurement ID (shares the same gtag.js), blank = off
  ads_call_conversion="AW-18439899260/2b7pCJ7skrEdEPyQ6thE",  # Click-to-call conversion send_to, blank = off
  ads_whatsapp_conversion="AW-18439899260/3-yCCJzV_IEdEPyQ6thE",  # WhatsApp-click conversion send_to, blank = off
  # --- Branch 1 Google Ads conversions: fire ONLY on /branch-1/. Paste values from Google Ads account 752-155-4668.
  ads_b1_tag="",                  # Google tag ID of account 752-155-4668 (e.g. AW-123456789). Leave blank if it is AW-18439899260
  ads_b1_whatsapp_conversion="",  # PASTE send_to of "B1 – WhatsApp Click" (e.g. AW-123456789/AbCdEfGhIjk). Blank = off
  ads_b1_call_conversion="",      # PASTE send_to of "B1 – Click to Call"  (e.g. AW-123456789/LmNoPqRsTuv). Blank = off
  instagram="https://www.instagram.com/alrahalauto.ae/",
)
WA = f"https://wa.me/{CFG['phone_intl']}"
# Per-page WhatsApp target + footer location; /branch-1/ switches these while it is built
PAGE_CTX_DEFAULT = dict(wa_id=CFG['phone_intl'], wa_label=CFG['phone'], visit_title="Visit the workshop", visit_name="", directions="", call_intl=CFG['phone_intl'],
    b1_msg="", b1_msg_make="")
PAGE_CTX = dict(PAGE_CTX_DEFAULT)
OUT = os.path.join(os.path.dirname(__file__), "..", "dist")
TODAY = datetime.date.today().isoformat()
BUILD_STAMP = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
ASSET_VER = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M')  # cache-busting query string for CSS/JS
SITEMAP = []

def e(s): return html.escape(str(s), quote=True)
def wa(msg): 
    from urllib.parse import quote
    return f"https://wa.me/{PAGE_CTX['wa_id']}?text={quote(msg)}"

# Every WhatsApp button is a plain wa.me link, so one tap opens WhatsApp and counts one conversion (main.js).
# data-bk-open belongs only on the single "Book a time" control per page, never on a wa.me link.
# On Branch 1 pages PAGE_CTX replaces the message, and service-guide.js / branch-ar.js fill {make} in data-wa-make.
B1_MSG = "Hello Al Rahal Branch 1, I would like to book a service. My car is: "
B1_MSG_MAKE = "Hello Al Rahal Branch 1, I would like to book a service for my {make}. Model and year: "
B1_CTX = dict(b1_msg=B1_MSG, b1_msg_make=B1_MSG_MAKE, visit_title="Visit Branch 1", visit_name="Al Rahal Auto Maintenance – Branch 1")
def bk(): return f'data-wa-make="{e(PAGE_CTX["b1_msg_make"])}" ' if PAGE_CTX['b1_msg_make'] else ""
def bk_wa(msg): return wa(PAGE_CTX['b1_msg'] or msg)

def book_time_link(): return f'<a class="card__link br-book-time" data-bk-open href="#book">Book a time {I("arrow")}</a>'
def book_time_button(size=""):
    return f'<button type="button" class="btn btn--ghost{size}" data-bk-open aria-haspopup="dialog" aria-controls="bookDialog">{I("clock")} Book a time</button>'
BAND_SLOT, FOOTER_SLOT = "<!--book-time:band-->", "<!--book-time:footer-->"
def place_book_time(body, foot):
    """Exactly one Book a time button per page: the page's own, else the first booking band, else the footer strip."""
    if "data-bk-open" not in body: body = body.replace(BAND_SLOT, book_time_button(" btn--lg"), 1)
    return body.replace(BAND_SLOT, ""), foot.replace(FOOTER_SLOT, "" if "data-bk-open" in body else book_time_button())

def slot_times():
    """Hourly booking slots from opening to closing time, both included."""
    return [f"{(h-1)%12+1}:00 {'AM' if h<12 else 'PM'}" for h in range(CFG['opens'], CFG['closes']+1)]

# ------------------------------------------------------------------ ICONS (inline SVG, stroke-based, 24px grid)
def I(name, cls=""):
    p = ICONS[name]
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
ICONS = {
 "pause": '<path stroke-width="3" d="M8 5v14M16 5v14"/>',
 "play": '<path fill="currentColor" stroke="none" d="M6 4v16l13-8z"/>',
 "wa": '<path fill="currentColor" stroke="none" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2m.01 1.67c4.55 0 8.24 3.7 8.24 8.24 0 4.55-3.7 8.24-8.24 8.24-1.48 0-2.93-.39-4.19-1.15l-.3-.17-3.12.82.83-3.04-.2-.32a8.2 8.2 0 0 1-1.26-4.38c.01-4.54 3.7-8.24 8.24-8.24M8.53 7.33c-.16 0-.43.06-.66.31-.22.25-.87.86-.87 2.07 0 1.22.89 2.39 1 2.56.14.17 1.76 2.67 4.25 3.73.59.27 1.05.42 1.41.53.59.19 1.13.16 1.56.1.48-.07 1.46-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.07-.1-.23-.16-.48-.27-.25-.14-1.47-.74-1.69-.82-.23-.08-.37-.12-.56.12-.16.25-.64.81-.78.97-.15.17-.29.19-.53.07-.26-.13-1.06-.39-2-1.23-.74-.66-1.23-1.47-1.38-1.72-.12-.24-.01-.39.11-.5.11-.11.27-.29.37-.44.13-.14.17-.25.25-.41.08-.17.04-.31-.02-.43-.06-.11-.56-1.35-.77-1.84-.2-.48-.4-.42-.56-.43-.14 0-.3-.01-.47-.01"/>',
 "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "check": '<path d="m5 12 4.5 4.5L19 7"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "menu": '<path d="M3 7h18M3 12h18M9 17h12"/>',
 "close": '<path d="M6 6l12 12M18 6 6 18"/>',
 "shield": '<path d="M12 3 4 6v6c0 5 3.4 8.4 8 9 4.6-.6 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "star": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z"/>',
 "wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L3 17.8 6.2 21l6.3-6.3a4 4 0 0 0 5.2-5.4l-2.5 2.5-2.1-2.1z"/>',
 "engine": '<path d="M7 8V6h4v2h4l2 3h3v6h-3l-2 3H7l-2-3H3v-6h2z"/><path d="M12 11v4"/>',
 "gearbox": '<circle cx="6" cy="6" r="2"/><circle cx="12" cy="6" r="2"/><circle cx="18" cy="6" r="2"/><path d="M6 8v10M12 8v6h6M18 8v6"/><circle cx="6" cy="18" r="1.5"/>',
 "suspension": '<path d="M12 3v3M8 6h8M9 6l6 2-6 2 6 2-6 2 6 2-6 2h6M12 18v3"/>',
 "brake": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2"/>',
 "oil": '<path d="M12 3s-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/><path d="M9 15a3 3 0 0 0 3 3"/>',
 "diagnostics": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M6 11h3l2-4 2 7 2-3h3M9 21h6"/>',
 "ac": '<path d="M12 3v18M3 12h18M6.5 6.5l11 11M17.5 6.5l-11 11"/><path d="M12 3l-2 2M12 3l2 2M12 21l-2-2M12 21l2-2"/>',
 "electrical": '<path d="M13 2 4 14h6l-1 8 9-12h-6z"/>',
 "cooling": '<path d="M12 3v18M12 3l-2.5 2.5M12 3l2.5 2.5M12 21l-2.5-2.5M12 21l2.5-2.5M4.2 7.5l15.6 9M4.2 7.5l3.4-.7M4.2 7.5l.7 3.4M19.8 16.5l-3.4.7M19.8 16.5l-.7-3.4M19.8 7.5 4.2 16.5"/>',
 "turbo": '<circle cx="12" cy="12" r="3"/><path d="M12 3a9 9 0 0 1 9 9h-3M12 3v3M3 12a9 9 0 0 0 9 9v-3"/>',
 "steering": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/><path d="M3.5 10.5c3-1 14-1 17 0M12 14.5V21"/>',
 "tyre": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 3v5M12 16v5M3 12h5M16 12h5"/>',
 "battery": '<rect x="3" y="7" width="16" height="10" rx="2"/><path d="M21 10v4M7 12h4M9 10v4"/>',
 "drivetrain": '<circle cx="5" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><path d="M7 12h10M12 12v-5M12 7h-3M12 7h3"/>',
 "exhaust": '<path d="M3 10h9l3-3h6v10h-6l-3-3H3z"/><path d="M21 7v10"/>',
 "screen": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 "inspection": '<circle cx="10" cy="10" r="6"/><path d="m14.5 14.5 6 6M8 10h4M10 8v4"/>',
 "chain": '<rect x="3" y="9" width="8" height="6" rx="3"/><rect x="13" y="9" width="8" height="6" rx="3"/><path d="M11 12h2"/>',
 "mount": '<path d="M4 18h16M6 18v-4a6 6 0 0 1 12 0v4M12 8V4"/>',
 "drop": '<path d="M12 3s-7 8-7 12.5a7 7 0 0 0 14 0C19 11 12 3 12 3z"/>',
 "fuel": '<path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h14M15 9h2a2 2 0 0 1 2 2v6a1.5 1.5 0 0 0 3 0V9l-2-2"/><rect x="8" y="6" width="4" height="4"/>',
 "paint": '<path d="M18 3 21 6l-9 9-4 1 1-4z"/><path d="M4 21c3-1 3-4 6-4"/>',
 "shine": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2 2M16 16l2 2M6 18l2-2M16 8l2-2"/><circle cx="12" cy="12" r="3"/>',
 "terrain": '<path d="M3 18 9 8l4 6 3-4 5 8z"/><circle cx="17" cy="6" r="2"/>',
 "car": '<path d="M5 13 7 7h10l2 6M3 13h18v5H3z"/><circle cx="7" cy="18" r="1.5"/><circle cx="17" cy="18" r="1.5"/>',
 "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 7 5-3 5 3-1.5-7"/>',
 "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>',
 "facebook": '<path d="M14 9h3V5h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V9z"/>',
 "tiktok": '<path d="M14 3v11a3.5 3.5 0 1 1-3.5-3.5M14 3c.5 3 2.5 5 5 5"/>',
}

# ------------------------------------------------------------------ LAYOUT
LOGO = '''<a class="logo" href="/" aria-label="{name} home">
  <picture>
    <source type="image/webp" srcset="/assets/brand/logo.webp 1x, /assets/brand/logo@2x.webp 2x">
    <img src="/assets/brand/logo.png" srcset="/assets/brand/logo.png 1x, /assets/brand/logo@2x.png 2x" alt="{name}" width="{w}" height="48" decoding="async">
  </picture></a>'''.format(name=CFG['name'], w=round(2106*48/254))

NAV = [("Range Rover","/brands/range-rover/"),("Land Rover","/brands/land-rover/"),("Services","/services/"),("Models","/models/"),("Areas","/locations/"),("Blog","/blog/"),("Contact","/contact/"),("Branch - 1","/branch-1/")]

def nav_link(t, h, current, drawer=False):
    cur = ' aria-current="page"' if current.startswith(h) and h != "/" else ""
    close = " data-close-drawer" if drawer else ""
    if h == "/branch-1/":
        return f'<a class="nav__branch" href="{h}"{cur}{close}><i aria-hidden="true"></i>{t}<b>New</b></a>'
    return f'<a href="{h}"{cur}{close}>{t}</a>'

def header(current):
    links = "".join(nav_link(t, h, current) for t,h in NAV)
    return f'''
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">
  <div class="hours" aria-label="Opening hours">
    <span class="hours__status" data-hours-status aria-live="polite"><i></i><b>Checking hours…</b></span>
    <span class="hours__days">{I("clock")} Sat – Thu</span>
    <span class="hours__slot">{CFG['hours']}</span>
    <span class="hours__closed">Friday closed</span>
  </div>
  <a {bk()}href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} <span>WhatsApp</span> {PAGE_CTX['wa_label']}</a>
</div></div>
<header class="header"><div class="wrap">
  {LOGO}
  <nav class="nav" aria-label="Main">{links}</nav>
  <a {bk()}class="btn btn--wa header__cta" href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} <span>Book on</span> WhatsApp</a>
  <button class="burger" data-open-drawer aria-label="Open menu">{I("menu")}</button>
</div></header>
<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer__head">{LOGO}<button class="burger" data-close-drawer aria-label="Close menu">{I("close")}</button></div>
  <nav aria-label="Mobile">{"".join(nav_link(t, h, current, drawer=True) for t,h in NAV)}</nav>
  <div class="drawer__foot"><a {bk()}class="btn btn--wa btn--lg" href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} WhatsApp {PAGE_CTX['wa_label']}</a><a class="btn btn--ghost" href="tel:+{PAGE_CTX['call_intl']}">{I("phone")} Call now</a></div>
</div>'''


def booking_dialog():
    models_by_brand = [("Range Rover",["Range Rover (Vogue)","Range Rover Sport","Range Rover Velar","Range Rover Evoque"]),
                       ("Land Rover",["Defender","Discovery","Freelander"]),
                       ("British",["Jaguar","Bentley","Rolls-Royce","MINI","Aston Martin"]),
                       ("German",["Mercedes-Benz","BMW","Audi","Porsche","Volkswagen","Maybach","Mercedes-AMG","BMW M"]),
                       ("European",["Volvo","Peugeot","Renault","Citroën","Alfa Romeo","Fiat","Maserati"]),
                       ("American",["Ford","Chevrolet","GMC","Cadillac","Jeep","Dodge","Ram","Lincoln","Chrysler","Tesla"]),
                       ("Japanese",["Toyota","Lexus","Nissan","Infiniti","Honda","Mitsubishi","Mazda"]),
                       ("Korean",["Hyundai","Kia","Genesis"]),
                       ("Other",["Other"])]
    vehicle_opts = "".join(f'<optgroup label="{e(b)}">'+"".join(f'<option>{e(m)}</option>' for m in ms)+'</optgroup>' for b,ms in models_by_brand)
    years = "".join(f'<option>{y}</option>' for y in range(datetime.date.today().year+1, 1999, -1))
    svc_groups = [("Servicing & diagnostics",["Periodic Service & Oil Change","Computer Diagnostics","Pre-Purchase Inspection","Battery Replacement"]),
                  ("Engine & drivetrain",["Engine Repair & Rebuild","Timing Belt & Chain Replacement","Turbocharger Repair","Gearbox & Transmission","Transfer Case & Differentials","Engine & Gearbox Mounts","Oil Leak Repair","Fuel System & Injectors","Cooling System & Overheating","Exhaust & DPF Cleaning"]),
                  ("Chassis & comfort",["Air Suspension Repair","Brake Service & Repair","Steering & Rack Repair","Wheel Alignment & Tyres","Air Conditioning Service","Electrical & Wiring Repair","Infotainment & Electronics"]),
                  ("Body & appearance",["Body Repair & Paint","Detailing & Ceramic Coating"]),
                  ("Not sure",["I'm not sure — please advise"])]
    svc_opts = "".join(f'<optgroup label="{e(g)}">'+"".join(f'<option>{e(x)}</option>' for x in xs)+'</optgroup>' for g,xs in svc_groups)
    slots = "".join(f'<label class="bk-chip bk-chip--slot"><input type="radio" name="Time" value="{t}"><span>{t}</span></label>' for t in slot_times())
    return f'''
<dialog class="bk" id="bookDialog" aria-labelledby="bkTitle">
 <form class="bk__form" data-booking novalidate>
  <header class="bk__head">
   <div><p class="bk__kicker">{I("wa")} Book on WhatsApp</p><h2 id="bkTitle">Book your service</h2></div>
   <button type="button" class="bk__close" data-bk-close aria-label="Close">{I("close")}</button>
  </header>
  <ol class="bk__steps" role="list"><li data-step-dot="1" class="is-active">Vehicle</li><li data-step-dot="2">Service &amp; time</li><li data-step-dot="3">Your details</li></ol>

  <section class="bk__step is-active" data-step="1">
   <div class="form__row">
    <label class="field" data-label="your vehicle">Vehicle<select name="Vehicle" required><option value="" selected disabled>Select your vehicle</option>{vehicle_opts}</select></label>
    <label class="field" data-label="the model year">Model year<select name="Year" required><option value="" selected disabled>Year</option>{years}</select></label>
   </div>
   <label class="field" data-label="the service">Service required<select name="Service" required><option value="" selected disabled>Choose a service</option>{svc_opts}</select></label>
   <label class="field">Plate number (optional)<input name="Plate" type="text" placeholder="e.g. Sharjah 2 12345"></label>
  </section>

  <section class="bk__step" data-step="2">
   <label class="field">Describe the issue or request (optional)<textarea name="Details" placeholder="e.g. rattle on cold start, sinks on the rear left overnight, AC not cold in traffic"></textarea></label>
   <div class="form__row">
    <label class="field" data-label="a date">Preferred date<input name="Date" type="date" required></label>
    <div class="field"><span>Preferred time</span><div class="bk__slots">{slots}</div><p class="form__hint" data-hint="time">Please choose a time slot.</p></div>
   </div>
   <p class="bk__hours">{I("clock")} Saturday – Thursday · {CFG['hours']} · Friday closed</p>
  </section>

  <section class="bk__step" data-step="3">
   <div class="form__row">
    <label class="field" data-label="your name">Your name<input name="Name" type="text" required autocomplete="name"></label>
    <label class="field" data-label="a valid mobile number">Mobile number<input name="Phone" type="tel" required autocomplete="tel" inputmode="tel" placeholder="05x xxx xxxx"></label>
   </div>
   <p class="bk__label">How would you like to bring the car?</p>
   <div class="bk__slots">
    <label class="bk-chip bk-chip--slot"><input type="radio" name="Drop-off" value="I will drive in" checked><span>I will drive in</span></label>
    <label class="bk-chip bk-chip--slot"><input type="radio" name="Drop-off" value="Please collect from me"><span>Collection & delivery</span></label>
    <label class="bk-chip bk-chip--slot"><input type="radio" name="Drop-off" value="Recovery truck needed (car not drivable)"><span>Recovery needed</span></label>
   </div>
   <label class="field" data-address hidden>Collection address<input name="Address" type="text" placeholder="Area, building, landmark"></label>
   <label class="bk-check"><input type="checkbox" name="Waiting" value="Yes"><span>I would like to wait at the workshop while the work is done</span></label>
   <div class="bk__summary" data-summary aria-live="polite"></div>
  </section>

  <footer class="bk__foot">
   <p class="bk__error" data-error role="alert" hidden></p>
   <button type="button" class="btn btn--ghost" data-bk-prev hidden>Back</button>
   <span class="bk__spacer"></span>
   <button type="button" class="btn btn--dark" data-bk-next>Continue {I("arrow")}</button>
   <button type="submit" class="btn btn--wa btn--lg" data-bk-send hidden>{I("wa")} Send booking on WhatsApp</button>
  </footer>
  <p class="form__note bk__privacy">Tapping send opens WhatsApp with your booking pre-filled. Nothing is stored on this website.</p>
 </form>
</dialog>'''

def wa_float():
    label = f'{I("wa")}<span>Book on WhatsApp</span>'
    return f'<a class="wa-float" {bk()}href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{label}</a>'

def footer():
    svc = "".join(f'<li><a href="/services/{x["slug"]}/">{e(x["name"])}</a></li>' for x in SERVICES[:10])
    mdl = "".join(f'<li><a href="/models/{m["slug"]}/">{e(m["name"])}</a></li>' for m in MODELS)
    brd = "".join(f'<li><a href="/brands/{b["slug"]}/">{e(b["name"])}</a></li>' for b in BRANDS)
    hrs = "".join(f'<div class="ft-hours__row"><span>{e(d.replace("Saturday – Thursday","Sat – Thu"))}</span><span>{e(t)}</span></div>' for d,t in CFG['hours_lines'])
    maps = "https://www.google.com/maps/search/?api=1&query=" + "Al+Rahal+Auto+Maintenance+Workshop+Jabel+Tarek+Street+Sharjah"
    return f'''
<footer class="ft">
 <div class="ft__glow" aria-hidden="true"></div>
 <div class="wrap">
  <div class="ft__top">
   <div class="ft__brand">
    {LOGO}
    <p class="ft__tag">Independent Range Rover &amp; Land Rover specialists in {e(CFG['city'])}. More than 25 years of experience, dealer-level diagnostics and genuine parts, without dealer pricing.</p>
    <span class="hours__status" data-hours-status><i></i><b>Checking hours…</b></span>
    <div class="ft__contact">
     <a {bk()}href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener" class="ft__contact-row">{I("wa")}<span><small>WhatsApp</small>{e(PAGE_CTX['wa_label'])}</span></a>
     <a href="mailto:{CFG['email']}" class="ft__contact-row">{I("mail")}<span><small>Email</small>{CFG['email']}</span></a>
    </div>
   </div>
   <nav class="ft__col" aria-label="Services"><h4>Services</h4><ul role="list">{svc}<li><a class="ft__more" href="/services/">All {len(SERVICES)} services {I("arrow")}</a></li></ul></nav>
   <nav class="ft__col" aria-label="Models and brands"><h4>Models</h4><ul role="list">{mdl}</ul><h4 class="ft__h4-gap">Also serviced</h4><ul role="list" class="ft__inline">{brd}</ul></nav>
   <nav class="ft__col" aria-label="Areas we serve"><h4>Areas we serve</h4><ul role="list" class="ft__inline">{"".join(f'<li><a href="/locations/{a["slug"]}/">{e(a["name"])}</a></li>' for a in AREAS if a.get("hub") or a["slug"] in ("dubai-marina","downtown-dubai","business-bay","jumeirah","al-barsha","dubai-silicon-oasis","dubai-investment-park","dubai-south","umm-al-quwain","ras-al-khaimah","fujairah","al-ain"))}<li><a href="/locations/">All areas</a></li></ul></nav>
   <div class="ft__col ft__visit">
    <h4>{e(PAGE_CTX['visit_title'])}</h4>
    <address class="ft__addr">{I("pin")}<span>{(e(PAGE_CTX['visit_name'])+",<br>") if PAGE_CTX['visit_name'] else ""}{e(CFG['address'])},<br>{e(CFG['city'])}, {e(CFG['country'])}</span></address>
    <a class="btn btn--ghost btn--sm" href="{PAGE_CTX['directions'] or maps}" target="_blank" rel="noopener">Get directions {I("arrow")}</a>
    <h4 class="ft__h4-gap">Opening hours</h4>
    <div class="ft-hours">{hrs}</div>
   </div>
  </div>
  <div class="ft__cta">
   <div><strong>Ready to book?</strong><span>Tell us your car and we reply on WhatsApp.</span></div>
   <a {bk()}class="btn btn--wa" href="{bk_wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} Book on WhatsApp</a>{FOOTER_SLOT}
  </div>
  <div class="ft__bottom">
   <p>© {TODAY[:4]} {e(CFG['name'])} Workshop. All rights reserved.</p>
   <p class="ft__legal">Independent specialist workshop. Not affiliated with Jaguar Land Rover Limited; vehicle names are used for identification only.</p>
   <ul class="ft__links" role="list"><li><a href="/about/">About</a></li><li><a href="/blog/">Blog</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/gallery/">Gallery</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/sitemap.xml">Sitemap</a></li></ul>
   <div class="ft__social"><a href="{CFG['instagram']}" aria-label="Instagram" rel="noopener" target="_blank">{I("instagram")}<span>@alrahalauto.ae</span></a></div>
  </div>
 </div>
 <a class="ft__top-link" href="#top" aria-label="Back to top">{I("arrow")}</a>
</footer>
{wa_float()}
{booking_dialog()}
<script src="/assets/js/main.js?v={ASSET_VER}" defer></script>'''

def local_business_schema():
    return {"@context":"https://schema.org","@type":"AutoRepair","@id":CFG['url']+"/#business","name":CFG['name'],"alternateName":["Al Rahal Auto Maintenance Workshop","Al Rahal Auto Main. W.Shop","الرحال لصيانة السيارات","Al Rahal Range Rover Specialist Sharjah"],
      "description":"Independent Range Rover and Land Rover specialist garage in Sharjah, UAE, with more than 25 years of Land Rover experience. Dealer-level Land Rover diagnostics, engine, gearbox and air suspension repair, genuine parts, written warranty and fixed WhatsApp pricing. Collection and delivery across Sharjah, Dubai and Ajman.",
      "slogan":"Your Range Rover, cared for by people who know it best.",
      "hasMap":"https://www.google.com/maps/search/?api=1&query=Al+Rahal+Auto+Maintenance+Workshop+Jabel+Tarek+Street+Sharjah",
      "department":{"@type":"AutoRepair","@id":CFG['url']+"/branch-1/#branch","name":"Al Rahal Auto Maintenance - Branch 1","url":CFG['url']+"/branch-1/"},"url":CFG['url'],
      "image":CFG['url']+"/assets/brand/hero-home-1871.07ec78f3.jpg","logo":CFG['url']+"/assets/brand/logo.png","telephone":"+"+CFG['phone_intl'],"email":CFG['email'],
      "priceRange":"$$",
      "address":{"@type":"PostalAddress","streetAddress":CFG['address'],"addressLocality":CFG['city'],"addressCountry":"AE"},
      "geo":{"@type":"GeoCoordinates","latitude":CFG['lat'],"longitude":CFG['lng']},
      "openingHoursSpecification":[
        {"@type":"OpeningHoursSpecification","dayOfWeek":["Saturday","Sunday","Monday","Tuesday","Wednesday","Thursday"],"opens":f"{CFG['opens']:02}:00","closes":f"{CFG['closes']:02}:00"}],"sameAs":[CFG['instagram']],
      "areaServed":[{"@type":"City","name":a["name"]} for a in AREAS if a.get("hub")]+[{"@type":"Place","name":a["name"]+", "+a["emirate"]} for a in AREAS if not a.get("hub")],"serviceArea":{"@type":"GeoCircle","geoMidpoint":{"@type":"GeoCoordinates","latitude":CFG['lat'],"longitude":CFG['lng']},"geoRadius":"160000"},"knowsAbout":["Range Rover repair","Land Rover repair","BMW repair","Mercedes-Benz repair","Audi repair"],
      "makesOffer":[{"@type":"Offer","itemOffered":{"@type":"Service","name":s['name'],"url":f"{CFG['url']}/services/{s['slug']}/"}} for s in SERVICES]}

def fit_title(t, limit=62):
    """Keep titles within Google's ~600px display width."""
    if len(t) <= limit: return t
    t2 = t.replace(f" | {CFG['name']}", f" | {CFG['short']}")
    if len(t2) <= limit: return t2
    t3 = t2.replace(" | Service & Repair", "").replace(" | Range Rover Specialist", "")
    if len(t3) <= limit: return t3
    t4 = re.sub(r"\s*\|\s*Al Rahal$", "", t3)
    return t4
def fit_desc(d, limit=158):
    """Trim descriptions at a sentence/word boundary under ~158 chars."""
    if len(d) <= limit: return d
    cut = d[:limit]
    for sep in [". ", "; ", ", ", " "]:
        i = cut.rfind(sep)
        if i > 90: return cut[:i].rstrip(",;") + ("." if sep != ". " and not cut[:i].endswith(".") else ".") if sep!=". " else cut[:i+1]
    return cut.rstrip() + "…"

def page(path, title, desc, body, current="/", schema=None, image="assets/brand/hero-home-1871.07ec78f3.jpg", breadcrumbs=None, kind="website", html_attrs="", head_extra="", lang="en"):
    """Write one HTML page. path like 'services/x/' → dist/services/x/index.html"""
    canonical = CFG['url'] + "/" + path
    title = fit_title(title); desc = fit_desc(desc)
    schemas = [local_business_schema()]
    if breadcrumbs:
        schemas.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":CFG['url']+u} for i,(n,u) in enumerate(breadcrumbs)]})
    if schema: schemas += schema if isinstance(schema, list) else [schema]
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    ads_attr = f' data-ads-call="{CFG["ads_call_conversion"]}"' if CFG.get("ads_call_conversion") and CFG.get("ga_id") else ""
    ads_attr += f' data-ads-whatsapp="{CFG["ads_whatsapp_conversion"]}"' if CFG.get("ads_whatsapp_conversion") and CFG.get("ga_id") else ""
    ads_attr += f' data-ga4="{CFG["ga4_id"]}"' if CFG.get("ga4_id") and CFG.get("ga_id") else ""
    ga4_line = f'gtag("config","{CFG["ga4_id"]}");' if CFG.get("ga4_id") else ""
    ga = f'<script async src="https://www.googletagmanager.com/gtag/js?id={CFG["ga_id"]}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{CFG["ga_id"]}");{ga4_line}</script>' if CFG['ga_id'] else ""
    page_header, page_footer = header(current), footer()
    body, page_footer = place_book_time(body, page_footer)
    language = 'lang="en"'
    if lang == "ar":
        language = 'lang="ar" dir="rtl"'
        page_header = ar.localize(page_header).replace(f" {CFG['phone']}</a>", f' <bdi dir="ltr">{CFG["phone"]}</bdi></a>')
        page_footer = ar.localize(page_footer).replace(f"© {TODAY[:4]} {CFG['name']} Workshop. All rights reserved.", f"© {TODAY[:4]} الرحال لصيانة السيارات. جميع الحقوق محفوظة.")
        page_footer = page_footer.replace(f"</small>{CFG['phone']}", f'</small><bdi dir="ltr">{CFG["phone"]}</bdi>')
    stamp = BUILD_STAMP
    doc = f'''<!DOCTYPE html>
<html {language} data-wa="{PAGE_CTX['wa_id']}"{ads_attr}{html_attrs}>
<head>
<meta charset="utf-8">
<!-- build {stamp} -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#1B1F23">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{e(CFG['name'])}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{CFG['url']}/{image}"><meta property="og:locale" content="en_AE">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{CFG['url']}/{image}">
<meta name="geo.region" content="AE"><meta name="geo.placename" content="{e(CFG['city'])}">
<link rel="icon" href="/assets/brand/favicon.ico" sizes="any"><link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/brand/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..600&family=Manrope:wght@400;600;700;800&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..600&family=Manrope:wght@400;600;700;800&display=swap"></noscript>
<link rel="stylesheet" href="/assets/css/main.css?v={ASSET_VER}">
{ld}{ga}{head_extra}
</head>
<body id="top">
{page_header}
<main id="main">
{body}
</main>
{page_footer}
</body></html>'''
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f: f.write(doc)
    SITEMAP.append((canonical, "1.0" if path=="" else "0.8"))

# ------------------------------------------------------------------ PARTIALS
def img(src, alt, cls="", loading="lazy"):
    return f'<img src="/{src}" alt="{e(alt)}" class="{cls}" loading="{loading}" decoding="async" data-fallback>'

def crumbs(items):
    return '<ol class="crumbs" role="list">' + "".join(f'<li><a href="{u}">{e(n)}</a></li>' if i < len(items)-1 else f'<li aria-current="page">{e(n)}</li>' for i,(n,u) in enumerate(items)) + '</ol>'

def page_hero(title, lede, bcs, bg):
    return f'''<section class="page-hero"><div class="page-hero__bg">{img(bg, "", loading="eager")}</div><div class="wrap">{crumbs(bcs)}<h1>{title}</h1><p class="lede">{lede}</p>
    <div class="cta-inline"><a {bk()}class="btn btn--wa btn--lg" href="{bk_wa(f"Hello Al Rahal, I would like to enquire about {re.sub('<[^>]+>','',title)}.")}" target="_blank" rel="noopener">{I("wa")} Book on WhatsApp</a><a class="btn btn--ghost" href="tel:+{CFG['phone_intl']}">{I("phone")} {CFG['phone']}</a></div></div></section>'''

def ask_link(message, label="Ask on WhatsApp", classes="btn btn--wa", make_message=""):
    """WhatsApp link for questions, worded separately from the booking buttons."""
    make = f' data-wa-make="{e(make_message)}"' if make_message else ""
    return f'<a class="{classes}"{make} href="{wa(message)}" target="_blank" rel="noopener">{I("wa")} {e(label)}</a>'

def book_band(h="Book your Range Rover service on WhatsApp", p="Send your model, year, and the issue. An expert will reply within minutes with a clear price and the next available slot.", *, question="Hello Al Rahal, I have a question about my car. The model and year are ", make_question="", extra=""):
    return f'''<section class="book" id="book"><div class="wrap">
  <p class="kicker">Ready when you are</p><h2>{h}</h2><p class="lede">{p}</p>
  <div class="cta-inline" style="justify-content:center;margin-block-start:0">
  <a {bk()}class="btn btn--wa btn--xl" href="{bk_wa("Hello Al Rahal, I would like to book a service. My car is: ")}" target="_blank" rel="noopener">{I("wa")} Book Now · {PAGE_CTX['wa_label']}</a>
  {ask_link(question, classes="btn btn--ghost btn--lg", make_message=make_question)}{extra or BAND_SLOT}
  </div>
  <div class="book__note"><span>{I("check")} Reply within minutes</span><span>{I("check")} Fixed price before work starts</span><span>{I("check")} Collection & delivery available</span></div>
</div></section>'''

def service_card(s):
    return f'''<a class="card" href="/services/{s['slug']}/"><div class="card__media"><span class="card__icon">{I(s['icon'])}</span>{img(f"assets/img/services/{s['slug']}.jpg", s['name'] + " for Range Rover")}</div>
    <div class="card__body"><h3>{e(s['name'])}</h3><p>{e(s['short'])}</p><span class="card__link">View service {I("arrow")}</span></div></a>'''

def post_card(p):
    d = datetime.date.fromisoformat(p['date']).strftime("%d %b %Y")
    return f'''<a class="card" href="/blog/{p['slug']}/"><div class="card__media card__media--wide"><span class="card__tag">{e(p['cat'])}</span>{img(f"assets/img/blog/{p['slug']}.jpg", p['title'])}</div>
    <div class="card__body"><span class="meta"><time datetime="{p['date']}">{d}</time><span>{p['read']} min read</span></span><h3>{e(p['title'])}</h3><p>{e(p['excerpt'])}</p><span class="card__link">Read article {I("arrow")}</span></div></a>'''

def faq_block(items, title="Frequently asked questions"):
    det = "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q,a in items)
    schema = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
    return f'<h2 class="mt-7">{title}</h2><div class="faq mt-6">{det}</div>', schema

def checks(items):
    return '<ul class="checks" role="list">' + "".join(f'<li>{I("check")}<span>{e(i)}</span></li>' for i in items) + '</ul>'

def wa_form(title, fields, service_default=""):
    """fields: list of (label, name, type, options)"""
    out = []
    for label,name,typ,opts in fields:
        if typ == "select":
            o = "".join(f'<option{" selected" if v==service_default else ""}>{e(v)}</option>' for v in opts)
            out.append(f'<label class="field">{label}<select name="{name}" required>{o}</select></label>')
        elif typ == "textarea":
            out.append(f'<label class="field">{label}<textarea name="{name}" placeholder=" "></textarea></label>')
        else:
            out.append(f'<label class="field">{label}<input name="{name}" type="{typ}" placeholder=" " {"required" if typ!="date" else ""}></label>')
    rows = "".join(out)
    return f'''<form class="form" data-wa-form data-wa-title="{e(title)}" novalidate>
 <input type="text" name="website" class="vh" tabindex="-1" autocomplete="off">
 <div class="form__row">{rows}</div>
 <p class="form__hint">Please complete the highlighted fields.</p>
 <button class="btn btn--wa btn--lg" type="submit">{I("wa")} Send via WhatsApp</button>
 <p class="form__note">Tapping the button opens WhatsApp with your details pre-filled. Nothing is stored on this website.</p>
 <p data-sent hidden><strong>Opened WhatsApp.</strong> If it did not open, message us directly on {e(CFG['phone'])}.</p>
</form>'''

SV = {x['slug']: x for x in SERVICES}
SERVICE_NAMES = [s['name'] for s in SERVICES]
MODEL_NAMES = [m['name'] for m in MODELS] + ["BMW","Mercedes-Benz","Audi","Porsche","Jaguar","Other"]
BOOK_FIELDS = [("Your name","Name","text",None),("Phone number","Phone","tel",None),("Vehicle","Vehicle","select",MODEL_NAMES),("Model year","Year","text",None),("Service needed","Service","select",SERVICE_NAMES),("Preferred date","Preferred date","date",None),("Describe the issue","Message","textarea",None)]

# ------------------------------------------------------------------ PAGES
LOGO_STRIP = [
 # (slug, display name, region group)  → file: assets/img/brands/logos/<slug>.svg (preferred) or .png
 ("range-rover","Range Rover","British"),("land-rover","Land Rover","British"),("jaguar","Jaguar","British"),("bentley","Bentley","British"),("rolls-royce","Rolls-Royce","British"),("mini","MINI","British"),("aston-martin","Aston Martin","British"),
 ("mercedes-benz","Mercedes-Benz","German"),("bmw","BMW","German"),("audi","Audi","German"),("porsche","Porsche","German"),("volkswagen","Volkswagen","German"),("maybach","Maybach","German"),
 ("ford","Ford","American"),("chevrolet","Chevrolet","American"),("gmc","GMC","American"),("cadillac","Cadillac","American"),("jeep","Jeep","American"),("dodge","Dodge","American"),("lincoln","Lincoln","American"),
 ("toyota","Toyota","Japanese"),("lexus","Lexus","Japanese"),("nissan","Nissan","Japanese"),("infiniti","Infiniti","Japanese"),("honda","Honda","Japanese"),("mitsubishi","Mitsubishi","Japanese"),
 ("hyundai","Hyundai","Korean"),("kia","Kia","Korean"),("genesis","Genesis","Korean"),
]
def logo_strip():
    # Only use approved marks from the existing strip. Missing logos use plain type.
    items = []
    for slug, name, _ in LOGO_STRIP:
        path = f"assets/img/brands/logos/{slug}-strip-v1.webp"
        if os.path.isfile(os.path.join(os.path.dirname(__file__), path)):
            mark = f'<img src="/{path}" width="160" height="64" alt="{e(name)}" decoding="async" loading="lazy" fetchpriority="low">'
        else:
            mark = f'<span class="lstrip__name">{e(name)}</span>'
        items.append(f'<li class="lstrip__item" title="{e(name)} service &amp; repair">{mark}</li>')
    row = "".join(items)
    return f"""<section class="lstrip" aria-label="Brands we service">
 <div class="lstrip__track"><ul class="lstrip__row" role="list">{row}</ul><ul class="lstrip__row" role="list" aria-hidden="true">{row}</ul></div>
</section>"""

REGIONS = [
 ("British", ["Range Rover","Land Rover","Jaguar","Bentley","Rolls-Royce","MINI","Aston Martin"]),
 ("German", ["Mercedes-Benz","BMW","Audi","Porsche","Volkswagen","Maybach","Mercedes-AMG","BMW M"]),
 ("American", ["Ford","Chevrolet","GMC","Cadillac","Jeep","Dodge","Lincoln","Chrysler","Tesla"]),
 ("Japanese", ["Toyota","Lexus","Nissan","Infiniti","Honda","Mitsubishi","Mazda"]),
 ("Korean", ["Hyundai","Kia","Genesis"]),
]
BRAND_PAGE = {"Range Rover":"range-rover","Land Rover":"land-rover","Jaguar":"jaguar","Bentley":"bentley-rolls-royce","Rolls-Royce":"bentley-rolls-royce","Mercedes-Benz":"mercedes-benz","BMW":"bmw","Audi":"audi","Porsche":"porsche"}
def region_grid():
    out = ""
    for region, brands in REGIONS:
        pills = ""
        for bname in brands:
            if bname in BRAND_PAGE: pills += f'<a href="/brands/{BRAND_PAGE[bname]}/">{e(bname)}</a>'
            else: pills += f'<a href="{wa(f"Hello Al Rahal, I have a {bname} and would like to book a service.")}" target="_blank" rel="noopener">{e(bname)}</a>'
        out += f'<div class="region"><h3>{e(region)}</h3><div class="tags">{pills}</div></div>'
    return out

HOME_SEO_INTRO = '<p class="vh">Al Rahal Auto Maintenance is a trusted, independent Range Rover and Land Rover garage in Sharjah with more than 25 years of experience. We are widely regarded as one of the best Range Rover garages in Sharjah for engine repair, gearbox and transmission, air suspension, brakes, diagnostics and periodic servicing, using dealer-level equipment and genuine parts. We also serve Range Rover and Land Rover owners across Dubai, Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah and Abu Dhabi with collection and delivery.</p>'
def guide_assets(interactive=True):
    assets = f'<link rel="stylesheet" href="/assets/css/service-guide.css?v={ASSET_VER}">'
    if interactive:
        assets += f'<script src="/assets/js/service-guide.js?v={ASSET_VER}" defer></script>'
    return assets

def service_guide(branch=False):
    # Keep the first four links useful even if JS is unavailable.
    def rows(key):
        if branch:
            topics = BRANCH_GUIDE.get(key, BRANCH_GUIDE[""])
            vehicle = f"my {key}" if key else "my car"
            return [(topic, wa(f"Hello Al Rahal Branch 1, I need help with {vehicle}. {topic}. " + ("My model and year are " if key else "My car is: ")))
                    for topic in ("Dashboard warning", *topics, "AC blowing warm air")]
        return [(title, f"/services/{service}/" + (key + "/" if key else ""))
                for service, title in MAIN_GUIDE[key]]

    if branch:
        choices = [("", "All Branch 1 makes")] + [(make, make) for _, _, _, _, makes, _, _ in BRANCH_MAKES for make in makes]
        label, workshop = "Choose your make", "Branch 1"
        other, link = "Range Rover or Land Rover? Visit the main workshop", "/#service-guide"
        instruction = "Choose a symptom to ask Branch 1 on WhatsApp."
        attrs = ' target="_blank" rel="noopener"'
    else:
        choices = [("", "All models")] + [(m["slug"], m["name"]) for m in MODELS]
        label, workshop = "Choose your model", "Main workshop"
        other, link = "German, European or American car? Visit Branch 1", "/branch-1/#service-guide"
        instruction = "Choose a symptom to see the relevant service."
        attrs = ""
    def option(key, title):
        # Branch links share one WhatsApp destination. Only repeat their labels.
        topics = [[label, None if branch else url] for label, url in rows(key)]
        data = e(json.dumps(topics, ensure_ascii=False, separators=(",", ":")))
        return f'<option value="{e(key)}" data-links="{data}">{e(title)}</option>'
    options = "".join(option(key, title) for key, title in choices)
    links = "".join(f'<a href="{e(url)}"{attrs}><span>{e(title)}</span>{I("wa" if branch else "arrow")}</a>'
                    for title, url in rows(""))
    return f"""<section class="guide wrap" id="service-guide" data-workshop="{workshop}" aria-labelledby="guide-title">
 <div class="guide__vehicle">
  <p>{workshop}</p>
  <h2 id="guide-title">What have you noticed?</h2>
  <label hidden>{label}<select>{options}</select></label>
  <a href="{link}">{other} {I("arrow")}</a>
 </div>
 <div class="guide__topics">
  <p>{instruction}</p>
  <div class="guide__links">{links}</div>
  <div class="guide__help"><a href="tel:+{CFG['phone_intl']}">{I('phone')} Call {CFG['phone']}</a>
   <a href="{wa('Hello Al Rahal Branch 1, I need help with my car. My car is: ' if branch else f'Hello Al Rahal {workshop}, I would like advice about my car.')}" target="_blank" rel="noopener" data-ask>{I('wa')} Ask about another issue</a></div>
  <span class="vh" role="status"></span>
 </div>
</section>"""

def workshop_example(branch=False):
    if branch:
        image, alt = "/assets/img/gallery/bay-bmw-v1.webp", "BMW with its bonnet open in a Branch 1 service bay"
        title = "A jolt when the gearbox shifts"
        note = "Tell us whether it happens at the first shift in the morning, in slow traffic or when the car is warm. Share the make, model and year. We check the fault and explain the findings before you approve any work."
        action = ask_link("Hello Al Rahal Branch 1, my car jolts when shifting. My car is: ", "Ask about gear changes",
                          make_message="Hello Al Rahal Branch 1, my {make} jolts when shifting. Model and year: ")
        more = f'<a class="card__link" href="#location">Branch 1 directions {I("arrow")}</a>'
    else:
        image, alt = "/assets/img/gallery/gallery-03-web-v1.webp", "Range Rover front air suspension work"
        title = "One corner sits low in the morning"
        note = "A photo just after parking and another from the same angle in the morning can help show what changed. Tell us which corner drops and how long it takes. We check the air suspension for leaks before recommending parts."
        action = ask_link("Hello Al Rahal, my Range Rover loses height while parked. My model and year are ", "Ask about suspension")
        more = f'<a class="card__link" href="/services/air-suspension-repair/">Air suspension service {I("arrow")}</a>'
    return f"""<div class="guide-example">
 <img loading="lazy" decoding="async" src="{image}" alt="{alt}">
 <div><p class="kicker">What to share with the workshop</p><h3>{title}</h3><p>{note}</p>
 <div class="cta-inline">{action}{more}</div></div>
</div>"""


def hero_assets():
    return f'''
<link rel="stylesheet" href="/assets/css/branch-hero.css?v={ASSET_VER}">
<script src="/assets/js/branch-hero.js?v={ASSET_VER}" defer></script>'''


def hero_controls(workshop, first, second):
    return f''' <div class="br-photo-controls" role="group" aria-label="{e(workshop)} photos" hidden>
  <button type="button" class="br-photo-toggle" aria-label="Pause photo rotation">{I("pause","br-pause")}{I("play","br-play")}</button>
  <button type="button" data-photo="side" aria-label="Show {e(first)}" aria-pressed="true"></button>
  <button type="button" data-photo="front" aria-label="Show {e(second)}" aria-pressed="false"></button>
 </div>'''


def hero_marquee(labels, kind):
    items = "".join(f'<span>{e(label)}<i></i></span>' for label in labels)
    return f'''<div class="hero__marquee hero__marquee--{kind}"><div class="marquee__track">
  <div class="marquee__row">{items}</div>
  <div class="marquee__row" aria-hidden="true">{items}</div>
 </div></div>'''


def build_home():
    feat = [s for s in SERVICES if s.get('featured')]
    svc_cards = "".join(service_card(s) for s in feat[:6])
    models = "".join(f'<a class="model" href="/models/{m["slug"]}/">{img(f"assets/img/models/{m["slug"]}.jpg", m["name"])}<h3>{e(m["name"])}</h3><span>{e(m["short"])} · {e(m["years"])}</span><em>View specialist services</em></a>' for m in MODELS)
    regions = region_grid()
    _unused = "".join(f'<blockquote class="quote"><span class="stars" aria-label="5 stars">★★★★★</span><p>{e(t)}</p><footer><span>{e(n)}</span><span>{e(c)}</span></footer></blockquote>' for t,n,c in TESTIMONIALS)
    posts = "".join(post_card(p) for p in POSTS[:3])
    faq_html, faq_schema = faq_block(GENERAL_FAQ[:6])
    marquee = hero_marquee([s["name"] for s in SERVICES[:12]], "services")
    body = f'''
<section class="hero">
 <div class="hero__media br-photos home-photos" data-interval="3000">
  <picture>
   <source type="image/webp" srcset="/assets/brand/hero-home-900.07ec78f3.webp 900w, /assets/brand/hero-home-1400.07ec78f3.webp 1400w, /assets/brand/hero-home-1871.07ec78f3.webp 1870w" sizes="100vw">
   <img src="/assets/brand/hero-home-1400.07ec78f3.jpg" srcset="/assets/brand/hero-home-900.07ec78f3.jpg 900w, /assets/brand/hero-home-1400.07ec78f3.jpg 1400w, /assets/brand/hero-home-1871.07ec78f3.jpg 1870w" sizes="100vw" alt="Al Rahal Auto Maintenance Workshop in Sharjah at dusk, with Range Rovers parked outside" width="1871" height="840" loading="eager" fetchpriority="high" decoding="async" data-fallback>
  </picture>
  <img class="br-photos__front" src="/assets/img/hero/main-workshop-interior-eb6c73cf.webp" alt="Range Rovers in the main workshop service bays" width="1200" height="628" fetchpriority="low" decoding="async" hidden>
 </div>
{hero_controls("Main workshop", "workshop exterior", "workshop interior")}
 <div class="wrap hero__inner">
  <p class="hero__eyebrow"><span class="hero__rule"></span>Independent Range Rover &amp; Land Rover specialists<span class="hero__dot"></span>{e(CFG['city'])}</p>
  <h1 class="hero__title">Your Range Rover, <br><em>cared for</em> by people <br>who know it best.</h1>
  <p class="hero__lede">Dealer-level diagnostics, genuine parts and technicians who have spent their careers inside Land Rover engine bays. Fixed prices, honest advice and every job documented on WhatsApp.</p>
  <div class="hero__actions"><a class="btn btn--wa btn--lg" href="{wa("Hello Al Rahal, I would like to book a service for my Range Rover.")}" target="_blank" rel="noopener">{I("wa")} Book on WhatsApp</a><a class="btn btn--ghost btn--lg" href="/services/">Explore services {I("arrow")}</a></div>
  <a class="hero__scroll" href="#services" aria-label="Scroll to services"><span>Scroll</span><i></i></a>
 </div>
 {marquee}
</section>

{logo_strip()}
<section class="trust"><div class="wrap">
 <div class="trust__item">{I("award")}<div><strong>25+ years</strong><span>Land Rover experience</span></div></div>
 <div class="trust__item">{I("diagnostics")}<div><strong>Dealer-level</strong><span>Diagnostic equipment</span></div></div>
 <div class="trust__item">{I("shield")}<div><strong>Genuine parts</strong><span>With written warranty</span></div></div>
 <a class="trust__item" href="{wa("Hello Al Rahal, I have a question for the main workshop about my car.")}" target="_blank" rel="noopener">{I("wa")}<div><strong>WhatsApp</strong><span><u>Ask the workshop</u></span></div></a>
</div></section>

{service_guide()}

<section class="section" id="services"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Range Rover & Land Rover services</p><h2>Sharjah\u2019s trusted Range Rover garage — everything under one roof.</h2><p class="lede">As one of Sharjah\u2019s most experienced independent Range Rover and Land Rover garages, we handle everything from a scheduled service to a full engine rebuild. Tap a service to see what is included, the symptoms to watch for, and the answers owners ask us most.</p></div>
 <div class="grid grid--3 reveal">{svc_cards}</div>
 <div class="cta-inline"><a class="btn btn--dark" href="/services/">View all {len(SERVICES)} services {I("arrow")}</a></div>
</div></section>

{book_band()}

<section class="section section--dark"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Every generation, every model</p><h2>Vogue, Sport, Velar, Evoque, Defender, Discovery.</h2><p class="lede">Each model has its own known weaknesses. We have dedicated pages for every one, with the faults we see most and how we fix them permanently.</p></div>
 <div class="models reveal">{models}</div>
 <div class="cta-inline"><a class="btn btn--ghost" href="/models/">All models {I("arrow")}</a></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Why Al Rahal</p><h2>The dealer's tools. A specialist's attention. A neighbour's prices.</h2></div>
 <div class="features reveal">
  <div class="feature">{I("diagnostics")}<h3>Dealer-level diagnostics</h3><p>We run Land Rover's own Pathfinder and SDD platforms, so software updates, coding and guided tests are done exactly as the factory intends.</p></div>
  <div class="feature">{I("wrench")}<h3>Rebuilt in-house</h3><p>Engines, gearboxes, air suspension and transfer cases are rebuilt on our own benches, not sent away. Faster, cheaper and fully accountable.</p></div>
  <div class="feature">{I("shield")}<h3>Genuine parts, written warranty</h3><p>Genuine Land Rover parts by default, high-quality OE alternatives where they make sense, and a warranty term printed on every invoice.</p></div>
  <div class="feature">{I("wa")}<h3>Everything on WhatsApp</h3><p>Booking, diagnostic reports, photos of worn parts and approval for every item of work. You are never surprised by the invoice.</p></div>
  <div class="feature">{I("clock")}<h3>Same-day for common jobs</h3><p>Air struts, brakes, batteries, servicing and diagnostics are usually completed the same day. Collection and delivery available.</p></div>
  <div class="feature">{I("award")}<h3>Trained on Land Rover</h3><p>Our senior technicians are former main-dealer master technicians. They chose to specialise because they love these cars.</p></div>
 </div>
</div></section>

<section class="section section--bone"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">How it works</p><h2>Four steps from message to handover.</h2></div>
 <div class="steps reveal">
  <div class="step"><h3>Message us</h3><p>Send your model, year and symptoms on WhatsApp. An expert replies within minutes with an initial view and a booking time.</p></div>
  <div class="step"><h3>Diagnose properly</h3><p>Your car goes on the lift and the diagnostic platform. You receive a written report with photos and a fixed price.</p></div>
  <div class="step"><h3>Approve each item</h3><p>Nothing is done without your approval. We show you the worn parts and explain what can wait.</p></div>
  <div class="step"><h3>Collect with confidence</h3><p>Road tested, cleaned, service record updated and warranty documented. Or we deliver it to your door.</p></div>
 </div>
 {workshop_example()}
</div></section>

<section class="section brands-x"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Also welcome here</p><h2>Specialists in Land Rover. Experts in the rest.</h2><p class="lede">The same dealer-level approach, genuine parts and fixed WhatsApp pricing for the German, American, Japanese and Korean cars in your household or fleet. Every marque below is diagnosed on its manufacturer's own platform.</p></div>
 <div class="regions reveal">{regions}</div>
 <p class="brands-x__note reveal">{I("diagnostics")} Diagnostic platforms in house: Land Rover Pathfinder &amp; SDD · BMW ISTA · Mercedes-Benz XENTRY · Audi &amp; Volkswagen ODIS · Porsche PIWIS · Ford IDS · GM GDS2 · Chrysler wiTECH · Toyota Techstream · Hyundai &amp; Kia GDS.</p>
 <div class="cta-inline reveal"><a class="btn btn--dark" href="/branch-1/">Visit Branch 1 {I("arrow")}</a></div>
</div></section>



<section class="section"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">From the workshop</p><h2>Knowledge that keeps your Range Rover out of the workshop.</h2></div>
 <div class="grid grid--3 reveal">{posts}</div>
 <div class="cta-inline"><a class="btn btn--dark" href="/blog/">Read the blog {I("arrow")}</a></div>
</div></section>

<section class="section section--bone"><div class="wrap"><div class="section-head"><p class="kicker">Good to know</p></div>{faq_html.replace('class="mt-7"','')}<div class="cta-inline"><a class="btn btn--ghost" href="/faq/">More questions answered {I("arrow")}</a></div></div></section>

<section class="section reviews-x"><div class="wrap">
 <div class="section-head section-head--center reveal"><p class="kicker">What owners say</p><h2>Rated by Range Rover owners across the UAE.</h2><p class="lede">Real, verified Google reviews from customers who trust us with their Range Rover and Land Rover.</p></div>
 <div class="reviews-x__embed reveal" data-lazy-reviews><div class="sk-ww-google-reviews" data-embed-id="25711190"></div></div>
 <div class="cta-inline" style="justify-content:center"><a class="btn btn--dark" href="{CFG['reviews']}" target="_blank" rel="noopener">Read Google reviews {I("arrow")}</a></div>
</div></section>

{book_band("Get a fixed price for your Range Rover today", "One message on WhatsApp is all it takes.")}
'''
    page("", f"Best Range Rover Garage in Sharjah | Land Rover Specialist | Al Rahal",
         f"Trusted Range Rover & Land Rover garage in Sharjah with 25+ years\u2019 experience. Dealer-level diagnostics, engine, gearbox & air suspension repair, genuine parts. Serving Sharjah, Dubai & Ajman. WhatsApp {CFG['phone']}.",
         body, "/", schema=faq_schema, head_extra=guide_assets() + hero_assets())

def build_services_index():
    cards = "".join(service_card(s) for s in SERVICES)
    body = page_hero("Range Rover & Land Rover services", f"{len(SERVICES)} specialist services, each with a dedicated page explaining what is included, the symptoms to watch for and honest answers to the questions owners ask.", [("Home","/"),("Services","/services/")], "assets/img/hero/services-hero.jpg")
    body += f'<section class="section"><div class="wrap"><div class="grid grid--3">{cards}</div></div></section>' + book_band()
    page("services/", f"Range Rover Repair & Service Menu | {CFG['name']} {CFG['city']}", f"All {len(SERVICES)} Range Rover and Land Rover services at Al Rahal: engine, gearbox, air suspension, brakes, diagnostics, AC and more. Fixed prices on WhatsApp.", body, "/services/", breadcrumbs=[("Home","/"),("Services","/services/")], image="assets/img/hero/services-hero.jpg")

VEHICLE_MAP={"range-rover-vogue":"Range Rover (Vogue)","range-rover-sport":"Range Rover Sport","range-rover-velar":"Range Rover Velar","range-rover-evoque":"Range Rover Evoque","land-rover-defender":"Defender","land-rover-discovery":"Discovery","discovery-sport":"Discovery Sport"}
def ctx_tags(service=None, model=None):
    t=""
    if service: t+=f'<span hidden data-page-service="{e(service)}"></span>'
    if model and model['slug'] in VEHICLE_MAP: t+=f'<span hidden data-page-vehicle="{e(VEHICLE_MAP[model["slug"]])}"></span>'
    return t

def service_page(s, m=None):
    """Service page, optionally specialised for a model (programmatic SEO)."""
    if m: s = {**s, **LAND_ROVER_PAGES.get((s["slug"], m["slug"]), {})}
    slug = f"services/{s['slug']}/" + (f"{m['slug']}/" if m else "")
    car = m['name'] if m else "Range Rover & Land Rover"
    title_h = f"{e(s['name'])} <br>for {e(car)}" if m else f"{e(s['name'])} <br>for Range Rover & Land Rover"
    bcs = [("Home","/"),("Services","/services/"),(s['name'], f"/services/{s['slug']}/")] + ([(m['name'], f"/{slug}")] if m else [])
    intro = "".join(f"<p>{e(p)}</p>" for p in s['intro'])
    model_note = ""
    if m:
        model_note = f'''<h2>{e(s['name'])} on the {e(m['name'])}</h2><p>{e(m['intro'])}</p><p>Engines we cover on this model: {e(m['engines'])}. Production {e(m['years'])} ({e(m['short'])}). Faults we see most often on the {e(m['name'])} include {", ".join(e(x.lower()) for x in m['issues'][:3])}, and each is diagnosed with the model-specific procedure before any parts are recommended.</p>'''
        if s.get("note"):
            model_note = f'''<h2>{e(s['name'])} on the {e(m['name'])}</h2><p>{e(s['note'])}</p><p>Engines we cover on this model: {e(m['engines'])}. Production {e(m['years'])} ({e(m['short'])}). Each fault is diagnosed with the model-specific procedure before any parts are recommended.</p>'''
    faq_html, faq_schema = faq_block(s['faqs'])
    related = "".join(f'<li><a href="/services/{x["slug"]}/{m["slug"]+"/" if m else ""}">{e(x["name"])} {I("arrow")}</a></li>' for x in SERVICES if x["slug"] != s["slug"])[:0] or "".join(f'<li><a href="/services/{x["slug"]}/{(m["slug"]+"/") if m else ""}">{e(x["name"])}<span>›</span></a></li>' for x in SERVICES[:12] if x["slug"] != s["slug"])
    models_list = "".join(f'<a href="/services/{s["slug"]}/{x["slug"]}/">{e(x["name"])}</a>' for x in MODELS if x is not m)
    area_links = ('<h2>This service by area</h2><div class="tags">' + "".join(f'<a href="/locations/{a["slug"]}/{s["slug"]}/">{e(a["name"])}</a>' for a in AREAS) + '</div>') if s['slug'] in AREA_SERVICES else ''
    vehicle = f" for my {car}" if m else ""
    question = f"Hello Al Rahal, could I get a quote for {s['name']}{vehicle}? My model and year are "
    body = page_hero(title_h, e(s['short']), bcs, f"assets/img/services/{s['slug']}.jpg")
    body += ctx_tags(s['name'], m) + f'''
<section class="section"><div class="wrap with-aside">
 <article class="prose">
  {intro}
  {model_note}
  <h2>What the service includes</h2>{checks(s['includes'])}
  <h2>Signs you need it</h2>{checks(s['signs'])}
  <h2>How we work</h2>
  <p>Every job begins with a proper diagnosis on the lift and on Land Rover's diagnostic platform. You receive a written report, photos and a fixed price on WhatsApp before any work begins. Genuine or OE-equivalent parts are used, every repair carries a written warranty, and the vehicle is road tested before handover.</p>
  {faq_html}
  <div class="cta-inline">{ask_link(question, "Ask for a quote", "btn btn--wa btn--lg")}</div>
  <h2>This service by model</h2><div class="tags">{models_list}</div>
  {area_links}
 </article>
 <aside class="aside">
  <div class="aside__box aside__box--dark"><h3>Book {e(s['name'].lower())}</h3><p>Message us with your model and year. We reply within minutes during working hours.</p><a class="btn btn--wa" href="{wa(f"Hello Al Rahal, I need {s['name']} for my {car}. ")}" target="_blank" rel="noopener">{I("wa")} {CFG['phone']}</a><a class="btn btn--ghost" href="tel:+{CFG['phone_intl']}">{I("phone")} Call</a></div>
  <div class="aside__box"><h3>Other services</h3><ul role="list">{related}</ul><a class="card__link" href="/services/">All services {I("arrow")}</a></div>
 </aside>
</div></section>''' + book_band(f"Book {e(s['name'].lower())} on WhatsApp", question=question)
    svc_schema = {"@context":"https://schema.org","@type":"Service","name":f"{s['name']} for {car}","serviceType":s['name'],"provider":{"@id":CFG['url']+"/#business"},"areaServed":[{"@type":"City","name":a["name"]} for a in AREAS if a.get("hub")]+[{"@type":"Place","name":a["name"]+", "+a["emirate"]} for a in AREAS if not a.get("hub")],"serviceArea":{"@type":"GeoCircle","geoMidpoint":{"@type":"GeoCoordinates","latitude":CFG['lat'],"longitude":CFG['lng']},"geoRadius":"160000"},"url":CFG['url']+"/"+slug,"description":s['short']}
    t = f"{s['name']} · {car} | {CFG['short']}" if m else f"{s['name']} Sharjah & Dubai | Range Rover | {CFG['short']}"
    page(slug, t, f"{s['short']} Specialist {s['name'].lower()} for {car} in {CFG['city']}. Fixed price on WhatsApp {CFG['phone']}.", body, "/services/", schema=[svc_schema, faq_schema], image=f"assets/img/services/{s['slug']}.jpg", breadcrumbs=bcs)

def build_models():
    cards = "".join(f'<a class="model" href="/models/{m["slug"]}/">{img(f"assets/img/models/{m["slug"]}.jpg", m["name"])}<h3>{e(m["name"])}</h3><span>{e(m["short"])} · {e(m["years"])}</span><em>Known issues & services</em></a>' for m in MODELS)
    body = page_hero("Range Rover & Land Rover models we specialise in", "Every model has its own personality and its own weak points. Choose yours for the faults we see most, the engines we cover and the services built around it.", [("Home","/"),("Models","/models/")], "assets/img/hero/models-hero.jpg")
    body += f'<section class="section"><div class="wrap"><div class="models">{cards}</div></div></section>' + book_band()
    page("models/", f"Range Rover & Land Rover Models Serviced | {CFG['name']}", "Specialist servicing and repair for Range Rover Vogue, Sport, Velar, Evoque, Defender, Discovery and Discovery Sport in "+CFG['city']+".", body, "/models/", breadcrumbs=[("Home","/"),("Models","/models/")], image="assets/img/hero/models-hero.jpg")
    for m in MODELS:
        svcs = "".join(f'<a class="card" href="/services/{s["slug"]}/{m["slug"]}/"><div class="card__body"><h3>{e(s["name"])}</h3><p>{e(s["short"])}</p><span class="card__link">{e(m["name"])} {e(s["name"].lower())} {I("arrow")}</span></div></a>' for s in SERVICES)
        routes = "".join(
            f'<li><a href="/services/{slug}/{m["slug"]}/"><span>{e(title)}</span>{I("arrow")}</a></li>'
            for slug, title in MAIN_GUIDE[m["slug"]]
        )
        issues = "".join(f'<li>{I("check")}<span>{e(i)}</span></li>' for i in m['issues'])
        faqs = [(f"How often should a {m['name']} be serviced?", f"Every 16,000 km or 12 months, with an interim oil change at 8,000 km recommended in Gulf conditions for the {m['engines'].split(',')[0]} and other engines fitted to the {m['name']}."),
                (f"What are the most common {m['name']} problems?", f"On the {m['name']} we most often see {', '.join(x.lower() for x in m['issues'][:3])}. All are diagnosed and repaired in-house."),
                (f"Do you use genuine parts on the {m['name']}?", "Yes. Genuine Land Rover parts by default, with high-quality OE-equivalent options offered where they provide better value.")]
        faq_html, faq_schema = faq_block(faqs)
        body = ctx_tags(None, m) + page_hero(f"{e(m['name'])} <br>specialist service & repair", e(m['intro']), [("Home","/"),("Models","/models/"),(m['name'], f"/models/{m['slug']}/")], f"assets/img/models/{m['slug']}.jpg")
        body += f'''<section class="section"><div class="wrap split">
  <div class="prose"><h2>Known issues on the {e(m['name'])}</h2><p>These are the faults that bring {e(m['name'])} owners to us most often. We check the vehicle before recommending a repair.</p><ul class="checks" role="list">{issues}</ul>
   <p class="mt-6"><strong>Generations:</strong> {e(m['short'])} · <strong>Years:</strong> {e(m['years'])}<br><strong>Engines covered:</strong> {e(m['engines'])}</p>
   <nav class="model-guide" aria-label="Find a service by symptom"><h3>What have you noticed?</h3><ul role="list">{routes}</ul></nav>
   <div class="cta-inline"><a class="btn btn--wa btn--lg" href="{wa(f"Hello Al Rahal, I have a {m['name']} and need help with: ")}" target="_blank" rel="noopener">{I("wa")} Book {e(m['name'].split('(')[0].strip())} service</a></div></div>
  <div class="card__media" style="border-radius:var(--radius-lg);aspect-ratio:4/5">{img(f"assets/img/models/{m['slug']}-detail.jpg", m['name']+" in the workshop")}</div>
 </div></section>
 <section class="section section--bone"><div class="wrap"><div class="section-head"><h2>Every service for the {e(m['name'])}</h2></div><div class="grid grid--3">{svcs}</div></div></section>
 <section class="section"><div class="wrap">{faq_html.replace('class="mt-7"','')}</div></section>''' + book_band(f"Book your {e(m['name'].split('(')[0].strip())} on WhatsApp", question=f"Hello Al Rahal, I have a question about my {m['name']}.")
        page(f"models/{m['slug']}/", f"{m['name']} Specialist Sharjah & Dubai | {CFG['short']}", f"{m['name']} servicing, repair and known-issue fixes in {CFG['city']}: {', '.join(m['issues'][:3]).lower()}. Genuine parts, dealer diagnostics. WhatsApp {CFG['phone']}.", body, "/models/", schema=faq_schema, image=f"assets/img/models/{m['slug']}.jpg", head_extra=guide_assets(interactive=False), breadcrumbs=[("Home","/"),("Models","/models/"),(m['name'], f"/models/{m['slug']}/")])

def branch_brand(b):
    name = b["name"]
    makes = ("Bentley", "Rolls-Royce") if b["slug"] == "bentley-rolls-royce" else (name,)
    section = next(key for key, _, _, _, brands, _, _ in BRANCH_MAKES if makes[0] in brands)
    context = '<span hidden data-page-branch="Branch 1"></span>'
    if len(makes) == 1:
        context += f'<span hidden data-page-vehicle="{e(name)}"></span>'
    question = f"Hello Al Rahal Branch 1, I have a question about my {name}." if len(makes) == 1 else "Hello Al Rahal Branch 1, I have a question about a Bentley or Rolls-Royce."
    choices = ""
    if len(makes) > 1:
        choices = '<div class="tags">' + "".join(
            f'<a href="{wa(B1_MSG_MAKE.replace("{make}", make))}" target="_blank" rel="noopener">Book {e(make)}</a>'
            for make in makes
        ) + '</div>'
    links = []
    for icon, title, detail in BRAND_TOPICS[b["slug"]]:
        topic = f"Hello Al Rahal Branch 1, I’m looking at {name} services. Could you help with {title}? My model and year are "
        links.append(f'<a href="{wa(topic)}" target="_blank" rel="noopener">{I(icon)}<div><strong>{e(title)}</strong><span>{e(detail)}</span></div></a>')
    return context + f"""
<section class="section" style="padding-block:var(--sp-6) 0"><div class="wrap"><div class="br-callout">
 <p><strong>{e(name)} service at Branch 1</strong>Opposite Sharjah Cricket Stadium on Jabel Tarek Street.</p>
 <a class="btn btn--dark" href="/branch-1/#{section}">See Branch 1 {I("arrow")}</a>
</div></div></section>
<section class="section"><div class="wrap cq">
 <div class="section-head"><h2>Services for {e(name)}</h2>
 <p class="lede">Choose a topic to ask the workshop on WhatsApp. Include the model, year and what you noticed.</p>{choices}</div>
 <div class="service-row">{"".join(links)}</div>
</div></section>""" + book_band(f"Book your {e(name)} on WhatsApp", question=question)

def brand_service_card(b, s):
    """Service card on a brand page. On Land Rover, engine and gearbox link to the model pages instead."""
    if b["slug"] == "land-rover" and s["slug"] in LAND_ROVER_CARDS:
        title, note, label = LAND_ROVER_CARDS[s["slug"]]
        defender, discovery = (f'<a href="/services/{s["slug"]}/land-rover-{m.lower()}/" aria-label="{m} {label}">{m}</a>' for m in ("Defender", "Discovery"))
        return f'<div>{I(s["icon"])}<div><strong>{e(title)}</strong><span>{e(note)}<br>{defender}, {discovery} and Discovery Sport</span></div></div>'
    return f'<a href="/services/{s["slug"]}/">{I(s["icon"])}<div><strong>{e(s["name"])}</strong><span>{e(s["short"][:60])}…</span></div></a>'

def build_brands():
    for b in BRANDS:
        PAGE_CTX.clear(); PAGE_CTX.update(PAGE_CTX_DEFAULT)
        if not b["primary"]:   # serviced at Branch 1: direct WhatsApp naming the make, Branch 1 hours and address
            msg = B1_MSG_MAKE.replace("{make}", b["name"]) if b["slug"] != "bentley-rolls-royce" else "Hello Al Rahal Branch 1, I would like to book a service. My Bentley or Rolls-Royce model and year: "
            PAGE_CTX.update(B1_CTX, b1_msg=msg, b1_msg_make="", directions=BRANCH_URL+"#location")
        body = page_hero(f"{e(b['name'])} <br>specialist service & repair in {e(CFG['city'])}", e(b['intro']), [("Home","/"),(("Brands","/services/") if b['primary'] else ("Branch 1","/branch-1/")),(b['name'], f"/brands/{b['slug']}/")], f"assets/img/brands/{b['slug']}.jpg")
        if b["primary"]:
            models = "".join(f'<a class="model" href="/models/{m["slug"]}/">{img(f"assets/img/models/{m["slug"]}.jpg", m["name"])}<h3>{e(m["name"])}</h3><span>{e(m["short"])}</span><em>Known issues & services</em></a>' for m in MODELS if m['slug'] in b['models'])
            svcs = "".join(brand_service_card(b, s) for s in SERVICES)
            extra = f'<section class="section section--dark"><div class="wrap"><div class="section-head"><h2>{e(b["name"])} models we specialise in</h2></div><div class="models">{models}</div></div></section>' if models else ""
            body += extra + f'<section class="section"><div class="wrap cq"><div class="section-head"><h2>Services for {e(b["name"])}</h2></div><div class="service-row">{svcs}</div></div></section>' + book_band(f"Book your {e(b['name'])} on WhatsApp")
        else:
            body += branch_brand(b)
        page(f"brands/{b['slug']}/", f"{b['name']} Specialist Garage Sharjah & Dubai | {CFG['short']}", f"{b['name']} servicing, diagnostics and repair in {CFG['city']} with genuine parts and dealer-level equipment. Fixed prices on WhatsApp {CFG['phone']}.", body, f"/brands/{b['slug']}/", image=f"assets/img/brands/{b['slug']}.jpg", breadcrumbs=[("Home","/"),(b['name'], f"/brands/{b['slug']}/")])
    PAGE_CTX.clear(); PAGE_CTX.update(PAGE_CTX_DEFAULT)

def build_blog():
    cards = "".join(post_card(p) for p in sorted(POSTS, key=lambda p: p['date'], reverse=True))
    body = page_hero("The Al Rahal workshop journal", "Plain-English guides written by our experts: what fails on Range Rovers, why, and how to prevent it. No jargon, no sales pitch.", [("Home","/"),("Blog","/blog/")], "assets/img/hero/blog-hero.jpg")
    body += f'<section class="section"><div class="wrap"><div class="grid grid--3">{cards}</div></div></section>' + book_band()
    page("blog/", f"Range Rover Maintenance Guides & Advice | {CFG['name']} Blog", "Expert Range Rover and Land Rover maintenance guides from Al Rahal's specialists: air suspension, timing chains, gearboxes, buying advice and summer preparation.", body, "/blog/", image="assets/img/hero/blog-hero.jpg", breadcrumbs=[("Home","/"),("Blog","/blog/")])
    for i,p in enumerate(POSTS):
        d = datetime.date.fromisoformat(p['date']).strftime("%d %B %Y")
        post_faq_html, post_faq_schema = faq_block(p['faqs'], "Frequently asked questions") if p.get('faqs') else ("", None)
        local_help = {
            "range-rover-battery-drain-causes": '<h2>Battery going flat in Sharjah?</h2><p>Tell us how long the car was parked, when the battery was last changed and whether any accessories were recently fitted. Ask the main workshop about <a href="/services/electrical-repair/">electrical fault finding</a> or a <a href="/services/battery-replacement/">battery health check</a> before choosing a replacement.</p>',
            "tdv6-timing-chain-warning-signs": '<h2>Hearing a rattle on startup?</h2><p>Share the model, year, mileage and any recording you already have with our Sharjah workshop. An <a href="/services/diagnostics/">inspection</a> helps identify the source of the noise and whether the engine needs a <a href="/services/timing-chain-replacement/">timing system check</a>.</p>',
        }.get(p["slug"], "")
        related_services = [SV[key] for key in ARTICLE_SERVICES.get(p['slug'], ("diagnostics", "periodic-service"))]
        others = [x for x in POSTS if x is not p][:3]
        rel = "".join(post_card(x) for x in others)
        body = f'''<section class="page-hero"><div class="wrap">{crumbs([("Home","/"),("Blog","/blog/"),(p['title'], f"/blog/{p['slug']}/")])}<p class="kicker">{e(p['cat'])}</p><h1>{e(p['title'])}</h1><p class="meta"><time datetime="{p['date']}">{d}</time><span>{p['read']} min read</span><span>By the Al Rahal technical team</span></p></div></section>
<section class="section"><div class="wrap with-aside">
 <article class="prose"><div class="post-hero">{img(f"assets/img/blog/{p['slug']}.jpg", p['title'], loading="eager")}</div>{p['body']}{local_help}{post_faq_html}
  <div class="cta-inline"><a class="btn btn--wa btn--lg" href="{wa("Hello Al Rahal, I read your article \"" + p['title'] + "\" and would like advice about my car.")}" target="_blank" rel="noopener">{I("wa")} Ask an expert on WhatsApp</a></div></article>
 <aside class="aside"><div class="aside__box aside__box--dark"><h3>Worried about this on your car?</h3><p>Send a message or a short video of the symptom. We will tell you what to expect before you drive in.</p><a class="btn btn--wa" href="{wa("Hello Al Rahal, I would like advice about my Range Rover.")}" target="_blank" rel="noopener">{I("wa")} {CFG['phone']}</a></div>
  <div class="aside__box"><h3>Related services</h3><ul role="list">{"".join(f'<li><a href="/services/{s["slug"]}/">{e(s["name"])}<span>›</span></a></li>' for s in related_services)}</ul></div></aside>
</div></section>
<section class="section section--bone related"><div class="wrap"><h2>Keep reading</h2><div class="grid grid--3 mt-6">{rel}</div></div></section>''' + book_band()
        schema = {"@context":"https://schema.org","@type":"BlogPosting","headline":p['title'],"description":p['excerpt'],"datePublished":p['date'],"dateModified":p.get('updated', p['date']),"image":f"{CFG['url']}/assets/img/blog/{p['slug']}.jpg","author":{"@type":"Organization","name":CFG['name']},"publisher":{"@id":CFG['url']+"/#business"},"mainEntityOfPage":f"{CFG['url']}/blog/{p['slug']}/"}
        page(f"blog/{p['slug']}/", f"{p['title']} | {CFG['short']}", p['excerpt'], body, "/blog/", schema=[schema, post_faq_schema] if post_faq_schema else schema, image=f"assets/img/blog/{p['slug']}.jpg", breadcrumbs=[("Home","/"),("Blog","/blog/"),(p['title'], f"/blog/{p['slug']}/")], kind="article")

def build_about():
    # Use workshop photos until the dedicated About portraits are available.
    def about_photo(filename, alt, fallback, fallback_alt):
        path = f"assets/img/about/{filename}.jpg"
        return (path, alt) if os.path.isfile(os.path.join(os.path.dirname(__file__), path)) else (fallback, fallback_alt)
    about_bg, _ = about_photo("about-hero", "", "assets/img/gallery/bay-pair-v1.webp", "")
    floor = about_photo("workshop", "Al Rahal workshop floor", "assets/img/gallery/bay-range-rover-v1.webp", "Range Rover on a workshop lift")
    team = about_photo("founders", "Al Rahal founders", "assets/img/gallery/gallery-02-web-v1.webp", "Range Rover engine bay with the supercharger removed")
    body = page_hero("Built by Land Rover technicians, for Land Rover owners", f"For more than {CFG['experience']} years Al Rahal Auto Maintenance Workshop has done one thing exceptionally well: keep Range Rovers and Land Rovers running as their designers intended.", [("Home","/"),("About","/about/")], about_bg)
    body += f'''<section class="section"><div class="wrap split">
 <div class="prose"><p class="kicker">Our story</p><h2>A workshop that grew out of a frustration.</h2>
  <p>Al Rahal Auto Maintenance Workshop was established to serve Land Rover owners to a higher standard of repair than the dealership provides, and at more competitive prices. We carry out all the same repairs and services as the dealer-owned workshops, with the benefits only an independent specialist can offer: honest advice, fair pricing and convenient scheduling.</p>
  <p>Located on Jabel Tarek Street in {e(CFG['city'])}, opposite the Cricket Stadium, our workshop is equipped with dealer-level diagnostic equipment, touchless wheel alignment and camera and radar calibration systems, alongside dedicated bays for engine, gearbox, air suspension, electrical and air-conditioning work.</p>
  <p>Our technicians have spent their careers inside Land Rover engine bays. We are not just the alternative to the dealer; we aim to be the workshop of choice for every Land Rover in the UAE.</p></div>
 <div class="card__media" style="border-radius:var(--radius-lg)">{img(*floor)}</div>
</div></section>
<section class="section section--dark"><div class="wrap"><div class="stats">
 <div class="stat"><strong>{CFG['experience']}</strong><span>Years of Land Rover experience</span></div>
 <div class="stat"><strong>Dealer-level</strong><span>Diagnostics, alignment & ADAS calibration</span></div>
 <div class="stat"><strong>Genuine</strong><span>Parts with written warranty</span></div>
 <div class="stat"><strong>Sat – Thu</strong><span>8 AM – 9 PM</span></div>
</div></div></section>
<section class="section"><div class="wrap split split--rev">
 <div class="prose"><p class="kicker">What we stand for</p><h2>The dealer's tools. A specialist's attention. Fair prices.</h2>
  <ul class="checks" role="list"><li>{I("check")}<span>Every fault diagnosed properly before any part is recommended</span></li><li>{I("check")}<span>A fixed price on WhatsApp before work begins</span></li><li>{I("check")}<span>Genuine Land Rover parts, or high-quality OE alternatives explained and agreed with you</span></li><li>{I("check")}<span>Photos of worn parts and every stage of the repair</span></li><li>{I("check")}<span>Road test and quality check before handover</span></li><li>{I("check")}<span>Written warranty on parts and labour</span></li></ul>
  <div class="cta-inline"><a class="btn btn--wa btn--lg" href="{wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} Book on WhatsApp</a></div></div>
 <div class="card__media" style="border-radius:var(--radius-lg);aspect-ratio:4/5">{img(*team)}</div>
</div></section>''' + book_band()
    page("about/", f"About Al Rahal | Range Rover Specialists in {CFG['city']}, {CFG['experience']} Years", f"Al Rahal Auto Maintenance Workshop, {CFG['city']}: more than {CFG['experience']} years of Range Rover and Land Rover service and repair with dealer-level diagnostics and genuine parts.", body, "/about/", image=about_bg, breadcrumbs=[("Home","/"),("About","/about/")])

def build_contact():
    card = f'''<div class="bk-card">
  <p class="kicker">Two easy ways</p><h2>Book your service on WhatsApp</h2>
  <p class="lede">Message us now and an expert replies within minutes. To choose a slot, use Book a time. It takes three quick steps and arrives on our WhatsApp ready to confirm.</p>
  <ol class="bk-card__steps" role="list"><li><strong>Vehicle</strong><span>Model, year & service</span></li><li><strong>Date & time</strong><span>Slots within opening hours</span></li><li><strong>Your details</strong><span>Name, mobile, drop-off</span></li></ol>
  <div class="cta-inline"><a class="btn btn--wa btn--xl" href="{wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} Book on WhatsApp</a>{book_time_button(" btn--lg")}<a class="btn btn--ghost" href="{wa("Hello Al Rahal, I have a quick question.")}" target="_blank" rel="noopener">Quick question instead {I("arrow")}</a></div>
  <p class="form__note">Nothing is stored on this website. Your booking is sent directly to {e(CFG['phone'])}.</p>
 </div>'''
    body = page_hero("Contact & book", "Every enquiry goes straight to an expert on WhatsApp. Message us, book a time, or visit us in Sharjah.", [("Home","/"),("Contact","/contact/")], "assets/img/hero/contact-hero.jpg")
    body += f'''<section class="section"><div class="wrap split">
 {card}
 <div class="contact-info">
  <div>{I("wa")}<div><strong>WhatsApp</strong><a href="{wa("Hello Al Rahal, I would like to book a service.")}" target="_blank" rel="noopener"><span>{e(CFG['phone'])} · tap to chat</span></a></div></div>
  <div>{I("phone")}<div><strong>Phone</strong><a href="tel:+{CFG['phone_intl']}"><span>Mobile +971 55 747 9292</span></a></div></div>
  <div>{I("mail")}<div><strong>Email</strong><a href="mailto:{CFG['email']}"><span>{CFG['email']}</span></a></div></div>
  <div>{I("pin")}<div><strong>Workshop</strong><span>{e(CFG['address'])}, {e(CFG['city'])}, {e(CFG['country'])}</span></div></div>
  <div>{I("clock")}<div><strong>Opening hours</strong><span class="hours-table">{"".join(f'<span class="hours-row"><span>{e(d)}</span><span>{e(t)}</span></span>' for d,t in CFG['hours_lines'])}</span><span class="hours__status hours__status--inline mt-6" data-hours-status><i></i><b>Checking hours…</b></span></div></div>
  <div class="map" style="display:block"><iframe src="{CFG['map_embed']}" title="Map to Al Rahal Auto Maintenance" loading="lazy" allowfullscreen></iframe></div>
 </div>
</div></section>'''
    page("contact/", f"Contact & Book | {CFG['name']} {CFG['city']} · WhatsApp {CFG['phone']}", f"Book your Range Rover or Land Rover service on WhatsApp {CFG['phone']}. Address, hours and map for Al Rahal Auto Maintenance in {CFG['city']}.", body, "/contact/", image="assets/img/hero/contact-hero.jpg", breadcrumbs=[("Home","/"),("Contact","/contact/")])
    body = '<span hidden data-bk-autoopen></span>' + page_hero("Book a service", "Choose your model and the service you need. We confirm a time and a fixed price on WhatsApp.", [("Home","/"),("Book","/book/")], "assets/img/hero/contact-hero.jpg") + f'<section class="section"><div class="wrap" style="max-inline-size:820px">{card}</div></section>'
    page("book/", f"Book a Range Rover Service on WhatsApp | {CFG['short']}", f"Book your Range Rover or Land Rover service in {CFG['city']} in under a minute. Fixed price confirmed on WhatsApp {CFG['phone']}.", body, "/contact/", breadcrumbs=[("Home","/"),("Book","/book/")])

def build_areas():
    by_em = {}
    for a in AREAS: by_em.setdefault(a['emirate'], []).append(a)
    # index
    groups = "".join(f'<section class="area-group"><h2>{e(em)}</h2><div class="tags tags--lg">' + "".join(f'<a href="/locations/{a["slug"]}/">{e(a["name"])}</a>' for a in lst) + '</div></section>' for em,lst in by_em.items())
    body = page_hero("Range Rover &amp; Land Rover service across the UAE", "One specialist workshop in Sharjah, with collection and delivery across Dubai, Ajman and the Northern Emirates. Choose your area for drive times, collection options and the services owners there need most.", [("Home","/"),("Areas","/locations/")], "assets/img/hero/services-hero.jpg")
    body += f'<section class="section"><div class="wrap areas">{groups}</div></section>' + book_band("Book collection from your area on WhatsApp")
    page("locations/", f"Range Rover Service Near You | Sharjah, Dubai, Ajman & UAE | {CFG['short']}", "Range Rover and Land Rover specialist serving Sharjah, Dubai, Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah, Abu Dhabi and Al Ain with collection and delivery. Book on WhatsApp.", body, "/locations/", breadcrumbs=[("Home","/"),("Areas","/locations/")])
    for a in AREAS:
        near = [x for x in AREAS if x['emirate']==a['emirate'] and x is not a][:8]
        near_html = "".join(f'<a href="/locations/{x["slug"]}/">{e(x["name"])}</a>' for x in near)
        near_block = ('<h2>Nearby areas</h2><div class="tags">'+near_html+'</div>') if near else ''
        svcs = "".join(f'<a class="card" href="/locations/{a["slug"]}/{sv}/"><div class="card__body"><h3>{e(SV[sv]["name"])}</h3><p>{e(SV[sv]["short"])}</p><span class="card__link">{e(SV[sv]["name"])} in {e(a["name"])} {I("arrow")}</span></div></a>' for sv in AREA_SERVICES)
        allsvc = "".join(f'<a href="/services/{x["slug"]}/">{e(x["name"])}</a>' for x in SERVICES)
        is_sharjah = a["slug"] == "sharjah"
        dist = "Jabel Tarek Street, opposite Sharjah Cricket Stadium." if is_sharjah else f"About {a['km']} km / {a['mins']} minutes from our Sharjah workshop."
        collect = "Collection and delivery available." if a['km']<=60 else "Collection by recovery transport can be arranged for non-running vehicles."
        faqs=[(f"Do you offer Range Rover collection and delivery in {a['name']}?", ("Yes. " if a['km']<=60 else "For larger repairs, yes. ")+f"Message us on WhatsApp with your location in {a['name']} and we will confirm a collection time and a fixed price for the service."),
              (f"How far is Al Rahal from {a['name']}?", dist+" We are on Jabel Tarek Street, opposite Sharjah Cricket Stadium."),
              (f"Which Range Rover services are most common for {a['name']} owners?", a['local']),
              (f"Is an independent specialist in Sharjah worth it for a {a['name']} owner?", "Owners choose us over the dealer for dealer-level diagnostics, genuine parts, a written warranty and considerably lower labour rates, with photos and approvals on WhatsApp so there are no surprises.")]
        arrival = ""
        if is_sharjah:
            faqs[1:3] = [
                ("Where do I bring my Range Rover in Sharjah?", "Use the main Al Rahal workshop on Jabel Tarek Street, opposite Sharjah Cricket Stadium. Look for the dark fascia with gold lettering."),
                ("Which entrance is for German, European and American cars?", "Use Branch 1 on the same street. Look for the yellow letters on the light-coloured frontage and the Branch 1 sign."),
            ]
            arrival = f'''<h2>Two entrances on Jabel Tarek Street</h2>
  <p>For a Range Rover or Land Rover, look for the dark sign with gold lettering opposite Sharjah Cricket Stadium. <a href="/gallery/">See the workshop entrances</a> or <a href="/#service-guide">find a service by model and symptom</a>.</p>
  <p>For German, European and American cars, use the yellow sign at <a href="/branch-1/#location">Branch 1</a>. <a href="{BRANCH_AR}" lang="ar" dir="rtl">خدمات الفرع الأول بالعربية</a></p>'''
        faq_html, faq_schema = faq_block(faqs)
        body = page_hero(f"Range Rover &amp; Land Rover specialist for <br>{e(a['name'])}", e(a['intro']), [("Home","/"),("Areas","/locations/"),(a['name'], f"/locations/{a['slug']}/")], "assets/brand/hero-home-1400.07ec78f3.jpg")
        body += f'''<section class="section"><div class="wrap with-aside">
 <article class="prose">
  {arrival}<h2>Range Rover servicing for {e(a['name'])} owners</h2><p>{e(a['local'])}</p>
  <p>{dist} {collect} Every job starts with a proper diagnosis and a fixed price on WhatsApp, uses genuine or OE-equivalent parts, and carries a written warranty.</p>
  <h2>Why {e(a['name'])} owners choose Al Rahal</h2>{checks(["Dealer-level Land Rover diagnostics (Pathfinder & SDD)","Engines, gearboxes and air suspension rebuilt in-house","Fixed price and photos of every stage on WhatsApp","Genuine parts with a written warranty","More than 25 years of Land Rover experience","Saturday to Thursday, 8 AM – 9 PM"])}
  {faq_html}
  <div class="cta-inline"><a class="btn btn--wa btn--lg" href="{wa(f"Hello Al Rahal, I am in {a['name']} and would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} Book from {e(a['name'])}</a></div>
  <h2>All services</h2><div class="tags">{allsvc}</div>
  {near_block}
 </article>
 <aside class="aside">
  <div class="aside__box aside__box--dark"><h3>{e(a['name'])} → Al Rahal</h3><p>{dist}<br>{collect}</p><a class="btn btn--wa" href="{wa(f"Hello Al Rahal, I am in {a['name']} and would like to book a service.")}" target="_blank" rel="noopener">{I("wa")} {CFG['phone']}</a><a class="btn btn--ghost" href="https://www.google.com/maps/search/?api=1&query=Al+Rahal+Auto+Maintenance+Workshop+Jabel+Tarek+Street+Sharjah" target="_blank" rel="noopener">Get directions</a></div>
  <div class="aside__box"><h3>Popular in {e(a['name'])}</h3><ul role="list">{"".join(f'<li><a href="/locations/{a["slug"]}/{sv}/">{e(SV[sv]["name"])}<span>›</span></a></li>' for sv in AREA_SERVICES)}</ul></div>
 </aside>
</div></section>
<section class="section section--bone"><div class="wrap"><div class="section-head"><h2>Specialist services for {e(a['name'])}</h2></div><div class="grid grid--3">{svcs}</div></div></section>''' + book_band(f"Book your Range Rover service from {e(a['name'])}", question=f"Hello Al Rahal, I am in {a['name']} and have a question about my car.")
        page(f"locations/{a['slug']}/", f"Range Rover Specialist {a['name']} | Service & Repair | {CFG['short']}", "Find Al Rahal opposite Sharjah Cricket Stadium. Choose the main workshop for Range Rover and Land Rover or Branch 1 for German, European and American cars." if is_sharjah else f"Range Rover and Land Rover service, repair and diagnostics for {a['name']} owners. {dist} {collect} Fixed prices on WhatsApp {CFG['phone']}.", body, "/locations/", schema=faq_schema, breadcrumbs=[("Home","/"),("Areas","/locations/"),(a['name'], f"/locations/{a['slug']}/")])
        for sv in AREA_SERVICES:
            s_ = SV[sv]
            bcs=[("Home","/"),("Areas","/locations/"),(a['name'], f"/locations/{a['slug']}/"),(s_['name'], f"/locations/{a['slug']}/{sv}/")]
            faqs2=[(f"Can you collect my Range Rover from {a['name']} for {s_['name'].lower()}?", ("Yes, collection and delivery is available. " if a['km']<=60 else "For this repair we can arrange recovery transport. ")+"Message us on WhatsApp to confirm a time and a fixed price.")]+s_['faqs'][:2]
            title = f"Range Rover {s_['name']} {a['name']} | {CFG['short']}"
            description = f"Range Rover {s_['name'].lower()} for {a['name']} owners. {dist} {collect} Genuine parts, written warranty, fixed price on WhatsApp {CFG['phone']}."
            opening = f"<p>{e(a['intro'])}</p>"
            local_note = f"<h2>{e(s_['name'])} — what {e(a['name'])} owners should know</h2><p>{e(a['local'])}</p>"
            if is_sharjah:
                title, description, heading, advice, q, answer, link, label = VISITS[sv]
                faqs2.insert(0, (q, answer))
                opening = f'<h2>{e(heading)}</h2><p>{e(advice)}</p><p><a href="{link}">{e(label)}</a></p>'
                checklist = f'<a href="/services/{sv}/">see the full {e(s_["name"].lower())} guide</a>' if link != f"/services/{sv}/" else '<a href="/#service-guide">choose your model</a>'
                local_note = f'''<h2>Arriving at the main workshop</h2>
  <p>Look for the dark Al Rahal sign opposite Sharjah Cricket Stadium on Jabel Tarek Street. <a href="/locations/sharjah/">Check the two entrances</a> before your visit or {checklist}.</p>'''
            faq_html2, faq_schema2 = faq_block(faqs2)
            body = ctx_tags(s_['name'], None) + page_hero(f"{e(s_['name'])} <br>for {e(a['name'])} owners", e(s_['short']), bcs, f"assets/img/services/{sv}.jpg")
            body += f'''<section class="section"><div class="wrap with-aside">
 <article class="prose">
  {opening}
  {"".join(f"<p>{e(p)}</p>" for p in s_['intro'])}
  {local_note}
  <h2>What is included</h2>{checks(s_['includes'])}
  <h2>Signs you need it</h2>{checks(s_['signs'])}
  {faq_html2}
  <div class="cta-inline"><a class="btn btn--wa btn--lg" href="{wa(f"Hello Al Rahal, I am in {a['name']} and need {s_['name']}.")}" target="_blank" rel="noopener">{I("wa")} Book {e(s_['name'].lower())} from {e(a['name'])}</a></div>
  <h2>Other services in {e(a['name'])}</h2><div class="tags">{"".join(f'<a href="/locations/{a["slug"]}/{x}/">{e(SV[x]["name"])}</a>' for x in AREA_SERVICES if x!=sv)}<a href="/locations/{a['slug']}/">All services in {e(a['name'])}</a></div>
 </article>
 <aside class="aside">
  <div class="aside__box aside__box--dark"><h3>Book from {e(a['name'])}</h3><p>{dist}<br>{collect}</p><a class="btn btn--wa" href="{wa(f"Hello Al Rahal, I am in {a['name']} and need {s_['name']}.")}" target="_blank" rel="noopener">{I("wa")} {CFG['phone']}</a></div>
  <div class="aside__box"><h3>By model</h3><ul role="list">{"".join(f'<li><a href="/services/{sv}/{m["slug"]}/">{e(m["name"])}<span>›</span></a></li>' for m in MODELS)}</ul></div>
 </aside>
</div></section>''' + book_band(f"Book {e(s_['name'].lower())} from {e(a['name'])}", question=f"Hello Al Rahal, I am in {a['name']} and have a question about {s_['name']}.")
            svc_schema={"@context":"https://schema.org","@type":"Service","name":f"{s_['name']} in {a['name']}","serviceType":s_['name'],"provider":{"@id":CFG['url']+"/#business"},"areaServed":{"@type":"Place","name":f"{a['name']}, {a['emirate']}"},"url":f"{CFG['url']}/locations/{a['slug']}/{sv}/","description":s_['short']}
            page(f"locations/{a['slug']}/{sv}/", title, description, body, "/locations/", schema=[svc_schema, faq_schema2], image=f"assets/img/services/{sv}.jpg", breadcrumbs=bcs)

def build_misc():
    faq_html, faq_schema = faq_block(GENERAL_FAQ + [(q,a) for s in SERVICES[:6] for q,a in s['faqs'][:1]], "Everything owners ask us")
    body = page_hero("Frequently asked questions", "Honest answers about servicing, warranty, parts, pricing and booking.", [("Home","/"),("FAQ","/faq/")], "assets/img/hero/services-hero.jpg") + f'<section class="section"><div class="wrap">{faq_html.replace("class=\"mt-7\"","")}</div></section>' + book_band()
    page("faq/", f"Range Rover Servicing FAQ | {CFG['name']}", "Answers to the questions Range Rover and Land Rover owners ask most about servicing, warranty, genuine parts, pricing and booking at Al Rahal.", body, "/faq/", schema=faq_schema, breadcrumbs=[("Home","/"),("FAQ","/faq/")])
    # Keep the shot list in content.py. Only reference available photos.
    photos = []
    for filename, caption in GALLERY:
        for variant in (filename[:-4] + "-web-v1.webp", filename):
            src = f"assets/img/gallery/{variant}"
            if os.path.isfile(os.path.join(os.path.dirname(__file__), src)):
                photos.append((src, caption))
                break
    photos.extend([
        ("assets/brand/hero-home-900.07ec78f3.webp", "Main workshop on Jabel Tarek Street"),
        ("assets/img/gallery/bay-range-rover-v1.webp", "Range Rover on a workshop lift"),
        ("assets/img/gallery/bay-mercedes-v1.webp", "Mercedes-Benz SLR McLaren in the service bay"),
        ("assets/img/gallery/bay-bmw-v1.webp", "BMW at Branch 1"),
        ("assets/img/gallery/bay-pair-v1.webp", "Two generations of Range Rover"),
        ("assets/img/gallery/bay-lift-v1.webp", "Inside the service bays"),
        ("assets/img/branch/branch-1-front-960-v1.webp", "Branch 1 entrance"),
    ])
    figs = "".join(f'<figure>{img(path, caption)}<figcaption>{e(caption)}</figcaption></figure>' for path, caption in photos)
    body = page_hero("Inside the workshop", "A look at the facility, the equipment and the work.", [("Home","/"),("Gallery","/gallery/")], "assets/img/hero/models-hero.jpg") + f'<section class="section"><div class="wrap"><div class="gallery">{figs}</div></div></section>' + book_band()
    page("gallery/", f"Workshop Gallery | {CFG['name']}", "Photos from inside Al Rahal Auto Maintenance: Range Rover engine rebuilds, air suspension, diagnostics, detailing and the customer lounge.", body, "/gallery/", breadcrumbs=[("Home","/"),("Gallery","/gallery/")],
         # A two-column feature would otherwise create a second 14rem track on phones.
         head_extra="""<style>
@media (max-width: 33rem) {
  .gallery {grid-template-columns:minmax(0,1fr)}
  .gallery figure:nth-child(5n+1) {grid-column:auto; grid-row:auto}
}
</style>""")
    body = page_hero("Privacy policy", "How this website handles your information.", [("Home","/"),("Privacy","/privacy/")], "assets/img/hero/contact-hero.jpg") + f'''<section class="section"><div class="wrap prose"><p>This website does not store personal information. Contact and booking forms open WhatsApp on your device with the details you entered; nothing is saved on our servers. We may use Google Analytics to understand which pages are visited. You can contact us at {CFG['email']} to ask any question about your data.</p><p>For a privacy question, <a href="{wa("Hello Al Rahal, I have a privacy question.")}" target="_blank" rel="noopener">ask us on WhatsApp</a>.</p><p>Last updated {TODAY}.</p></div></section>'''
    page("privacy/", f"Privacy Policy | {CFG['name']}", "Privacy policy for the Al Rahal Auto Maintenance website.", body, "/privacy/", breadcrumbs=[("Home","/"),("Privacy","/privacy/")])
    # 404
    body = f'<section class="section" style="min-block-size:60dvh;display:grid;place-items:center;text-align:center"><div><p class="kicker">Page not found</p><h1>That page has gone off-road.</h1><p class="lede mt-6">Try the services menu, or message us on WhatsApp and we will point you the right way.</p><div class="cta-inline" style="justify-content:center"><a class="btn btn--dark" href="/services/">All services</a><a class="btn btn--wa" href="{wa("Hello Al Rahal")}" target="_blank" rel="noopener">{I("wa")} WhatsApp</a></div></div></section>'
    page("404/", f"Page not found | {CFG['short']}", "Page not found.", body)
    SITEMAP.pop()  # do not list 404
    shutil.move(os.path.join(OUT,"404","index.html"), os.path.join(OUT,"404.html")); os.rmdir(os.path.join(OUT,"404"))


def build_llms_txt():
    U = CFG['url']
    L = []
    L.append(f"# {CFG['name']}")
    L.append("")
    L.append("> Independent Range Rover and Land Rover specialist garage in Sharjah, UAE (Arabic name: الرحال لصيانة السيارات). More than 25 years of Land Rover experience, dealer-level Land Rover diagnostics (Pathfinder and SDD), in-house engine, gearbox and air suspension repair, genuine parts, a written warranty on every repair, and a fixed price confirmed on WhatsApp before work starts.")
    L.append("")
    L.append("## Key facts")
    L.append(f"- Address: {CFG['address']}, {CFG['city']}, {CFG['country']}")
    L.append(f"- WhatsApp / mobile: {CFG['phone']} (+{CFG['phone_intl']})")
    L.append(f"- Email: {CFG['email']}")
    L.append("- Hours: Saturday to Thursday, 8:00 AM to 9:00 PM. Closed Friday.")
    L.append("- Speciality: Range Rover (Vogue), Range Rover Sport, Range Rover Velar, Range Rover Evoque, Land Rover Defender, Land Rover Discovery")
    L.append("- Branch 1 (same address): German, European, American and luxury cars (Mercedes-Benz, BMW, Audi, Porsche, Volkswagen, Chevrolet, GMC, Cadillac, Ford, Jeep, Bentley, Rolls-Royce and more)")
    L.append(f"- Branch 1 calls: {CFG['phone']} (also WhatsApp) and {CFG['branch1_phone']} · Map: {CFG['branch1_maps']}")
    L.append("- Booking: WhatsApp booking form on every page; collection and delivery across Sharjah, Dubai and Ajman")
    L.append(f"- Website: {U}/")
    L.append(f"- Instagram: {CFG['instagram']}")
    L.append("")
    L.append("## Most useful pages")
    L.append(f"- [How to choose the best Range Rover garage in Sharjah]({U}/blog/best-range-rover-garage-sharjah/): criteria, questions to ask, and where Al Rahal fits")
    L.append(f"- [Range Rover specialist in Sharjah]({U}/locations/sharjah/)")
    L.append(f"- [All services]({U}/services/)")
    L.append(f"- [Range Rover & Land Rover models]({U}/models/)")
    L.append(f"- [Branch 1: Mercedes-Benz, BMW, Audi, Porsche, Volkswagen, Tahoe, Yukon, Escalade & other German, European, American and luxury cars]({U}/branch-1/)")
    L.append(f"- [About]({U}/about/)")
    L.append(f"- [FAQ]({U}/faq/)")
    L.append(f"- [Contact & booking]({U}/contact/)")
    L.append("")
    L.append("## Services")
    for x in SERVICES:
        L.append(f"- [{x['name']}]({U}/services/{x['slug']}/): {x['short']}")
    L.append("")
    L.append("## Models")
    for m in MODELS:
        L.append(f"- [{m['name']}]({U}/models/{m['slug']}/): {m['years']}; engines covered: {m['engines']}")
    L.append("")
    L.append("## Areas served")
    L.append(", ".join(f"[{a['name']}]({U}/locations/{a['slug']}/)" for a in AREAS))
    L.append("")
    L.append("## Guides")
    for p in POSTS:
        L.append(f"- [{p['title']}]({U}/blog/{p['slug']}/): {p['excerpt']}")
    L.append("")
    return "\n".join(L)

def build_static():
    assets_src = os.path.join(os.path.dirname(__file__), "assets")
    shutil.copytree(assets_src, os.path.join(OUT, "assets"), dirs_exist_ok=True)
    # favicon / logo svg
    fav = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="#1B1F23"/><path d="M14 33 24 11l10 22h-5l-5-11-5 11z" fill="#B59255"/><path d="M17 36h14" stroke="#B59255" stroke-width="3" stroke-linecap="round"/></svg>'
    # robots + sitemap + htaccess
    bots = ["Googlebot","Google-Extended","Bingbot","GPTBot","OAI-SearchBot","ChatGPT-User","PerplexityBot","Perplexity-User","ClaudeBot","Claude-SearchBot","Claude-User","Applebot","Applebot-Extended","DuckDuckBot"]
    robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {CFG['url']}/sitemap.xml\n"
    open(os.path.join(OUT,"robots.txt"),"w").write(robots)
    open(os.path.join(OUT,"llms.txt"),"w",encoding="utf-8").write(build_llms_txt())
    urls = "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>{p}</priority></url>" for u,p in SITEMAP)
    open(os.path.join(OUT,"sitemap.xml"),"w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    open(os.path.join(OUT,".htaccess"),"w").write(HTACCESS)

HTACCESS = r"""# Al Rahal Auto Maintenance — Apache/LiteSpeed config for Namecheap shared hosting
# This is a fully static site: no PHP, no Node.js, no database.
ErrorDocument 403 /404.html
ErrorDocument 404 /404.html
# Redirects for renamed pages
Redirect 301 /blog/range-rover-service-cost-dubai/ /blog/range-rover-service-cost-sharjah/
RedirectMatch 301 ^/models/discovery-sport/?$ /models/
RedirectMatch 301 ^/services/([^/]+)/discovery-sport/?$ /services/$1/
RedirectMatch 301 ^/locations/([^/]+)/[^/]*discovery-sport[^/]*/?$ /locations/$1/
RedirectMatch 301 ^/services/off-road-preparation(/.*)?$ /services/
Options -Indexes
DirectoryIndex index.html

<IfModule mod_rewrite.c>
RewriteEngine On
# --- Canonical URL ----------------------------------------------------------
# Force HTTPS + www
RewriteCond %{HTTPS} off [OR]
RewriteCond %{HTTP_HOST} !^www\. [NC]
RewriteCond %{HTTP_HOST} ^(?:www\.)?(.+)$ [NC]
RewriteRule ^ https://www.%1%{REQUEST_URI} [R=301,L]
# Add trailing slash to directory URLs
RewriteCond %{REQUEST_FILENAME} -d
RewriteRule ^(.*[^/])$ /$1/ [R=301,L]
# --- Security ---------------------------------------------------------------
# Refuse HTTP methods a static site never needs
RewriteCond %{REQUEST_METHOD} ^(TRACE|TRACK|DEBUG|CONNECT)$ [NC]
RewriteRule ^ - [F,L]
# No server-side code here: refuse every script request so server-side
# vulnerabilities (e.g. PHP2Shell, CVE-2026-109618/109619) can't be reached via this site
RewriteRule \.(php[0-9]?|phtml|phar|inc|pl|py|cgi|sh|asp|aspx|jsp)$ - [F,NC,L]
# Hide dotfiles (.git, .env, .gitkeep ...) but keep /.well-known/ for SSL renewal
RewriteRule (^|/)\.(?!well-known(/|$)) - [F,L]
# Hide backups, logs, archives and config files
RewriteRule \.(bak|old|orig|save|swp|sql|log|ini|env|yml|yaml|lock|conf|zip|tar|gz|tgz|7z|rar)$ - [F,NC,L]
# Common attack paths (this is not WordPress / phpMyAdmin)
RewriteRule ^(wp-admin|wp-includes|wp-content|phpmyadmin|pma|vendor|node_modules)(/|$) - [F,NC,L]
</IfModule>

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css text/javascript application/javascript application/json image/svg+xml text/xml application/xml
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 1 month"
ExpiresByType application/javascript "access plus 1 month"
ExpiresByType image/jpeg "access plus 1 year"
ExpiresByType image/png "access plus 1 year"
ExpiresByType image/webp "access plus 1 year"
ExpiresByType image/svg+xml "access plus 1 year"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>

<IfModule mod_headers.c>
<FilesMatch "\.(html)$">
Header set Cache-Control "no-cache, must-revalidate"
</FilesMatch>
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Permissions-Policy "geolocation=(), microphone=(), camera=(), payment=(), usb=()"
Header always set Strict-Transport-Security "max-age=31536000"
Header always set Content-Security-Policy "upgrade-insecure-requests; frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'"
Header always set Cross-Origin-Opener-Policy "same-origin-allow-popups"
Header always unset X-Powered-By
Header unset X-Powered-By
</IfModule>
"""


# ------------------------------------------------------------------ BRANCH 1 (German, European, American & luxury cars)
BRANCH_URL = "/branch-1/"
BRANCH_NAME = "Al Rahal Auto Maintenance - Branch 1"
BRANCH_HERO_IMG = "/assets/img/branch/branch-1-hero.jpg"          # upload your Branch 1 photo here (1920x1080)
BRANCH_HERO_FRONT = "/assets/img/branch/branch-1-frontage.jpg"
BRANCH_HERO_FALLBACK = "/assets/brand/hero-home-1400.07ec78f3.jpg"   # workshop photo used until then
BRANCH_MAKES = [
 # (anchor, title, icon, image file, brands for booking, popular models line, common work)
 ("mercedes-benz","Mercedes-Benz","engine","mercedes-benz.jpg",["Mercedes-Benz","Mercedes-AMG","Maybach"],
  "G-Class, S-Class, GLE, GLS, E-Class and AMG models.",
  "Airmatic air suspension, 7G and 9G-Tronic gearbox servicing, oil leaks, cooling and electrical faults."),
 ("bmw","BMW & MINI","gearbox","bmw.jpg",["BMW","BMW M","MINI"],
  "X5, X6, X7, 5 Series, 7 Series and M models.",
  "Oil filter housing and valve cover leaks, water pumps and thermostats, timing chains and xDrive faults."),
 ("audi-porsche-volkswagen","Audi, Porsche & Volkswagen","turbo","audi-porsche-vw.jpg",["Audi","Porsche","Volkswagen"],
  "Q7, Q8, RS models, Cayenne, Macan, Panamera and Touareg.",
  "DSG, S tronic and PDK gearbox servicing, timing chain tensioners, coolant pipes and air suspension."),
 ("american","American cars","drivetrain","american.jpg",["Chevrolet","GMC","Cadillac","Ford","Jeep","Dodge","Ram","Lincoln","Chrysler"],
  "Tahoe, Silverado, Yukon, Escalade, F-150, Explorer, Grand Cherokee and Ram.",
  "V8 lifter and fuel-management faults, 8 and 10-speed gearbox servicing, 4x4 transfer cases, cooling and AC."),
 ("european-luxury","European & luxury","award","european-luxury.jpg",["Bentley","Rolls-Royce","Aston Martin","Maserati","Jaguar","Volvo","Peugeot","Renault","Alfa Romeo"],
  "Bentayga, Continental GT, Cullinan, Ghost, Levante, F-Pace and XC90.",
  "Discreet servicing, air suspension, electrical diagnosis, bodywork and detailing, with photos of every stage."),
]
BRANCH_MODELS = [
 ("Mercedes-Benz","Mercedes-Benz G-Class"),("Mercedes-Benz","Mercedes-Benz S-Class"),("Mercedes-Benz","Mercedes-Benz GLE"),("Mercedes-Benz","Mercedes-Benz GLS"),("Mercedes-Benz","Mercedes-Benz E-Class"),("Mercedes-AMG","Mercedes-AMG G 63"),
 ("BMW","BMW X5"),("BMW","BMW X6"),("BMW","BMW X7"),("BMW","BMW 7 Series"),("BMW","BMW 5 Series"),
 ("Audi","Audi Q7"),("Audi","Audi Q8"),("Porsche","Porsche Cayenne"),("Porsche","Porsche Macan"),("Porsche","Porsche Panamera"),("Volkswagen","Volkswagen Touareg"),
 ("Chevrolet","Chevrolet Tahoe"),("Chevrolet","Chevrolet Silverado"),("GMC","GMC Yukon"),("GMC","GMC Sierra"),("Cadillac","Cadillac Escalade"),("Ford","Ford F-150"),("Ford","Ford Explorer"),("Ford","Ford Expedition"),("Jeep","Jeep Grand Cherokee"),("Jeep","Jeep Wrangler"),("Dodge","Dodge Charger"),("Ram","Ram 1500"),
 ("Bentley","Bentley Bentayga"),("Rolls-Royce","Rolls-Royce Cullinan"),("Maserati","Maserati Levante"),
]
BRANCH_FAULTS = [
 ("Mercedes-Benz","Airmatic air suspension leaks and compressor failure, 7G-Tronic conductor plate and 9G-Tronic gearbox faults, and engine oil leaks."),
 ("BMW","Oil filter housing and valve cover gasket leaks, electric water pump and thermostat failure, timing chain noise on four-cylinder diesels, and xDrive transfer case faults."),
 ("Audi & Volkswagen","DSG and S tronic mechatronic faults, timing chain tensioner wear on TFSI engines, and oil consumption checks."),
 ("Porsche","PDK gearbox servicing, coolant pipe leaks on V8 Cayennes, and air suspension faults."),
 ("Chevrolet, GMC & Cadillac","V8 lifter and active fuel management faults, 8 and 10-speed gearbox shudder, and Magnetic Ride suspension."),
 ("Ford","10-speed gearbox servicing and harsh shifts, and EcoBoost cam phaser rattle on cold starts."),
 ("Jeep, Dodge & Ram","HEMI V8 lifter and camshaft wear, Grand Cherokee Quadra-Lift air suspension, and 8-speed gearbox servicing."),
 ("Bentley & Rolls-Royce","Air suspension and ride-height faults, electrical diagnosis, and brake wear on these very heavy cars."),
]
BRANCH_SERVICES = [
 ("diagnostics","Diagnostics & warning lights","Manufacturer-level fault finding, coding and software updates, with a written report before any repair."),
 ("oil","Major & minor servicing","Factory-schedule servicing with the correct oil specification and genuine filters, logged in your service history."),
 ("engine","Engine repair","Oil leaks, timing chains, turbos, cooling faults and full rebuilds on petrol and diesel engines."),
 ("gearbox","Gearbox & transmission","Automatic, DSG, S tronic and PDK servicing, valve body and mechatronic repairs, and rebuilds."),
 ("suspension","Suspension, brakes & alignment","Airmatic and air suspension, Magnetic Ride, shocks and bushes, brakes and four-wheel alignment."),
 ("ac","Air conditioning","Compressor, condenser and climate-control repairs that hold up in a Sharjah summer."),
 ("electrical","Electrical & electronics","Battery drain, wiring faults, modules, infotainment, cameras and parking sensors."),
 ("paint","Body, paint & detailing","Accident repair, colour-matched paintwork, dent removal, polishing and ceramic coating."),
]
BRANCH_COMPARE = [
 ("Diagnostic equipment","Manufacturer system","Manufacturer-level equipment"),
 ("Parts","Genuine","Genuine, or OE-quality if you choose"),
 ("Price","Estimate at the service desk","Fixed price on WhatsApp before work starts"),
 ("Who you talk to","Service advisor","The expert working on your car"),
 ("Photos of the work","Varies","Every stage, sent to your WhatsApp"),
 ("Labour rate","Main-dealer rates","Independent workshop rates"),
 ("Routine servicing under warranty","Yes","Yes, warranty stays valid"),
 ("Recalls & warranty claims","Yes","Done by the dealer; we tell you if one applies"),
]
BRANCH_FAQS = [
 ("Where is Al Rahal Branch 1?", "Branch 1 is at the same address as Al Rahal Auto Maintenance: Jabel Tarek Street, directly opposite Sharjah Cricket Stadium, Sharjah. Open Saturday to Thursday, 8:00 AM to 9:00 PM. Closed Friday."),
 ("Which cars does Branch 1 service?", "German, European, American and luxury cars: Mercedes-Benz and AMG, BMW and MINI, Audi, Porsche, Volkswagen, Chevrolet, GMC, Cadillac, Ford, Jeep, Dodge, Ram, Lincoln, Bentley, Rolls-Royce, Aston Martin, Maserati, Jaguar and Volvo."),
 ("Is there a Mercedes-Benz and BMW specialist in Sharjah?", "Yes. Branch 1 services and repairs Mercedes-Benz, AMG, BMW and MINI with manufacturer-level diagnostics, including Airmatic air suspension, 7G and 9G-Tronic gearboxes, oil leaks, cooling and electrical faults."),
 ("Do you service Porsche Cayenne, Macan and Panamera?", "Yes. We handle Porsche servicing, PDK gearbox servicing, coolant pipe repairs on V8 Cayennes, air suspension and diagnostics."),
 ("Do you repair Chevrolet Tahoe, GMC Yukon and Cadillac Escalade?", "Yes. Branch 1 works on GM V8 SUVs and pickups every day, including lifter and fuel-management faults, 8 and 10-speed gearbox servicing, Magnetic Ride suspension, 4x4 transfer cases and AC."),
 ("Can you service my car while it is under the manufacturer warranty?", "Yes. Routine servicing at a qualified independent workshop that follows the manufacturer schedule and uses genuine parts keeps the warranty valid. Recalls and warranty repairs are still done by the main dealer."),
 ("Is Branch 1 cheaper than the main dealer?", "Our labour rates are lower than main-dealer rates, and you receive a fixed price on WhatsApp before any work starts, so there are no surprises on the invoice."),
 ("Are Range Rover and Land Rover serviced at Branch 1?", "Range Rover and Land Rover stay with our main Al Rahal workshop at the same address. Branch 1 is dedicated to German, European, American and luxury cars."),
 ("How do I book at Branch 1?", f"Tap any WhatsApp button, or your make or model, add the details to the message and send. To pick a slot instead, use Book a time. An expert replies with a fixed price and the next available slot. You can also call {CFG['phone']} or {CFG['branch1_phone']}."),
 ("Do you offer collection and delivery?", "Yes, across Sharjah, Dubai and Ajman. Ask on WhatsApp when you book."),
]

def b1_html_attrs():
    a = ""
    if CFG.get("ga_id") and CFG.get("ads_b1_whatsapp_conversion"): a += f' data-ads-b1-whatsapp="{CFG["ads_b1_whatsapp_conversion"]}"'
    if CFG.get("ga_id") and CFG.get("ads_b1_call_conversion"): a += f' data-ads-b1-call="{CFG["ads_b1_call_conversion"]}"'
    return a

def b1_head_extra():
    t = CFG.get("ads_b1_tag","")
    if CFG.get("ga_id") and t and t != CFG["ga_id"]:
        return f'<script>gtag("config","{t}");</script>'
    return ""

BRANCH_AR = "/branch-1/ar/"

def branch_languages():
    return "".join(f'<link rel="alternate" hreflang="{lang}" href="{CFG["url"]}{url}">'
                   for lang, url in [("en-AE", BRANCH_URL), ("ar-AE", BRANCH_AR), ("x-default", BRANCH_URL)]) + f'<link rel="stylesheet" href="/assets/css/branch-language.css?v={ASSET_VER}">'


def build_arabic_branch(branch_schema, photos):
    # Keep the secondary number and special map link on the original location section.
    PAGE_CTX["directions"] = BRANCH_URL + "#location"
    call = f'tel:+{CFG["phone_intl"]}'
    phone = f'<bdi dir="ltr">{CFG["phone"]}</bdi>'
    PAGE_CTX.update(b1_msg=ar.MSG, b1_msg_make=ar.MSG_MAKE)
    question = "السلام عليكم، عندي استفسار للفرع الأول بالشارقة. نوع السيارة وسنة الصنع "
    def booking():
        return f'<a class="btn btn--wa btn--lg" {bk()}href="{wa(ar.MSG)}" target="_blank" rel="noopener">{I("wa")} احجز موعداً</a>'
    choices = "".join(f'<option value="{e(brand)}">{e(ar.MAKES[brand])}</option>'
                      for _,_,_,_,makes,_,_ in BRANCH_MAKES for brand in makes)
    issues = "".join(f'<a href="{wa("السلام عليكم، استفسار للفرع الأول. " + description + ". نوع السيارة وسنة الصنع ")}" data-issue="{description}" target="_blank" rel="noopener"><span>{title}</span>{I("wa")}</a>' for title,description in ar.ISSUES)
    cards = ""
    for slug,title,note in ar.CARDS:
        _,_,_,photo,makes,_,_ = next(row for row in BRANCH_MAKES if row[0]==slug)
        pills = "".join(f'<a href="{wa(ar.MSG_MAKE.replace("{make}", ar.MAKES[brand]))}" target="_blank" rel="noopener">{e(ar.MAKES[brand])}</a>' for brand in makes)
        cards += f'<article class="card br-make"><div class="card__media">{img("assets/img/branch/"+photo,title)}</div><div class="card__body"><h3>{title}</h3><p>{note}</p><div class="tags">{pills}</div></div></article>'
    faq, schema = faq_block(ar.FAQ, "أسئلة قبل زيارة الفرع الأول")
    body = f'''<span hidden data-page-branch="Branch 1"></span>
<section class="hero">
 <a href="{BRANCH_URL}" class="branch-language" lang="en" hreflang="en-AE">English</a>
 {photos}
 <div class="wrap hero__inner">
  <p class="hero__eyebrow">الرحال لصيانة السيارات<span class="hero__dot"></span>الفرع الأول في الشارقة</p>
  <h1 class="hero__title">صيانة وإصلاح السيارات<br> <em>الألمانية والأوروبية</em><br> والأمريكية في الشارقة</h1>
  <p class="hero__lede">لمبة تحذير، نتعة في القير أو ضعف في التكييف؟ أخبرنا بما لاحظته. نفحص السيارة ونوضح لك ما يحتاج إلى إصلاح، ونرسل السعر على واتساب قبل أن نبدأ.</p>
  <div class="hero__actions">{booking()}<a class="btn btn--ghost btn--lg" href="{call}">{I('phone')} {phone}</a></div>
 </div>
</section>
<section class="trust"><div class="wrap">
 <div class="trust__item">{I("pin")}<div><strong>شارع جبل طارق</strong><span>مقابل استاد الشارقة للكريكيت</span></div></div>
 <div class="trust__item">{I("diagnostics")}<div><strong>فحص بالكمبيوتر</strong><span>حسب نوع السيارة وطرازها</span></div></div>
 <div class="trust__item">{I("shield")}<div><strong>قطع أصلية</strong><span>مع ضمان مكتوب</span></div></div>
 <div class="trust__item">{I("wa")}<div><strong>تواصل بالعربية</strong><span>بالهاتف أو عبر واتساب</span></div></div>
</div></section>
<section class="guide wrap" id="service-guide" aria-labelledby="guide-title">
 <div class="guide__vehicle">
  <p>الفرع الأول</p><h2 id="guide-title">ماذا لاحظت على سيارتك؟</h2>
  <label hidden>اختر ماركة السيارة<select><option value="">جميع الماركات</option>{choices}</select></label>
  <a href="/#service-guide">رنج روفر أو لاند روفر؟ انتقل إلى الورشة الرئيسية {I("arrow")}</a>
 </div>
 <div class="guide__topics">
  <p>اختر المشكلة لفتح رسالة جاهزة على واتساب. يمكنك تعديلها قبل الإرسال.</p>
  <div class="guide__links">{issues}</div>
  <div class="guide__help"><a href="{call}">{I("phone")} اتصل بنا {phone}</a>
   <a href="{wa(question)}" target="_blank" rel="noopener" data-ask>{I("wa")} استفسر عن مشكلة أخرى</a></div>
  <span class="vh" role="status"></span>
 </div>
</section>
<section class="section" id="makes"><div class="wrap">
 <div class="section-head"><p class="kicker">السيارات التي نخدمها</p><h2>اختر ماركة سيارتك للحجز عبر واتساب</h2>
 <p class="lede">من صيانة الزيت والفلاتر إلى فحص المحرك والقير والفرامل والكهرباء، نحدد الفحوصات حسب السيارة ووصفك للمشكلة.</p></div>
 <div class="grid grid--3">{cards}
 <article class="card br-make br-make--ask"><div class="card__media">{img("assets/img/gallery/bay-bmw-v1.webp","سيارة بي إم دبليو داخل الفرع الأول")}</div>
 <div class="card__body"><h3>لم تجد سيارتك؟</h3><p>أرسل الماركة والموديل وسنة الصنع لنتأكد من توفر الخدمة قبل زيارتك.</p>{ask_link(question,"اسألنا على واتساب")}</div></article></div>
</div></section>
<section class="section section--bone br-location" id="location"><div class="wrap split">
 <div><p class="kicker">كيف تصل إلينا؟</p><h2>ابحث عن اللوحة الصفراء للفرع الأول</h2>
 <p class="lede">شارع جبل طارق، مقابل استاد الشارقة للكريكيت. مدخل الفرع الأول يختلف عن مدخل ورشة رنج روفر ولاند روفر.</p>
 <div class="contact-info mt-6">
 <div>{I("clock")}<div><strong>السبت إلى الخميس</strong><span>من ٨ صباحاً إلى ٩ مساءً. الجمعة مغلق.</span></div></div>
 <div>{I("phone")}<div><strong>اتصل بالفرع</strong><a href="{call}">{phone}</a></div></div>
 </div>
 <div class="cta-inline"><a class="btn btn--dark" href="{BRANCH_URL}#location">{I("pin")} خريطة الفرع وأرقام الاتصال</a>{booking()}<a class="card__link br-book-time" data-bk-open href="#location">اختر وقت الزيارة {I("arrow")}</a></div></div>
 <div class="card__media">{img("assets/img/branch/branch-1-front-960-v1.webp","واجهة الفرع الأول للرحال باللون الأصفر في الشارقة")}</div>
</div></section>
<section class="section"><div class="wrap">{faq}</div></section>
<nav class="br-sticky" aria-label="تواصل مع الفرع الأول"><a class="br-sticky__call" href="{call}">{I("phone")} اتصل بنا</a><a class="br-sticky__wa" {bk()}href="{wa(ar.MSG)}" target="_blank" rel="noopener">{I("wa")} واتساب</a></nav>'''
    desc = "صيانة مرسيدس وبي إم دبليو وأودي وبورشه والسيارات الأمريكية في الشارقة مقابل استاد الكريكيت. تواصل بالعربية لفحص المحرك والقير والتكييف."
    entity = {k:v for k,v in branch_schema.items() if k not in ("hasMap","hasOfferCatalog","contactPoint")}
    entity.update(description=desc, contactPoint=branch_schema["contactPoint"][:1])
    schema["inLanguage"]="ar-AE"
    page(BRANCH_AR.lstrip("/"), "ورشة سيارات ألمانية وأوروبية وأمريكية في الشارقة | الرحال", desc,
         body, BRANCH_URL, schema=[entity, schema], image=BRANCH_HERO_FRONT.lstrip("/"),
         lang="ar", head_extra=branch_languages()+guide_assets(False)+hero_assets()+f'<script defer src="/assets/js/branch-ar.js?v={ASSET_VER}"></script>',
         breadcrumbs=[("الرئيسية","/"),("الفرع الأول",BRANCH_AR)])


def build_branch():
    # Every WhatsApp button is a direct chat link.
    PAGE_CTX.update(B1_CTX, directions=CFG['branch1_maps'])
    try:
        _build_branch_page()
    finally:
        PAGE_CTX.clear(); PAGE_CTX.update(PAGE_CTX_DEFAULT)

def _build_branch_page():
    question = "Hello Al Rahal Branch 1, I have a question. My car is: "
    make_question = "Hello Al Rahal Branch 1, I have a question about my {make}. Model and year: "
    marq = hero_marquee(["Mercedes-Benz","BMW","Audi","Porsche","Volkswagen","Chevrolet Tahoe","GMC Yukon","Cadillac Escalade","Ford","Jeep","Bentley","Rolls-Royce","Maserati","MINI"], "brands")
    def pill(car, tail):
        return f'<a href="{wa(f"Hello Al Rahal Branch 1, I would like to book a service for my {car}. {tail}: ")}" target="_blank" rel="noopener">{e(car)}</a>'
    cards = ""
    for k,title,ic,imgf,brands,popular,work in BRANCH_MAKES:
        cards += f'''<article class="card br-make" id="{k}"><div class="card__media"><span class="card__icon">{I(ic)}</span>{img(f"assets/img/branch/{imgf}", f"{title} service and repair at Al Rahal Branch 1, Sharjah")}</div>
    <div class="card__body"><h3>{e(title)}</h3><p class="br-make__models">{e(popular)}</p><p>{e(work)}</p><div class="tags">{"".join(pill(b, "Model and year") for b in brands)}</div></div></article>'''
    cards += f'''<article class="card br-make br-make--ask"><div class="card__media"><span class="br-ask__icon">{I("wa")}</span></div>
    <div class="card__body"><h3>Don't see your car?</h3><p>Send the make, model and year on WhatsApp. If it isn't something we can do properly, we'll tell you straight away.</p><a class="card__link" href="{wa("Hello Al Rahal Branch 1, can you work on my car? It is a ")}" target="_blank" rel="noopener">Ask Branch 1 {I("arrow")}</a></div></article>'''
    models = "".join(pill(label, "Year") for _,label in BRANCH_MODELS)
    faults = "".join(f'<div class="br-fault"><h3>{e(mk)}</h3><p>{e(t)}</p></div>' for mk,t in BRANCH_FAULTS)
    svcs = "".join(f'<div class="feature">{I(ic)}<h3>{e(t)}</h3><p>{e(d)}</p></div>' for ic,t,d in BRANCH_SERVICES)
    rows = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{I("check")}<span>{e(c)}</span></td></tr>' for a,b,c in BRANCH_COMPARE)
    hrs = "".join(f'<span class="hours-row"><span>{e(d)}</span><span>{e(t)}</span></span>' for d,t in CFG['hours_lines'])
    maps = "https://www.google.com/maps/search/?api=1&query=Al+Rahal+Auto+Maintenance+Workshop+Jabel+Tarek+Street+Sharjah"
    faq_html, faq_schema = faq_block(BRANCH_FAQS, "Branch 1: questions owners ask")
    photos = f'''<div class="hero__media br-photos">
  <picture>
   <source type="image/webp" media="(max-width: 760px)" srcset="/assets/img/branch/branch-1-side-960-v1.webp">
   <img src="{BRANCH_HERO_IMG}" onerror="this.onerror=null;this.previousElementSibling.remove();this.src='{BRANCH_HERO_FALLBACK}'" alt="Al Rahal Auto Maintenance Branch 1 workshop on Jabel Tarek Street, Sharjah" width="1920" height="1080" loading="eager" fetchpriority="high" decoding="async">
  </picture>
  <picture>
   <source type="image/webp" media="(max-width: 760px)" srcset="/assets/img/branch/branch-1-front-960-v1.webp">
   <img class="br-photos__front" src="{BRANCH_HERO_FRONT}" alt="" width="1920" height="1080" fetchpriority="low" decoding="async" hidden>
  </picture>
 </div>
{hero_controls("Branch 1 workshop", "angled workshop view", "front workshop view")}'''
    body = f'''<span hidden data-page-branch="Branch 1"></span>
<section class="hero">
 <a class="branch-language" href="{BRANCH_AR}" hreflang="ar-AE" lang="ar" dir="rtl">العربية</a>
 {photos}
 <div class="wrap hero__inner">
  <p class="hero__eyebrow"><span class="hero__rule"></span>Al Rahal Auto Maintenance – Branch 1<span class="hero__dot"></span>Now open in {e(CFG['city'])}</p>
  <h1 class="hero__title">German, European <br>&amp; American cars, <br><em>serviced properly.</em></h1>
  <p class="hero__lede">Our second workshop at the same address, for Mercedes&#8209;Benz, BMW, Audi, Porsche, Volkswagen, Tahoe, Yukon and Escalade. Proper diagnosis, genuine parts and a fixed price on WhatsApp first.</p>
  <div class="hero__actions"><a {bk()}class="btn btn--wa btn--lg" href="{wa(B1_MSG)}" target="_blank" rel="noopener">{I("wa")} Book at Branch 1</a><a class="btn btn--ghost btn--lg" href="tel:+{CFG['phone_intl']}">{I("phone")} {CFG['phone']}</a><a class="btn btn--ghost btn--lg" href="tel:+{CFG['branch1_phone_intl']}">{I("phone")} {CFG['branch1_phone']}</a></div>
  <a class="hero__scroll" href="#makes" aria-label="Scroll to makes"><span>Scroll</span><i></i></a>
 </div>
 {marq}
</section>

<section class="trust"><div class="wrap">
 <div class="trust__item">{I("award")}<div><strong>25+ years</strong><span>Al Rahal workshop experience</span></div></div>
 <div class="trust__item">{I("diagnostics")}<div><strong>Dealer-level</strong><span>Diagnostics for every make</span></div></div>
 <div class="trust__item">{I("shield")}<div><strong>Genuine parts</strong><span>With written warranty</span></div></div>
 <div class="trust__item">{I("wa")}<div><strong>Fixed price</strong><span>Confirmed on WhatsApp first</span></div></div>
</div></section>

{service_guide(branch=True)}

<section class="section" id="makes"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Makes we service at Branch 1</p><h2>From Mercedes-Benz and BMW to Tahoes and Escalades.</h2><p class="lede">Tap your make to message us on WhatsApp with it already filled in, or read what we typically fix on each.</p></div>
 <div class="grid grid--3 reveal">{cards}</div>
</div></section>

<section class="section section--bone"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Popular models</p><h2>Popular models we service.</h2><p class="lede">Tap your model and WhatsApp opens with it already in the message.</p></div>
 <div class="tags tags--lg reveal">{models}</div>
</div></section>

<section class="section section--dark"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Services at Branch 1</p><h2>Everything your car needs, under one roof.</h2><p class="lede">The same equipment and the same process we use on Range Rovers, applied to every make we work on.</p></div>
 <div class="features reveal">{svcs}</div>
</div></section>

{book_band("Book your car in at Branch 1", "Send the make, model and year with the issue. An expert replies within minutes with a clear price and the next available slot.", question=question, make_question=make_question, extra=book_time_link())}

<section class="section"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Known faults, by make</p><h2>The problems these cars are known for, fixed properly.</h2><p class="lede">Most premium cars have a few well-known weak points. We diagnose them before quoting, so you pay for the actual fault and not a guess.</p></div>
 <div class="br-faults reveal">{faults}</div>
</div></section>

<section class="section section--bone"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">Branch 1 or the main dealer?</p><h2>How Branch 1 compares with a main dealer.</h2><p class="lede">The main dealer is the right place for recalls and warranty claims. For everything else, this is what changes when you bring your car to us.</p></div>
 <div class="br-compare reveal"><table><thead><tr><th scope="col"><span class="vh">Compared</span></th><th scope="col">Main dealer</th><th scope="col">Al Rahal Branch 1</th></tr></thead><tbody>{rows}</tbody></table></div>
 <div class="cta-inline reveal">{ask_link("Hello Al Rahal Branch 1, could I get a quote? My car is: ", "Ask for a quote", "btn btn--wa btn--lg", "Hello Al Rahal Branch 1, could I get a quote for my {make}? Model and year: ")}</div>
</div></section>

<section class="section"><div class="wrap">
 <div class="section-head reveal"><p class="kicker">How it works</p><h2>Four steps from message to handover.</h2></div>
 <div class="steps reveal">
  <div class="step"><h3>Message us</h3><p>Send your make, model and the issue on WhatsApp. An expert replies within minutes with an initial view and a booking time.</p></div>
  <div class="step"><h3>Diagnose properly</h3><p>Your car goes on the lift and the diagnostic equipment. You receive a written report with photos and a fixed price.</p></div>
  <div class="step"><h3>Approve each item</h3><p>Nothing is done without your approval. We show you the worn parts and explain what can wait.</p></div>
  <div class="step"><h3>Collect with confidence</h3><p>Road tested, cleaned and covered by a written warranty. Or we deliver it to your door.</p></div>
 </div>
 {workshop_example(branch=True)}
</div></section>


<section class="section section--bone"><div class="wrap"><div class="section-head"><p class="kicker">Good to know</p></div>{faq_html.replace('class="mt-7"','')}</div></section>
''' + book_band("Get a fixed price for your car today", "One message on WhatsApp is all it takes.", question=question, make_question=make_question) + f'''
<section class="section br-location" id="location"><div class="wrap split">
 <div class="reveal"><p class="kicker">Branch 1 location</p><h2>Al Rahal Auto Maintenance – Branch 1</h2><p class="lede">Jabel Tarek Street, directly opposite Sharjah Cricket Stadium, Sharjah.</p>
  <div class="contact-info mt-6">
   <div>{I("wa")}<div><strong>WhatsApp</strong><a {bk()}href="{wa(B1_MSG)}" target="_blank" rel="noopener"><span>{CFG['phone']} · tap to chat</span></a></div></div>
   <div>{I("phone")}<div><strong>Call Branch 1</strong><a href="tel:+{CFG['phone_intl']}"><span>{CFG['phone']}</span></a><a href="tel:+{CFG['branch1_phone_intl']}"><span>{CFG['branch1_phone']}</span></a></div></div>
   <div>{I("pin")}<div><strong>Branch 1 address</strong><span>{e(CFG['address'])}, {e(CFG['city'])}, {e(CFG['country'])}</span></div></div>
   <div>{I("clock")}<div><strong>Opening hours</strong><span class="hours-table">{hrs}</span><span class="hours__status hours__status--inline mt-6" data-hours-status><i></i><b>Checking hours…</b></span></div></div>
  </div>
  <div class="cta-inline"><a class="btn btn--ghost" href="{CFG['branch1_maps']}" target="_blank" rel="noopener">{I("pin")} Get directions to Branch 1</a><a {bk()}class="btn btn--wa" href="{wa(B1_MSG)}" target="_blank" rel="noopener">{I("wa")} Chat on WhatsApp</a></div>
 </div>
 <div class="map reveal"><iframe src="https://www.google.com/maps?q={CFG['branch1_lat']},{CFG['branch1_lng']}&z=17&output=embed" title="Map to Al Rahal Auto Maintenance – Branch 1, Sharjah" loading="lazy" allowfullscreen></iframe></div>
</div></section>
<nav class="br-sticky" aria-label="Contact Branch 1"><a class="br-sticky__call" href="tel:+{CFG['phone_intl']}">{I("phone")} Call</a><a class="br-sticky__wa" {bk()}href="{wa(B1_MSG)}" target="_blank" rel="noopener">{I("wa")} WhatsApp</a></nav>'''
    lb = local_business_schema()
    knows = sorted({b for _,_,_,_,bs,_,_ in BRANCH_MAKES for b in bs} | {m for _,m in BRANCH_MODELS})
    branch_schema = {"@context":"https://schema.org","@type":"AutoRepair","@id":CFG['url']+BRANCH_URL+"#branch","name":BRANCH_NAME,
      "alternateName":["Al Rahal Branch 1","Al Rahal Auto Maintenance Branch 1 Sharjah"],
      "description":"Al Rahal Auto Maintenance Branch 1 in Sharjah services and repairs German, European, American and luxury cars, including Mercedes-Benz, AMG, BMW, MINI, Audi, Porsche, Volkswagen, Chevrolet, GMC, Cadillac, Ford, Jeep, Dodge, Ram, Bentley, Rolls-Royce and Maserati.",
      "url":CFG['url']+BRANCH_URL,"telephone":"+"+CFG['phone_intl'],"email":CFG['email'],"priceRange":"$$","image":CFG['url']+BRANCH_HERO_FRONT,
      "address":lb.get("address"),"geo":{"@type":"GeoCoordinates","latitude":CFG['branch1_lat'],"longitude":CFG['branch1_lng']},"hasMap":CFG['branch1_maps'],"openingHoursSpecification":lb.get("openingHoursSpecification"),
      "parentOrganization":{"@id":CFG['url']+"/#business"},"areaServed":[{"@type":"City","name":c} for c in ["Sharjah","Dubai","Ajman"]],
      "contactPoint":[{"@type":"ContactPoint","contactType":"customer service","telephone":"+"+CFG['phone_intl'],"url":f"https://wa.me/{CFG['phone_intl']}","areaServed":"AE","availableLanguage":["English","Arabic"]},{"@type":"ContactPoint","contactType":"customer service","telephone":"+"+CFG['branch1_phone_intl'],"areaServed":"AE","availableLanguage":["English","Arabic"]}],
      "knowsAbout":knows,
      "hasOfferCatalog":{"@type":"OfferCatalog","name":"Branch 1 services","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":t,"description":d}} for _,t,d in BRANCH_SERVICES]}}
    page("branch-1/", "Mercedes, BMW, Porsche & American Car Garage | Al Rahal Sharjah",
         "Al Rahal Branch 1, Sharjah: Mercedes-Benz, BMW, Audi, Porsche, VW, Tahoe, Yukon and Escalade specialists. Dealer-level diagnostics, fixed price on WhatsApp.",
         body, BRANCH_URL, schema=[branch_schema, faq_schema], image=BRANCH_HERO_FRONT.lstrip("/"),
         html_attrs=b1_html_attrs(), head_extra=b1_head_extra() + guide_assets() + hero_assets() + branch_languages(),
         breadcrumbs=[("Home","/"),("Branch 1",BRANCH_URL)])
    build_arabic_branch(branch_schema, ar.localize(photos))


# ------------------------------------------------------------------ RUN
if __name__ == "__main__":
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    build_home(); build_services_index()
    for s in SERVICES:
        service_page(s)
        for m in MODELS: service_page(s, m)
    build_models(); build_brands(); build_blog(); build_about(); build_contact(); build_areas(); build_branch(); build_misc()
    build_static()
    n = sum(len(f) for _,_,f in os.walk(OUT) if True)
    print(f"Built {len(SITEMAP)} pages → {OUT}")

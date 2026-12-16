"""Create/refresh the Ganpati Steel Traders website as a Frappe Builder page.

Run with:  cp ganpati_site/gst_site.py apps/builder/builder/ && bench --site build_web execute builder.gst_site.run

Colours are Builder Tokens (Builder editor > Tokens, group "Ganpati") with a light and a
dark value each; the page switches between them with the theme toggle in the navbar.
"""
import os
import re
import shutil
from urllib.parse import quote

import frappe

# Folder holding the SVGs and brands/ logos; override with GST_ASSET_DIR on another machine
ASSET_DIR = os.environ.get("GST_ASSET_DIR", "/home/auriga/made-web/ganpati_site/assets")
ROUTE = "ganpati-steel-traders"
TITLE = "Ganpati Steel Traders | TMT Bars & Cement Authorised Dealer, Mansarovar Jaipur"

# ---------------------------------------------------------------- theme tokens
# name: (label, light, dark)
TOKENS = {
	"gst-bg": ("Page background", "#faf8f5", "#0e1013"),
	"gst-surface": ("Card surface", "#ffffff", "#171a1f"),
	"gst-alt": ("Alternate section", "#f3eee6", "#121418"),
	"gst-text": ("Text", "#1a1d21", "#eef0f2"),
	"gst-muted": ("Muted text", "#5d6570", "#9ba2ab"),
	"gst-border": ("Border", "#e9e2d7", "#262a31"),
	"gst-accent": ("Accent", "#c4762c", "#e39b4f"),
	"gst-accent-hover": ("Accent hover", "#a9611d", "#f0ad66"),
	"gst-accent-soft": ("Accent soft", "rgba(196,118,44,0.10)", "rgba(227,155,79,0.14)"),
	"gst-on-accent": ("Text on accent", "#ffffff", "#141414"),
	"gst-nav": ("Navbar glass", "rgba(250,248,245,0.82)", "rgba(14,16,19,0.82)"),
	"gst-panel": ("Steel panel", "#1e2227", "#181b20"),
	"gst-footer": ("Footer", "#16181c", "#08090b"),
	"gst-shadow": ("Shadow", "rgba(26,29,33,0.08)", "rgba(0,0,0,0.45)"),
}


def v(name):
	return f"var(--{name})"


BG, SURFACE, ALT, TEXT, MUTED, BORDER = (v(n) for n in ("gst-bg", "gst-surface", "gst-alt", "gst-text", "gst-muted", "gst-border"))
ACCENT, ACCENT_H, ACCENT_SOFT, ON_ACCENT = (v(n) for n in ("gst-accent", "gst-accent-hover", "gst-accent-soft", "gst-on-accent"))
NAV, PANEL, FOOTER, SHADOW = (v(n) for n in ("gst-nav", "gst-panel", "gst-footer", "gst-shadow"))

HEAD_FONT = "Plus Jakarta Sans"
BODY_FONT = "Inter"

PHONE_1 = ("Vikas Joshi", "8385021308")
PHONE_2 = ("Rahul Joshi", "9024415781")
LANDLINE = "0141-3697723"
ADDRESS = "Opp. Saint Anslem School, Heerapath Petrol Pump, New Sanganer Road, Mansarovar, Jaipur"
WA_LINK = "https://wa.me/91{}?text={}".format(
	PHONE_1[1], quote("Hello Ganpati Steel Traders, I need a quotation for TMT bars / cement.")
)
MAP_EMBED = "https://maps.google.com/maps?q={}&output=embed".format(quote(ADDRESS))
MAP_LINK = "https://www.google.com/maps/search/?api=1&query={}".format(quote(ADDRESS))

# ---------------------------------------------------------------- icons (feather-style, stroke=currentColor)


def icon(paths, size=24, sw=2, cls=""):
	c = f' class="{cls}"' if cls else ""
	return (
		f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
		f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
	)


I_PHONE = '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>'
I_PIN = '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>'
I_SHIELD = '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>'
I_TAG = '<path d="M20.59 13.41 13.42 20.58a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><circle cx="7" cy="7" r="1.5"/>'
I_BOX = '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="M3.27 6.96 12 12.01l8.73-5.05M12 22.08V12"/>'
I_USERS = '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>'
I_TRUCK = '<rect x="1" y="3" width="15" height="13"/><path d="M16 8h4l3 3v5h-7V8z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>'
I_REBAR = '<path d="M3 21 21 3M3 15 15 3M9 21 21 9"/><path d="M6 15l3 3M12 9l3 3M9 6l3 3M15 12l3 3" stroke-width="1.5"/>'
I_BAG = '<path d="M5 7h14l1.5 14h-17z"/><path d="M8 7V5a4 4 0 0 1 8 0v2"/><path d="M8 13h8M9 17h6"/>'
I_CHAT = '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8v.5z"/>'
I_FILE = '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>'
I_CHECK = '<path d="M20 6 9 17l-5-5"/>'
I_ARROW = '<path d="M5 12h14M12 5l7 7-7 7"/>'
I_SUN = '<circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v2M12 20.5v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1.5 12h2M20.5 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4"/>'
I_MOON = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>'
WA_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.1.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 1.9 1.1 1 2 1.3 2.3 1.4.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.4.2.5.3.1.1.1.6-.2 1.2z"/></svg>'

# ---------------------------------------------------------------- block helpers
_counter = [0]


def bid():
	_counter[0] += 1
	return f"gst{_counter[0]:07d}"


def el(tag, base=None, children=None, html=None, mobile=None, tablet=None, attrs=None, name=None, custom=None, cls=None):
	b = {"blockId": bid(), "element": tag, "baseStyles": base or {}}
	if cls:
		b["classes"] = cls.split()
	if children:
		b["children"] = children
	if html is not None:
		b["innerHTML"] = html
	if mobile:
		b["mobileStyles"] = mobile
	if tablet:
		b["tabletStyles"] = tablet
	if attrs:
		b["attributes"] = attrs
	if custom:
		b["customAttributes"] = custom
	if name:
		b["blockName"] = name
	return b


def px(n):
	return f"{n}px"


def pad(y, x):
	return {"paddingTop": px(y), "paddingBottom": px(y), "paddingLeft": px(x), "paddingRight": px(x)}


def flex(direction="row", gap=0, **extra):
	s = {"display": "flex", "flexDirection": direction, "gap": px(gap)}
	s.update(extra)
	return s


def wrap(children, gap=24, extra=None, mobile=None, tablet=None):
	s = {"display": "flex", "flexDirection": "column", "width": "100%", "maxWidth": "1200px", "gap": px(gap)}
	s.update(extra or {})
	return el("div", s, children, mobile=mobile, tablet=tablet)


def section(name, children, bg=BG, anchor=None, extra=None, cls=None):
	s = {"display": "flex", "flexDirection": "column", "alignItems": "center", "width": "100%", "backgroundColor": bg, **pad(96, 24)}
	s.update(extra or {})
	return el("section", s, children, mobile=pad(60, 18), name=name, custom={"id": anchor} if anchor else None, cls=cls)


def icon_box(paths, size=52, radius=14, isize=24):
	return el(
		"div",
		{
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "center",
			"flexShrink": "0",
			"width": px(size),
			"height": px(size),
			"borderRadius": px(radius),
			"backgroundColor": ACCENT_SOFT,
			"color": ACCENT,
		},
		html=icon(paths, isize),
		cls="gst-ibox",
	)


def eyebrow(text):
	return el(
		"span",
		{
			"display": "inline-flex",
			"alignItems": "center",
			"gap": "8px",
			"fontSize": "13px",
			"fontWeight": "700",
			"letterSpacing": "0.14em",
			"textTransform": "uppercase",
			"color": ACCENT,
		},
		html=f'<span style="width:22px;height:2px;background:currentColor;display:inline-block;border-radius:2px"></span>{text}',
	)


def h2(text, align="left", color=TEXT):
	return el(
		"h2",
		{
			"fontFamily": HEAD_FONT,
			"fontSize": "42px",
			"fontWeight": "800",
			"lineHeight": "1.12",
			"letterSpacing": "-0.02em",
			"color": color,
			"margin": "0px",
			"textAlign": align,
		},
		html=text,
		mobile={"fontSize": "30px"},
	)


def para(text, color=MUTED, size=17, extra=None, mobile=None):
	s = {"fontSize": px(size), "lineHeight": "1.7", "color": color, "margin": "0px"}
	s.update(extra or {})
	return el("p", s, html=text, mobile=mobile)


def heading(eb, title, sub=None, align="center"):
	kids = [eyebrow(eb), h2(title, align)]
	if sub:
		kids.append(para(sub, extra={"textAlign": align, "maxWidth": "640px"}))
	return el(
		"div",
		flex("column", 14, alignItems="center" if align == "center" else "flex-start", textAlign=align),
		kids,
		cls="gst-reveal",
	)


def btn(text, href, kind="primary", new_tab=False, icon_html=""):
	base = {
		"display": "inline-flex",
		"alignItems": "center",
		"justifyContent": "center",
		"gap": "10px",
		"fontWeight": "600",
		"fontSize": "16px",
		"textDecoration": "none",
		"borderRadius": "12px",
		**pad(15, 24),
		"transition": "all .2s ease",
		"cursor": "pointer",
	}
	if kind == "primary":
		base.update(
			{
				"backgroundColor": ACCENT,
				"color": ON_ACCENT,
				"boxShadow": "0 8px 20px rgba(196,118,44,.28)",
				"hover:backgroundColor": ACCENT_H,
				"hover:transform": "translateY(-1px)",
			}
		)
	elif kind == "outline":
		base.update(
			{
				"backgroundColor": SURFACE,
				"color": TEXT,
				"border": f"1.5px solid {BORDER}",
				"hover:borderColor": ACCENT,
				"hover:color": ACCENT,
			}
		)
	elif kind == "whatsapp":
		base.update({"backgroundColor": "#25d366", "color": "#ffffff", "hover:backgroundColor": "#1eb457"})
	attrs = {"href": href}
	if new_tab:
		attrs.update({"target": "_blank", "rel": "noopener"})
	cls = "gst-btn gst-shine" if kind in ("primary", "whatsapp") else "gst-btn"
	return el("a", base, html=f"{icon_html}{text}", attrs=attrs, mobile={"width": "100%"}, cls=cls)


def grid(children, cols=3, gap=24, tablet_cols=2, mobile_cols=1):
	return el(
		"div",
		{"display": "grid", "gridTemplateColumns": f"repeat({cols}, minmax(0, 1fr))", "gap": px(gap), "width": "100%"},
		children,
		tablet={"gridTemplateColumns": f"repeat({tablet_cols}, minmax(0, 1fr))"},
		mobile={"gridTemplateColumns": f"repeat({mobile_cols}, minmax(0, 1fr))"},
	)


def card_style(extra=None):
	s = {
		"backgroundColor": SURFACE,
		"border": f"1px solid {BORDER}",
		"borderRadius": "20px",
		"transition": "all .25s ease",
		"hover:boxShadow": f"0 18px 40px {SHADOW}",
		"hover:transform": "translateY(-3px)",
	}
	s.update(extra or {})
	return s


# ---------------------------------------------------------------- sections


def logo(size=42):
	return el(
		"a",
		{"display": "flex", "alignItems": "center", "gap": "10px", "textDecoration": "none"},
		[
			el("img", {"width": px(size), "height": px(size), "filter": "none"}, attrs={"src": "/files/gst-logo-mark.svg", "alt": "Ganpati Steel Traders logo"}),
			el(
				"div",
				flex("column", 2, lineHeight="1"),
				[
					el("span", {"fontFamily": HEAD_FONT, "fontSize": "20px", "fontWeight": "800", "color": TEXT, "letterSpacing": "0.03em"}, html="GANPATI"),
					el("span", {"fontSize": "10.5px", "fontWeight": "700", "color": ACCENT, "letterSpacing": "0.24em"}, html="STEEL TRADERS"),
				],
			),
		],
		attrs={"href": "#top", "aria-label": "Ganpati Steel Traders home"},
		name="Logo",
	)


def theme_toggle():
	return el(
		"button",
		{
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "center",
			"width": "42px",
			"height": "42px",
			"borderRadius": "12px",
			"border": f"1px solid {BORDER}",
			"backgroundColor": SURFACE,
			"color": TEXT,
			"cursor": "pointer",
			"padding": "0px",
			"transition": "all .2s ease",
			"hover:borderColor": ACCENT,
			"hover:color": ACCENT,
		},
		html=icon(I_MOON, 19, cls="gst-ico-moon") + icon(I_SUN, 19, cls="gst-ico-sun"),
		attrs={"type": "button", "aria-label": "Switch light / dark theme", "title": "Switch light / dark theme"},
		custom={"id": "gst-theme-toggle"},
		name="Theme Toggle",
	)


def navbar():
	link = {"color": MUTED, "fontSize": "15px", "fontWeight": "500", "textDecoration": "none", "hover:color": ACCENT, "transition": "color .2s"}
	links = [("Products", "#products"), ("Brands", "#brands"), ("How to order", "#order"), ("Why us", "#why-us"), ("Contact", "#contact")]
	return el(
		"header",
		{
			"display": "flex",
			"justifyContent": "center",
			"width": "100%",
			"position": "sticky",
			"top": "0px",
			"zIndex": "50",
			"backgroundColor": NAV,
			"backdropFilter": "saturate(180%) blur(14px)",
			"borderBottom": f"1px solid {BORDER}",
			**pad(14, 24),
		},
		[
			el(
				"div",
				{"display": "flex", "justifyContent": "space-between", "alignItems": "center", "width": "100%", "maxWidth": "1200px", "gap": "20px"},
				[
					logo(),
					el("nav", flex("row", 30, alignItems="center"), [el("a", link, html=t, attrs={"href": h}, cls="gst-navlink") for t, h in links], tablet={"display": "none"}),
					el(
						"div",
						flex("row", 10, alignItems="center"),
						[
							theme_toggle(),
							el(
								"a",
								{
									"display": "inline-flex",
									"alignItems": "center",
									"gap": "8px",
									"backgroundColor": ACCENT,
									"color": ON_ACCENT,
									"fontWeight": "600",
									"fontSize": "14px",
									"textDecoration": "none",
									"borderRadius": "12px",
									"height": "42px",
									"paddingLeft": "16px",
									"paddingRight": "16px",
									"hover:backgroundColor": ACCENT_H,
								},
								html=icon(I_PHONE, 16) + '<span class="gst-hide-sm">Call now</span>',
								attrs={"href": f"tel:+91{PHONE_1[1]}", "aria-label": "Call now"},
								mobile={"paddingLeft": "13px", "paddingRight": "13px"},
								cls="gst-shine",
							),
							burger_button(),
						],
					),
				],
			),
			mobile_menu(links),
		],
		mobile=pad(12, 16),
		name="Navbar",
		cls="gst-nav",
	)


def burger_button():
	return el(
		"button",
		{
			"display": "none",
			"flexDirection": "column",
			"alignItems": "center",
			"justifyContent": "center",
			"gap": "4px",
			"width": "42px",
			"height": "42px",
			"borderRadius": "12px",
			"border": f"1px solid {BORDER}",
			"backgroundColor": SURFACE,
			"color": TEXT,
			"cursor": "pointer",
			"padding": "0px",
		},
		html='<span class="gst-bl"></span><span class="gst-bl"></span><span class="gst-bl"></span>',
		attrs={"type": "button", "aria-label": "Open menu", "aria-expanded": "false", "aria-controls": "gst-menu"},
		custom={"id": "gst-menu-btn"},
		tablet={"display": "flex"},
		name="Menu Button",
		cls="gst-burger",
	)


def mobile_menu(links):
	item = {
		"display": "flex",
		"alignItems": "center",
		"justifyContent": "space-between",
		"fontSize": "17px",
		"fontWeight": "600",
		"color": TEXT,
		"textDecoration": "none",
		"borderRadius": "12px",
		**pad(14, 14),
		"hover:backgroundColor": ACCENT_SOFT,
		"hover:color": ACCENT,
	}
	return el(
		"div",
		{
			"position": "absolute",
			"top": "100%",
			"left": "0px",
			"right": "0px",
			"flexDirection": "column",
			"gap": "2px",
			"backgroundColor": SURFACE,
			"borderBottom": f"1px solid {BORDER}",
			"boxShadow": f"0 24px 40px {SHADOW}",
			"paddingTop": "10px",
			"paddingBottom": "18px",
			"paddingLeft": "18px",
			"paddingRight": "18px",
		},
		[el("a", item, html=t + icon(I_ARROW, 18), attrs={"href": h}) for t, h in links]
		+ [
			el(
				"div",
				flex("row", 10, marginTop="10px"),
				[btn("WhatsApp", WA_LINK, "whatsapp", True, WA_SVG), btn("Call now", f"tel:+91{PHONE_1[1]}", "primary", icon_html=icon(I_PHONE, 18))],
				mobile={"flexDirection": "column"},
			)
		],
		custom={"id": "gst-menu"},
		name="Mobile Menu",
	)


def hero():
	pill = {
		"display": "inline-flex",
		"alignItems": "center",
		"gap": "8px",
		"fontSize": "13.5px",
		"fontWeight": "600",
		"color": ACCENT,
		"backgroundColor": ACCENT_SOFT,
		"borderRadius": "999px",
		**pad(7, 14),
		"alignSelf": "flex-start",
	}
	check = lambda t: el(
		"span",
		{"display": "inline-flex", "alignItems": "center", "gap": "8px", "fontSize": "15px", "color": MUTED, "fontWeight": "500"},
		html=f'<span style="color:var(--gst-accent);display:inline-flex">{icon(I_CHECK, 18, 2.5)}</span>{t}',
	)
	left = el(
		"div",
		flex("column", 26, flex="1.05 1 0%", minWidth="0px"),
		cls="gst-hero-left",
		children=[
			el("span", pill, html=icon(I_SHIELD, 16) + "Authorised dealer · Mansarovar, Jaipur"),
			el(
				"h1",
				{
					"fontFamily": HEAD_FONT,
					"fontSize": "66px",
					"lineHeight": "1.06",
					"letterSpacing": "-0.03em",
					"fontWeight": "800",
					"color": TEXT,
					"margin": "0px",
				},
				html=(
					'Strong steel.<br>'
					'Solid cement.<br>'
					'<span class="gst-grad" style="background:linear-gradient(90deg,#c4762c 0%,#e9a54f 30%,#f3c77a 50%,#e9a54f 70%,#c4762c 100%);background-size:200% auto;'
					'-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;'
					'display:inline-block;padding-bottom:6px;position:relative">Honest rates.'
					'<svg class="gst-draw" viewBox="0 0 300 14" preserveAspectRatio="none" aria-hidden="true" '
					'style="position:absolute;left:0;bottom:-6px;width:100%;height:14px">'
					'<path d="M3 10 C 80 2, 200 2, 297 8" stroke="#e39b4f" stroke-width="5" fill="none" stroke-linecap="round"/></svg>'
					'</span>'
				),
				tablet={"fontSize": "48px"},
				mobile={"fontSize": "36px"},
			),
			para(
				"Ganpati Steel Traders supplies Jindal Panther, Tata Tiscon, JSW and Rathi steel along with "
				"JK Super, UltraTech and Ambuja cement to builders, contractors and home owners across Jaipur.",
				MUTED,
				18.5,
				{"maxWidth": "560px"},
				mobile={"fontSize": "16.5px"},
			),
			el(
				"div",
				flex("row", 12, flexWrap="wrap"),
				[
					btn("Get today's rate", WA_LINK, "primary", True, WA_SVG),
					btn(f"Call {PHONE_1[1]}", f"tel:+91{PHONE_1[1]}", "outline", icon_html=icon(I_PHONE, 18)),
				],
			),
			el("div", flex("row", 22, flexWrap="wrap", marginTop="4px"), [check("ISI-marked brands"), check("Bulk & retail"), check("Daily rates")], mobile={"gap": "12px"}),
		],
	)

	visual = el(
		"div",
		{"position": "relative", "display": "flex", "flex": "1 1 0%", "minWidth": "0px"},
		[
			el(
				"div",
				{
					"display": "flex",
					"alignItems": "center",
					"justifyContent": "center",
					"width": "100%",
					"minHeight": "460px",
					"borderRadius": "28px",
					"backgroundColor": PANEL,
					"backgroundImage": "radial-gradient(circle at 80% 15%, rgba(227,155,79,.35), transparent 50%), "
					"radial-gradient(circle at 10% 90%, rgba(227,155,79,.18), transparent 45%)",
					"overflow": "hidden",
					**pad(30, 30),
				},
				[
					el(
						"img",
						{"width": "100%", "maxWidth": "520px", "height": "auto", "filter": "drop-shadow(0 28px 36px rgba(0,0,0,.5))"},
						attrs={"src": "/files/gst-tmt-bars.svg", "alt": "TMT steel bars"},
						cls="gst-float",
					)
				],
				mobile={"minHeight": "280px"},
				cls="gst-panel",
			),
			# floating rate badge
			el(
				"a",
				{
					"position": "absolute",
					"right": "-18px",
					"top": "28px",
					"display": "flex",
					"alignItems": "center",
					"gap": "10px",
					"textDecoration": "none",
					"backgroundColor": SURFACE,
					"border": f"1px solid {BORDER}",
					"borderRadius": "14px",
					"boxShadow": f"0 16px 36px {SHADOW}",
					**pad(12, 16),
					"hover:borderColor": ACCENT,
				},
				html=f'<span style="display:inline-flex;width:34px;height:34px;border-radius:10px;align-items:center;justify-content:center;background:#25d366;color:#fff">{WA_SVG}</span>'
				f'<span style="display:flex;flex-direction:column;line-height:1.25"><b style="font-size:14px;color:var(--gst-text)">Today\'s steel rate?</b>'
				f'<span style="font-size:12.5px;color:var(--gst-muted)">Ask us on WhatsApp</span></span>',
				attrs={"href": WA_LINK, "target": "_blank", "rel": "noopener"},
				tablet={"right": "16px"},
				mobile={"display": "none"},
				cls="gst-bob",
			),
			# floating brands badge
			el(
				"a",
				{
					"position": "absolute",
					"left": "-22px",
					"bottom": "34px",
					"display": "flex",
					"alignItems": "center",
					"gap": "12px",
					"textDecoration": "none",
					"backgroundColor": SURFACE,
					"border": f"1px solid {BORDER}",
					"borderRadius": "14px",
					"boxShadow": f"0 16px 36px {SHADOW}",
					**pad(12, 16),
					"hover:borderColor": ACCENT,
				},
				html=f'<span style="display:inline-flex;width:34px;height:34px;border-radius:10px;align-items:center;justify-content:center;background:var(--gst-accent-soft);color:var(--gst-accent)">{icon(I_SHIELD, 18)}</span>'
				f'<span style="display:flex;flex-direction:column;line-height:1.25"><b style="font-size:14px;color:var(--gst-text)">8 trusted brands</b>'
				f'<span style="font-size:12.5px;color:var(--gst-muted)">Genuine TMT &amp; cement</span></span>',
				attrs={"href": "#brands"},
				tablet={"left": "16px"},
				mobile={"display": "none"},
				cls="gst-bob2",
			),
		],
		mobile={"flexDirection": "column"},
		cls="gst-hero-visual",
	)
	return el(
		"section",
		{
			"display": "flex",
			"justifyContent": "center",
			"width": "100%",
			"backgroundColor": BG,
			"backgroundImage": "radial-gradient(circle at 0% 0%, var(--gst-accent-soft), transparent 40%)",
			"position": "relative",
			"overflow": "hidden",
			"paddingTop": "72px",
			"paddingBottom": "110px",
			"paddingLeft": "24px",
			"paddingRight": "24px",
		},
		[
			el("div", {}, cls="gst-blob gst-blob-a"),
			el("div", {}, cls="gst-blob gst-blob-b"),
			el(
				"div",
				{"display": "flex", "alignItems": "center", "gap": "64px", "width": "100%", "maxWidth": "1200px", "position": "relative", "zIndex": "1"},
				[left, visual],
				tablet={"flexDirection": "column", "alignItems": "stretch", "gap": "48px"},
			),
		],
		mobile={"paddingTop": "40px", "paddingBottom": "56px", "paddingLeft": "18px", "paddingRight": "18px"},
		name="Hero",
		cls="gst-hero",
	)


def brand_strip():
	names = ["Jindal Panther", "Jindal TMT", "Tata Tiscon", "JSW Neosteel", "Rathi Shaktiman", "JK Super", "UltraTech", "Ambuja"]
	one = "".join(f"<span>{n}</span>" for n in names)
	# two identical copies so the loop is seamless; the copy is hidden from screen readers
	track = f'<div class="gst-track-set">{one}</div><div class="gst-track-set" aria-hidden="true">{one}</div>'
	return el(
		"div",
		{"display": "flex", "justifyContent": "center", "width": "100%", "backgroundColor": SURFACE, "borderTop": f"1px solid {BORDER}", "borderBottom": f"1px solid {BORDER}", **pad(26, 24)},
		[
			el(
				"div",
				{"display": "flex", "alignItems": "center", "gap": "28px", "width": "100%", "maxWidth": "1200px"},
				[
					el(
						"span",
						{"flexShrink": "0", "fontSize": "13px", "fontWeight": "600", "color": MUTED, "textTransform": "uppercase", "letterSpacing": "0.1em", "whiteSpace": "nowrap"},
						html="We deal in",
						mobile={"display": "none"},
					),
					el(
						"div",
						{"flex": "1 1 0%", "minWidth": "0px"},
						[el("div", {}, html=track, cls="gst-track")],
						cls="gst-marquee",
					),
				],
			)
		],
		mobile={"paddingTop": "20px", "paddingBottom": "20px", "paddingLeft": "0px", "paddingRight": "0px"},
		name="Brand Strip",
	)


def chips(items):
	return el(
		"div",
		flex("row", 8, flexWrap="wrap"),
		[
			el(
				"span",
				{"fontSize": "13.5px", "fontWeight": "600", "color": TEXT, "backgroundColor": ALT, "border": f"1px solid {BORDER}", "borderRadius": "8px", **pad(6, 12)},
				html=t,
				cls="gst-chip",
			)
			for t in items
		],
	)


def product_card(paths, title, body, chip_title, chip_items, bullets):
	bl = el(
		"div",
		flex("column", 10),
		[
			el(
				"span",
				{"display": "flex", "alignItems": "center", "gap": "10px", "fontSize": "15px", "color": TEXT},
				html=f'<span style="color:var(--gst-accent);display:inline-flex">{icon(I_CHECK, 18, 2.5)}</span>{b}',
			)
			for b in bullets
		],
	)
	return el(
		"div",
		card_style({"display": "flex", "flexDirection": "column", "gap": "20px", **pad(36, 36)}),
		[
			el("div", flex("row", 16, alignItems="center"), [icon_box(paths, 60, 16, 28), el("h3", {"fontFamily": HEAD_FONT, "fontSize": "26px", "fontWeight": "800", "color": TEXT, "margin": "0px"}, html=title)]),
			para(body, MUTED, 16),
			bl,
			el("div", {"height": "1px", "backgroundColor": BORDER}),
			el("span", {"fontSize": "12.5px", "fontWeight": "700", "color": MUTED, "letterSpacing": "0.1em", "textTransform": "uppercase"}, html=chip_title),
			chips(chip_items),
		],
		mobile=pad(26, 22),
		cls="gst-card gst-spot gst-reveal",
	)


def products():
	bulk = el(
		"div",
		{
			**card_style({"hover:transform": "none"}),
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "space-between",
			"gap": "24px",
			"width": "100%",
			**pad(28, 32),
		},
		[
			el(
				"div",
				flex("row", 18, alignItems="center"),
				[
					icon_box(I_TRUCK, 56, 16, 26),
					el(
						"div",
						flex("column", 4),
						[
							el("h3", {"fontFamily": HEAD_FONT, "fontSize": "20px", "fontWeight": "700", "color": TEXT, "margin": "0px"}, html="Bulk &amp; project orders"),
							para("Wholesale quantities for builders, contractors and dealers, with the best rate on bulk requirements.", MUTED, 15.5),
						],
					),
				],
				mobile={"flexDirection": "column", "alignItems": "flex-start"},
			),
			btn("Request a quote", WA_LINK, "primary", True, icon(I_ARROW, 18, cls="gst-arr")),
		],
		tablet={"flexDirection": "column", "alignItems": "flex-start"},
		mobile=pad(24, 22),
		cls="gst-card gst-spot gst-reveal",
	)
	return section(
		"Products",
		[
			wrap(
				[
					heading("What we supply", "Everything for a strong structure", "From the foundation to the roof slab. Rates change daily, so call or WhatsApp for today's price."),
					grid(
						[
							product_card(
								I_REBAR,
								"TMT Steel Bars",
								"High-strength, earthquake-resistant TMT rebars from leading Indian mills, for slabs, beams, columns and foundations.",
								"Available sizes",
								["8 mm", "10 mm", "12 mm", "16 mm", "20 mm", "25 mm", "32 mm"],
								["Fe 500 / Fe 500D / Fe 550D grades*", "Full bundles or loose bars", "Mill test certificate on request"],
							),
							product_card(
								I_BAG,
								"Cement",
								"Fresh stock from trusted cement brands for RCC, plaster, masonry and flooring work.",
								"Types",
								["OPC 43", "OPC 53", "PPC"],
								["Fresh, properly stored bags", "Single bags to truck loads", "Brand of your choice"],
							),
						],
						2,
						24,
						1,
					),
					bulk,
					el("span", {"fontSize": "12.5px", "color": MUTED}, html="*Grades and sizes depend on brand availability."),
				],
				32,
				{"alignItems": "center"},
			)
		],
		anchor="products",
	)


BRAND_LOGOS = {
	# name: (file in assets/brands, logo panel background)
	"Jindal Panther": ("jindal-panther.png", "#ffffff"),
	"Jindal TMT": ("jindal-tmt.png", "#ffffff"),
	"Tata Tiscon": ("tata-tiscon.png", "#ffffff"),
	"JSW Neosteel": ("jsw.svg", "#ffffff"),
	"Rathi": ("rathi.png", "#ffffff"),
	"JK Super": ("jk-cement.png", "#ffffff"),
	"UltraTech": ("ultratech.png", "#ffffff"),
	"Ambuja": ("ambuja.png", "#ffffff"),
}


TMT_BRANDS = ["Jindal Panther", "Jindal TMT", "Tata Tiscon", "JSW Neosteel", "Rathi"]  # brands with a price popup


def price_button(name, file):
	return el(
		"button",
		{
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "space-between",
			"gap": "10px",
			"width": "100%",
			"border": "0px",
			"borderTop": f"1px solid {BORDER}",
			"backgroundColor": "transparent",
			"color": ACCENT,
			"fontFamily": "inherit",
			"fontSize": "14px",
			"fontWeight": "600",
			"cursor": "pointer",
			"textAlign": "left",
			**pad(13, 18),
			"hover:backgroundColor": ACCENT_SOFT,
		},
		html=f'<span style="display:inline-flex;align-items:center;gap:8px">{icon(I_TAG, 16)}View this month\'s prices</span>' + icon(I_ARROW, 16, cls="gst-arr"),
		attrs={"type": "button", "data-brand": name, "data-logo": f"/files/gst-brands/{file}", "aria-haspopup": "dialog"},
		cls="gst-btn gst-price-btn",
	)


def brand_tile(name, sub):
	file, panel_bg = BRAND_LOGOS[name]
	priced = name in TMT_BRANDS
	return el(
		"div",
		card_style({"display": "flex", "flexDirection": "column", "overflow": "hidden", "hover:borderColor": ACCENT, "flex": "0 1 calc((100% - 32px) / 3)", "minWidth": "0px"}),
		[
			# logo panel stays light in both themes so brand colours read correctly
			el(
				"div",
				{
					"display": "flex",
					"alignItems": "center",
					"justifyContent": "center",
					"height": "120px",
					"backgroundColor": panel_bg,
					"borderBottom": f"1px solid {BORDER}",
					**pad(18, 28),
				},
				[
					el(
						"img",
						{"maxWidth": "100%", "maxHeight": "100%", "width": "auto", "height": "auto", "objectFit": "contain", "filter": "none"},
						attrs={"src": f"/files/gst-brands/{file}", "alt": f"{name} logo", "loading": "lazy"},
					)
				],
				mobile={"height": "104px"},
			),
			el(
				"div",
				{"display": "flex", "justifyContent": "space-between", "alignItems": "center", "gap": "10px", **pad(14, 18)},
				[
					el("span", {"fontFamily": HEAD_FONT, "fontSize": "16px", "fontWeight": "700", "color": TEXT}, html=name),
					el("span", {"fontSize": "12.5px", "color": MUTED, "textAlign": "right"}, html=sub),
				],
			),
		]
		+ ([price_button(name, file)] if priced else []),
		tablet={"flex": "0 1 calc((100% - 16px) / 2)"},
		mobile={"flex": "0 1 100%"},
		cls="gst-card gst-brand gst-reveal" + (" gst-priced" if priced else ""),
	)


def brand_group(title, paths, tiles, cols):
	return el(
		"div",
		flex("column", 18, width="100%"),
		[
			el(
				"div",
				flex("row", 12, alignItems="center"),
				[
					el("span", {"display": "inline-flex", "color": ACCENT}, html=icon(paths, 20)),
					el("span", {"fontFamily": HEAD_FONT, "fontSize": "18px", "fontWeight": "700", "color": TEXT}, html=title),
					el("div", {"flex": "1", "height": "1px", "backgroundColor": BORDER}),
				],
			),
			el("div", {"display": "flex", "flexWrap": "wrap", "justifyContent": "center", "gap": "16px", "width": "100%"}, tiles),
		],
	)


def brands():
	return section(
		"Brands",
		[
			wrap(
				[
					heading("Authorised dealer", "Brands we deal in", "Only genuine material, sourced through authorised channels. Tap a TMT brand to see this month's company rates for your state and city."),
					brand_group(
						"TMT Bars",
						I_REBAR,
						[
							brand_tile("Jindal Panther", "TMT rebars"),
							brand_tile("Jindal TMT", "TMT 550 HD"),
							brand_tile("Tata Tiscon", "Joy of building"),
							brand_tile("JSW Neosteel", "TMT rebars"),
							brand_tile("Rathi", "Shaktiman TMT"),
						],
						3,
					),
					brand_group(
						"Cement",
						I_BAG,
						[brand_tile("JK Super", "JK Cement"), brand_tile("UltraTech", "The engineer's choice"), brand_tile("Ambuja", "Cement")],
						3,
					),
				],
				40,
				{"alignItems": "center"},
			)
		],
		bg=ALT,
		anchor="brands",
	)


def how_to_order():
	steps = [
		(I_CHAT, "Share your requirement", "Tell us the brand, bar size or cement type, and the quantity you need."),
		(I_FILE, "Get today's best rate", "We confirm the current price and availability on call or WhatsApp."),
		(I_TRUCK, "Collect or get it delivered", "Pick up from our Mansarovar store, or ask us to arrange delivery to your site."),
	]
	cards = []
	for i, (p, t, b) in enumerate(steps, 1):
		cards.append(
			el(
				"div",
				card_style({"position": "relative", "display": "flex", "flexDirection": "column", "gap": "16px", **pad(32, 30), "overflow": "hidden"}),
				[
					el(
						"span",
						{
							"position": "absolute",
							"right": "18px",
							"top": "6px",
							"fontFamily": HEAD_FONT,
							"fontSize": "84px",
							"fontWeight": "800",
							"color": ACCENT,
							"opacity": "0.12",
							"lineHeight": "1",
						},
						html=f"0{i}",
					),
					icon_box(p),
					el("h3", {"fontFamily": HEAD_FONT, "fontSize": "20px", "fontWeight": "700", "color": TEXT, "margin": "0px"}, html=t),
					para(b, MUTED, 15.5),
				],
				cls="gst-card gst-spot gst-reveal gst-step",
			)
		)
	return section(
		"How to Order",
		[wrap([heading("Simple process", "How to order"), grid(cards, 3, 24, 3)], 44, {"alignItems": "center"})],
		anchor="order",
	)


def why_us():
	items = [
		(I_SHIELD, "100% genuine material", "Bought directly through brand channels, never mixed or duplicate stock."),
		(I_TAG, "Best price", "Competitive daily rates for bulk and regular buyers. One call gets today's price."),
		(I_BOX, "Ready stock", "Common TMT sizes and fresh cement kept ready, so work at your site doesn't stop."),
		(I_USERS, "Trusted local partner", "A family-run business on New Sanganer Road, Mansarovar, serving Jaipur."),
	]
	tiles = [
		el(
			"div",
			card_style({"display": "flex", "flexDirection": "column", "gap": "14px", **pad(26, 24)}),
			[icon_box(p), el("h3", {"fontFamily": HEAD_FONT, "fontSize": "19px", "fontWeight": "700", "color": TEXT, "margin": "0px"}, html=t), para(b, MUTED, 15.5)],
			cls="gst-card gst-spot gst-reveal",
		)
		for p, t, b in items
	]
	return section(
		"Why Us",
		[
			wrap(
				[
					el(
						"div",
						{"display": "flex", "gap": "64px", "alignItems": "flex-start", "width": "100%"},
						[
							el(
								"div",
								flex("column", 20, flex="0.8 1 0%", minWidth="0px", position="sticky", top="110px"),
								[
									heading("Why choose us", "Why builders in Jaipur buy from Ganpati Steel", align="left"),
									el("div", {}, [para("We keep it simple: genuine brands, honest rates and material ready when your site needs it.")], cls="gst-reveal"),
									el("div", {"alignSelf": "flex-start"}, [btn("Talk to us", f"tel:+91{PHONE_1[1]}", "outline", icon_html=icon(I_PHONE, 18))], cls="gst-reveal"),
								],
							),
							el("div", {"flex": "1.2 1 0%", "minWidth": "0px"}, [grid(tiles, 2, 20, 2)]),
						],
						tablet={"flexDirection": "column", "gap": "40px"},
					)
				]
			)
		],
		bg=ALT,
		anchor="why-us",
	)


def cta_band():
	return el(
		"section",
		{"display": "flex", "justifyContent": "center", "width": "100%", "backgroundColor": BG, "paddingTop": "96px", "paddingLeft": "24px", "paddingRight": "24px"},
		[
			el(
				"div",
				{
					"display": "flex",
					"justifyContent": "space-between",
					"alignItems": "center",
					"gap": "28px",
					"width": "100%",
					"maxWidth": "1200px",
					"borderRadius": "28px",
					"backgroundColor": PANEL,
					"backgroundImage": "radial-gradient(circle at 100% 0%, rgba(227,155,79,.45), transparent 55%)",
					**pad(52, 56),
				},
				[
					el(
						"div",
						flex("column", 10),
						[
							el(
								"h2",
								{"fontFamily": HEAD_FONT, "fontSize": "34px", "fontWeight": "800", "letterSpacing": "-0.02em", "color": "#ffffff", "margin": "0px"},
								html="Need a quote for your site?",
								mobile={"fontSize": "26px"},
							),
							para("Send the brand, size and quantity. We reply with today's best rate.", "#c7ccd2", 17),
						],
					),
					el("div", flex("row", 12, flexWrap="wrap"), [btn("WhatsApp us", WA_LINK, "whatsapp", True, WA_SVG), btn(f"Call {PHONE_2[1]}", f"tel:+91{PHONE_2[1]}", "primary", icon_html=icon(I_PHONE, 18))]),
				],
				tablet={"flexDirection": "column", "alignItems": "flex-start"},
				mobile=pad(36, 24),
				cls="gst-cta gst-reveal",
			)
		],
		mobile={"paddingTop": "60px", "paddingLeft": "18px", "paddingRight": "18px"},
		name="CTA",
	)


def person_card(name, number):
	return el(
		"div",
		card_style({"display": "flex", "alignItems": "center", "justifyContent": "space-between", "gap": "16px", **pad(20, 22), "hover:transform": "none"}),
		[
			el(
				"div",
				flex("row", 14, alignItems="center"),
				[
					el(
						"div",
						{
							"display": "flex",
							"alignItems": "center",
							"justifyContent": "center",
							"width": "46px",
							"height": "46px",
							"borderRadius": "999px",
							"backgroundColor": ACCENT,
							"color": ON_ACCENT,
							"fontFamily": HEAD_FONT,
							"fontWeight": "800",
							"fontSize": "16px",
						},
						html="".join(w[0] for w in name.split()),
					),
					el(
						"div",
						flex("column", 2),
						[
							el("span", {"fontFamily": HEAD_FONT, "fontSize": "17px", "fontWeight": "700", "color": TEXT}, html=name),
							el("span", {"fontSize": "14.5px", "color": MUTED}, html=f"+91 {number}"),
						],
					),
				],
			),
			el(
				"a",
				{
					"display": "inline-flex",
					"alignItems": "center",
					"gap": "8px",
					"fontWeight": "600",
					"fontSize": "14px",
					"color": ACCENT,
					"textDecoration": "none",
					"backgroundColor": ACCENT_SOFT,
					"borderRadius": "10px",
					**pad(10, 14),
					"hover:backgroundColor": ACCENT,
					"hover:color": ON_ACCENT,
				},
				html=icon(I_PHONE, 16) + "Call",
				attrs={"href": f"tel:+91{number}"},
			),
		],
		cls="gst-card gst-reveal",
	)


def info_row(paths, label, value_html):
	return el(
		"div",
		flex("row", 14, alignItems="flex-start"),
		cls="gst-reveal",
		children=[
			icon_box(paths, 44, 12, 20),
			el(
				"div",
				flex("column", 3),
				[
					el("span", {"fontSize": "12.5px", "fontWeight": "700", "color": MUTED, "textTransform": "uppercase", "letterSpacing": "0.1em"}, html=label),
					el("div", {"fontSize": "16px", "color": TEXT, "lineHeight": "1.6"}, html=value_html),
				],
			),
		],
	)


def contact():
	info = el(
		"div",
		flex("column", 22, flex="1 1 0%", minWidth="0px"),
		[
			heading("Get in touch", "Visit or call us today", align="left"),
			person_card(*PHONE_1),
			person_card(*PHONE_2),
			info_row(I_PHONE, "Office", f'<a style="color:var(--gst-text);text-decoration:none;font-weight:600" href="tel:+911413697723">{LANDLINE}</a>'),
			info_row(
				I_PIN,
				"Address",
				f'{ADDRESS}<br><a style="color:var(--gst-accent);text-decoration:none;font-weight:600" href="{MAP_LINK}" target="_blank" rel="noopener">Get directions →</a>',
			),
		],
	)
	map_box = el(
		"div",
		{"display": "flex", "flex": "1 1 0%", "minWidth": "0px", "minHeight": "480px", "borderRadius": "24px", "overflow": "hidden", "border": f"1px solid {BORDER}", "boxShadow": f"0 18px 40px {SHADOW}"},
		[
			el(
				"iframe",
				{"width": "100%", "height": "100%", "minHeight": "480px", "border": "0px"},
				attrs={"src": MAP_EMBED, "loading": "lazy", "title": "Ganpati Steel Traders location", "referrerpolicy": "no-referrer-when-downgrade"},
				mobile={"minHeight": "320px"},
			)
		],
		mobile={"minHeight": "320px"},
		cls="gst-reveal",
	)
	return section(
		"Contact",
		[wrap([el("div", {"display": "flex", "gap": "56px", "width": "100%"}, [info, map_box], tablet={"flexDirection": "column"})])],
		anchor="contact",
	)


def footer():
	WHITE = "#ffffff"
	SOFT = "#a3aab3"
	DIM = "#7c838b"
	LINE = "rgba(255,255,255,.08)"
	CARD = "rgba(255,255,255,.035)"
	col_title = {"fontFamily": HEAD_FONT, "fontSize": "15px", "fontWeight": "700", "color": WHITE, "margin": "0px", "letterSpacing": "0.02em"}
	link = {"fontSize": "14.5px", "color": SOFT, "textDecoration": "none", "hover:color": ACCENT, "transition": "color .2s"}

	logo_block = logo(44)
	logo_block["children"][1]["children"][0]["baseStyles"]["color"] = WHITE  # footer is always dark

	def fmt(n):
		return f"+91 {n[:5]} {n[5:]}"

	def contact_card(paths, label, title, lines_html, action_text, action_href, new_tab=False, wide=False):
		attrs = {"href": action_href}
		if new_tab:
			attrs.update({"target": "_blank", "rel": "noopener"})
		return el(
			"div",
			{
				"display": "flex",
				"flexDirection": "column",
				"gap": "14px",
				"backgroundColor": CARD,
				"border": f"1px solid {LINE}",
				"borderRadius": "18px",
				**pad(24, 24),
				"transition": "border-color .2s ease, transform .25s ease",
				"hover:borderColor": ACCENT,
				"hover:transform": "translateY(-3px)",
			},
			cls="gst-card gst-reveal",
			children=[
				el(
					"div",
					flex("row", 12, alignItems="center"),
					[
						icon_box(paths, 42, 12, 20),
						el("span", {"fontSize": "12px", "fontWeight": "700", "color": SOFT, "textTransform": "uppercase", "letterSpacing": "0.12em"}, html=label),
					],
				),
				el(
					"div",
					flex("column", 6, flex="1"),
					[
						el("span", {"fontFamily": HEAD_FONT, "fontSize": "18px", "fontWeight": "700", "color": WHITE, "lineHeight": "1.35"}, html=title),
						el("div", {"fontSize": "14.5px", "color": SOFT, "lineHeight": "1.7"}, html=lines_html),
					],
				),
				el(
					"a",
					{
						"display": "inline-flex",
						"alignItems": "center",
						"gap": "8px",
						"alignSelf": "flex-start",
						"fontSize": "14px",
						"fontWeight": "600",
						"color": ACCENT,
						"textDecoration": "none",
						"hover:color": ACCENT_H,
					},
					html=action_text + icon(I_ARROW, 16, cls="gst-arr"),
					attrs=attrs,
					cls="gst-btn",
				),
			],
		)

	address_lines = (
		"Opp. Saint Anslem School,<br>"
		"Heerapath Petrol Pump,<br>"
		"New Sanganer Road, Mansarovar,<br>"
		"Jaipur, Rajasthan"
	)
	contact_row = el(
		"div",
		{"display": "grid", "gridTemplateColumns": "1.4fr 1fr 1fr 1fr", "gap": "16px", "width": "100%"},
		[
			contact_card(I_PIN, "Visit our store", "Ganpati Steel Traders", address_lines, "Get directions", MAP_LINK, True),
			contact_card(
				I_PHONE,
				"Call / WhatsApp",
				PHONE_1[0],
				f'<a href="tel:+91{PHONE_1[1]}" style="color:#fff;text-decoration:none;font-size:16px;font-weight:600">{fmt(PHONE_1[1])}</a><br>For rates &amp; orders',
				"WhatsApp now",
				WA_LINK,
				True,
			),
			contact_card(
				I_PHONE,
				"Call",
				PHONE_2[0],
				f'<a href="tel:+91{PHONE_2[1]}" style="color:#fff;text-decoration:none;font-size:16px;font-weight:600">{fmt(PHONE_2[1])}</a><br>For rates &amp; orders',
				"Call now",
				f"tel:+91{PHONE_2[1]}",
			),
			contact_card(
				I_PHONE,
				"Office landline",
				"Shop / Office",
				f'<a href="tel:+911413697723" style="color:#fff;text-decoration:none;font-size:16px;font-weight:600">{LANDLINE}</a><br>Jaipur (STD 0141)',
				"Call office",
				"tel:+911413697723",
			),
		],
		tablet={"gridTemplateColumns": "repeat(2, minmax(0, 1fr))"},
		mobile={"gridTemplateColumns": "repeat(1, minmax(0, 1fr))"},
	)

	def link_col(title, items):
		return el(
			"div",
			flex("column", 14),
			[el("h4", col_title, html=title)]
			+ [el("a", link, html=t, attrs={"href": h}) if h else el("span", {**link, "hover:color": SOFT}, html=t) for t, h in items],
		)

	about = el(
		"div",
		flex("column", 18, maxWidth="360px"),
		[
			logo_block,
			el(
				"p",
				{"fontSize": "14.5px", "color": SOFT, "lineHeight": "1.75", "margin": "0px"},
				html="Authorised dealer of TMT bars and cement on New Sanganer Road, Mansarovar, Jaipur. "
				"Genuine brands, best price and ready stock for builders, contractors and home owners.",
			),
			el(
				"div",
				flex("row", 10, flexWrap="wrap"),
				[
					el(
						"a",
						{"display": "inline-flex", "alignItems": "center", "gap": "8px", "backgroundColor": "#25d366", "color": WHITE, "fontSize": "14px", "fontWeight": "600", "textDecoration": "none", "borderRadius": "10px", **pad(10, 16), "hover:backgroundColor": "#1eb457"},
						html=WA_SVG + "WhatsApp",
						attrs={"href": WA_LINK, "target": "_blank", "rel": "noopener"},
					),
					el(
						"a",
						{"display": "inline-flex", "alignItems": "center", "gap": "8px", "backgroundColor": ACCENT, "color": ON_ACCENT, "fontSize": "14px", "fontWeight": "600", "textDecoration": "none", "borderRadius": "10px", **pad(10, 16), "hover:backgroundColor": ACCENT_H},
						html=icon(I_PHONE, 16) + "Call now",
						attrs={"href": f"tel:+91{PHONE_1[1]}"},
					),
				],
			),
		],
	)

	links_row = el(
		"div",
		{"display": "grid", "gridTemplateColumns": "1.6fr 1fr 1fr 1fr", "gap": "40px", "width": "100%"},
		[
			about,
			link_col("Quick links", [("Products", "#products"), ("Brands", "#brands"), ("How to order", "#order"), ("Why choose us", "#why-us"), ("Contact", "#contact")]),
			link_col("TMT bars", [(n, "#brands") for n in ["Jindal Panther", "Jindal TMT", "Tata Tiscon", "JSW Neosteel", "Rathi Shaktiman"]]),
			link_col("Cement", [(n, "#brands") for n in ["JK Super", "UltraTech", "Ambuja"]] + [("OPC 43 · OPC 53 · PPC", None)]),
		],
		tablet={"gridTemplateColumns": "repeat(2, minmax(0, 1fr))"},
		mobile={"gridTemplateColumns": "repeat(1, minmax(0, 1fr))", "gap": "32px"},
	)

	bottom = el(
		"div",
		{"display": "flex", "justifyContent": "space-between", "alignItems": "center", "gap": "12px", "width": "100%", "paddingTop": "24px", "borderTop": f"1px solid {LINE}", "fontSize": "13px", "color": DIM},
		[
			el("span", {}, html="© 2026 Ganpati Steel Traders, Mansarovar, Jaipur. All rights reserved."),
			el("span", {}, html="Brand names and logos belong to their respective owners."),
			el("a", {"color": SOFT, "textDecoration": "none", "fontWeight": "600", "hover:color": ACCENT}, html="Back to top ↑", attrs={"href": "#top"}),
		],
		tablet={"flexDirection": "column", "alignItems": "flex-start"},
	)

	return el(
		"footer",
		{
			"display": "flex",
			"flexDirection": "column",
			"alignItems": "center",
			"width": "100%",
			"backgroundColor": FOOTER,
			"backgroundImage": "radial-gradient(circle at 100% 0%, rgba(227,155,79,.10), transparent 40%)",
			"marginTop": "96px",
			"paddingTop": "64px",
			"paddingBottom": "36px",
			"paddingLeft": "24px",
			"paddingRight": "24px",
		},
		[
			wrap(
				[
					el(
						"div",
						flex("column", 8),
						[
							eyebrow("Contact details"),
							el(
								"h3",
								{"fontFamily": HEAD_FONT, "fontSize": "28px", "fontWeight": "800", "color": WHITE, "margin": "0px", "letterSpacing": "-0.01em"},
								html="Reach Ganpati Steel Traders",
								mobile={"fontSize": "24px"},
							),
						],
					),
					contact_row,
					el("div", {"height": "1px", "width": "100%", "backgroundColor": LINE}),
					links_row,
					bottom,
				],
				36,
			)
		],
		mobile={"marginTop": "60px", "paddingTop": "48px", "paddingBottom": "110px", "paddingLeft": "18px", "paddingRight": "18px"},
		name="Footer",
	)


def whatsapp_fab():
	return el(
		"a",
		{
			"position": "fixed",
			"right": "22px",
			"bottom": "22px",
			"zIndex": "60",
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "center",
			"width": "58px",
			"height": "58px",
			"borderRadius": "999px",
			"backgroundColor": "#25d366",
			"color": "#ffffff",
			"boxShadow": "0 12px 28px rgba(37,211,102,.4)",
			"transition": "transform .2s ease",
			"hover:transform": "scale(1.07)",
		},
		html=WA_SVG.replace('width="20" height="20"', 'width="28" height="28"') + '<span class="gst-tip">Chat with us</span>',
		attrs={"href": WA_LINK, "target": "_blank", "rel": "noopener", "aria-label": "Chat on WhatsApp"},
		mobile={"display": "none"},
		name="WhatsApp Button",
		cls="gst-fab",
	)


def back_to_top():
	return el(
		"a",
		{
			"position": "fixed",
			"right": "30px",
			"bottom": "96px",
			"zIndex": "59",
			"display": "flex",
			"alignItems": "center",
			"justifyContent": "center",
			"width": "42px",
			"height": "42px",
			"borderRadius": "999px",
			"backgroundColor": SURFACE,
			"border": f"1px solid {BORDER}",
			"color": TEXT,
			"boxShadow": f"0 10px 24px {SHADOW}",
			"hover:color": ACCENT,
			"hover:borderColor": ACCENT,
		},
		html=icon('<path d="M12 19V5M5 12l7-7 7 7"/>', 18),
		attrs={"href": "#top", "aria-label": "Back to top"},
		custom={"id": "gst-totop"},
		mobile={"right": "16px", "bottom": "88px"},
		name="Back To Top",
	)


def mobile_action_bar():
	act = {
		"display": "flex",
		"alignItems": "center",
		"justifyContent": "center",
		"gap": "8px",
		"flex": "1 1 0%",
		"height": "48px",
		"borderRadius": "12px",
		"fontWeight": "700",
		"fontSize": "15px",
		"textDecoration": "none",
	}
	return el(
		"div",
		{
			"display": "none",
			"position": "fixed",
			"left": "0px",
			"right": "0px",
			"bottom": "0px",
			"zIndex": "60",
			"gap": "10px",
			"backgroundColor": NAV,
			"backdropFilter": "saturate(180%) blur(14px)",
			"borderTop": f"1px solid {BORDER}",
			"boxShadow": f"0 -10px 30px {SHADOW}",
			"paddingTop": "10px",
			"paddingBottom": "calc(10px + env(safe-area-inset-bottom))",
			"paddingLeft": "12px",
			"paddingRight": "12px",
		},
		[
			el("a", {**act, "backgroundColor": ACCENT, "color": ON_ACCENT}, html=icon(I_PHONE, 18) + "Call now", attrs={"href": f"tel:+91{PHONE_1[1]}"}, cls="gst-shine"),
			el("a", {**act, "backgroundColor": "#25d366", "color": "#ffffff"}, html=WA_SVG + "WhatsApp", attrs={"href": WA_LINK, "target": "_blank", "rel": "noopener"}, cls="gst-shine"),
		],
		mobile={"display": "flex"},
		name="Mobile Action Bar",
		cls="gst-mbar",
	)


def build_blocks():
	root = {
		"blockId": "root",
		"element": "div",
		"originalElement": "body",
		"blockName": "body",
		"draggable": False,
		"baseStyles": {"display": "flex", "flexDirection": "column", "alignItems": "center", "fontFamily": BODY_FONT, "backgroundColor": BG, "color": TEXT},
		"customAttributes": {"id": "top"},
		"children": [navbar(), hero(), brand_strip(), products(), brands(), how_to_order(), why_us(), cta_band(), contact(), footer(), whatsapp_fab(), back_to_top(), mobile_action_bar()],
	}
	return [root]


# Runs in <head> before paint: pick saved theme, else the system one (no flash).
# "gst-js" marks that scripts run, so scroll-reveal content is only hidden when it can be revealed.
HEAD_HTML = """<script>(function(){var r=document.documentElement;r.classList.add('gst-js');try{var t=localStorage.getItem('gst-theme');if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}r.setAttribute('data-theme',t)}catch(e){}})();</script>
<style>
html{scroll-behavior:smooth;scroll-padding-top:80px}
html,body{background:var(--gst-bg)!important;color:var(--gst-text);overflow-x:hidden}
body,body *{transition:background-color .25s ease,border-color .25s ease,color .2s ease}
::selection{background:var(--gst-accent);color:var(--gst-on-accent)}
a:focus-visible,button:focus-visible{outline:2px solid var(--gst-accent);outline-offset:3px}
.gst-ico-sun{display:none}
:root[data-theme="dark"] .gst-ico-sun{display:block}
:root[data-theme="dark"] .gst-ico-moon{display:none}
#gst-theme-toggle svg{pointer-events:none;transition:transform .5s cubic-bezier(.3,1.5,.5,1)}
#gst-theme-toggle:hover svg{transform:rotate(25deg)}

/* keyframes */
@keyframes gst-up{from{opacity:0;translate:0 28px}to{opacity:1;translate:0 0}}
@keyframes gst-zoom{from{opacity:0;scale:.94}to{opacity:1;scale:1}}
@keyframes gst-draw{to{stroke-dashoffset:0}}
@keyframes gst-shimmer{to{background-position:-200% center}}
@keyframes gst-float{0%,100%{translate:0 0;rotate:0deg}50%{translate:0 -14px;rotate:-1.5deg}}
@keyframes gst-bob{0%,100%{translate:0 0}50%{translate:0 -9px}}
@keyframes gst-drift{to{transform:translate(70px,40px) scale(1.12)}}
@keyframes gst-sweep{0%{left:-60%}40%,100%{left:140%}}
@keyframes gst-marquee{to{transform:translateX(-50%)}}
@keyframes gst-ping{0%{transform:scale(1);opacity:.5}100%{transform:scale(1.75);opacity:0}}
@keyframes gst-bar-in{from{transform:translateY(110%)}to{transform:none}}

/* scroll progress */
#gst-progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:100;background:linear-gradient(90deg,#c4762c,#f3c77a);transform-origin:0 50%;transform:scaleX(0);pointer-events:none}

/* navbar */
.gst-nav{transition:box-shadow .3s ease,background-color .25s ease}
.gst-nav.is-scrolled{box-shadow:0 10px 30px var(--gst-shadow)}
.gst-navlink{position:relative}
.gst-navlink::after{content:"";position:absolute;left:0;right:0;bottom:-7px;height:2px;border-radius:2px;background:var(--gst-accent);transform:scaleX(0);transform-origin:left;transition:transform .35s cubic-bezier(.2,.7,.2,1)}
.gst-navlink:hover::after,.gst-navlink.is-active::after{transform:scaleX(1)}
.gst-navlink.is-active{color:var(--gst-text)!important}
.gst-bl{display:block;width:18px;height:2px;border-radius:2px;background:currentColor;transition:transform .3s ease,opacity .2s ease}
#gst-menu-btn[aria-expanded="true"] .gst-bl:nth-child(1){transform:translateY(6px) rotate(45deg)}
#gst-menu-btn[aria-expanded="true"] .gst-bl:nth-child(2){opacity:0}
#gst-menu-btn[aria-expanded="true"] .gst-bl:nth-child(3){transform:translateY(-6px) rotate(-45deg)}
#gst-menu{display:none}
@media (max-width:1023px){
#gst-menu{display:flex;visibility:hidden;opacity:0;transform:translateY(-12px);pointer-events:none;transition:opacity .25s ease,transform .35s cubic-bezier(.2,.7,.2,1),visibility 0s linear .35s}
#gst-menu.is-open{visibility:visible;opacity:1;transform:none;pointer-events:auto;transition:opacity .25s ease,transform .35s cubic-bezier(.2,.7,.2,1)}
}
@media (max-width:576px){.gst-hide-sm{display:none}}

/* hero */
.gst-hero::before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.55;background-image:linear-gradient(var(--gst-border) 1px,transparent 1px),linear-gradient(90deg,var(--gst-border) 1px,transparent 1px);background-size:56px 56px;-webkit-mask-image:radial-gradient(ellipse at 25% 30%,#000 0%,transparent 62%);mask-image:radial-gradient(ellipse at 25% 30%,#000 0%,transparent 62%)}
.gst-blob{position:absolute;border-radius:50%;filter:blur(70px);pointer-events:none;z-index:0}
.gst-blob-a{width:440px;height:440px;top:-140px;left:-140px;background:rgba(227,155,79,.22);animation:gst-drift 14s ease-in-out infinite alternate}
.gst-blob-b{width:380px;height:380px;bottom:-170px;right:6%;background:rgba(227,155,79,.16);animation:gst-drift 18s ease-in-out infinite alternate-reverse}
.gst-js .gst-hero-left>*{animation:gst-up .9s cubic-bezier(.2,.7,.2,1) both}
.gst-hero-left>*:nth-child(2){animation-delay:.1s}
.gst-hero-left>*:nth-child(3){animation-delay:.2s}
.gst-hero-left>*:nth-child(4){animation-delay:.3s}
.gst-hero-left>*:nth-child(5){animation-delay:.4s}
.gst-js .gst-hero-visual{animation:gst-zoom 1.1s cubic-bezier(.2,.7,.2,1) .2s both}
.gst-grad{animation:gst-shimmer 7s linear infinite}
.gst-draw path{stroke-dasharray:320;stroke-dashoffset:320;animation:gst-draw 1.1s cubic-bezier(.6,0,.3,1) 1s forwards}
.gst-float{animation:gst-float 6s ease-in-out infinite}
.gst-bob{animation:gst-bob 4.5s ease-in-out infinite}
.gst-bob2{animation:gst-bob 5.5s ease-in-out 1.2s infinite}
.gst-panel{position:relative}
.gst-panel::after{content:"";position:absolute;top:0;left:-60%;width:40%;height:100%;pointer-events:none;background:linear-gradient(105deg,transparent,rgba(255,255,255,.09),transparent);transform:skewX(-14deg);animation:gst-sweep 7s ease-in-out 1.6s infinite}

/* brand marquee */
.gst-marquee{overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent);mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent)}
.gst-track{display:flex;width:max-content;animation:gst-marquee 34s linear infinite}
.gst-marquee:hover .gst-track{animation-play-state:paused}
.gst-track-set{display:flex}
.gst-track span{display:inline-flex;align-items:center;gap:42px;padding-right:42px;white-space:nowrap;font-family:'Plus Jakarta Sans',sans-serif;font-size:18px;font-weight:700;color:var(--gst-text);opacity:.72;transition:opacity .2s,color .2s}
.gst-track span:hover{opacity:1;color:var(--gst-accent)}
.gst-track span::after{content:"";width:7px;height:7px;border-radius:1px;background:var(--gst-accent);opacity:.55;transform:rotate(45deg)}

/* scroll reveal */
.gst-js .gst-reveal{opacity:0}
.gst-js .gst-reveal.is-in{animation:gst-up .8s cubic-bezier(.2,.7,.2,1) both;animation-delay:var(--rd,0s)}

/* cards */
.gst-spot:hover{background-image:radial-gradient(420px circle at var(--mx,50%) var(--my,50%),var(--gst-accent-soft),transparent 55%)}
.gst-ibox{transition:transform .45s cubic-bezier(.3,1.6,.5,1),background-color .25s ease,color .25s ease}
.gst-card:hover .gst-ibox{transform:rotate(-8deg) scale(1.08);background-color:var(--gst-accent)!important;color:var(--gst-on-accent)!important}
.gst-brand img{transition:transform .45s cubic-bezier(.2,.7,.2,1)}
.gst-brand:hover img{transform:scale(1.08)}
.gst-chip{transition:border-color .2s,color .2s,translate .2s}
.gst-chip:hover{border-color:var(--gst-accent)!important;color:var(--gst-accent)!important;translate:0 -2px}
.gst-step:hover span:first-child{opacity:.22!important}

/* buttons */
.gst-shine{position:relative;overflow:hidden;isolation:isolate}
.gst-shine::after{content:"";position:absolute;top:0;left:-80%;width:50%;height:100%;z-index:-1;pointer-events:none;background:linear-gradient(120deg,transparent,rgba(255,255,255,.38),transparent);transform:skewX(-20deg);transition:left .7s ease}
.gst-shine:hover::after{left:130%}
.gst-arr{transition:transform .25s ease}
.gst-btn:hover .gst-arr,.gst-card:hover .gst-btn .gst-arr{transform:translateX(4px)}

/* CTA */
.gst-cta{position:relative;overflow:hidden;isolation:isolate}
.gst-cta::before{content:"";position:absolute;z-index:-1;width:560px;height:560px;right:-180px;top:-280px;border-radius:50%;pointer-events:none;background:radial-gradient(circle,rgba(227,155,79,.38),transparent 62%);animation:gst-drift 12s ease-in-out infinite alternate}

/* floating actions */
.gst-fab{isolation:isolate}
.gst-fab::before,.gst-fab::after{content:"";position:absolute;inset:0;border-radius:50%;background:#25d366;z-index:-1;animation:gst-ping 2.8s cubic-bezier(0,0,.2,1) infinite}
.gst-fab::after{animation-delay:1.4s}
.gst-tip{position:absolute;right:72px;top:50%;translate:8px -50%;white-space:nowrap;background:var(--gst-surface);color:var(--gst-text);border:1px solid var(--gst-border);font-size:13.5px;font-weight:600;padding:8px 12px;border-radius:10px;box-shadow:0 10px 24px var(--gst-shadow);opacity:0;pointer-events:none;transition:opacity .2s,translate .25s}
.gst-fab:hover .gst-tip{opacity:1;translate:0 -50%}
#gst-totop{opacity:0;visibility:hidden;translate:0 14px;transition:opacity .3s,translate .3s,visibility 0s linear .3s,color .2s,border-color .2s}
#gst-totop.is-shown{opacity:1;visibility:visible;translate:0 0;transition:opacity .3s,translate .3s,color .2s,border-color .2s}
.gst-mbar{animation:gst-bar-in .6s cubic-bezier(.2,.7,.2,1) .6s both}

/* TMT price popup */
.gst-priced{cursor:pointer}
.gst-dlg [hidden]{display:none!important}
html:has(.gst-dlg[open]){overflow:hidden}
@keyframes gst-dlg-in{from{opacity:0;translate:0 24px;scale:.97}to{opacity:1;translate:0 0;scale:1}}
@keyframes gst-dlg-out{to{opacity:0;translate:0 16px;scale:.98}}
@keyframes gst-fade{from{opacity:0}to{opacity:1}}
@keyframes gst-skel{to{background-position:-200% 0}}
.gst-dlg{width:min(640px,calc(100% - 32px));max-height:min(88vh,820px);padding:0;border:1px solid var(--gst-border);border-radius:24px;background:var(--gst-surface);color:var(--gst-text);box-shadow:0 40px 80px rgba(0,0,0,.35);overflow:hidden;font-family:Inter,sans-serif}
.gst-dlg[open]{display:flex;flex-direction:column;animation:gst-dlg-in .4s cubic-bezier(.2,.7,.2,1)}
.gst-dlg.is-closing{animation:gst-dlg-out .2s ease forwards}
.gst-dlg::backdrop{background:rgba(10,12,15,.55);backdrop-filter:blur(4px);animation:gst-fade .3s ease}
.gst-dlg-head{display:flex;align-items:center;gap:14px;padding:20px 22px;border-bottom:1px solid var(--gst-border)}
.gst-dlg-logo{display:flex;align-items:center;justify-content:center;width:76px;height:48px;flex-shrink:0;background:#fff;border:1px solid var(--gst-border);border-radius:12px;padding:6px 8px}
.gst-dlg-logo img{max-width:100%;max-height:100%;object-fit:contain}
.gst-dlg-eyebrow{display:block;font-size:11.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--gst-accent)}
.gst-dlg h3{margin:2px 0 0;font-family:'Plus Jakarta Sans',sans-serif;font-size:21px;font-weight:800;line-height:1.2;color:var(--gst-text)}
.gst-dlg-x{margin-left:auto;display:flex;align-items:center;justify-content:center;width:40px;height:40px;flex-shrink:0;border-radius:12px;border:1px solid var(--gst-border);background:var(--gst-surface);color:var(--gst-text);cursor:pointer}
.gst-dlg-x:hover{border-color:var(--gst-accent);color:var(--gst-accent)}
.gst-dlg-body{display:flex;flex-direction:column;gap:16px;padding:20px 22px;overflow-y:auto}
.gst-dlg-filters{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.gst-dlg-filters label{display:flex;flex-direction:column;gap:6px;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--gst-muted)}
.gst-dlg select{appearance:none;-webkit-appearance:none;width:100%;height:46px;padding:0 38px 0 14px;border-radius:12px;border:1.5px solid var(--gst-border);background:var(--gst-bg) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%23c4762c' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E") no-repeat right 14px center;color:var(--gst-text);font:600 15px Inter,sans-serif;letter-spacing:0;text-transform:none;cursor:pointer}
.gst-dlg select:focus-visible{outline:2px solid var(--gst-accent);outline-offset:2px}
.gst-dlg-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:13.5px;color:var(--gst-muted)}
.gst-dlg-meta b{color:var(--gst-text)}
.gst-pill{display:inline-flex;align-items:center;font-size:12px;font-weight:700;padding:4px 10px;border-radius:999px;background:var(--gst-accent-soft);color:var(--gst-accent)}
.gst-pill.warn{background:rgba(217,119,6,.14);color:#b45309}
.gst-ptable{width:100%;border-collapse:separate;border-spacing:0;border:1px solid var(--gst-border);border-radius:14px;overflow:hidden;font-size:15px}
.gst-ptable th{text-align:left;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--gst-muted);background:var(--gst-alt);padding:11px 14px}
.gst-ptable td{padding:12px 14px;border-top:1px solid var(--gst-border)}
.gst-ptable td:first-child{font-weight:700}
.gst-ptable td:last-child,.gst-ptable th:last-child{text-align:right}
.gst-ptable td:last-child{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-variant-numeric:tabular-nums}
.gst-ptable td small{font-family:Inter,sans-serif;font-weight:500;color:var(--gst-muted);font-size:12.5px}
.gst-ptable tbody tr{animation:gst-up .45s cubic-bezier(.2,.7,.2,1) both}
.gst-ptable tbody tr:hover td{background:var(--gst-accent-soft)}
.gst-ptable-cap{font-size:12.5px;font-weight:600;color:var(--gst-muted);margin-bottom:-6px}
.gst-ptable-wrap{overflow-x:auto;border-radius:14px}
.gst-grid th:not(:first-child),.gst-grid td:not(:first-child){text-align:right;font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
.gst-grid th:not(:first-child){font-family:Inter,sans-serif;font-weight:700}
.gst-dash{color:var(--gst-muted);font-weight:500}
.gst-pnote{margin:0;display:flex;gap:8px;font-size:13.5px;line-height:1.6;color:var(--gst-muted);background:var(--gst-accent-soft);border-radius:12px;padding:10px 14px}
.gst-grid td:first-child,.gst-grid th:first-child{white-space:nowrap;position:sticky;left:0;z-index:1;background:var(--gst-surface)}
.gst-grid th:first-child{background:var(--gst-alt)}
@media (max-width:576px){
.gst-ptable th,.gst-ptable td{padding:10px 8px;font-size:13.5px}
.gst-ptable th{font-size:10.5px;letter-spacing:.03em}
.gst-dlg-body{padding:16px 16px;gap:14px}
.gst-dlg-head{padding:16px}
.gst-dlg-foot{padding:12px 16px 16px;gap:10px}
.gst-dlg-note{font-size:11.5px}
.gst-dlg-wa{padding:11px 16px}
}
.gst-skel{height:44px;border-radius:10px;background:linear-gradient(90deg,var(--gst-alt) 25%,var(--gst-border) 50%,var(--gst-alt) 75%);background-size:200% 100%;animation:gst-skel 1.2s linear infinite}
.gst-empty{display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;padding:26px 12px;border:1.5px dashed var(--gst-border);border-radius:16px;color:var(--gst-muted);font-size:15px;line-height:1.6}
.gst-empty b{font-family:'Plus Jakarta Sans',sans-serif;font-size:17px;color:var(--gst-text)}
.gst-dlg-foot{display:flex;flex-direction:column;gap:14px;padding:16px 22px 20px;border-top:1px solid var(--gst-border);background:var(--gst-alt)}
.gst-dlg-note{margin:0;font-size:12.5px;line-height:1.6;color:var(--gst-muted)}
.gst-dlg-actions{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.gst-dlg-src{font-size:13.5px;font-weight:600;color:var(--gst-accent);text-decoration:none}
.gst-dlg-src:hover{text-decoration:underline}
.gst-dlg-wa{display:inline-flex;align-items:center;gap:8px;margin-left:auto;padding:12px 18px;border-radius:12px;background:#25d366;color:#fff;font-weight:700;font-size:14.5px;text-decoration:none}
.gst-dlg-wa:hover{background:#1eb457}
@media (max-width:576px){
.gst-dlg{width:100%;max-width:100%;max-height:92vh;margin:auto 0 0;border-radius:22px 22px 0 0;border-bottom:0}
.gst-dlg-filters{grid-template-columns:1fr}
.gst-dlg-wa{width:100%;justify-content:center}
}

@media (prefers-reduced-motion:reduce){
html{scroll-behavior:auto}
*,*::before,*::after{animation:none!important;transition-duration:.01ms!important}
.gst-js .gst-reveal{opacity:1}
.gst-draw path{stroke-dashoffset:0}
}
</style>"""

BODY_HTML = """<dialog id="gst-prices" class="gst-dlg" aria-labelledby="gst-p-title">
<div class="gst-dlg-head"><div class="gst-dlg-logo"><img id="gst-p-logo" alt=""></div>
<div><span class="gst-dlg-eyebrow">Company TMT rates</span><h3 id="gst-p-title">TMT prices</h3></div>
<button type="button" class="gst-dlg-x" data-close aria-label="Close prices"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button></div>
<div class="gst-dlg-body"><div class="gst-dlg-filters" id="gst-p-filters" hidden>
<label>State<select id="gst-p-state"></select></label><label>City<select id="gst-p-city"></select></label></div>
<div class="gst-dlg-meta" id="gst-p-meta"></div><div id="gst-p-out" aria-live="polite"></div></div>
<div class="gst-dlg-foot"><p class="gst-dlg-note">Indicative rates as published by the company for the month shown. The final price depends on quantity, size mix and delivery. Ask us for today's rate before ordering.</p>
<div class="gst-dlg-actions"><a id="gst-p-src" class="gst-dlg-src" target="_blank" rel="noopener" hidden>View on brand website ↗</a>
<a id="gst-p-wa" class="gst-dlg-wa" target="_blank" rel="noopener" href="#">__WA_SVG__Get a quote on WhatsApp</a></div></div>
</dialog>
<script>(function(){var d=document,r=d.documentElement;
/* theme toggle */
var b=d.getElementById('gst-theme-toggle');
if(b){var set=function(t){r.setAttribute('data-theme',t);try{localStorage.setItem('gst-theme',t)}catch(e){}b.setAttribute('aria-pressed',t==='dark')};
b.addEventListener('click',function(){set(r.getAttribute('data-theme')==='dark'?'light':'dark')});
b.setAttribute('aria-pressed',r.getAttribute('data-theme')==='dark')}
/* scroll progress, navbar shadow, back-to-top */
var pb=d.createElement('div');pb.id='gst-progress';d.body.appendChild(pb);
var nav=d.querySelector('.gst-nav'),up=d.getElementById('gst-totop'),tick=false;
function onScroll(){var y=window.scrollY,h=r.scrollHeight-window.innerHeight;pb.style.transform='scaleX('+(h>0?Math.min(y/h,1):0)+')';
if(nav)nav.classList.toggle('is-scrolled',y>8);if(up)up.classList.toggle('is-shown',y>700);tick=false}
window.addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
/* scroll reveal with sibling stagger */
var els=[].slice.call(d.querySelectorAll('.gst-reveal'));
els.forEach(function(el){var sibs=[].filter.call(el.parentNode.children,function(c){return c.classList.contains('gst-reveal')});
el.style.setProperty('--rd',(Math.min(sibs.indexOf(el),6)*0.09)+'s')});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('is-in');io.unobserve(e.target)}})},{threshold:0.12,rootMargin:'0px 0px -40px 0px'});
els.forEach(function(el){io.observe(el)});
/* active nav link */
var links=[].slice.call(d.querySelectorAll('.gst-navlink')),map={};
links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
var spy=new IntersectionObserver(function(es){es.forEach(function(e){var a=map[e.target.id];if(!a)return;
if(e.isIntersecting){links.forEach(function(l){l.classList.remove('is-active')});a.classList.add('is-active')}else a.classList.remove('is-active')})},{rootMargin:'-45% 0px -50% 0px'});
Object.keys(map).forEach(function(id){var s=d.getElementById(id);if(s)spy.observe(s)})}
else els.forEach(function(el){el.classList.add('is-in')});
/* mobile menu */
var mb=d.getElementById('gst-menu-btn'),mm=d.getElementById('gst-menu');
if(mb&&mm){var setM=function(o){mm.classList.toggle('is-open',o);mb.setAttribute('aria-expanded',o?'true':'false');mb.setAttribute('aria-label',o?'Close menu':'Open menu')};
mb.addEventListener('click',function(e){e.stopPropagation();setM(mb.getAttribute('aria-expanded')!=='true')});
mm.addEventListener('click',function(e){if(e.target.closest('a'))setM(false)});
d.addEventListener('click',function(e){if(!mm.contains(e.target))setM(false)});
d.addEventListener('keydown',function(e){if(e.key==='Escape')setM(false)});
window.addEventListener('resize',function(){if(window.innerWidth>1023)setM(false)})}
/* TMT price popup */
var dlg=d.getElementById('gst-prices');
if(dlg&&dlg.showModal){
var $=function(id){return d.getElementById(id)},stSel=$('gst-p-state'),ctSel=$('gst-p-city'),out=$('gst-p-out'),meta=$('gst-p-meta'),src=$('gst-p-src'),wa=$('gst-p-wa'),filters=$('gst-p-filters');
var cache={},rows=[],brand='',pick={state:'Rajasthan',city:'Jaipur'},opener=null;
var esc=function(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var uniq=function(a){return a.filter(function(v,i){return v&&a.indexOf(v)===i}).sort()};
var inr=new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0});
var monthName=function(iso){return new Date(iso+'T00:00:00').toLocaleDateString('en-IN',{month:'long',year:'numeric'})};
var dayName=function(dt){return new Date(String(dt).slice(0,10)+'T00:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})};
var sizeNum=function(s){return parseFloat(s)||0};
var tmt=function(b){return /TMT$/i.test(b)?b:b+' TMT'};
function load(b){if(cache[b])return cache[b];
var f=['brand','state','city','month','size','grade','price','unit','tax','note','source_url','modified'];
var url='/api/resource/TMT%20Price?fields='+encodeURIComponent(JSON.stringify(f))+'&filters='+encodeURIComponent(JSON.stringify([['brand','=',b]]))+'&order_by='+encodeURIComponent('month desc')+'&limit_page_length=0';
return cache[b]=fetch(url,{headers:{Accept:'application/json'},credentials:'same-origin'}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).then(function(j){return j.data||[]}).catch(function(e){delete cache[b];throw e})}
function waLink(city){var m='Hello Ganpati Steel Traders, I need a quote for '+tmt(brand)+' bars'+(city?' in '+city:'')+'.';wa.href='https://wa.me/91__WA_PHONE__?text='+encodeURIComponent(m)}
function fill(sel,opts,want){sel.innerHTML=opts.map(function(o){return '<option>'+esc(o)+'</option>'}).join('');sel.value=opts.indexOf(want)>-1?want:opts[0]}
function empty(title,text){filters.hidden=true;meta.innerHTML='';src.hidden=true;out.innerHTML='<div class="gst-empty"><b>'+title+'</b>'+text+'</div>';waLink('')}
function render(){
var st=stSel.value,ct=ctSel.value;pick={state:st,city:ct};
var here=rows.filter(function(x){return x.state===st&&x.city===ct});
var latest=here.reduce(function(m,x){return x.month>m?x.month:m},'');
var list=here.filter(function(x){return x.month===latest}).sort(function(a,b){return sizeNum(a.size)-sizeNum(b.size)||String(a.grade).localeCompare(String(b.grade))});
waLink(ct);
if(!list.length){meta.innerHTML='';src.hidden=true;out.innerHTML='<div class="gst-empty"><b>No rate published for '+esc(ct)+'</b>Call or WhatsApp us and we will tell you today\\'s price.</div>';return}
var now=new Date(),cur=now.getFullYear()+'-'+String(now.getMonth()+1).padStart(2,'0');
var upd=list.reduce(function(m,x){return x.modified>m?x.modified:m},'');
var taxes=uniq(list.map(function(x){return x.tax})),units=uniq(list.map(function(x){return x.unit||'per tonne'}));
meta.innerHTML='<span>Effective from <b>'+esc(dayName(latest))+'</b></span>'+(latest.slice(0,7)<cur?'<span class="gst-pill warn">Latest published</span>':'<span class="gst-pill">This month</span>')
+(taxes.length===1?'<span class="gst-pill">'+esc(taxes[0])+'</span>':'')+'<span>· Checked '+esc(dayName(upd))+'</span>';
var grades=uniq(list.map(function(x){return x.grade}));
grades.sort(function(a,b){return (parseFloat(a.replace(/[^\\d.]/g,''))||0)-(parseFloat(b.replace(/[^\\d.]/g,''))||0)||a.length-b.length});
if(units.length===1&&grades.length>1){
var sizes=uniq(list.map(function(x){return x.size})).sort(function(a,b){return sizeNum(a)-sizeNum(b)});
var cell=function(sz,g){var h=list.filter(function(x){return x.size===sz&&x.grade===g})[0];return h?inr.format(h.price):'<span class="gst-dash">–</span>'};
out.innerHTML='<div class="gst-ptable-cap">Price in ₹ '+esc(units[0])+'</div><div class="gst-ptable-wrap"><table class="gst-ptable gst-grid"><thead><tr><th>Size</th>'+grades.map(function(g){return '<th>'+esc(g)+'</th>'}).join('')+'</tr></thead><tbody>'
+sizes.map(function(sz,i){return '<tr style="animation-delay:'+(i*0.04)+'s"><td>'+esc(sz)+'</td>'+grades.map(function(g){return '<td>'+cell(sz,g)+'</td>'}).join('')+'</tr>'}).join('')+'</tbody></table></div>';
}else{
var showGrade=list.some(function(x){return x.grade});
out.innerHTML='<table class="gst-ptable"><thead><tr><th>Size</th>'+(showGrade?'<th>Grade</th>':'')+'<th>Price</th></tr></thead><tbody>'
+list.map(function(x,i){return '<tr style="animation-delay:'+(i*0.04)+'s"><td>'+esc(x.size)+'</td>'+(showGrade?'<td>'+esc(x.grade||'–')+'</td>':'')
+'<td>'+inr.format(x.price)+' <small>'+esc(x.unit||'per tonne')+(taxes.length>1&&x.tax?', '+esc(x.tax):'')+'</small></td></tr>'}).join('')+'</tbody></table>';}
var s=list.map(function(x){return x.source_url}).filter(Boolean)[0];
src.hidden=!s;if(s)src.href=s}
function cities(){fill(ctSel,uniq(rows.filter(function(x){return x.state===stSel.value}).map(function(x){return x.city})),pick.city)}
stSel.addEventListener('change',function(){cities();render()});ctSel.addEventListener('change',render);
function open(b,logo,from){brand=b;opener=from;$('gst-p-title').textContent=tmt(b)+' prices';var im=$('gst-p-logo');im.src=logo;im.alt=b+' logo';
filters.hidden=true;meta.innerHTML='';src.hidden=true;waLink('');out.innerHTML='<div class="gst-skel"></div><div class="gst-skel" style="margin-top:8px"></div><div class="gst-skel" style="margin-top:8px"></div>';
dlg.classList.remove('is-closing');if(!dlg.open)dlg.showModal();
load(b).then(function(data){if(brand!==b)return;rows=data;
if(!rows.length)return empty('Prices not added yet','This month\\'s '+esc(b)+' rates will appear here soon. Call or WhatsApp us for today\\'s price.');
filters.hidden=false;var states=uniq(rows.map(function(x){return x.state}));fill(stSel,states,pick.state);cities();render()})
.catch(function(){if(brand===b)empty('Could not load prices','Please check your connection and try again, or WhatsApp us for today\\'s rate.')})}
function close(){if(!dlg.open||dlg.classList.contains('is-closing'))return;dlg.classList.add('is-closing');
var done=function(){dlg.classList.remove('is-closing');dlg.close();if(opener)opener.focus()};
if(matchMedia('(prefers-reduced-motion: reduce)').matches)done();else setTimeout(done,190)}
d.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('.gst-priced');if(!t)return;var bt=t.querySelector('[data-brand]');if(bt)open(bt.getAttribute('data-brand'),bt.getAttribute('data-logo'),bt)});
dlg.addEventListener('cancel',function(e){e.preventDefault();close()});
dlg.addEventListener('click',function(e){if(e.target===dlg||e.target.closest('[data-close]'))close()});
}
/* card spotlight follows the pointer */
d.addEventListener('pointermove',function(e){var c=e.target.closest&&e.target.closest('.gst-spot');if(!c)return;var q=c.getBoundingClientRect();
c.style.setProperty('--mx',(e.clientX-q.left)+'px');c.style.setProperty('--my',(e.clientY-q.top)+'px')},{passive:true});
})();</script>"""


# ---------------------------------------------------------------- persist


def upload_assets():
	public = frappe.get_site_path("public", "files")
	for src, name in [("tmt-bars.svg", "gst-tmt-bars.svg"), ("logo-mark.svg", "gst-logo-mark.svg")]:
		shutil.copy(os.path.join(ASSET_DIR, src), os.path.join(public, name))
		if not frappe.db.exists("File", {"file_url": f"/files/{name}"}):
			frappe.get_doc({"doctype": "File", "file_name": name, "file_url": f"/files/{name}", "is_private": 0}).insert(ignore_permissions=True)
	# brand logos -> /files/gst-brands/
	brands_dst = os.path.join(public, "gst-brands")
	os.makedirs(brands_dst, exist_ok=True)
	for f in os.listdir(os.path.join(ASSET_DIR, "brands")):
		shutil.copy(os.path.join(ASSET_DIR, "brands", f), os.path.join(brands_dst, f))


def upsert_tokens():
	"""Create/update tokens (looked up by label; Builder names them with a UUID).
	Returns {"gst-bg": "<uuid>", ...}."""
	mapping = {}
	for key, (label, light, dark) in TOKENS.items():
		token_name = f"GST {label}"
		values = {"token_name": token_name, "type": "Color", "value": light, "dark_value": dark, "group": "Ganpati"}
		existing = frappe.db.get_value("Builder Token", {"token_name": token_name})
		if existing:
			doc = frappe.get_doc("Builder Token", existing)
			doc.update(values)
			doc.save(ignore_permissions=True)
		else:
			doc = frappe.new_doc("Builder Token")
			doc.update(values)
			doc.insert(ignore_permissions=True)
		mapping[key] = doc.name
	from builder.builder.doctype.builder_token.builder_token import clear_builder_token_cache

	clear_builder_token_cache()
	return mapping


def bind_tokens(text, mapping):
	return re.sub(r"--(gst-[a-z-]+)", lambda m: "--" + mapping.get(m.group(1), m.group(1)), text)


PRICE_DOCTYPE = "TMT Price"


def ensure_price_doctype():
	"""Custom DocType holding company TMT rates (one row per brand / city / size / grade / effective date).
	Filled automatically by gst_prices.py; staff can also edit it at /app/tmt-price or upload Excel via
	Data Import. Guests may only read it (the price popup). Re-running keeps the definition in sync."""
	f = lambda fieldname, label, fieldtype, **kw: {"fieldname": fieldname, "label": label, "fieldtype": fieldtype, **kw}
	fields = [
		f("brand", "Brand", "Select", options="\n".join(TMT_BRANDS), reqd=1, in_list_view=1, in_standard_filter=1),
		f("month", "Effective from", "Date", reqd=1, in_list_view=1, in_standard_filter=1, description="Date the brand's rate takes effect. The website shows the newest date for each city."),
		f("source_url", "Source (brand web page)", "Data", options="URL", length=1000),
		f("col_loc", None, "Column Break"),
		f("state", "State", "Data", reqd=1, in_list_view=1, in_standard_filter=1),
		f("city", "City", "Data", reqd=1, in_list_view=1, in_standard_filter=1),
		f("sec_rate", "Rate", "Section Break"),
		f("size", "Bar size", "Select", options="6 mm\n8 mm\n10 mm\n12 mm\n16 mm\n20 mm\n25 mm\n28 mm\n32 mm\n36 mm\n40 mm", reqd=1, in_list_view=1),
		f("grade", "Grade", "Select", options="\nFe 500\nFe 500D\nFe 550\nFe 550D\nFe 550D-CRS\nFe 600", in_list_view=1),
		f("col_price", None, "Column Break"),
		f("price", "Price (₹)", "Currency", reqd=1, in_list_view=1, non_negative=1),
		f("unit", "Unit", "Select", options="per tonne\nper kg\nper piece (12 m)\nper bundle", default="per tonne"),
		f("tax", "Tax", "Select", options="\nIncl. GST\nExcl. GST"),
		f("note", "Note shown to visitors", "Small Text"),
	]
	full = {"read": 1, "write": 1, "create": 1, "delete": 1, "import": 1, "export": 1, "report": 1, "print": 1, "email": 1, "share": 1}
	if frappe.db.exists("DocType", PRICE_DOCTYPE):
		doc = frappe.get_doc("DocType", PRICE_DOCTYPE)
		existing = {d.fieldname: d for d in doc.fields}
		for i, spec in enumerate(fields, 1):
			d = existing.get(spec["fieldname"]) or doc.append("fields", {})
			d.update({**spec, "idx": i})
		doc.fields.sort(key=lambda d: d.idx)
		doc.save(ignore_permissions=True)
		return
	frappe.get_doc(
		{
			"doctype": "DocType",
			"name": PRICE_DOCTYPE,
			"module": "Website",
			"custom": 1,
			"autoname": "hash",
			"allow_import": 1,
			"track_changes": 1,
			"sort_field": "month",
			"sort_order": "DESC",
			"title_field": "brand",
			"search_fields": "brand,state,city,size",
			"description": "Company TMT rates shown on the website when a visitor taps a brand.",
			"fields": fields,
			"permissions": [
				{"role": "System Manager", **full},
				{"role": "Website Manager", **full},
				{"role": "Guest", "read": 1},
			],
		}
	).insert(ignore_permissions=True)


def run():
	upload_assets()
	ensure_price_doctype()
	mapping = upsert_tokens()
	blocks = bind_tokens(frappe.as_json(build_blocks(), indent=None), mapping)
	name = frappe.db.get_value("Builder Page", {"route": ROUTE})
	doc = frappe.get_doc("Builder Page", name) if name else frappe.new_doc("Builder Page")
	doc.update(
		{
			"page_title": TITLE,
			"route": ROUTE,
			"blocks": blocks,
			"draft_blocks": None,
			"meta_description": "Ganpati Steel Traders, Mansarovar Jaipur: authorised dealer of Jindal Panther, Tata Tiscon, JSW, Rathi "
			"TMT bars and JK Super, UltraTech, Ambuja cement. Call 8385021308.",
			"favicon": "/files/gst-logo-mark.svg",
			"head_html": bind_tokens(HEAD_HTML, mapping),
			"body_html": BODY_HTML.replace("__WA_PHONE__", PHONE_1[1]).replace("__WA_SVG__", WA_SVG),
		}
	)
	doc.save(ignore_permissions=True) if name else doc.insert(ignore_permissions=True)
	doc.reload()
	if not doc.published:
		doc.publish()
	frappe.db.set_single_value("Website Settings", "home_page", ROUTE)
	frappe.db.commit()
	frappe.clear_cache()
	print("OK", doc.name, doc.route, "published:", doc.published, "tokens:", len(TOKENS))

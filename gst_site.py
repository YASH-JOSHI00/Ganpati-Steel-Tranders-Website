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


def el(tag, base=None, children=None, html=None, mobile=None, tablet=None, attrs=None, name=None, custom=None):
	b = {"blockId": bid(), "element": tag, "baseStyles": base or {}}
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


def section(name, children, bg=BG, anchor=None, extra=None):
	s = {"display": "flex", "flexDirection": "column", "alignItems": "center", "width": "100%", "backgroundColor": bg, **pad(96, 24)}
	s.update(extra or {})
	return el("section", s, children, mobile=pad(60, 18), name=name, custom={"id": anchor} if anchor else None)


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
	return el("a", base, html=f"{icon_html}{text}", attrs=attrs, mobile={"width": "100%"})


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
					el("nav", flex("row", 30, alignItems="center"), [el("a", link, html=t, attrs={"href": h}) for t, h in links], tablet={"display": "none"}),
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
								html=icon(I_PHONE, 16) + "Call now",
								attrs={"href": f"tel:+91{PHONE_1[1]}"},
							),
						],
					),
				],
			)
		],
		mobile=pad(12, 16),
		name="Navbar",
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
		[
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
					'<span style="background:linear-gradient(90deg,#c4762c 0%,#e9a54f 55%,#f3c77a 100%);'
					'-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;'
					'display:inline-block;padding-bottom:6px;position:relative">Honest rates.'
					'<svg viewBox="0 0 300 14" preserveAspectRatio="none" aria-hidden="true" '
					'style="position:absolute;left:0;bottom:-6px;width:100%;height:14px">'
					'<path d="M3 10 C 80 2, 200 2, 297 8" stroke="#e39b4f" stroke-width="5" fill="none" stroke-linecap="round"/></svg>'
					'</span>'
				),
				tablet={"fontSize": "48px"},
				mobile={"fontSize": "36px"},
			),
			para(
				"Ganpati Steel Traders supplies Jindal Panther, Tata Tiscon, JSW, Rathi and Bandhan TMX steel along with "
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
					)
				],
				mobile={"minHeight": "280px"},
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
			),
		],
		mobile={"flexDirection": "column"},
	)
	return el(
		"section",
		{
			"display": "flex",
			"justifyContent": "center",
			"width": "100%",
			"backgroundColor": BG,
			"backgroundImage": "radial-gradient(circle at 0% 0%, var(--gst-accent-soft), transparent 40%)",
			"paddingTop": "72px",
			"paddingBottom": "110px",
			"paddingLeft": "24px",
			"paddingRight": "24px",
		},
		[
			el(
				"div",
				{"display": "flex", "alignItems": "center", "gap": "64px", "width": "100%", "maxWidth": "1200px"},
				[left, visual],
				tablet={"flexDirection": "column", "alignItems": "stretch", "gap": "48px"},
			)
		],
		mobile={"paddingTop": "40px", "paddingBottom": "56px", "paddingLeft": "18px", "paddingRight": "18px"},
		name="Hero",
	)


def brand_strip():
	names = ["Jindal Panther", "Tata Tiscon", "JSW Neosteel", "Rathi", "Bandhan TMX", "JK Super", "UltraTech", "Ambuja"]
	return el(
		"div",
		{"display": "flex", "justifyContent": "center", "width": "100%", "backgroundColor": SURFACE, "borderTop": f"1px solid {BORDER}", "borderBottom": f"1px solid {BORDER}", **pad(26, 24)},
		[
			el(
				"div",
				{"display": "flex", "alignItems": "center", "justifyContent": "space-between", "flexWrap": "wrap", "gap": "18px 34px", "width": "100%", "maxWidth": "1200px"},
				[el("span", {"fontSize": "13px", "fontWeight": "600", "color": MUTED, "textTransform": "uppercase", "letterSpacing": "0.1em"}, html="We deal in")]
				+ [
					el("span", {"fontFamily": HEAD_FONT, "fontSize": "18px", "fontWeight": "700", "color": TEXT, "opacity": "0.75"}, html=n)
					for n in names
				],
				tablet={"justifyContent": "center"},
			)
		],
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
			btn("Request a quote", WA_LINK, "primary", True, icon(I_ARROW, 18)),
		],
		tablet={"flexDirection": "column", "alignItems": "flex-start"},
		mobile=pad(24, 22),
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
	"Jindal TMT": ("jindal-steel.svg", "#ffffff"),
	"Tata Tiscon": ("tata-tiscon.png", "#ffffff"),
	"JSW Neosteel": ("jsw.svg", "#ffffff"),
	"Rathi": ("rathi.png", "#ffffff"),
	"Bandhan TMX": ("bandhan-tmx.png", "#ffffff"),
	"JK Super": ("jk-cement.png", "#ffffff"),
	"UltraTech": ("ultratech.png", "#ffffff"),
	"Ambuja": ("ambuja.png", "#ffffff"),
}


def brand_tile(name, sub):
	file, panel_bg = BRAND_LOGOS[name]
	return el(
		"div",
		card_style({"display": "flex", "flexDirection": "column", "overflow": "hidden", "hover:borderColor": ACCENT}),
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
		],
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
			grid(tiles, cols, 16, 2, 1),
		],
	)


def brands():
	return section(
		"Brands",
		[
			wrap(
				[
					heading("Authorised dealer", "Brands we deal in", "Only genuine material, sourced through authorised channels."),
					brand_group(
						"TMT Bars",
						I_REBAR,
						[
							brand_tile("Jindal Panther", "TMT rebars"),
							brand_tile("Jindal TMT", "TMT rebars"),
							brand_tile("Tata Tiscon", "Joy of building"),
							brand_tile("JSW Neosteel", "TMT rebars"),
							brand_tile("Rathi", "Shaktiman TMT"),
							brand_tile("Bandhan TMX", "TMX bars"),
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
			flex("column", 14),
			[icon_box(p), el("h3", {"fontFamily": HEAD_FONT, "fontSize": "19px", "fontWeight": "700", "color": TEXT, "margin": "0px"}, html=t), para(b, MUTED, 15.5)],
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
								flex("column", 20, flex="0.8 1 0%", minWidth="0px"),
								[
									heading("Why choose us", "Why builders in Jaipur buy from Ganpati Steel", align="left"),
									para("We keep it simple: genuine brands, honest rates and material ready when your site needs it."),
									el("div", {"alignSelf": "flex-start"}, [btn("Talk to us", f"tel:+91{PHONE_1[1]}", "outline", icon_html=icon(I_PHONE, 18))]),
								],
							),
							el("div", {"flex": "1.2 1 0%", "minWidth": "0px"}, [grid(tiles, 2, 36, 2)]),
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
	)


def info_row(paths, label, value_html):
	return el(
		"div",
		flex("row", 14, alignItems="flex-start"),
		[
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
				"transition": "border-color .2s ease",
				"hover:borderColor": ACCENT,
			},
			[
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
					html=action_text + icon(I_ARROW, 16),
					attrs=attrs,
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
			link_col("TMT bars", [(n, "#brands") for n in ["Jindal Panther", "Jindal TMT", "Tata Tiscon", "JSW Neosteel", "Rathi Shaktiman", "Bandhan TMX"]]),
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
		mobile={"marginTop": "60px", "paddingTop": "48px", "paddingLeft": "18px", "paddingRight": "18px"},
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
		html=WA_SVG.replace('width="20" height="20"', 'width="28" height="28"'),
		attrs={"href": WA_LINK, "target": "_blank", "rel": "noopener", "aria-label": "Chat on WhatsApp"},
		name="WhatsApp Button",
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
		"children": [navbar(), hero(), brand_strip(), products(), brands(), how_to_order(), why_us(), cta_band(), contact(), footer(), whatsapp_fab()],
	}
	return [root]


# Runs in <head> before paint: pick saved theme, else the system one (no flash).
HEAD_HTML = """<script>(function(){try{var t=localStorage.getItem('gst-theme');if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}document.documentElement.setAttribute('data-theme',t)}catch(e){}})();</script>
<style>
html{scroll-behavior:smooth;scroll-padding-top:80px}
html,body{background:var(--gst-bg)!important;color:var(--gst-text)}
body,body *{transition:background-color .25s ease,border-color .25s ease,color .2s ease}
.gst-ico-sun{display:none}
:root[data-theme="dark"] .gst-ico-sun{display:block}
:root[data-theme="dark"] .gst-ico-moon{display:none}
#gst-theme-toggle svg{pointer-events:none}
</style>"""

BODY_HTML = """<script>(function(){var b=document.getElementById('gst-theme-toggle');if(!b)return;var r=document.documentElement;
function set(t){r.setAttribute('data-theme',t);try{localStorage.setItem('gst-theme',t)}catch(e){}b.setAttribute('aria-pressed',t==='dark')}
b.addEventListener('click',function(){set(r.getAttribute('data-theme')==='dark'?'light':'dark')});
b.setAttribute('aria-pressed',r.getAttribute('data-theme')==='dark');})();</script>"""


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


def run():
	upload_assets()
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
			"meta_description": "Ganpati Steel Traders, Mansarovar Jaipur: authorised dealer of Jindal Panther, Tata Tiscon, JSW, Rathi, "
			"Bandhan TMX TMT bars and JK Super, UltraTech, Ambuja cement. Call 8385021308.",
			"favicon": "/files/gst-logo-mark.svg",
			"head_html": bind_tokens(HEAD_HTML, mapping),
			"body_html": BODY_HTML,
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

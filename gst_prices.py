"""Automatic TMT price updates for the Ganpati Steel Traders website.

Reads each brand's published consumer-price page (always Rajasthan / Jaipur) and saves the
rates into the "TMT Price" table that the website's brand price popup reads from.

Install / run once by hand:
    cp ganpati_site/gst_prices.py apps/builder/builder/
    bench --site build_web execute builder.gst_prices.setup      # creates the daily job
    bench --site build_web execute builder.gst_prices.sync_all   # fetch now

The daily job runs at 07:00 (site time zone). Each run:
  * fetches the page and checks it really is the Rajasthan / Jaipur price list,
  * inserts the rates for the page's "with effect from" date, or updates them if the brand
    corrected a price on the same date,
  * keeps older dates as history (the popup always shows the newest date),
  * on any failure leaves the existing prices untouched and writes an Error Log entry.
"""
import io
import itertools
import json
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from datetime import datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin

import numpy as np
from PIL import Image

import frappe
import requests
from bs4 import BeautifulSoup

PRICE_DOCTYPE = "TMT Price"
STATE = "Rajasthan"
CITY = "Jaipur"
JOB_METHOD = "builder.gst_prices.sync_all"
JOB_CRON = "0 7 * * *"  # every day at 07:00
USER_AGENT = "Mozilla/5.0 (compatible; GanpatiSteelPriceBot/1.0)"

# Jindal TMT publishes its price list as an image. It is read with a small built-in digit
# reader (numpy + Pillow, no OCR software): glyph shapes learned from Jindal's own price list,
# stored in gst_glyphs.py. See read_price_image().
JINDAL_TMT_URL = "https://jindaltmt550.com/price-list.php"

# Tata Tiscon prices appear on Tata Steel Aashiyana's shop only after a delivery pincode is entered,
# so the page is opened in headless Chrome and the Jaipur pincode is typed in, as a visitor would.
TATA_TISCON_URL = "https://aashiyana.tatasteel.com/in/en/brands/tiscon-rebars/product-details.html/tsc-550sd"
JAIPUR_PINCODE = "302020"
CHROME = "/usr/bin/google-chrome"
MAX_PRICE_JUMP = 0.30  # refuse image readings that move any price more than 30% from the last saved one

# JSW Neosteel's "Know current prices" page fills its table from two small JSON endpoints
# (state -> districts, state + district -> prices). The state and district ids are looked up
# by name each run, so a renumbering on JSW's side does not break the job.
JSW_NEOSTEEL_URL = "https://www.jswneosteel.in/solutions/know-current-prices"
JSW_DISTRICTS_API = "https://www.jswneosteel.in/get-districts-inner-kcp.php"
JSW_PRICES_API = "https://www.jswneosteel.in/get-know-price.php"

SOURCES = [
	{
		"brand": "Jindal Panther",
		"parser": "parse_jindal_panther",
		"url": (
			"https://www.jindalpanther.com/recommended-consumer-price?category=1"
			"&product%5B%5D=Jindal+Panther+TMT+Fe+550D"
			"&product%5B%5D=Jindal+Panther+TMT+Fe+550D-CRS"
			"&product%5B%5D=Jindal+Panther+TMT+Fe+600"
			f"&state={STATE}&district={CITY}"
		),
	},
	{
		# One price-list image for all states (the site has no Rajasthan list), read with OCR and
		# saved under Rajasthan / Jaipur with a note saying so.
		"brand": "Jindal TMT",
		"parser": "parse_jindal_tmt",
		"url": JINDAL_TMT_URL,
		"max_jump": MAX_PRICE_JUMP,
	},
	{
		"brand": "Tata Tiscon",
		"fetch": "fetch_tata_tiscon",
		"url": TATA_TISCON_URL,
		"max_jump": MAX_PRICE_JUMP,
	},
	{
		"brand": "JSW Neosteel",
		"fetch": "fetch_jsw_neosteel",
		"url": JSW_NEOSTEEL_URL,
	},
]

class PriceParseError(Exception):
	pass


def _text(node):
	return re.sub(r"\s+", " ", node.get_text(" ", strip=True)).strip() if node else ""


def _grade(label):
	"""'550D' -> 'Fe 550D', '550D-CRS' -> 'Fe 550D-CRS', 'Fe 600' -> 'Fe 600'."""
	label = label.strip().upper().replace("FE", "").strip()
	return f"Fe {label}"


def parse_jindal_panther(html):
	soup = BeautifulSoup(html, "html.parser")

	heading = _text(soup.select_one(".price-heading"))
	if CITY.lower() not in heading.lower() or STATE.lower() not in heading.lower():
		raise PriceParseError(f"Page is not the {CITY} ({STATE}) price list: heading was {heading!r}")

	table = soup.select_one("table.price-list-table")
	if not table:
		raise PriceParseError("Price table not found")

	header_rows = table.select("thead tr")
	title = _text(header_rows[0]).lower() if header_rows else ""
	if "per piece" in title:
		unit = "per piece (12 m)"
	elif "tonne" in title or "ton" in title or "mt" in title.split():
		unit = "per tonne"
	elif "kg" in title:
		unit = "per kg"
	else:
		raise PriceParseError(f"Unknown price unit in table title {title!r}")

	grades = [_grade(_text(th)) for th in header_rows[-1].find_all("th")[1:]]
	if not grades:
		raise PriceParseError("No grade columns found")

	rows = []
	for tr in table.select("tbody tr"):
		cells = tr.find_all("td")
		if len(cells) < 2:
			continue
		size_cell = cells[0]
		override = size_cell.find("span")  # e.g. "6 mm (500D)": that row is a different grade
		override_grade = _grade(_text(override).strip("()")) if override else None
		if override:
			override.extract()
		m = re.search(r"(\d+)\s*mm", _text(size_cell), re.I)
		if not m:
			continue
		size = f"{int(m.group(1))} mm"
		for i, cell in enumerate(cells[1:]):
			raw = _text(cell).replace(",", "").replace("₹", "")
			if not re.fullmatch(r"\d+(\.\d+)?", raw):
				continue  # "-" means not sold in this grade
			grade = override_grade or grades[i]
			rows.append({"size": size, "grade": grade, "price": float(raw)})

	if len(rows) < 5:
		raise PriceParseError(f"Only {len(rows)} prices found; page layout may have changed")

	page_text = _text(soup)
	m = re.search(r"with effect from\s+(\d{1,2}-[A-Za-z]{3}-\d{4})", page_text, re.I)
	if not m:
		raise PriceParseError("'with effect from' date not found")
	effective = datetime.strptime(m.group(1), "%d-%b-%Y").date()

	tax = "Incl. GST" if re.search(r"inclusive of all taxes", page_text, re.I) else ""
	notes = []
	if unit.startswith("per piece"):
		notes.append("Each piece is a 12 m bar.")
	if tax:
		notes.append("Prices include all taxes.")
	if re.search(r"freight|delivery charges", page_text, re.I):
		notes.append("Ex-dealer counter price; delivery charges extra.")

	return {"effective": effective, "unit": unit, "tax": tax, "note": " ".join(notes), "rows": rows}


# ---------------------------------------------------------------- built-in price-image reader
GLYPH_W, GLYPH_H = 20, 30
DARK = 150  # grey level below which a pixel counts as ink


def _bands(mask_1d, gap):
	"""Runs of True in a 1-D mask; runs separated by at most `gap` False positions are merged."""
	idx = np.where(mask_1d)[0]
	if not len(idx):
		return []
	out, start, prev = [], idx[0], idx[0]
	for i in idx[1:]:
		if i > prev + 1 + gap:
			out.append((int(start), int(prev)))
			start = i
		prev = i
	out.append((int(start), int(prev)))
	return out


def _table_layout(rgb):
	"""Find the size / price columns and the text rows of the price table.
	The price header is the tall orange box; the size header is the navy box to its left."""
	r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
	h, w = r.shape
	orange = (r > 220) & (g > 140) & (g < 190) & (b < 80)
	tall = [(y0, y1) for y0, y1 in _bands(orange.sum(1) > w * 0.3, 0) if 60 < y1 - y0 < 260]
	if not tall:
		raise PriceParseError("Price table header not found in the image")
	hy0, hy1 = tall[0]
	ym = (hy0 + hy1) // 2
	px = np.where(orange[ym])[0]
	price_x0, price_x1 = int(px.min()), int(px.max())
	navy = (b > 60) & (r < 70) & (g < 90) & (b > r + 30)
	nx = np.where(navy[ym, :price_x0])[0]
	if not len(nx):
		raise PriceParseError("Size column header not found in the image")
	size_x0, size_x1 = int(nx.min()), price_x0 - 1

	dark = rgb.mean(2) < DARK
	rows = []
	for y0, y1 in _bands(dark[hy1 + 5 :, size_x0:size_x1].any(1), 3):
		y0, y1 = y0 + hy1 + 5, y1 + hy1 + 5
		if dark[y0 : y1 + 1, size_x0:price_x1].sum(1).max() > (price_x1 - size_x0) * 0.5:
			break  # decorative band under the table
		if y1 - y0 >= 15:
			rows.append((y0, y1))
	return dark, rows, (size_x0, size_x1), (price_x0, price_x1)


def _glyphs(dark, y0, y1, x0, x1):
	"""Normalised ink images of the characters on one text row, left to right, plus their sizes."""
	sub = dark[max(0, y0 - 4) : y1 + 5, x0:x1]
	out = []
	for s, e in _bands(sub.any(0), 0):
		g = sub[:, s : e + 1]
		rows = np.where(g.any(1))[0]
		g = g[rows.min() : rows.max() + 1]
		img = Image.fromarray((g * 255).astype("uint8")).resize((GLYPH_W, GLYPH_H), Image.BILINEAR)
		out.append({"img": np.asarray(img, dtype=float) / 255.0, "w": g.shape[1], "h": g.shape[0]})
	return out


def _classify(glyph, templates):
	"""Best matching character, or None when no template is a clear match."""
	scores = []
	for ch, (tmpl, aspect) in templates.items():
		diff = np.abs(glyph["img"] - tmpl).mean() + abs(glyph["w"] / glyph["h"] - aspect) * 0.5
		scores.append((diff, ch))
	scores.sort()
	(best, ch), (second, _) = scores[0], scores[1]
	if best > 0.16 or best > second * 0.8:
		return None
	return ch


def _read_text(glyphs, templates):
	chars = [_classify(g, templates) for g in glyphs]
	if None in chars:
		raise PriceParseError("Could not recognise every character in the price image (new font or layout?)")
	return "".join(chars)


def read_price_image(image_bytes, templates):
	"""Return [(size_mm, price_or_None)] read from a Jindal-style price-list image."""
	rgb = np.asarray(Image.open(io.BytesIO(image_bytes)).convert("RGB")).astype(int)
	dark, rows, (sx0, sx1), (px0, px1) = _table_layout(rgb)
	result = []
	for y0, y1 in rows:
		size_g = _glyphs(dark, y0, y1, sx0, sx1)
		price_g = _glyphs(dark, y0, y1, px0, px1)
		size_txt = _read_text(size_g, templates)
		m = re.fullmatch(r"(\d{1,2})mm", size_txt)
		if not m:
			raise PriceParseError(f"Unexpected bar size text {size_txt!r} in the price image")
		if len(price_g) == 1 and price_g[0]["w"] > price_g[0]["h"] * 2:
			result.append((int(m.group(1)), None))  # "-": not sold in this size
			continue
		price_txt = _read_text(price_g, templates)
		pm = re.fullmatch(r"R(\d{2,5})", price_txt)  # "R" = rupee sign
		if not pm:
			raise PriceParseError(f"Unexpected price text {price_txt!r} in the price image")
		result.append((int(m.group(1)), int(pm.group(1))))
	return result


def _load_templates():
	try:
		from builder import gst_glyphs  # generated by build_glyphs.py
	except ImportError:
		import gst_glyphs

	return gst_glyphs.templates()


def parse_jindal_tmt(html):
	soup = BeautifulSoup(html, "html.parser")
	img = soup.select_one(".priceTab .tab-pane.active img") or soup.select_one(".priceTab .tab-pane img")
	if not img or not img.get("src"):
		raise PriceParseError("Price-list image not found on the page")
	img_url = urljoin(JINDAL_TMT_URL, img["src"])
	resp = requests.get(img_url, headers={"User-Agent": USER_AGENT}, timeout=60)
	resp.raise_for_status()
	read = read_price_image(resp.content, _load_templates())
	rows = [{"size": f"{size} mm", "grade": "Fe 550 HD", "price": float(price)} for size, price in read if price]
	if len(rows) < 5:
		raise PriceParseError(f"Only {len(rows)} prices read from the image")
	prices = [r["price"] for r in rows]
	if any(b <= a for a, b in zip(prices, prices[1:])) or not all(100 <= p <= 20000 for p in prices):
		raise PriceParseError(f"Prices read from the image look wrong (must rise with bar size): {rows}")
	# The image's date is drawn in a different font, so the upload date (Last-Modified) is used as the
	# effective date; the rows are only saved when the prices actually differ from the last saved ones.
	lm = resp.headers.get("Last-Modified")
	effective = parsedate_to_datetime(lm).date() if lm else datetime.now().date()
	return {
		"effective": effective,
		"unit": "per piece (12 m)",
		"tax": "Incl. GST",
		"note": "Each piece is a 12 m bar. All rates tax paid. Company price list, the same for all states.",
		"rows": rows,
		"skip_if_unchanged": True,  # "View on brand website" links to the price-list page, not the image
	}


# ---------------------------------------------------------------- headless Chrome (for shops that need a pincode)
class _Chrome:
	"""Minimal Chrome DevTools client: open a page, run JavaScript, type and click like a visitor."""

	def __init__(self):
		from websockets.sync.client import connect

		with socket.socket() as sock:
			sock.bind(("127.0.0.1", 0))
			port = sock.getsockname()[1]
		self.profile = tempfile.mkdtemp(prefix="gst-chrome-")
		self.proc = subprocess.Popen(
			[CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", f"--remote-debugging-port={port}",
			 f"--user-data-dir={self.profile}", "--window-size=1366,900", "about:blank"],
			stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
		)
		tabs = None
		for _ in range(100):
			try:
				tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=2))
				break
			except Exception:
				time.sleep(0.2)
		if not tabs:
			self.close()
			raise PriceParseError("Could not start headless Chrome")
		self.ws = connect([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"], max_size=None, open_timeout=20)
		self.ids = itertools.count(1)

	def send(self, method, **params):
		i = next(self.ids)
		self.ws.send(json.dumps({"id": i, "method": method, "params": params}))
		while True:
			msg = json.loads(self.ws.recv(timeout=60))
			if msg.get("id") == i:
				if "error" in msg:
					raise PriceParseError(f"Chrome {method} failed: {msg['error']}")
				return msg.get("result", {})

	def js(self, expr):
		res = self.send("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
		return None if "exceptionDetails" in res else res["result"].get("value")

	def wait_for(self, expr, timeout, what):
		end = time.time() + timeout
		while time.time() < end:
			val = self.js(expr)
			if val:
				return val
			time.sleep(1)
		raise PriceParseError(f"Timed out waiting for {what}")

	def click_at(self, xy):
		for kind in ("mousePressed", "mouseReleased"):
			self.send("Input.dispatchMouseEvent", type=kind, x=xy[0], y=xy[1], button="left", clickCount=1)

	def close(self):
		try:
			if getattr(self, "ws", None):
				self.ws.close()
		finally:
			self.proc.terminate()
			try:
				self.proc.wait(15)
			except subprocess.TimeoutExpired:
				self.proc.kill()
			shutil.rmtree(self.profile, ignore_errors=True)


def _center_js(find):
	"""JS returning the centre of the first visible element matched by `find` (a JS expression)."""
	return f"(()=>{{const e=({find});if(!e||!e.offsetParent)return null;e.scrollIntoView({{block:'center'}});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}})()"


def fetch_tata_tiscon(src):
	chrome = _Chrome()
	try:
		chrome.send("Page.enable")
		chrome.send("Page.navigate", url=src["url"])
		chrome.wait_for("document.readyState==='complete'", 90, "the page to load")
		time.sleep(8)  # the shop finishes wiring up its pincode form after load
		saved = "localStorage.getItem('pincode')==='%s'&&JSON.stringify({city:localStorage.getItem('district_name'),state:localStorage.getItem('state')})" % JAIPUR_PINCODE
		loc = None
		for _attempt in range(3):
			box = chrome.wait_for(_center_js("document.querySelector('#zipcodeId')"), 30, "the pincode box")
			chrome.click_at(box)
			chrome.js("(()=>{const i=document.querySelector('#zipcodeId');if(i){i.select&&i.select()}})()")
			chrome.send("Input.insertText", text=JAIPUR_PINCODE)
			time.sleep(1)
			save = chrome.wait_for(
				_center_js("[...document.querySelectorAll('button,a,input[type=submit]')].find(x=>x.offsetParent&&/save my location/i.test(x.textContent||x.value))"),
				20,
				"the 'Save my location' button",
			)
			chrome.click_at(save)
			try:
				loc = json.loads(chrome.wait_for(saved, 25, "the Jaipur location to be saved"))
				break
			except PriceParseError:
				continue
		if not loc:
			raise PriceParseError("The shop did not accept the Jaipur pincode after 3 tries")
		if (loc.get("city") or "").lower() != CITY.lower() or (loc.get("state") or "").lower() != STATE.lower():
			raise PriceParseError(f"Pincode {JAIPUR_PINCODE} was saved as {loc}, not {CITY}, {STATE}")
		table = json.loads(
			chrome.wait_for(
				"""(()=>{const t=[...document.querySelectorAll('table')].find(t=>/Size/.test(t.innerText)&&/Price/.test(t.innerText)&&/₹/.test(t.innerText));
				if(!t)return null;const rows=[...t.querySelectorAll('tr')].map(r=>[...r.children].map(c=>c.innerText.replace(/\\s+/g,' ').trim()));
				return rows.filter(r=>/₹/.test(r.join(' '))).length>=5?JSON.stringify(rows):null})()""",
				60,
				"the Jaipur price table",
			)
		)
	finally:
		chrome.close()

	header = [h.lower() for h in table[0]]
	try:
		size_col, price_col = header.index("size"), header.index("price")
	except ValueError:
		raise PriceParseError(f"Unexpected price table header {table[0]}")
	rows, units = [], set()
	for cells in table[1:]:
		if len(cells) <= max(size_col, price_col):
			continue
		sm = re.match(r"(\d{1,2})\s*mm", cells[size_col], re.I)
		pm = re.search(r"₹\s*([\d,]+(?:\.\d+)?)\s*/\s*([a-z]+)", cells[price_col], re.I)
		if not sm or not pm:
			continue
		grade = "Fe 500D" if re.search(r"500D", cells[size_col]) else "Fe 550SD"
		rows.append({"size": f"{int(sm.group(1))} mm", "grade": grade, "price": float(pm.group(1).replace(",", ""))})
		units.add(pm.group(2).lower())
	if len(rows) < 5:
		raise PriceParseError(f"Only {len(rows)} Tata Tiscon prices found")
	if units != {"piece"}:
		raise PriceParseError(f"Unexpected Tata Tiscon price unit(s): {units}")
	main = [r["price"] for r in rows if r["grade"] == "Fe 550SD"]
	if any(b <= a for a, b in zip(main, main[1:])) or not all(100 <= p <= 20000 for p in main):
		raise PriceParseError(f"Tata Tiscon prices look wrong (must rise with bar size): {rows}")
	return {
		# The shop shows no 'effective from' date: the date the prices are first seen is used, and new
		# rows are saved only when the prices change.
		"effective": datetime.now().date(),
		"unit": "per piece",
		"tax": "",
		"note": f"Tata Tiscon 550SD price on Tata Steel Aashiyana for Jaipur (pincode {JAIPUR_PINCODE}). "
		"Ex-dealer counter price; shipping charges extra. The 6 mm bar is Tata Tiscon 500D.",
		"rows": rows,
		"skip_if_unchanged": True,
	}


def fetch_jsw_neosteel(src):
	headers = {"User-Agent": USER_AGENT}
	page = requests.get(src["url"], headers={**headers, "Accept": "text/html"}, timeout=40)
	page.raise_for_status()
	soup = BeautifulSoup(page.content, "html.parser")

	state_opt = next((o for o in soup.select("#StateSelect option") if _text(o).lower() == STATE.lower()), None)
	if not state_opt or not state_opt.get("value"):
		raise PriceParseError(f"{STATE} not found in JSW Neosteel's state list")
	state_id = state_opt["value"]

	api_headers = {**headers, "Referer": src["url"], "X-Requested-With": "XMLHttpRequest"}
	resp = requests.post(JSW_DISTRICTS_API, data={"state_id": state_id}, headers=api_headers, timeout=40)
	resp.raise_for_status()
	districts = resp.json()
	districts = districts.get("data", districts) if isinstance(districts, dict) else districts
	district = next((d for d in districts or [] if str(d.get("district_name", "")).strip().lower() == CITY.lower()), None)
	if not district:
		raise PriceParseError(f"{CITY} not found in JSW Neosteel's {STATE} district list")

	resp = requests.post(
		JSW_PRICES_API, data={"state_id": state_id, "district_id": district["district_id"]}, headers=api_headers, timeout=40
	)
	resp.raise_for_status()
	payload = resp.json()
	if isinstance(payload, dict) and payload.get("success") is False:
		raise PriceParseError(f"JSW Neosteel price API error: {payload.get('error')!r}")
	data = payload.get("data", payload) if isinstance(payload, dict) else payload
	if not isinstance(data, list) or not data:
		raise PriceParseError("JSW Neosteel returned no prices")

	states = {str(d.get("state_name") or "").strip().lower() for d in data}
	if states != {STATE.lower()}:
		raise PriceParseError(f"JSW Neosteel prices are for {states}, not {STATE}")
	dates = {d.get("formatted_price_date") for d in data}
	if len(dates) != 1:
		raise PriceParseError(f"JSW Neosteel prices carry several dates: {dates}")
	effective = datetime.strptime(dates.pop(), "%d-%b-%Y").date()

	rows = []
	for d in data:
		if not d.get("price_value") or str(d.get("size_unit", "mm")).lower() != "mm":
			continue  # 6 mm has no price (JSW does not sell it in 550D)
		rows.append({"size": f"{int(float(d['size_name']))} mm", "grade": "Fe 550D", "price": float(d["price_value"])})
	rows.sort(key=lambda r: int(r["size"].split()[0]))
	prices = [r["price"] for r in rows]
	if len(rows) < 5:
		raise PriceParseError(f"Only {len(rows)} JSW Neosteel prices found")
	if any(b <= a for a, b in zip(prices, prices[1:])) or not all(100 <= p <= 20000 for p in prices):
		raise PriceParseError(f"JSW Neosteel prices look wrong (must rise with bar size): {rows}")

	page_text = _text(soup)
	if not re.search(r"12\s*m\b", page_text, re.I):
		raise PriceParseError("JSW Neosteel page no longer says prices are per 12 m piece")
	tax = "Incl. GST" if re.search(r"inclusive of all taxes", page_text, re.I) else ""
	notes = ["JSW Neosteel 550D recommended consumer price for Jaipur, Rajasthan.", "Each piece is a 12 m bar."]
	if tax:
		notes.append("Prices include all taxes.")
	if re.search(r"advance payment", page_text, re.I):
		notes.append("Applicable on advance payment.")
	return {"effective": effective, "unit": "per piece (12 m)", "tax": tax, "note": " ".join(notes), "rows": rows}


def _check_jump(src, rows):
	"""Stop if any OCR'd price moved more than src["max_jump"] from the last saved price for that size."""
	limit = src.get("max_jump")
	if not limit:
		return
	for row in rows:
		last = frappe.get_all(
			PRICE_DOCTYPE,
			filters={"brand": src["brand"], "state": STATE, "city": CITY, "size": row["size"], "grade": row["grade"]},
			fields=["price"],
			order_by="month desc",
			limit=1,
		)
		if last and abs(row["price"] - last[0].price) > last[0].price * limit:
			raise PriceParseError(
				f"{src['brand']} {row['size']}: read ₹{row['price']:.0f}, last saved ₹{last[0].price:.0f}. "
				"Change is too large to trust automatically; please check the brand's price list and enter it by hand."
			)


def _same_as_latest(brand, rows):
	latest = frappe.get_all(PRICE_DOCTYPE, filters={"brand": brand, "state": STATE, "city": CITY}, fields=["month"], order_by="month desc", limit=1)
	if not latest:
		return False
	saved = frappe.get_all(PRICE_DOCTYPE, filters={"brand": brand, "state": STATE, "city": CITY, "month": latest[0].month}, fields=["size", "grade", "price"])
	return {(d.size, d.grade, float(d.price)) for d in saved} == {(r["size"], r["grade"], r["price"]) for r in rows}


def _ensure_options(rows, unit):
	"""Add any new size / grade / unit the brand publishes to the table's dropdowns."""
	changed = False
	for fieldname, values in (
		("size", {r["size"] for r in rows}),
		("grade", {r["grade"] for r in rows}),
		("unit", {unit}),
	):
		opts = (frappe.db.get_value("DocField", {"parent": PRICE_DOCTYPE, "fieldname": fieldname}, "options") or "").split("\n")
		missing = sorted(values - set(opts), key=lambda v: (float(re.sub(r"[^\d.]", "", v) or 0), v))
		if missing:
			frappe.db.set_value("DocField", {"parent": PRICE_DOCTYPE, "fieldname": fieldname}, "options", "\n".join(opts + missing))
			changed = True
	if changed:
		frappe.clear_cache(doctype=PRICE_DOCTYPE)


def sync_source(src):
	if src.get("fetch"):
		data = globals()[src["fetch"]](src)
	else:
		resp = requests.get(src["url"], headers={"User-Agent": USER_AGENT, "Accept": "text/html"}, timeout=40)
		resp.raise_for_status()
		data = globals()[src["parser"]](resp.text)
	_check_jump(src, data["rows"])
	if data.get("skip_if_unchanged") and _same_as_latest(src["brand"], data["rows"]):
		return {"brand": src["brand"], "effective": "unchanged prices", "inserted": 0, "updated": 0, "unchanged": len(data["rows"])}
	_ensure_options(data["rows"], data["unit"])

	inserted = updated = unchanged = 0
	for row in data["rows"]:
		key = {"brand": src["brand"], "state": STATE, "city": CITY, "month": data["effective"], "size": row["size"], "grade": row["grade"]}
		values = {"price": row["price"], "unit": data["unit"], "tax": data["tax"], "note": data["note"], "source_url": data.get("source_url") or src["url"]}
		name = frappe.db.get_value(PRICE_DOCTYPE, key)
		if name:
			doc = frappe.get_doc(PRICE_DOCTYPE, name)
			if any(str(doc.get(k) or "") != str(v or "") for k, v in values.items() if k != "price") or float(doc.price) != row["price"]:
				doc.update(values)
				doc.save(ignore_permissions=True)
				updated += 1
			else:
				unchanged += 1
		else:
			frappe.get_doc({"doctype": PRICE_DOCTYPE, **key, **values}).insert(ignore_permissions=True)
			inserted += 1
	frappe.db.commit()
	return {"brand": src["brand"], "effective": str(data["effective"]), "inserted": inserted, "updated": updated, "unchanged": unchanged}


def sync_all():
	results = []
	for src in SOURCES:
		try:
			results.append(sync_source(src))
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"TMT price update failed: {src['brand']}", reference_doctype=PRICE_DOCTYPE)
			results.append({"brand": src["brand"], "error": frappe.get_traceback().strip().splitlines()[-1]})
	print(results)
	return results


def setup():
	"""Create (or refresh) the daily scheduled job. Linked to a Scheduler Event so `bench migrate` keeps it."""
	event = frappe.db.get_value("Scheduler Event", {"scheduled_against": PRICE_DOCTYPE, "method": JOB_METHOD})
	if not event:
		event = frappe.get_doc({"doctype": "Scheduler Event", "scheduled_against": PRICE_DOCTYPE, "method": JOB_METHOD}).insert(ignore_permissions=True).name
	job = frappe.db.get_value("Scheduled Job Type", {"method": JOB_METHOD})
	values = {"frequency": "Cron", "cron_format": JOB_CRON, "scheduler_event": event, "create_log": 1, "stopped": 0}
	if job:
		doc = frappe.get_doc("Scheduled Job Type", job)
		doc.update(values)
		doc.save(ignore_permissions=True)
	else:
		doc = frappe.get_doc({"doctype": "Scheduled Job Type", "method": JOB_METHOD, **values}).insert(ignore_permissions=True)
	frappe.db.commit()
	print("Scheduled", doc.name, JOB_CRON)

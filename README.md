# Ganpati Steel Traders – Website

Website for **Ganpati Steel Traders**, authorised dealer of TMT bars and cement on
New Sanganer Road, Mansarovar, Jaipur. Built with [Frappe Builder](https://github.com/frappe/builder).

## What's in the site

- Hero ("Strong steel. Solid cement. Honest rates.") with WhatsApp / call actions
- Products: TMT bars (8–32 mm) and cement (OPC 43, OPC 53, PPC), bulk orders
- Brands with logos – TMT: Jindal Panther, Jindal TMT (logo from jindaltmt550.com), Tata Tiscon, JSW Neosteel,
  Rathi Shaktiman · Cement: JK Super, UltraTech, Ambuja
- How to order, Why choose us, quote banner, contact section with Google Map
- Detailed footer with address and all contact numbers
- **Light / dark theme** toggle (remembers the visitor's choice, follows the system theme on first visit)
- Fully responsive (desktop, tablet, mobile)
- Mobile menu (hamburger), sticky Call / WhatsApp bar on phones, back-to-top button,
  active-section highlight in the navbar and a scroll progress bar
- Animations: hero entrance, floating TMT bars and badges, scrolling brand marquee,
  cards that fade up on scroll, hover effects on cards, logos and buttons.
  All motion is switched off for visitors who set "reduce motion" on their device.

## Project layout

```
gst_site.py          # builds the whole page as a Frappe Builder page (blocks, tokens, scripts)
assets/
  logo-mark.svg      # site logo mark
  tmt-bars.svg       # hero illustration
  brands/            # brand logos shown in the "Brands we deal in" section
```

## How it works

`gst_site.py` generates the Builder block tree in Python and saves it as a published
**Builder Page** (route `ganpati-steel-traders`, also set as the site's home page).

- Colours are **Builder Tokens** (group *Ganpati*), each with a light and a dark value,
  so they can be edited in the Builder editor under *Tokens*.
- The theme toggle sets `data-theme` on `<html>`; Builder's `light-dark()` tokens follow it.
- Images are copied to the site's public files (`/files/gst-*.svg`, `/files/gst-brands/`).

## Deploy to a Frappe site

Requires a bench with the `builder` app installed.

```bash
cd ~/frappe-bench
export GST_ASSET_DIR=/path/to/this/repo/assets
cp /path/to/this/repo/gst_site.py apps/builder/builder/
bench --site <your-site> execute builder.gst_site.run
rm apps/builder/builder/gst_site.py
```

Re-running the script rebuilds the page from scratch: edits made in the Builder editor
(and token colours) are replaced with the values in the script.

## Contact

- Vikas Joshi – +91 83850 21308
- Rahul Joshi – +91 90244 15781
- Office – 0141-3697723
- Opp. Saint Anslem School, Heerapath Petrol Pump, New Sanganer Road, Mansarovar, Jaipur

---

Brand names and logos belong to their respective owners.

## Monthly TMT prices (brand price popup)

Tapping a TMT brand in "Brands we deal in" opens a popup with that brand's company rates
by state and city. The rates live in the **TMT Price** table (a custom DocType created by
`gst_site.py`; nothing needs restarting).

- **Add / edit by hand:** Desk → `/app/tmt-price` → *Add TMT Price*.
  One row = brand + state + city + bar size (+ grade) + price, for one *Rate month*.
- **Upload from Excel (fastest each month):** `/app/data-import/new` → Document Type
  *TMT Price* → *Insert New Records* → download the template, fill it, upload, *Start Import*.
- Use the 1st of the month as *Rate month*. Old months can stay: the popup always shows the
  latest month for the chosen city and marks it "Latest published" if it is not the current month.
- Fill *Source* with the brand's price page so visitors can check it.
- Brands with no rows show "Prices not added yet" with a WhatsApp button.
- To add a brand, add it to `TMT_BRANDS` in `gst_site.py` and re-run the script.

### Automatic price updates (`gst_prices.py`)

Every day at 07:00 (Asia/Kolkata) a scheduled job reads each brand's price page for
**Rajasthan → Jaipur** and saves the rates into *TMT Price*. Set up so far:

| Brand | Source page |
|---|---|
| Jindal Panther | jindalpanther.com/recommended-consumer-price (Fe 550D, 550D-CRS, 600; state=Rajasthan, district=Jaipur) |
| Jindal TMT | jindaltmt550.com/price-list.php — the price list is an **image**, one list for all states (saved under Rajasthan / Jaipur) |
| Tata Tiscon | aashiyana.tatasteel.com — Tata Tiscon 550SD product page; prices appear only after a pincode is entered, so headless Chrome types **302020 (Jaipur)** and reads the Size / Price table (per piece, ex-dealer counter) |

**Tata Tiscon:** `fetch_tata_tiscon()` opens the page in headless Chrome (`/usr/bin/google-chrome`), types the pincode,
checks the shop saved it as Jaipur, Rajasthan, and reads the table. The shop shows no effective date, so the
date the prices are first seen is used and rows are saved only when prices change. A run takes about 30 s.

**How the Jindal TMT image is read (no OCR software):** `gst_prices.read_price_image()` finds the
price table (orange "PRICE (PER PIECE)" header, navy "SECTION" header), splits each row into
characters and matches them against digit shapes learned from Jindal's own list (`gst_glyphs.py`).
Checks before saving: every character recognised, at least 5 prices, prices rise with bar size,
no price moved more than 30% from the last saved one. The image's date is in a different font, so
the upload date of the image is used as "Effective from", and new rows are saved only when the
prices actually change. If Jindal changes the font or design, the job stops with an Error Log
entry and the old prices stay; rebuild the shapes from the new image:
`env/bin/python ganpati_site/build_glyphs.py <image> "06:-,08:431,..."` then copy `gst_glyphs.py`
to `apps/builder/builder/`.

- It checks that the page heading says Jaipur (Rajasthan) and that a sensible number of prices
  were found, reads the "with effect from" date, the unit (per piece / 12 m), and GST.
- Same effective date again → prices are updated only if the brand changed them; a new date →
  new rows (older dates stay as history; the website shows the newest).
- If the page can't be read or its layout changes, nothing is overwritten and an entry appears in
  **Error Log** titled "TMT price update failed: <brand>". Job runs are in **Scheduled Job Log**.
- Run by hand: `bench --site build_web execute builder.gst_prices.sync_all`
- After editing the file: `cp ganpati_site/gst_prices.py ganpati_site/gst_glyphs.py apps/builder/builder/`
  (re-create the job with `builder.gst_prices.setup` if it was removed).
- To add another brand: add an entry to `SOURCES` with its URL and a parser function for its page.

Note: `gst_site.py` and `gst_prices.py` are copied into `apps/builder/builder/`; updating the
Builder app replaces that folder, so copy them back and re-run `setup` after a Builder update.

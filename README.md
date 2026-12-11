# Ganpati Steel Traders – Website

Website for **Ganpati Steel Traders**, authorised dealer of TMT bars and cement on
New Sanganer Road, Mansarovar, Jaipur. Built with [Frappe Builder](https://github.com/frappe/builder).

## What's in the site

- Hero ("Strong steel. Solid cement. Honest rates.") with WhatsApp / call actions
- Products: TMT bars (8–32 mm) and cement (OPC 43, OPC 53, PPC), bulk orders
- Brands with logos – TMT: Jindal Panther, Jindal TMT, Tata Tiscon, JSW Neosteel,
  Rathi Shaktiman, Bandhan TMX · Cement: JK Super, UltraTech, Ambuja
- How to order, Why choose us, quote banner, contact section with Google Map
- Detailed footer with address and all contact numbers
- **Light / dark theme** toggle (remembers the visitor's choice, follows the system theme on first visit)
- Fully responsive (desktop, tablet, mobile)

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

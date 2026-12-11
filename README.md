# Eurogrip homologation lookup

Scan the barcode on a Eurogrip tyre label and see the SKU's E-mark, BIS, DOT and INMETRO status.

Everything runs in the phone's browser. There is no server, no API key and no running cost. The barcode is read on the phone with the open-source ZXing library (bundled in `vendor/`), turned into the SKU using the GTIN mapping, and looked up in the register.

If the barcode won't scan, users can scan from a photo, or type the SKU or the 13-digit barcode number.

## Files

| File | What it is |
|---|---|
| `index.html` | The page |
| `homologations.json` | The data: approval statuses per SKU, plus the barcode (GTIN) to SKU mapping |
| `assets/` | Logo and the "where to find the SKU" image |
| `vendor/zxing-browser.min.js` | Barcode reader (ZXing, Apache 2.0 licence) |
| `tools/build_data.py` | Rebuilds `homologations.json` from the two Excel sheets |

## Put it on GitHub Pages (free)

1. Create a new GitHub repo and upload everything in this folder (keep the folder structure).
2. In the repo, go to **Settings → Pages**, set **Source** to "Deploy from a branch", pick `main` and `/ (root)`, and save.
3. After a minute you get a link like `https://<your-username>.github.io/<repo-name>/`. Open it on your phone.

The live camera only works on https pages, and GitHub Pages is https, so it works out of the box.

Note: on GitHub Pages the site is public even if the repo is private (private-repo Pages needs a paid GitHub plan). If the register shouldn't be public, host it on the Eurogrip server instead.

## Later: Eurogrip server

It's a plain static site. Copy the folder to any web server (IIS, nginx, Apache) behind HTTPS. Nothing to install or run.

## Updating the data

When approvals change or a new SKU gets a barcode:

```bash
pip install openpyxl
python tools/build_data.py Homologations.xlsx SKU_to_GTIN.xlsx
```

This writes a new `homologations.json` and prints warnings for anything to fix: missing or invalid barcodes, barcodes shared by two SKUs, and SKUs with a barcode but no homologation row. Upload the new file to replace the old one.

## Known gaps in the current data (Dec 2026)

- 313 of the 535 SKUs in the register have no barcode in the mapping. For these, the scan says the barcode isn't in the list and asks the user to type the SKU.
- 6 SKUs have `#N/A` as their GTIN: 3AUT81408BF610, 3MCY8199745F11, 3MCY81278JU611, 3MCY8118745R11, 3MCY81318DUP11, 3SCO81910DUP11.
- GTIN 8904239736872 is used for both 3MCY81277DP610 and 3MCY81257DP610. The page asks the user to pick.
- 4 SKUs have a barcode but no homologation row: 3AUT50408BF610, 3MCY5018745R11, 3MCY5099745F11, 3SCO5018245F11.

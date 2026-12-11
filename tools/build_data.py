"""
Rebuild homologations.json from the two Excel sheets.

Usage (from the project folder):
    pip install openpyxl
    python tools/build_data.py Homologations.xlsx SKU_to_GTIN.xlsx

Homologations.xlsx: column A = SAP code (SKU), then E-mark, BIS, DOT, INMETRO
                    with values Yes / No / NA / Initiated / Under process.
SKU_to_GTIN.xlsx:   first sheet, column B = Material (SKU), column C = GTIN Number.
"""
import json, re, sys, collections
import openpyxl

STATUS = {"yes": "Y", "no": "N", "na": "A", "initiated": "P", "under process": "P"}


def valid_gtin(g):
    if not re.fullmatch(r"\d{13}", g):
        return False
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(g[:12]))
    return (10 - s % 10) % 10 == int(g[12])


def main(homol_path, gtin_path, out="homologations.json"):
    skus, warnings = {}, []
    ws = openpyxl.load_workbook(homol_path, data_only=True).active
    for n, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not r[0]:
            continue
        sku = str(r[0]).strip().upper()
        try:
            skus[sku] = "".join(STATUS[str(v).strip().lower()] for v in r[1:5])
        except KeyError as e:
            warnings.append(f"Homologations row {n}: unknown status {e} for {sku}, skipped")

    gtin = collections.defaultdict(list)
    ws = openpyxl.load_workbook(gtin_path, data_only=True).worksheets[0]
    for n, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not r[1]:
            continue
        sku, g = str(r[1]).strip().upper(), str(r[2] or "").strip()
        if g.endswith(".0"):
            g = g[:-2]
        if not valid_gtin(g):
            warnings.append(f"GTIN row {n}: {sku} has no valid GTIN ({g or 'blank'}), skipped")
            continue
        if sku not in gtin[g]:
            gtin[g].append(sku)

    for g, s in gtin.items():
        if len(s) > 1:
            warnings.append(f"GTIN {g} is shared by {', '.join(s)} (the page will ask which one)")
    missing = sorted({s for v in gtin.values() for s in v} - set(skus))
    if missing:
        warnings.append(f"{len(missing)} SKUs have a GTIN but no homologation row: {', '.join(missing)}")
    no_gtin = [s for s in skus if not any(s in v for v in gtin.values())]

    data = {
        "_legend": {"order": ["E-mark", "BIS", "DOT", "INMETRO"],
                    "Y": "Approved", "N": "Not approved", "A": "Not applicable", "P": "In progress"},
        "skus": skus,
        "gtin": dict(gtin),
    }
    with open(out, "w") as f:
        json.dump(data, f, separators=(",", ":"))

    print(f"Wrote {out}: {len(skus)} SKUs, {len(gtin)} barcodes")
    print(f"{len(no_gtin)} SKUs have no barcode mapping (typing the SKU still works for them)")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

import zipfile, io, re, pandas as pd, glob, os
os.chdir("./ext")
def parse(fn):
    z = zipfile.ZipFile(fn); txt = z.read(z.namelist()[0]).decode("latin1").splitlines()
    out, hdr, rows, name = {}, None, [], "main"
    for line in txt:
        parts = [p.strip() for p in line.split(",")]
        if re.fullmatch(r"\d{8}", parts[0] or ""):
            rows.append(parts)
        else:
            if rows and hdr:
                df = pd.DataFrame(rows, columns=["d"] + hdr[1:len(rows[0])]); df["d"] = pd.to_datetime(df.d)
                out[name] = df.set_index("d").apply(pd.to_numeric, errors="coerce").pipe(lambda x: x.mask(x <= -99.99)) / 100
                rows = []
            if len(parts) >= 2 and parts[0] == "" and parts[1]: hdr = parts
            elif line.strip() and not rows: name = line.strip()[:60] if len(parts) < 3 else name
    if rows: df = pd.DataFrame(rows, columns=["d"] + hdr[1:len(rows[0])]); df["d"] = pd.to_datetime(df.d); out[name] = df.set_index("d").apply(pd.to_numeric, errors="coerce") / 100
    return out
for fn in sorted(glob.glob("*.zip")):
    o = parse(fn)
    for k, v in o.items(): print(f"{fn[:45]:<46} [{k[:40]:<40}] {v.shape} {v.index[0].date()}..{v.index[-1].date()} cols: {list(v.columns)[:6]}")
    first = list(o.values())[0]; first.to_pickle(fn.replace(".zip", ".pkl"))

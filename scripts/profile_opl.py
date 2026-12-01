import csv, sys, collections
path = sys.argv[1]
n = 0
miss = collections.Counter()
cnt = {k: collections.Counter() for k in ["Sex","Event","Equipment","Place","Tested","Federation","ParentFederation","Country","Division"]}
years = collections.Counter()
seen = set(); dups = 0
d3 = collections.Counter()     # SBD rows with deadlift3 present
full3 = collections.Counter()  # SBD rows with all 3 deadlift attempts present
with open(path, newline="", encoding="utf-8") as f:
    r = csv.DictReader(f)
    cols = r.fieldnames
    for row in r:
        n += 1
        for c in cols:
            if row[c] == "": miss[c] += 1
        for k in cnt: cnt[k][row[k]] += 1
        years[row["Date"][:4]] += 1
        h = hash(tuple(row.values()))
        if h in seen: dups += 1
        else: seen.add(h)
        if row["Event"] == "SBD":
            if row["Deadlift3Kg"] != "":
                d3["present"] += 1
                full3["SBD with D3"] += 1
                full3["D3 failed" if float(row["Deadlift3Kg"]) < 0 else "D3 made"] += 1
            else:
                d3["absent"] += 1
print("rows", n, "cols", len(cols)); print(cols)
print("\nmissing % per column")
for c in cols: print(f"  {c:18s}{100*miss[c]/n:6.1f}%")
for k, v in cnt.items():
    print(f"\n{k} (distinct {len(v)}):", v.most_common(8))
print("\nyears:", sorted(years.items())[-12:], "earliest", min(years))
print("\nfull-row duplicates:", dups)
print("\nSBD D3:", dict(d3), dict(full3))

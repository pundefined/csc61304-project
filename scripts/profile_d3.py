import csv, sys, collections
path = sys.argv[1]
def f(x):
    return float(x) if x != "" else None
n = 0
C = collections.defaultdict(collections.Counter)  # name -> counter(fail/made)
names = collections.Counter(); keys = collections.Counter()
miss = collections.Counter()
by = {k: collections.defaultdict(lambda: [0,0]) for k in ["D2","D1","Equipment","Sex","Tested","Federation","Year","Jump","Country"]}
zero = 0; has123 = 0; sbd = 0; d3only = 0
def add(k, v, fail):
    by[k][v][0] += 1; by[k][v][1] += fail
with open(path, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["Event"] != "SBD": continue
        sbd += 1
        d1, d2, d3 = f(r["Deadlift1Kg"]), f(r["Deadlift2Kg"]), f(r["Deadlift3Kg"])
        if d3 is None: continue
        if d1 is None or d2 is None: d3only += 1; continue
        has123 += 1
        if d3 == 0: zero += 1; continue
        fail = 1 if d3 < 0 else 0
        names[r["Name"]] += 1
        keys[(r["Name"], r["Date"], r["MeetName"])] += 1
        for c in ["Age","BodyweightKg","Best3SquatKg","Best3BenchKg","Squat3Kg","Bench3Kg","Tested","Country"]:
            if r[c] == "": miss[c] += 1
        add("D1", "failed" if d1 < 0 else "made", fail)
        add("D2", "failed" if d2 < 0 else "made", fail)
        add("Equipment", r["Equipment"], fail); add("Sex", r["Sex"], fail)
        add("Tested", r["Tested"] or "blank", fail)
        add("Federation", r["Federation"], fail); add("Country", r["Country"] or "blank", fail)
        add("Year", r["Date"][:3] + "0s", fail)
        if d2 > 0:
            j = abs(d3)/d2 - 1
            b = "<0" if j < 0 else "0-2%" if j < .02 else "2-5%" if j < .05 else "5-10%" if j < .10 else ">10%"
            add("Jump", b, fail)
tot = sum(v[0] for v in by["D2"].values()); print("SBD rows", sbd, "| D3 but missing D1/D2:", d3only, "| has D1,D2,D3:", has123, "| D3==0:", zero, "| used:", tot)
print("distinct lifters", len(names), "| max rows/lifter", max(names.values()), "| mean", round(tot/len(names), 2))
print("lifters with >=5 rows:", sum(1 for v in names.values() if v >= 5))
print("duplicate (Name,Date,MeetName):", sum(v-1 for v in keys.values() if v > 1))
print("missing among used rows:", {k: f"{100*v/tot:.1f}%" for k, v in miss.items()})
for k, d in by.items():
    items = sorted(d.items(), key=lambda kv: -kv[1][0])[:9]
    print(f"\n{k}:"); [print(f"  {a:14s} n={v[0]:8d} fail={100*v[1]/v[0]:5.1f}%") for a, v in items]

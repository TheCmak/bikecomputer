import json, sys, collections
d = json.load(open(sys.argv[1], encoding="utf-8"))
v = d.get("violations", [])
u = d.get("unconnected_items", [])
c = collections.Counter(x["type"] for x in v)
print("violations", len(v), dict(c))
print("unconnected", len(u))
show = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
for x in v:
    if show and x["type"] not in show:
        continue
    items = " | ".join(i["description"][:70] for i in x["items"])
    print(f'{x["type"]:28s} {x["severity"][:4]} {items}')

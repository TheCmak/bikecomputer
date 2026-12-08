"""Prepare a KiCad-exported DSN for Freerouting:
- inner layers In1/In2 become power layers (plane only, no signal routing)
- copper pours on the outer layers are dropped from the DSN (they are refilled in KiCad afterwards)
"""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
for L in ("In1.Cu", "In2.Cu"):
    t = re.sub(r"(\(layer %s\s*\n\s*)\(type signal\)" % re.escape(L), r"\1(type power)", t)

out, i = [], 0
pat = re.compile(r"\(plane [^\s]+ \(polygon (F\.Cu|B\.Cu) ")
while True:
    m = pat.search(t, i)
    if not m:
        out.append(t[i:]); break
    out.append(t[i:m.start()])
    depth, j = 0, m.start()
    while True:
        c = t[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                j += 1; break
        j += 1
    i = j
t = "".join(out)
open(dst, "w", encoding="utf-8").write(t)
print("planes left:", re.findall(r"\(plane ([^\s]+) \(polygon ([^\s]+)", t))

import sys, re, collections
src = open("foam_where.py", encoding="utf-8").read().split('print("core elements"')[0]
exec(compile(src, "foam_where", "exec"))
over=[e for e in core if rows.get(e,0)>1]
lo=nset["NLO"]; hi=nset["NHI"]
print("over",len(over),"touch pinned NLO",sum(1 for e in over if lo&set(el[e])),"touch NHI (equation)",sum(1 for e in over if hi&set(el[e])))
zs=sorted({round(float(N[n][2]),2) for e in core for n in el[e]})
print("distinct z planes of core nodes", zs[:5], "... total", len(zs))
lay=sorted({round(float(cen[e][2]),2) for e in core}); print("element layers",len(lay),"first",lay[:3])
print("over-limit by layer", collections.Counter(round(float(cen[e][2]),1) for e in over))
free=[e for e in core if not ((lo|hi)&set(el[e]))]
m=max(rows.get(e,0) for e in free); print("max index in core elements not touching a constraint %.2f -> FOS %.2f"%(m,1/m))

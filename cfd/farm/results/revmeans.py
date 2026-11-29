import sys,glob,math,os
T=60/2495; t=math.radians(11.47)
for case in sys.argv[1:]:
    fs=sorted(glob.glob(os.path.expanduser(f'{case}/postProcessing/forces_total/*/forces.dat'))) or sorted(glob.glob(os.path.expanduser(f'~/cyclo_runs/{case}/postProcessing/forces_total/*/*.dat')))
    rows={}
    for f in fs:
        for l in open(f):
            if l.startswith('#') or not l.strip(): continue
            v=l.replace('(',' ').replace(')',' ').split()
            try: rows[float(v[0])]=[float(x) for x in v[1:]]
            except: pass
    ts=sorted(rows); print(case, os.path.basename(fs[0]) if fs else None, len(ts), 'cols',len(rows[ts[0]]) if ts else 0)
    n=int(ts[-1]/T+0.01)
    for r in range(max(0,n-6),n):
        sel=[rows[x] for x in ts if r*T<=x<(r+1)*T]
        fx=sum(s[0]+s[3] for s in sel)/len(sel); fy=sum(s[1]+s[4] for s in sel)/len(sel)
        print(f' rev {r+1}: Fx {fx:8.3f} Fy {fy:8.3f} |F| {math.hypot(fx,fy):8.3f} along-axis {fx*math.cos(t)+fy*math.sin(t):8.3f} angle {math.degrees(math.atan2(fy,fx)):7.2f}')

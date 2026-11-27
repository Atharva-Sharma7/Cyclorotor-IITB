"""Every number put into Stage2_CycloProp_Report_v21_2.docx, from one place.
Inputs are the v21.1 report values and the 25 Nov measured numerical uncertainty (docs/research/CFD_results_v18.md §4).
Rounding as in the report: thrust, T/W and margins down; mass, power, current and rpm up/outward."""
import math
g = 9.80665
dn = lambda x, d=3: math.floor(x*10**d)/10**d
up = lambda x, d=1: math.ceil(x*10**d)/10**d
m = 531.104                       # g, expected build (CHANGES.md 1)
m_spec = 516.6
U_old, U_new = 0.0502178, 0.0486  # thrust numerical allowance: placeholder vs measured RSS of grid, statistics, time step and outer iterations (compare_runs.py, 4.86 %)
# v21.1 report thrust at 2480 rpm (design_point.json): central / low / high
Tc, Tl, Th = 14.55, 13.09, 16.10
Tl_n = Tl*(1-U_new)/(1-U_old); Th_n = Th*(1+U_new)/(1+U_old)
k_trim = 0.9984                   # coupling factor at the trim-window edge e_eff ~14.4 mm
f = lambda n: (n/2480)**2
def T(n, trim=True): k = k_trim if trim else 1.0; return Tc*f(n)*k, Tl_n*f(n)*k, Th_n*f(n)*k
c, l, h = T(2485)
print(f"thrust at 2485 rpm, trim edge: {dn(c,2)} / {dn(l,2)} / {dn(h,2)} N")
print(f"T/W {dn(c/(m/1000*g))} / {dn(l/(m/1000*g))}; margin {dn(100*(c/(m/1000*g)/2.5-1),1)} % / {dn(100*(l/(m/1000*g)/2.5-1),1)} %")
print(f"over 10 N: {dn(100*(c/10-1),1)} % / {dn(100*(l/10-1),1)} %")
print(f"spare to 2.5: {dn(l/2.5/g*1000-m,1)} g -> max mass {dn(l/2.5/g*1000,1)} g; to 2.625: {l/2.625/g*1000-m:.1f} g")
print(f"vs 2.75: central {100*(c/(m/1000*g)/2.75-1):+.1f} %, low {100*(l/(m/1000*g)/2.75-1):+.1f} %")
c2, l2, h2 = T(2495, trim=False)
# e_eff 14.0 at 2495 rpm: coupling factor 1
print(f"set-point 2495, e 14.0: {dn(c2,2)} / {dn(l2,2)} / {dn(h2,2)} N; T/W {dn(c2/(m/1000*g))} / {dn(l2/(m/1000*g))}")
print(f"low edge at 2455 rpm (gate fails): {dn(Tl_n*f(2455)/(m/1000*g))}; 2400 rpm cap: {dn(Tl_n*f(2400)*k_trim/(m/1000*g))}")
hot = 101325/(287.05*303.15)/1.2
print(f"30 C: {dn(l*hot/(m/1000*g))}; 2.5 holds up to {101325/(287.05*1.2*2.5*m/1000*g/l)-273.15:.1f} C")
mv = m+35.2; print(f"V3115 (+35.2 g, audit A06-004) ({mv:.1f} g): {dn(c/(mv/1000*g))} / {dn(l/(mv/1000*g))}")
print(f"k_T needed for 2.5 at the low edge: {0.9*2.5*m/1000*g/l:.3f}")
# rpm for 10 N (pure scaling of the old 1976-2191 by the thrust change, rounded outward)
print(f"10 N: {math.floor(1976*math.sqrt(Th/Th_n))}-{math.ceil(2191*math.sqrt(Tl/Tl_n))} rpm")
# power from the corrected pipeline: 2D input power 210.0 W at 2284 rpm, 3D factor 1.35 (band 1.15-1.55), 10 % losses,
# measured U_P 24.23 % (compare_runs.py; was 24.16 % from analyse_v18.py on a scratch copy)
P2D, U_P = 210.0, 0.2423
PB = (P2D*1.15/0.9*(1-U_P), P2D*1.35/0.9, P2D*1.55/0.9*(1+U_P))   # shaft at 2284 rpm: low / central / high
print(f"shaft at 2284 rpm {PB[0]:.1f} / {PB[1]:.1f} / {PB[2]:.1f} W")
Kt = 60/(2*math.pi*925); belt_rating = 0.500
for n in (2495, 2505):
    s = (n/2284)**3; w = n*5.5*2*math.pi/60; Om = n*2*math.pi/60
    for nm, P0 in (("low", PB[0]), ("central", PB[1]), ("high", PB[2])):
        P = P0*s; I = P/.95/w/Kt+1.16; tq = P/.95/w
        print(f"{n} {nm:7s} shaft {up(P,0):.0f} W, rotor torque {up(P/Om,2)} N m, elec {up(P/.95/.8,0):.0f} W, motor {up(I)} A ({100*I/41.4:.0f} %), ESC {100*I/55:.0f} %, belt SF {dn(belt_rating/tq,2)}")
# extra values quoted in the report copy
lo = lambda x, d=0: math.floor(x*10**d)/10**d
s = (2495/2284)**3; w = 2495*5.5*2*math.pi/60
P = [P0*s for P0 in PB]
print(f"2495 band shaft {lo(P[0])}-{up(P[2],0)} W; exact {P[0]:.1f} / {P[1]:.1f} / {P[2]:.1f} W")
for nm, p in (("central", P[1]), ("high", P[2])):
    I = p/.95/w/Kt+1.16; tq = p/.95/w
    print(f"{nm}: I {I:.2f} A ({100*I/41.4:.1f} %), margin to rule {100*((0.6 if nm=='central' else 0.8)*41.4-I)/((0.6 if nm=='central' else 0.8)*41.4):.1f} %, ESC {100*I/55:.1f} % margin {100*((50 if nm=='central' else 70)-100*I/55)/(50 if nm=='central' else 70):.1f} %, motor torque {tq:.4f} N m, belt SF {belt_rating/tq:.3f} margin {100*(dn(belt_rating/tq,2)/(1.5 if nm=='central' else 1.4)-1):.1f} %")
print(f"motor rpm {2495*5.5:.1f}")
print(f"2.5 at the low edge needs >= {math.ceil(2485*math.sqrt(2.5/(l/(m/1000*g))))} rpm (trim edge)")
print(f"mass for 2.625 at the low edge: {dn(l/2.625/g*1000,1)} g; vs 2.625: {100*(l/(m/1000*g)/2.625-1):.2f} %")
print(f"10 N at fixed e 14: {math.floor(1953*math.sqrt(Th/Th_n))}-{math.ceil(2166*math.sqrt(Tl/Tl_n))} rpm")
print(f"band at 2284 rpm, 3D: {lo(11.121*(1-U_new)/(1-U_old),1)}-{up(13.663*(1+U_new)/(1+U_old),1)} N")
print(f"limit speed 2980 vs 1.1 x 2495 = {1.1*2495:.0f}: +{dn(100*(2980/(1.1*2495)-1),1)} %")
print(f"exact thrust at 2485 trim edge {c:.3f} / {l:.3f} / {h:.3f} N")

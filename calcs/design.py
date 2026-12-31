"""Engineering calculations for the two-stage back-to-back cantilever pump.

Run:  python calcs/design.py      -> writes 04_calculations.md and charts.
Every number in the report is produced here so it can be checked and changed.
"""
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
import params as p  # noqa: E402

G = 9.81
OUT = []
R = {}  # results reused by other scripts


def w(line=""):
    OUT.append(line)


def h(title, level=2):
    w()
    w("#" * level + " " + title)
    w()


def table(head, rows):
    w("| " + " | ".join(head) + " |")
    w("|" + "---|" * len(head))
    for r in rows:
        w("| " + " | ".join(str(c) for c in r) + " |")
    w()


# ======================================================================
def slurry(cw, rho_l=p.RHO_LIQUID):
    sl = rho_l / 1000.0
    sm = 1.0 / (cw / 100 / p.SG_SOLIDS + (1 - cw / 100) / sl)
    cv = cw / 100 * sm / p.SG_SOLIDS
    return sm, cv


def head_ratio(cw, d50):
    """Cave-type closed form, valid d50 > 50 um, Cw < 50 %."""
    s = p.SG_SOLIDS
    return 1 - 0.000385 * (s - 1) * (1 + 4 / s) * cw * math.log(d50 / 22.7)


def friction_factor(re, rel):
    f = 0.02
    for _ in range(50):
        f = (-2 * math.log10(rel / 3.7 + 2.51 / (re * math.sqrt(f)))) ** -2
    return f


def pipe_friction_per_100m(q, d_m, eps=0.007e-3, nu=6.5e-7):
    v = q / (math.pi * d_m ** 2 / 4)
    f = friction_factor(v * d_m / nu, eps / d_m)
    return f * 100 / d_m * v ** 2 / (2 * G), v


# ======================================================================
w("> **Read [09_simulation.md](09_simulation.md) with this.** A later flow simulation found the stage drawing "
  "16 to 20 % more power than estimated here (about 37 to 41 kW on slurry, not 32 kW), and head within "
  "-5 to +3 %. The figures below have not been reworked.")
w()
h("1. Duty, slurry properties and what was assumed", 2)
sm, cv = slurry(p.CW)
sm5, cv5 = slurry(5.0)
table(["Item", "Value", "Label"], [
    ["Flow", f"{p.Q_DUTY*1000:.0f} L/s ({p.Q_DUTY*3600:.0f} m3/h)", "target (placeholder)"],
    ["Total head", f"{p.H_DUTY:.0f} m of slurry", "target (placeholder)"],
    ["Solids, design maximum", f"{p.CW:.0f} % w/w, top size {p.D_MAX:.0f} mm", "target"],
    ["Solids, assumed usual running", "5 % w/w", "ASSUMED"],
    ["Median particle size d50", f"{p.D50_UM/1000:.1f} mm", "ASSUMED - measure it"],
    ["Solids SG", p.SG_SOLIDS, "silica sand; handbook value"],
    ["Liquid density (100 g/L NaCl, 45 C)", f"{p.RHO_LIQUID:.0f} kg/m3", "calculated from published correlation"],
    ["Slurry SG at 20 % / 5 %", f"{sm:.3f} / {sm5:.3f}", "calculated"],
    ["Volume concentration at 20 % / 5 %", f"{cv*100:.1f} % / {cv5*100:.1f} %", "calculated"],
    ["Solids pumped at 20 %", f"{p.Q_DUTY*sm*p.CW/100*3600:.1f} t/h "
     f"({p.Q_DUTY*sm*p.CW/100*3600*8000/1000:,.0f} kt per 8000 h)", "calculated"],
])
w("Sm = 1 / (Cw/Ss + (1-Cw)/Sl);  Cv = Cw Sm / Ss")
w()
w("**About that target.** 20 % by weight continuous is about "
  f"{p.Q_DUTY*sm*p.CW/100*3600:.0f} t of rock an hour. That is a slurry duty, not mine dewatering. "
  "The pump is designed to survive it, but check a real water sample before believing any wear life.")

# ======================================================================
h("2. Pipeline: velocity needed so solids do not settle")
dvals = [0.080, 0.090, 0.100, 0.125]
rows = []
for d in dvals:
    v = p.Q_DUTY / (math.pi * d ** 2 / 4)
    sl = p.RHO_LIQUID / 1000
    vlo = 1.34 * math.sqrt(2 * G * d * (p.SG_SOLIDS - sl) / sl)
    vhi = 1.55 * math.sqrt(2 * G * d * (p.SG_SOLIDS - sl) / sl)
    fr, _ = pipe_friction_per_100m(p.Q_DUTY, d)
    rows.append([f"{d*1000:.0f}", f"{v:.2f}", f"{vlo:.2f} - {vhi:.2f}",
                 "yes" if v > vhi else ("marginal" if v > vlo else "NO - settles"), f"{fr:.1f}"])
w("Durand: V_L = F_L sqrt(2 g D (Ss - Sl)/Sl), with F_L = 1.34 (coarse) to 1.55 (peak).")
w()
table(["Pipe bore, mm", "Velocity, m/s", "Settling velocity, m/s", "OK?", "Friction, m/100 m"], rows)
cd = 0.45
vt = math.sqrt(4 * G * p.D_MAX / 1000 * (p.SG_SOLIDS / (p.RHO_LIQUID / 1000) - 1) / (3 * cd))
w(f"Vertical pipe: a {p.D_MAX:.0f} mm stone falls at about {vt:.2f} m/s (Cd = {cd}); "
  "the upward velocity must be several times this.")
w()
fr90, v90 = pipe_friction_per_100m(p.Q_DUTY, 0.090)
w(f"**Choose 90 mm bore** (for example PE100 110 mm OD SDR11): {v90:.2f} m/s, "
  f"friction {fr90:.1f} m per 100 m. Do not go up to 125 mm: it will sand up. "
  "Do not slow the pump below the speed that keeps about 2.6 m/s "
  f"({2.6*math.pi*0.09**2/4*1000:.1f} L/s).")
H_STATIC = 30.0
h_fr = p.H_DUTY - H_STATIC
w()
w(f"Example system used for the curves: {H_STATIC:.0f} m static lift + {h_fr:.0f} m friction, "
  f"which is about {h_fr/fr90*100:.0f} m of 90 mm pipe including fittings (ASSUMED layout).")

# ======================================================================
h("3. Loss of head and efficiency from the solids")
w("HR = ER = 1 - 0.000385 (Ss-1)(1 + 4/Ss) Cw ln(d50/22.7)   (Cw in %, d50 in microns)")
w()
rows = [[f"{d/1000:g}", f"{head_ratio(p.CW, d):.3f}", f"{head_ratio(5, d):.3f}"]
        for d in (100, 300, 1000, 2000, 5000)]
table(["d50, mm", "HR=ER at 20 %", "HR=ER at 5 %"], rows)
HR = head_ratio(p.CW, p.D50_UM)
H_WATER = p.H_DUTY / HR
w(f"Design: HR = ER = **{HR:.3f}**. The pump must be able to make {H_WATER:.1f} m on clean water "
  f"to deliver {p.H_DUTY:.0f} m of slurry. This formula was fitted to single-stage pumps and "
  "ignores impeller size; treat it as +/- 0.05.")

# ======================================================================
h("4. Hydraulics: speed, impeller size, estimated curve and efficiency")
H_XOVER = 0.7
H_STAGE = H_WATER / 2 + H_XOVER / 2
omega = p.N_RPM * math.pi / 30
D2, b2 = p.D2 / 1000, p.B2 / 1000
u2 = omega * D2 / 2
nq = p.N_RPM * math.sqrt(p.Q_DUTY) / H_STAGE ** 0.75
psi = G * H_STAGE / u2 ** 2
def leak(c):
    dpb = H_STAGE * sm * 1000 * G
    loss = 1.5 + 0.035 * p.BUSH_L / (2 * c)
    v = math.sqrt(2 * dpb / (sm * 1000 * loss))
    return math.pi * p.SLEEVE_OD / 1000 * c / 1000 * v * 1000


q_leak = leak(p.BUSH_CLR) / 1000      # m3/s, carried by both impellers (slightly conservative for stage 1)
q_imp = p.Q_DUTY + q_leak
beta = math.radians(p.BETA2)
slip = 1 - math.sqrt(math.sin(beta)) / p.Z_VANES ** 0.7
vm2 = q_imp / (math.pi * D2 * b2 * 0.90)
h_th = u2 / G * (slip * u2 - vm2 / math.tan(beta))
eta_h = H_STAGE / h_th
table(["Quantity", "Value", "How"], [
    ["Speed", f"{p.N_RPM:.0f} rpm", "4-pole motor, VSD"],
    ["Clean-water head per stage (incl. half the crossover loss)", f"{H_STAGE:.1f} m", "calculated"],
    ["Specific speed nq", f"{nq:.1f}", "n sqrt(Q) / H^0.75"],
    ["Impeller outer diameter D2", f"{p.D2:.0f} mm", "chosen"],
    ["Tip speed u2", f"{u2:.1f} m/s", "pi D2 n / 60"],
    ["Head coefficient g H / u2^2", f"{psi:.3f}", "typical radial slurry 0.45-0.55 (assumed range)"],
    ["Outlet width b2 / vane angle / vanes", f"{p.B2:.0f} mm / {p.BETA2:.0f} deg / {p.Z_VANES}", "b2 set by 10 mm solids"],
    ["Slip factor (Wiesner)", f"{slip:.3f}", "1 - sqrt(sin b2)/Z^0.7"],
    ["Meridional velocity at outlet", f"{vm2:.2f} m/s", "Q/(pi D2 b2 0.9)"],
    ["Euler head with slip", f"{h_th:.1f} m", "u2/g (slip u2 - vm2/tan b2)"],
    ["Hydraulic efficiency this needs", f"{eta_h:.2f}", "H / H_euler; 0.70-0.78 is believable"],
])
# loss budget, clean water
rho_w = 1000.0
re = omega * (D2 / 2) ** 2 / 7e-7
cm = 0.102 * (0.008 / (D2 / 2)) ** 0.1 * re ** -0.2
p_disc = 0.5 * cm * rho_w * omega ** 3 * (D2 / 2) ** 5 * 1.5 / 1000   # kW, rough surfaces x1.5
p_pov = 2.0                                                           # kW, pump-out vanes, ESTIMATE
p_imp = rho_w * G * q_imp * h_th / 1000
p_stage = p_imp + p_disc + p_pov
p_useful = rho_w * G * p.Q_DUTY * H_STAGE / 1000
eta_w = p_useful / p_stage
table(["Per stage, clean water", "kW"], [
    ["Power into the fluid passing the impeller (incl. leakage)", f"{p_imp:.2f}"],
    ["Disc friction on two shrouds (Daily-Nece x 1.5 for roughness)", f"{p_disc:.2f}"],
    ["Pump-out vanes, both shrouds (ESTIMATE)", f"{p_pov:.2f}"],
    ["Total per stage", f"{p_stage:.2f}"],
    ["Useful water power", f"{p_useful:.2f}"],
])
ETA_W = 0.52
w(f"Loss budget gives {eta_w:.2f}. **Design value: {ETA_W:.2f} +/- 0.06 on clean water.** "
  f"On slurry: {ETA_W:.2f} x {HR:.3f} = **{ETA_W*HR:.3f}**. This is low. It is the price of 10 mm "
  "passages at a small flow, plus pump-out vanes. A two-stage dewatering pump with tighter passages "
  "publishes about 0.63.")
R.update(HR=HR, eta_w=ETA_W, eta_sl=ETA_W * HR, u2=u2, nq=nq, psi=psi, h_stage=H_STAGE)

# curve
Q_BEP = 0.028
H0 = 2 * 0.565 * u2 ** 2 / G                         # shut-off, two stages
a_coef = (H0 - (H_WATER + H_XOVER)) / p.Q_DUTY ** 2
qs = np.linspace(0, 0.036, 200)
h_water = H0 - a_coef * qs ** 2 - H_XOVER * (qs / p.Q_DUTY) ** 2
h_slurry = h_water * HR
x = p.Q_DUTY / Q_BEP
eta_max = ETA_W / (2 * x - x ** 2)
eta_q = np.clip(eta_max * (2 * qs / Q_BEP - (qs / Q_BEP) ** 2), 0, None)
sys_h = H_STATIC + h_fr * (qs / p.Q_DUTY) ** 1.85
power = np.divide(sm * 1000 * G * qs * h_slurry, eta_q * HR * 1000, out=np.zeros_like(qs), where=eta_q > 0.05)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
ax[0].plot(qs * 1000, h_water, label="clean water")
ax[0].plot(qs * 1000, h_slurry, label="20 % slurry")
ax[0].fill_between(qs * 1000, h_slurry * 0.9, h_slurry * 1.1, alpha=0.15, color="C1", label="+/-10 % uncertainty")
ax[0].plot(qs * 1000, sys_h, "k--", label="example system")
ax[0].plot(p.Q_DUTY * 1000, p.H_DUTY, "ko")
ax[0].set_ylim(0, 85); ax[0].set_xlabel("flow, L/s"); ax[0].set_ylabel("head, m"); ax[0].legend(fontsize=8); ax[0].set_title("Head (1475 rpm)")
ax[1].plot(qs * 1000, eta_q * 100, label="clean water"); ax[1].plot(qs * 1000, eta_q * HR * 100, label="20 % slurry")
ax[1].set_xlabel("flow, L/s"); ax[1].set_ylabel("efficiency, %"); ax[1].legend(fontsize=8); ax[1].set_title("Efficiency (estimate, +/-8 points)")
m = qs > 0.008
ax[2].plot(qs[m] * 1000, power[m]); ax[2].axhline(p.MOTOR_KW * 0.95, color="r", ls=":", label="motor at 45 C (est.)")
ax[2].set_xlabel("flow, L/s"); ax[2].set_ylabel("shaft kW, slurry"); ax[2].legend(fontsize=8); ax[2].set_title("Power")
for a in ax:
    a.grid(alpha=0.3)
fig.suptitle("ESTIMATED curves - not tested")
fig.tight_layout()
fig.savefig(ROOT / "calcs" / "pump_curve.png", dpi=130)
plt.close(fig)
w()
w("![Estimated pump curve](calcs/pump_curve.png)")
w()
rows = []
for q in (10, 15, 20, 24, 28):
    i = int(np.argmin(abs(qs * 1000 - q)))
    rows.append([q, f"{h_slurry[i]:.1f}", f"{eta_q[i]*HR*100:.0f}", f"{power[i]:.1f}"])
table(["Flow, L/s", "Head on slurry, m", "Efficiency on slurry, %", "Shaft kW"], rows)
w(f"Best-efficiency flow is estimated at {Q_BEP*1000:.0f} L/s, so duty sits at "
  f"{p.Q_DUTY/Q_BEP*100:.0f} % of it.")

# ======================================================================
h("5. Suction requirement and minimum water level")
p_atm = 101300.0
rho_m = sm * 1000
sub = 0.25
npsha = (p_atm - p.P_VAPOUR) / (rho_m * G) + sub - 0.2
npshr = (p.N_RPM * math.sqrt(p.Q_DUTY) / 140.0) ** (4 / 3)
w(f"NPSHa = (Patm - Pv)/(rho g) + submergence - inlet loss = {npsha:.1f} m "
  f"(sea level, 45 C, {sub} m over the inlet).")
w(f"NPSHr estimate from suction specific speed 140: {npshr:.1f} m. Margin ratio {npsha/npshr:.1f}. "
  "Cavitation is not the limit; air drawn in by a vortex is.")
floor_clear = 100.0
z_bottom = p.Z_XOVER_LOW - 98.0          # underside of the clean-out flange
min_water = p.Z_WATER_MIN
R["min_water_above_floor_mm"] = min_water - (z_bottom - floor_clear)
w(f"Stage 1 takes water from the top, so the level must stay about 250 mm above the stage 1 cover. "
  f"With the pump set 100 mm off the floor, **it leaves about {R['min_water_above_floor_mm']/1000:.2f} m of water behind.** "
  "Below that it snores; with no submerged seal or bearing that does no harm, but it does not strip a sump.")
R["water_max"], R["water_min"] = p.Z_WATER_MAX, p.Z_WATER_MIN
w()
w(f"**The water level window is narrow.** The top limit is {p.Z_WATER_MAX - p.Z_WATER_MIN:.0f} mm above the bottom one: "
  f"above it, water comes within {-124 - p.Z_WATER_MAX:.0f} mm of the lower bearing seal. On a fixed sump the level "
  "control (VSD) has to hold that band; on a pontoon the floats set it and must be designed to do so (not done here). "
  f"The deck frame runs from z = {p.DECK_Z - 150:.0f} to {p.DECK_Z:.0f}, so **it sits in the water at every permitted "
  "level**. It needs a coating that suits the water or an upgrade in material, and its lifting lugs (brought up above "
  "the water) need inspection before each lift. This is a real limit that an ordinary submersible does not have.")

# ======================================================================
h("6. Shaft power, motor and starting")
p_hyd = rho_m * G * p.Q_DUTY * p.H_DUTY / 1000
p_sh = p_hyd / (ETA_W * HR) + rho_m * G * p.Q_DUTY * H_XOVER / 1000
p_mech = 0.8
p_total = p_sh + p_mech
derate = 0.95
t_rated = p.MOTOR_KW * 1000 / (1480 * math.pi / 30)
table(["Item", "Value"], [
    ["Useful hydraulic power, 20 % slurry", f"{p_hyd:.1f} kW"],
    ["Shaft power incl. bearings and seals", f"{p_total:.1f} kW"],
    ["Motor", f"{p.MOTOR_KW:.0f} kW 4-pole IE3, {p.MOTOR_KW*derate:.0f} kW usable at 45 C (ESTIMATE: 5 % derate)"],
    ["Margin", f"{(p.MOTOR_KW*derate/p_total-1)*100:.0f} %"],
    ["Electrical input (motor 0.94, VSD 0.97)", f"{p_total/0.94/0.97:.1f} kW"],
    ["Specific energy", f"{p_total/0.94/0.97/(p.Q_DUTY*3600):.2f} kWh/m3"],
    ["Full-load current at 415 V (pf 0.86)", f"about {p.MOTOR_KW*1000/(math.sqrt(3)*415*0.86*0.94):.0f} A"],
])
R.update(p_shaft=p_total, p_in=p_total / 0.94 / 0.97)
# starting torque in a settled bed
tau_bed = 5000.0
r = D2 / 2
t_one = 2 * (2 * math.pi * tau_bed * r ** 3 / 3) + 2 * math.pi * r ** 2 * (p.IMP_W + 2 * p.POV_H) / 1000 * tau_bed
t_start = 2 * t_one
w(f"**Starting with both casings full of settled solids.** Treat the bed as shearing at {tau_bed/1000:.0f} kPa "
  "on both faces and the rim of each impeller (ESTIMATE, deliberately high):")
w()
w(f"T = 2 stages x [2 x (2 pi tau r^3 / 3) + 2 pi r^2 width tau] = **{t_start:.0f} N m**. "
  f"Motor rated torque {t_rated:.0f} N m; a VSD holding 150 % gives {1.5*t_rated:.0f} N m "
  f"(margin {1.5*t_rated/t_start:.2f}). A direct-on-line start would also manage it but hits the coupling hard. "
  "Test this: packed sand can lock far harder than the estimate (jamming between vane and disc).")
R["t_start"] = t_start

# ======================================================================
h("7. Loads on the shaft")
rho_g = rho_m * G
h0_stage = H0 / 2
B2_tot = (p.IMP_W) / 1000
f_rad = 0.36 * rho_g * h0_stage * D2 * B2_tot
w(f"Radial hydraulic load per stage, Stepanoff: F = K rho g H D2 B2 = 0.36 x {rho_g:.0f} x {h0_stage:.1f} x "
  f"{D2} x {B2_tot} = **{f_rad/1000:.1f} kN** (shut-off value). The two outlets face opposite ways so the "
  "forces tend to cancel; the shaft is sized as if they add.")
dp = 2.5e5
p_i2 = (H_STAGE) * rho_g
ae1 = math.pi / 4 * (p.EYE1_D ** 2 - p.SLEEVE_OD ** 2) / 1e6
ae2 = math.pi / 4 * (p.EYE2_D ** 2) / 1e6
a_sh = math.pi / 4 * (p.SLEEVE_OD / 1000) ** 2
f1 = dp * ae1
f2 = -dp * (ae2 - a_sh) + p_i2 * a_sh
ROTOR_PARTS = ["Shaft", "Key stage 1", "Key stage 2", "Impeller stage 1", "Impeller stage 2", "Interstage sleeve",
               "Impeller retainer plate", "Retainer bolts", "Lower bearing 23030", "Bearing spacer",
               "Upper bearing 22230", "Locknut KM30", "Coupling hub, pump"]
import json  # noqa: E402
_m = json.loads((ROOT / "cad" / "masses.json").read_text())["parts"]
ROTOR_KG = sum(_m[n] for n in ROTOR_PARTS)
rotor_w = ROTOR_KG * G
f_ax = f1 + f2 - rotor_w
w()
w("Axial load (up positive), back-to-back impellers:")
table(["Part", "kN"], [
    ["Stage 1 (inlet faces up)", f"{f1/1000:+.1f}"],
    ["Stage 2 (inlet faces down), incl. interstage pressure on the shaft", f"{f2/1000:+.1f}"],
    [f"Rotor weight ({ROTOR_KG:.0f} kg from the CAD model)", f"{-rotor_w/1000:+.1f}"],
    ["Net", f"{f_ax/1000:+.1f}"],
])
w("The net is small, and **may reverse in service**: its sign depends on pressures behind the shrouds that only a test will give. "
  "The locating bearing is checked for +/- 10 kN.")
f_unb = 0.3 * 0.15 * omega ** 2
w(f"Unbalance from uneven wear: allow 300 g lost at 150 mm radius = {f_unb/1000:.1f} kN rotating.")

# ======================================================================
h("8. Shaft: stress, deflection and critical speed")
E = 200e9
rho_s = 7800.0


def segments():
    # (z_top, z_bot, OD, ID) in mm
    return [(p.Z_SHAFT_TOP, p.Z_COUPLING_BOT, p.COUPLING_D, 0),
            (p.Z_COUPLING_BOT, 565, 130, 0),
            (565, -28, p.BRG_BORE, p.SHAFT_ID),
            (-28, p.Z_SHAFT_HOLLOW_END, p.SHAFT_MID_D, p.SHAFT_ID),
            (p.Z_SHAFT_HOLLOW_END, p.Z_HUB1_TOP, p.NECK_D, 0),
            (p.Z_HUB1_TOP, p.Z_SLEEVE_TOP, p.BORE1_D, 0),
            (p.Z_SLEEVE_TOP, p.Z_SHAFT_END, p.BORE2_D, 0)]


def fem(kb, masses, loads=(), max_el=25.0):
    nodes = [p.Z_SHAFT_TOP]
    els = []
    for zt, zb, od, idd in segments():
        n = max(1, int(math.ceil((zt - zb) / max_el)))
        for i in range(n):
            els.append(((zt - zb) / n / 1000, od / 1000, idd / 1000))
            nodes.append(zt - (zt - zb) * (i + 1) / n)
    nn = len(nodes)
    K = np.zeros((2 * nn, 2 * nn)); M = np.zeros_like(K); F = np.zeros(2 * nn)
    for e, (ln, od, idd) in enumerate(els):
        I = math.pi * (od ** 4 - idd ** 4) / 64
        A = math.pi * (od ** 2 - idd ** 2) / 4
        ke = E * I / ln ** 3 * np.array([[12, 6*ln, -12, 6*ln], [6*ln, 4*ln*ln, -6*ln, 2*ln*ln],
                                         [-12, -6*ln, 12, -6*ln], [6*ln, 2*ln*ln, -6*ln, 4*ln*ln]])
        me = rho_s * A * ln / 420 * np.array([[156, 22*ln, 54, -13*ln], [22*ln, 4*ln*ln, 13*ln, -3*ln*ln],
                                              [54, 13*ln, 156, -22*ln], [-13*ln, -3*ln*ln, -22*ln, 4*ln*ln]])
        ix = [2*e, 2*e+1, 2*e+2, 2*e+3]
        K[np.ix_(ix, ix)] += ke; M[np.ix_(ix, ix)] += me

    def nd(z):
        return int(np.argmin([abs(n - z) for n in nodes]))
    for z in (p.BRG_UPPER_Z, p.BRG_LOWER_Z):
        K[2*nd(z), 2*nd(z)] += kb
    for z, mm, jd in masses:
        i = nd(z); M[2*i, 2*i] += mm; M[2*i+1, 2*i+1] += jd
    for z, f in loads:
        F[2*nd(z)] += f
    ev = np.linalg.eigvals(np.linalg.solve(M, K))
    wn = np.sqrt(np.sort(ev.real[ev.real > 1]))
    u = np.linalg.solve(K, F)
    return nodes, wn * 30 / math.pi, u, nd, K


def lumped(m_imp):
    # impeller + trapped/added liquid, diametral inertia m r^2/4; plus coupling half
    mm = m_imp + 9.0
    jd = mm * (p.D2 / 2000) ** 2 / 4
    return [(p.Z_C1, mm, jd), (p.Z_C2, mm, jd), (p.Z_C2 - 25, 6.0, 0.0), (700, 15.0, 0.05)]


M_IMP = 30.0
try:
    import json
    cad_mass = json.loads((ROOT / "cad" / "masses.json").read_text())
    M_IMP = max(cad_mass["parts"]["Impeller stage 1"], cad_mass["parts"]["Impeller stage 2"])
except (FileNotFoundError, KeyError):
    pass
w(f"Beam finite-element model of the shaft (2205 hollow bar {p.SHAFT_MID_D:.0f} OD x {p.SHAFT_ID:.0f} ID, "
  f"solid spigots), bearings as springs, impellers {M_IMP:.0f} kg each plus 9 kg of liquid. "
  "Ignores gyroscopic effect (which raises the first critical slightly) and frame rocking.")
w()
rows = []
for kb, label in ((1e8, "soft (1e8 N/m)"), (3e8, "expected (3e8 N/m)"), (1e12, "rigid")):
    _, cr, _, _, _ = fem(kb, lumped(M_IMP))
    rows.append([label, f"{cr[0]:.0f}", f"{p.N_RPM/cr[0]:.2f}"])
    if kb == 3e8:
        R["n_crit"] = float(cr[0])
    if kb == 1e8:
        R["n_crit_soft"] = float(cr[0])
table(["Bearing + housing stiffness", "First critical, rpm", "Run speed / critical"], rows)
w("Target: run below 0.75 of the first critical. Do not overspeed on the VSD above 1500 rpm. "
  "The mounting frame must be checked by bump test on the real build.")
Z_BUSH = (p.Z_CAV1_BOT + p.Z_CAV2_TOP) / 2
cases = {
    "Outlets opposed, 40 % mismatch, unbalance in phase (design)": [(p.Z_C1, f_rad + f_unb), (p.Z_C2, -0.6 * f_rad + f_unb)],
    "Everything in phase (should not happen)": [(p.Z_C1, f_rad + f_unb), (p.Z_C2, f_rad + f_unb)],
}
dcase = {}
for name, lc in cases.items():
    _, _, u, nd, _ = fem(3e8, lumped(M_IMP), lc)
    dcase[name] = [abs(u[2*nd(z)]) * 1000 for z in (p.Z_C1, Z_BUSH, p.Z_C2)]
# reactions and bending use the worst case
loads = cases["Everything in phase (should not happen)"]
nodes, _, u, nd, K = fem(3e8, lumped(M_IMP), loads)
# reactions and bending
rl = 3e8 * u[2*nd(p.BRG_LOWER_Z)]
ru = 3e8 * u[2*nd(p.BRG_UPPER_Z)]
F_LOW, F_UP = abs(rl), abs(ru)
M_low = sum(f * (p.BRG_LOWER_Z - z) / 1000 for z, f in loads)
od, idd = p.BRG_BORE / 1000, p.SHAFT_ID / 1000
Z_mod = math.pi * (od ** 4 - idd ** 4) / (32 * od)
sig = M_low / Z_mod / 1e6
tq = 1.5 * t_rated
tau_tip = 16 * tq / (math.pi * (p.BORE2_D / 1000) ** 3) / 1e6
kt = 3.0
M_1 = sum(f * (p.Z_HUB1_TOP - z) / 1000 for z, f in loads)
sig_sp = M_1 / (math.pi * 0.095 ** 3 / 32) / 1e6
sig_eq = math.sqrt((kt * max(sig, sig_sp)) ** 2 + 3 * (2.0 * tau_tip) ** 2)
table(["Check", "Value", "Limit"], [
    *[[f"Deflection at stage 1 / bush / stage 2. {k}",
       " / ".join(f"{x:.2f}" for x in v) + " mm", f"bush radial clearance {p.BUSH_CLR} mm; bush floats +/- 1 mm"]
      for k, v in dcase.items()],
    ["Bending moment at lower bearing", f"{M_low/1000:.1f} kN m", "-"],
    ["Bending stress at lower bearing seat", f"{sig:.0f} MPa", "-"],
    ["Bending stress at 95 mm seat", f"{sig_sp:.0f} MPa", "-"],
    ["Torsion at 80 mm tip, 150 % torque", f"{tau_tip:.0f} MPa", "-"],
    [f"Von Mises with Kt = {kt:.0f} and shear doubled for keyway", f"{sig_eq:.0f} MPa",
     "about 150 MPa corrected fatigue limit for 2205 in brine (ESTIMATE) -> "
     f"factor {150/sig_eq:.1f}"],
])
w("The shaft is sized by stiffness, not strength. In the all-in-phase case a rigid bush would rub, so the "
  "bush is a grooved sleeve carried in a rubber mount that lets it follow the shaft. "
  "Check to AS 1403 with real fillet details before machining.")
R.update(defl_bush=list(dcase.values())[0][1], defl_bush_worst=list(dcase.values())[1][1], F_low=F_LOW, F_up=F_UP)

# ======================================================================
h("9. Bearings")
brg = {"lower": {"C": 510e3, "label": "ESTIMATE"}, "upper": {"C": 850e3, "label": "ESTIMATE"}}
try:
    import json
    brg = json.loads((ROOT / "calcs" / "bearing.json").read_text())
except FileNotFoundError:
    pass
F_AX = 10000.0
w(f"Lower (non-locating): spherical roller 23030 CC/W33 ({p.BRG_BORE:.0f} x {p.BRG_OD:.0f} x {p.BRG_W:.0f}), "
  f"C = {brg['lower']['C']/1000:.0f} kN ({brg['lower']['label']}).")
w(f"Upper (locating, takes thrust both ways): spherical roller 22230 CC/W33 ({p.BRG_BORE:.0f} x {p.BRG_U_OD:.0f} x "
  f"{p.BRG_U_W:.0f}), C = {brg['upper']['C']/1000:.0f} kN ({brg['upper']['label']}).")
w()
w(f"Design thrust {F_AX/1000:.0f} kN, {F_AX/abs(f_ax):.1f} times the calculated {f_ax/1000:+.1f} kN.")
w()
rows = []
for name, key, fr, fa in (("Lower", "lower", F_LOW + 1000, 0.0), ("Upper", "upper", F_UP + 1000, F_AX)):
    e, y1, y2 = 0.24, 2.8, 4.2      # spherical roller, typical series values
    P = fr + y1 * fa if fa / fr <= e else 0.67 * fr + y2 * fa
    l10 = (brg[key]["C"] / P) ** (10 / 3) * 1e6 / (60 * p.N_RPM)
    rows.append([name, f"{fr/1000:.1f}", f"{fa/1000:.1f}", f"{P/1000:.1f}", f"{l10:,.0f}", f"{0.2*l10:,.0f}"])
    R["L10_" + key] = l10
table(["Bearing", "Fr kN", "Fa kN", "P kN", "L10 h", "L10 x 0.2 (dirty grease allowance)"], rows)
w("ISO 281 basic life, L10 = (C/P)^(10/3) x 10^6 / (60 n). The radial loads are the worst-case (in-phase) "
  "reactions plus 1 kN. The bearings are sized by shaft diameter; they will die from water and grit long before "
  "fatigue if the seals are neglected. Lightly loaded spherical rollers can skid, so check temperature on the "
  "prototype; a CARB toroidal roller is the alternative for the lower position.")

# ======================================================================
h("10. Casing pressure, studs and covers")
p_shut = H0 * sm * 1000 * G / 1e5
P_DES = 12.0
P_TEST = 18.0
w(f"Shut-off head at 1475 rpm about {H0:.0f} m -> {p_shut:.1f} bar on slurry. "
  f"**Design pressure {P_DES:.0f} bar, hydrotest {P_TEST:.0f} bar.** The VSD must be capped so that "
  "overspeed cannot exceed it.")
a_seal = math.pi / 4 * 0.497 ** 2
F_end = P_DES * 1e5 * a_seal
F_stud = F_end / p.STUD_N
A_s = 245.0
preload = 1.6 * F_stud
torque = 0.18 * preload * p.STUD_D / 1000
hoop = P_DES * 0.1 * (p.RING_OD / 2) / p.SHELL_T
a = 0.249
sig_c = 0.75 * P_DES * 1e5 * a ** 2 / (p.COVER_T / 1000) ** 2 / 1e6
defl_c = 0.695 * P_DES * 1e5 * a ** 4 / (E * (p.COVER_T / 1000) ** 3) * 1000
op = 9.0
table(["Check", "Value"], [
    ["End force inside O-ring (497 mm) at design pressure", f"{F_end/1000:.0f} kN"],
    [f"Load per stud ({p.STUD_N} x M{p.STUD_D:.0f} duplex)", f"{F_stud/1000:.1f} kN, {F_stud/A_s:.0f} MPa"],
    ["Preload to set (1.6 x load)", f"{preload/1000:.0f} kN, {preload/A_s:.0f} MPa; torque about {torque:.0f} N m with anti-seize (K = 0.18, ESTIMATE)"],
    ["Hoop stress in 12 mm shell ring", f"{hoop:.0f} MPa (2205 yield at least 450 MPa)"],
    [f"Flat cover {p.COVER_T:.0f} mm, simply supported plate, design pressure", f"{sig_c:.0f} MPa, centre deflection {defl_c:.2f} mm"],
    [f"Cover deflection at {op:.0f} bar working", f"{defl_c*op/P_DES:.2f} mm against {p.FRONT_CLR} mm front clearance"],
])
w("The covers have a central hole and are clamped, so simple plate theory is only indicative. "
  "**Get an FEA of the covers and nozzle penetrations before casting or cutting.** AS 1210 excludes pump "
  "casings from pressure-vessel registration (confirm wording), but it is good practice to design to it.")
R.update(p_des=P_DES, stud_torque=torque)

w()
w("**Front wear discs.** Pressure pushes a front disc away from its impeller, onto the jacking screws.")
r_o, r_i, t_c = 0.240, 0.090, p.DISC_CORE_T / 1000
p_disc_avg = 0.6 * H_STAGE * rho_g                       # ESTIMATE: average over the face
F_disc = p_disc_avg * math.pi * (r_o ** 2 - r_i ** 2)
D_pl = E * t_c ** 3 / (12 * (1 - 0.3 ** 2))
defl_disc = p_disc_avg * r_o ** 4 / (64 * D_pl) * 1000
table(["Check", "Value"], [
    ["Pressure force on one front disc (average 0.6 of stage pressure, ESTIMATE)", f"{F_disc/1000:.0f} kN"],
    ["Per jacking screw, 4 x M20", f"{F_disc/4000:.1f} kN, {F_disc/4/245:.0f} MPa"],
    [f"Order-of-size bow of a {p.DISC_CORE_T:.0f} mm core once jacked off the cover", f"about {defl_disc:.1f} mm"],
])
w("The bow is away from the impeller, so it costs efficiency rather than causing a rub. **Check by FEA.** "
  "Each front disc has four M12 draw studs with nuts outside its cover. They hold the disc on the jacking screws "
  "when the pump is stopped and pull it back after a clearance adjustment, against O-ring friction (not calculated).")
w()
k_rot = 0.5                                              # ESTIMATE: core rotation factor beside a shroud
ri_b, ro_b = 0.075, 0.240
F_seat = 0.5 * sm * 1000 * (k_rot * omega) ** 2 * math.pi / 2 * (ro_b ** 2 - ri_b ** 2) ** 2
w(f"**Back discs.** Pressure in the spinning cavity rises with radius, while the back of each disc is vented to the "
  f"pressure at its inner edge, so the net force pushes each back disc **onto** the diaphragm: about "
  f"{F_seat/1000:.0f} kN in service (swirl factor {k_rot}, ESTIMATE). Their screws and dowels only position them. "
  "This depends on the vent grooves on the back of each core: a trapped 4 bar behind a disc would be about 65 kN, far "
  "more than the fixings could hold. Keep the grooves clear and check them at every strip.")
F_bush = 4e5 * math.pi * (0.075 ** 2 - 0.0575 ** 2)
w(f"The interstage bush carries about {F_bush/1000:.1f} kN upward (4 bar, ESTIMATE). A shoulder in the diaphragm "
  "takes it; a circlip below stops the bush dropping and a lug stops it turning.")

# ======================================================================
h("11. Sealing - no gland water, no mechanical seal in the slurry")
w("- The shaft leaves the pressure parts only through the stage 1 inlet, which is at sump pressure. "
  "There is nothing to seal there.")
w("- Casing joints are static EPDM O-rings; the outlet inserts have flat gaskets both sides; the jacking screws "
  "and draw studs through the bottom cover have sealed washers and sealing nuts; the back disc screws go in with sealant. "
  "None of these has been pressure tested.")
w("- Between stages there is a throttle bush. It leaks by design, from stage 2 back to stage 1, inside the casing.")


table(["Bush radial clearance, mm", "Leakage, L/s"],
      [[c, f"{leak(c):.1f}"] for c in (p.BUSH_CLR, 0.8, 1.2)])
R["leak_new"] = leak(p.BUSH_CLR)
w("So bush wear costs flow and efficiency: replace the sleeve and bush when clearance passes about 1.2 mm.")
w("- Bearings sit at the top in a sealed grease housing with a labyrinth, V-ring and flinger. The lower seal "
  f"is {-124 - p.Z_WATER_MAX:.0f} mm above the highest permitted water level (z = {p.Z_WATER_MAX:.0f}). "
  "Fit a high level trip: flooding the seal will kill the bearing.")

# ======================================================================
h("12. Wear: where first, expected life, take-up")
w("There is no published wear data for this pump. These are ESTIMATES scaled from mill-duty experience "
  "(tip speed about 26 m/s; wear goes roughly with speed^2.5-3 and with solids concentration). "
  "Treat them as a factor of three either way until tested.")
w()
table(["Order", "Part", "20 % solids, h", "5 % solids, h", "How it is taken up or replaced"], [
    ["1", "Outlet throat inserts (tongue)", "800 - 2,500", "2,500 - 8,000", "Unbolt from outside; casing stays shut"],
    ["2", "Interstage sleeve and bush", "1,500 - 4,000", "4,000 - 10,000", "Slide-off sleeve, pressed bush"],
    ["3", "Front wear discs", "1,500 - 4,000", "4,000 - 10,000", f"Jacking screws close up to {p.DISC_TRAVEL:.0f} mm; then replace"],
    ["4", "Impellers (A49-type iron)", "2,000 - 4,000", "5,000 - 12,000", "Slide off, puller holes"],
    ["5", "Ring liners (rubber on steel)", "3,000 - 8,000", "8,000 - 20,000", "Lift out with the shell ring"],
    ["6", "Back discs, crossover bends", "4,000 - 10,000", "10,000 +", "Lift out discs; unbolt spools"],
])
w("Reducing speed to suit a lower system head is the cheapest life extension available: 10 % less speed "
  "gives roughly 25 to 30 % less wear rate.")

# ======================================================================
h("13. Stirring jet off the discharge")
w("Stage 1 draws from above and the intake window sill is about "
  f"{(p.Z_COVER1_TOP + 16 - (z_bottom - floor_clear))/1000:.1f} m above the floor, so settled sand has to be lifted to it. "
  "A nozzle tapped off the discharge does that. It is **not free**: every litre through the jet is a litre not delivered.")
w()
d_j, d_line, CD_J = p.JET_NOZZLE_D / 1000, 0.040, 0.95
a_j, a_l = math.pi * d_j ** 2 / 4, math.pi * d_line ** 2 / 4
K_line = 0.02 * 1.6 / d_line + 0.6 + 0.6          # pipe, two bends, open pinch valve (ESTIMATE)


def jet_flow(head):
    # head = CD-reduced velocity head at the nozzle plus line loss
    return math.sqrt(2 * G * head / (1 / (CD_J * a_j) ** 2 + K_line / a_l ** 2))


def pump_head(q):
    return float(np.interp(q, qs, h_slurry))


def line_flow(h_at_pump):
    return p.Q_DUTY * (max(h_at_pump - H_STATIC, 0) / h_fr) ** (1 / 1.85)


lo, hi = 0.001, 0.036
for _ in range(60):
    qt = (lo + hi) / 2
    hh = pump_head(qt)
    if line_flow(hh) + jet_flow(hh) > qt:
        lo = qt
    else:
        hi = qt
q_j, q_l = jet_flow(pump_head(qt)), line_flow(pump_head(qt))
p_jet = sm * 1000 * G * qt * pump_head(qt) / (float(np.interp(qt, qs, eta_q)) * HR) / 1000 + p_mech
v_j = q_j / a_j
table(["With the jet valve open (example system)", "Value"], [
    ["Nozzle bore (passes 10 mm)", f"{p.JET_NOZZLE_D:.0f} mm, tungsten carbide"],
    ["Total pump flow", f"{qt*1000:.1f} L/s at {pump_head(qt):.0f} m"],
    ["Jet flow", f"{q_j*1000:.1f} L/s at {v_j:.0f} m/s"],
    ["Flow still delivered", f"{q_l*1000:.1f} L/s (from {p.Q_DUTY*1000:.0f})"],
    ["Shaft power", f"{p_jet:.1f} kW against {p.MOTOR_KW*derate:.0f} kW usable"],
    ["Free-jet speed 1 m from the nozzle (6 d u0 / x)", f"{6*d_j*v_j:.1f} m/s"],
])
w(f"**Run it in bursts, not continuously:** about 60 s before stopping and after starting, and on a timer "
  "(ASSUMED; set on site). A bed of sand kills a jet quickly and the floor area it keeps clean is not something "
  "this calculation can give: test it in the real sump shape. The jet line also wears and can block.")
R.update(jet_q=q_j * 1000, jet_line_q=q_l * 1000, jet_power=p_jet)

# ======================================================================
h("14. Tilting, lifting and the tilt lock")
st = json.loads((ROOT / "cad" / "strip.json").read_text())
moms = [m_[2] for m_ in st["moment_while_stripping_Nm"]]
m_max = max(abs(x) for x in moms)
table(["Item", "Value"], [
    ["Mass carried on the trunnions, complete", f"{st['rotating_mass_kg']} kg"],
    ["Centre of gravity below the tilt axis (upright)", f"{-st['cg_above_trunnion_mm']} mm, so it hangs stable"],
    ["Moment to hold it horizontal, complete", f"{abs(moms[0])/1000:.1f} kN m, wet end wants to drop"],
    ["Moment with the wet end stripped", f"{moms[-1]/1000:.1f} kN m the other way: **motor end wants to drop**"],
    ["Shear per 24 mm lock pin, 2 pins at 115 radius, worst case", f"{m_max/0.115/2/1000:.1f} kN, {m_max/0.115/2/452:.0f} MPa"],
    ["Same with one pin taking it all", f"{m_max/0.115/1000:.1f} kN, {m_max/0.115/452:.0f} MPa"],
    ["Bending in 80 mm trunnion, 207 mm arm", f"{st['rotating_mass_kg']*G/2*0.207/(math.pi*0.08**3/32)/1e6:.0f} MPa"],
])
top = max(c for _, _, c in st["cg_above_trunnion_upright_mm"])
w("The balance reverses when the bottom cover and discs come off. Upright with the wet end off and the motor on, "
  f"the centre of gravity is about {top} mm ABOVE the tilt axis: it will go over if the pins are pulled. "
  "Rules: never pull a lock pin with the pump horizontal; put a stand under the motor end before stripping; "
  "keep the crane hooked on until both pins are in; take the motor off before pulling the pins. "
  "These figures come from CAD masses with an estimated motor mass: weigh the real thing. Lifting lugs, trunnions, "
  "keepers and welds need a proper lifting design and proof load by an engineer.")

# ======================================================================
(ROOT / "04_calculations.md").write_text(
    "# Calculations - two-stage back-to-back sealless cantilever pump\n\n"
    "Paper design. Nothing here has been built or tested. Needs checking and sign-off by a qualified engineer.\n"
    "Every figure is calculated by `calcs/design.py` from `cad/params.py`; assumptions are labelled.\n"
    + "\n".join(OUT) + "\n")
import json  # noqa: E402
(ROOT / "calcs" / "results.json").write_text(json.dumps({k: float(v) for k, v in R.items()}, indent=1))
for k, v in R.items():
    print(f"{k:28s} {v:.4g}")

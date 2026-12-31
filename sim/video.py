"""Turn the mid-passage slices of the turning (sliding mesh) run into a video.

python video.py CASE_DIR OUT_DIR
Left: water speed, with white streaks that drift with the computed water movement in the slice.
Right: static pressure as metres of water above the inlet.
The white streaks are massless tracers following the computed water velocity within the slice.
They are not sand.
"""
import glob
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import vtk
from matplotlib.collections import LineCollection
from PIL import Image
from vtk.util.numpy_support import vtk_to_numpy

CASE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
OMEGA = 154.462
G = 9.81
files = sorted(glob.glob(str(CASE / "postProcessing/mid/*/plane.vt*")), key=lambda f: float(Path(f).parent.name))
times = [float(Path(f).parent.name) for f in files]
dt_frame = float(np.median(np.diff(times)))
per_rev = int(round(2 * math.pi / OMEGA / dt_frame))


H = 0.0012
X0, X1, Y0, Y1 = -0.235, 0.315, -0.235, 0.42
NX, NY = int((X1 - X0) / H) + 1, int((Y1 - Y0) / H) + 1
ZPLANE = None
GRID = None


def make_grid(z):
    g = vtk.vtkImageData()
    g.SetOrigin(X0, Y0, z)
    g.SetSpacing(H, H, 1.0)
    g.SetDimensions(NX, NY, 1)
    return g


def read(path):
    r = vtk.vtkXMLPolyDataReader() if path.endswith(".vtp") else vtk.vtkPolyDataReader()
    r.SetFileName(path)
    if not path.endswith(".vtp"):
        r.ReadAllScalarsOn()
        r.ReadAllVectorsOn()
        r.ReadAllFieldsOn()
    r.Update()
    global GRID
    if GRID is None:
        GRID = make_grid(r.GetOutput().GetPoints().GetPoint(0)[2])
    # resample on to a regular grid: robust, and the grid marks which points are in water
    probe = vtk.vtkProbeFilter()
    probe.SetInputData(GRID)
    probe.SetSourceData(r.GetOutput())
    probe.ComputeToleranceOff()
    probe.SetTolerance(2e-4)
    probe.Update()
    d = probe.GetOutput().GetPointData()
    ok = vtk_to_numpy(d.GetArray("vtkValidPointMask")).astype(bool).reshape(NY, NX)
    u = vtk_to_numpy(d.GetArray("U")).astype(float).reshape(NY, NX, 3)
    pr = vtk_to_numpy(d.GetArray("p")).astype(float).reshape(NY, NX)
    return ok, u, pr


rng = np.random.default_rng(1)


def seed(n, ok):
    """Random points spread evenly through the water in the slice."""
    j, i = np.nonzero(ok)
    k = rng.integers(0, len(i), n)
    return np.c_[X0 + H * (i[k] + rng.uniform(-0.5, 0.5, n)), Y0 + H * (j[k] + rng.uniform(-0.5, 0.5, n))]


def sample(field, pts):
    """Bilinear interpolation; NaN wherever a corner is not water."""
    ok, val = field
    fx, fy = (pts[:, 0] - X0) / H, (pts[:, 1] - Y0) / H
    i = np.clip(np.floor(fx).astype(int), 0, NX - 2)
    j = np.clip(np.floor(fy).astype(int), 0, NY - 2)
    ax_, ay_ = (fx - i)[:, None], (fy - j)[:, None]
    out = ((val[j, i] * (1 - ax_) + val[j, i + 1] * ax_) * (1 - ay_)
           + (val[j + 1, i] * (1 - ax_) + val[j + 1, i + 1] * ax_) * ay_)
    good = ok[j, i] & ok[j, i + 1] & ok[j + 1, i] & ok[j + 1, i + 1]
    out[~good] = np.nan
    return out


def advect(pts, age, life, ok, u):
    """Move dots through one frame interval. A dot that would enter a vane is carried round with it."""
    field = (ok, u[:, :, :2])
    nsub = 6
    h = dt_frame / nsub
    for _ in range(nsub):
        a = sample(field, pts)
        b = sample(field, pts + 0.5 * h * np.nan_to_num(a))
        b = np.where(np.isnan(b), a, b)
        new = pts + h * b
        bad = np.isnan(sample(field, np.nan_to_num(new))).any(1) | np.isnan(new).any(1)
        c, s = math.cos(OMEGA * h), math.sin(OMEGA * h)
        rot = pts @ np.array([[c, s], [-s, c]])
        rot[np.hypot(pts[:, 0], pts[:, 1]) > 0.175] = pts[np.hypot(pts[:, 0], pts[:, 1]) > 0.175]
        new[bad] = rot[bad]
        pts = new
    age = age + 1
    gone = (pts[:, 1] > 0.41) | (age > life)
    pts[gone], age[gone] = seed(int(gone.sum()), ok), 0
    return pts, age, gone


# tracers: warm up on the last revolution so they have settled into the flow
last = [read(f) for f in files[-per_rev:]]
N, TAIL = 1100, 4
pts = seed(N, last[0][0])
life = rng.integers(20, 70, N)
age = rng.integers(0, 20, N)
trail = np.repeat(pts[None], TAIL, axis=0)


def step(ok, u):
    global pts, age, trail
    pts, age, gone = advect(pts, age, life, ok, u)
    trail = np.roll(trail, -1, axis=0)
    trail[-1] = pts
    trail[:, gone] = pts[gone]


for ok, u, _pr in last:
    step(ok, u)

gx, gy = np.meshgrid(X0 + H * np.arange(NX), Y0 + H * np.arange(NY))
radius = np.hypot(gx, gy)
# pressure reference: static pressure at the inlet face = inlet total pressure less its velocity head
rows = [ln.split() for f in glob.glob(str(CASE / "postProcessing/inH/*/*.dat")) for ln in open(f) if ln[0] != "#"]
v_in = 0.020 / (math.pi * (0.090 ** 2 - 0.060 ** 2))
p_ref = float(np.mean([float(r[1]) for r in rows[-360:]])) - 0.5 * v_in ** 2
# The sliding-mesh solver makes the whole pressure field jump up and down from step to step (numerical
# noise, mostly at the inlet end). Hold the casing's level at its average over the revolution.
casing = (radius > 0.18) & (radius < 0.21)
level = [float(pr[ok & casing].mean()) for ok, _u, pr in last]
mean_level = float(np.mean(level))
# the same noise ramps along the outlet pipe, so the pipe is shown at its average over the revolution
pipe = (gy > 0.0) & (radius > 0.216)
pipe_mean = np.mean([pr for _ok, _u, pr in last], axis=0)
EXT = (X0 - H / 2, X0 + H * (NX - 0.5), Y0 - H / 2, Y0 + H * (NY - 0.5))

frames = []
for i in range(2 * per_rev):
    ok, u, pr = last[i % len(last)]
    speed = np.ma.masked_array(np.sqrt((u ** 2).sum(2)), ~ok)
    shown = np.where(pipe, pipe_mean, pr - level[i % len(last)] + mean_level)
    head = np.ma.masked_array((shown - p_ref) / G, ~ok)
    fig, ax = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100, facecolor="#10141a")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.11, wspace=0.03)
    for a, val, vmax, cmap, label, title in (
            (ax[0], speed, 28, "viridis", "water speed, m/s", "Water movement"),
            (ax[1], head, 50, "inferno", "static pressure, metres of water above inlet", "Pressure build-up")):
        a.set_facecolor("#3a424e")
        im = a.imshow(val, origin="lower", extent=EXT, interpolation="bilinear", cmap=cmap,
                      vmin=-5 if a is ax[1] else 0, vmax=vmax)
        a.set_aspect("equal")
        a.set_xlim(-0.235, 0.315)
        a.set_ylim(-0.235, 0.42)
        a.set_xticks([])
        a.set_yticks([])
        a.set_title(title, color="white", fontsize=13)
        cax = a.inset_axes([0.08, -0.06, 0.84, 0.028])
        cb = fig.colorbar(im, cax=cax, orientation="horizontal")
        cb.set_label(label, color="white")
        cb.ax.tick_params(colors="white", labelsize=8)
    ax[0].add_collection(LineCollection(np.swapaxes(trail, 0, 1), colors="white", linewidths=0.9, alpha=0.75))
    ax[0].scatter(pts[:, 0], pts[:, 1], s=2.5, c="white", linewidths=0)
    # vanes and walls drawn over the streaks so nothing appears to pass through metal
    solid = np.zeros((NY, NX, 4))
    solid[~ok] = (0x3a / 255, 0x42 / 255, 0x4e / 255, 1.0)
    ax[0].imshow(solid, origin="lower", extent=EXT, zorder=3, interpolation="nearest")
    ax[0].annotate("outlet", (0.13, 0.39), color="white", ha="center", fontsize=11, zorder=4)
    ax[0].annotate("", xy=(0.185, 0.39), xytext=(0.155, 0.39), zorder=4, arrowprops=dict(arrowstyle="->", color="white"))
    ax[0].annotate("shaft", (0, 0), color="white", ha="center", va="center", fontsize=10, zorder=4)
    fig.suptitle("Stage 1 only, clean water, 20 L/s, 1475 rpm, turning anticlockwise, seen from above, "
                 "slowed about 150 times\nComputer simulation of a paper design. Not a test. No sand. Pressure smoothed to remove solver noise.",
                 color="white", fontsize=12)
    fig.canvas.draw()
    frames.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()))
    plt.close(fig)
    step(ok, u)

png = OUT / "frames"
png.mkdir(exist_ok=True)
for i, f in enumerate(frames):
    f.save(png / f"f{i:04d}.png")
frames[per_rev // 2].save(OUT / "still.png")
small = [f.resize((960, 540), Image.LANCZOS).quantize(colors=200, method=Image.MEDIANCUT) for f in frames[:per_rev]]
small[0].save(OUT / "stage1_running.gif", save_all=True, append_images=small[1:], duration=50, loop=0,
              optimize=True)
print(f"casing static head above inlet {(mean_level - p_ref) / G:.1f} m")
print(f"{len(frames)} frames, {per_rev} per revolution")

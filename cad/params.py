"""Single source of dimensions for both the calculations and the CAD model.

Units: mm unless a name says otherwise. z is up; z = 0 is the lower bearing
centreline; the shaft axis is the z axis.
"""

# ---- duty (placeholder targets, plus stated assumptions) ----------
Q_DUTY = 0.020          # m3/s
H_DUTY = 60.0           # m of slurry, total head
CW = 20.0               # % solids by weight, design maximum
SG_SOLIDS = 2.65
RHO_LIQUID = 1056.0     # kg/m3, 100 g/L NaCl at 45 C (computed correlation)
D50_UM = 1000.0         # ASSUMED median particle size
D_MAX = 10.0            # mm
P_VAPOUR = 9590.0       # Pa, water at 45 C
T_AMB = 45.0

# ---- drive ----------------------------------------------------------------
N_RPM = 1475.0
MOTOR_KW = 45.0
MOTOR_MASS = 330.0      # kg, ESTIMATE for a 45 kW 4-pole IEC 225M
MOTOR_FRAME_H = 225.0

# ---- impellers ------------------------------------------------------------
D2 = 340.0              # outer diameter
B2 = 18.0               # outlet width (passage)
BETA2 = 30.0            # deg, outlet vane angle from tangent
Z_VANES = 4
T_VANE = 12.0
T_SHROUD_F = 12.0
T_SHROUD_B = 14.0
POV_H = 7.0             # pump-out vane height, both shrouds
EYE1_D = 172.0          # stage 1 eye (shaft passes through it)
EYE2_D = 172.0          # stage 2 eye; must leave a 10 mm passage round hub and retainer
HUB1_D = 140.0
HUB2_D = 120.0
BORE1_D = 95.0          # deliberately different so impellers cannot swap
BORE2_D = 80.0
RETAINER_D = 104.0

IMP_W = T_SHROUD_F + B2 + T_SHROUD_B          # 44
FRONT_CLR = 1.5         # axial clearance, pump-out vane tip to disc

# ---- casing stack ---------------------------------------------------------
CAV_W = IMP_W + 2 * POV_H + 2 * FRONT_CLR     # 61 cavity width
D3 = 430.0              # ring liner bore (concentric casing)
RING_T = 25.0           # ring liner thickness incl. steel backing
RING_OD = D3 + 2 * RING_T                     # 480
SHELL_T = 12.0
SHELL_OD = RING_OD + 2 * SHELL_T              # 504
COVER_OD = 620.0
STUD_PCD = 570.0
STUD_D = 20.0
# 180-degree symmetric except one stud (312 instead of 305): plates only fit one way
STUD_ANGLES = (0, 58, 90, 125, 155, 180, 238, 270, 312, 335)
STUD_N = len(STUD_ANGLES)
COVER_T = 28.0
DISC_T = 18.0           # wear disc: rubber on the wet face only, steel core behind
DISC_CORE_T = 12.0
DISC_TRAVEL = 5.0       # take-up of the front discs
FRONT_RUBBER_D = 429.0  # front disc wet face; runs inside the liner bore
DIAPH_T = 24.0          # interstage diaphragm core between the two back discs
THROAT_D = 50.0         # tangential outlet insert bore
DISCH_D = 92.0          # crossover / riser bore (rubber lined DN100)
PIPE_OD = 114.3
SLEEVE_OD = 115.0       # interstage sleeve
BUSH_CLR = 0.6          # radial clearance, grooved bush on a rubber mount
BUSH_L = 60.0

# ---- z stations (top down) -------------------------------------------------
Z_COVER1_TOP = -900.0
Z_COVER1_BOT = Z_COVER1_TOP - COVER_T
Z_DISC1_TOP = Z_COVER1_BOT
Z_CAV1_TOP = Z_DISC1_TOP - DISC_T
Z_CAV1_BOT = Z_CAV1_TOP - CAV_W
Z_BACK1_BOT = Z_CAV1_BOT - DISC_T
Z_DIAPH_BOT = Z_BACK1_BOT - DIAPH_T
Z_CAV2_TOP = Z_DIAPH_BOT - DISC_T
Z_CAV2_BOT = Z_CAV2_TOP - CAV_W
Z_DISC2_BOT = Z_CAV2_BOT - DISC_T
Z_COVER2_BOT = Z_DISC2_BOT - COVER_T
Z_C1 = (Z_CAV1_TOP + Z_CAV1_BOT) / 2          # stage 1 centre plane
Z_C2 = (Z_CAV2_TOP + Z_CAV2_BOT) / 2          # stage 2 centre plane

# ---- shaft and bearings ----------------------------------------------------
BRG_LOWER_Z = 0.0
BRG_UPPER_Z = 500.0
BRG_BORE = 150.0        # both seats; bearings both fitted from the drive end
BRG_OD = 225.0          # lower, non-locating: 23030 CC/W33 (150 x 225 x 56)
BRG_W = 56.0
BRG_U_OD = 270.0        # upper, locating: 22230 CC/W33 (150 x 270 x 73)
BRG_U_W = 73.0
TRUNNION_Z = 120.0      # tilt axis, a little above the centre of gravity
SHAFT_MID_D = 170.0     # hollow bar, below the lower bearing
SHAFT_ID = 100.0        # hollow bar bore
Z_SHAFT_HOLLOW_END = -870.0
NECK_D = 120.0          # shaft through the stage 1 eye
Z_HUB1_TOP = -946.0     # shoulder for impeller 1
Z_SLEEVE_TOP = -998.5   # impeller 1 hub face
Z_HUB2_TOP = -1065.0    # impeller 2 hub face
Z_SHAFT_END = -1112.0
COUPLING_D = 80.0
Z_COUPLING_BOT = 640.0
Z_SHAFT_TOP = 750.0

# ---- frame and pipework ----------------------------------------------------
DECK_Z = TRUNNION_Z - 650.0     # top of deck frame (sets working height; the frame may be awash)
Z_WATER_MIN = Z_COVER1_TOP + 250.0   # keeps the stage 1 inlet covered
Z_WATER_MAX = -300.0            # splash margin below the lower bearing seal at z = -124
XOVER_Y = 586.0                 # plan offset of the downcomer and riser
Z_XOVER_JOINT = -1175.0         # flange between the two crossover spools
Z_XOVER_LOW = -1365.0           # centreline of the bottom run
JET_NOZZLE_D = 16.0             # stirring jet; must pass 10 mm stones
Z_JET_TAP = 0.0          # centreline of the jet tapping on the riser
Z_JET_END = -1390.0      # nozzle joint

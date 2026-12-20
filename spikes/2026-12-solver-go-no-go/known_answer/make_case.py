"""Write an SU2 case for the 2D plate oscillating along x in still air.

Usage: python3 make_case.py <inc|comp> <KC> <mesh.su2> <cycles> <steps_per_cycle> <out.cfg>
Forces are reported in newtons per metre of span (reference force 1 N).
"""

import math
import sys
from pathlib import Path

WIDTH = 0.04
PERIOD = 0.5
RHO = 1.177
MU = 1.846e-5

COMMON = """
KIND_TURB_MODEL= NONE
MATH_PROBLEM= DIRECT
RESTART_SOL= NO
TIME_DOMAIN= YES
TIME_MARCHING= DUAL_TIME_STEPPING-2ND_ORDER
TIME_STEP= {dt}
MAX_TIME= {tmax}
TIME_ITER= {nsteps}
INNER_ITER= {inner}
GRID_MOVEMENT= RIGID_MOTION
MOTION_ORIGIN= 0.0 0.0 0.0
PLUNGING_OMEGA= {omega} 0.0 0.0
PLUNGING_AMPL= {ampl} 0.0 0.0
MARKER_HEATFLUX= ( plate, 0.0 )
MARKER_FAR= ( farfield )
MARKER_MONITORING= ( plate )
MARKER_PLOTTING= ( plate )
MESH_FILENAME= {mesh}
MESH_FORMAT= SU2
TABULAR_FORMAT= CSV
CONV_FILENAME= history
OUTPUT_FILES= ( RESTART )
OUTPUT_WRT_FREQ= 10000000
HISTORY_OUTPUT= ( ITER, RMS_RES, REL_RMS_RES, AERO_COEFF )
NUM_METHOD_GRAD= WEIGHTED_LEAST_SQUARES
MUSCL_FLOW= YES
SLOPE_LIMITER_FLOW= NONE
TIME_DISCRE_FLOW= EULER_IMPLICIT
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-4
LINEAR_SOLVER_ITER= 10
CONV_RESIDUAL_MINVAL= -3
CONV_STARTITER= 3
SCREEN_WRT_FREQ_INNER= 1000
SCREEN_WRT_FREQ_TIME= 50
REF_AREA= 2.0
REF_LENGTH= 1.0
"""

INC = """
SOLVER= INC_NAVIER_STOKES
INC_DENSITY_MODEL= CONSTANT
INC_ENERGY_EQUATION= NO
INC_DENSITY_INIT= {rho}
INC_VELOCITY_INIT= ( 0.0, 0.0, 0.0 )
INC_NONDIM= REFERENCE_VALUES
INC_DENSITY_REF= 1.0
INC_VELOCITY_REF= 1.0
INC_TEMPERATURE_REF= 1.0
VISCOSITY_MODEL= CONSTANT_VISCOSITY
MU_CONSTANT= {mu}
CONV_NUM_METHOD_FLOW= FDS
CFL_NUMBER= 50.0
CONV_FIELD= REL_RMS_PRESSURE
"""

# The settings of cases/flat_air_compressible.cfg. The reference force is made 1 N per metre by
# choosing MACH_MOTION so that 0.5 * rho * (M a)^2 * REF_AREA = 1 with REF_AREA = 2.
COMP = """
SOLVER= NAVIER_STOKES
MACH_NUMBER= 1e-9
REF_DIMENSIONALIZATION= DIMENSIONAL
FREESTREAM_TEMPERATURE= 300.0
FREESTREAM_PRESSURE= 101325.0
INIT_OPTION= TD_CONDITIONS
FREESTREAM_OPTION= TEMPERATURE_FS
LOW_MACH_PREC= YES
MIN_ROE_TURKEL_PREC= 0.01
MAX_ROE_TURKEL_PREC= 0.2
MACH_MOTION= {mach_motion}
CONV_NUM_METHOD_FLOW= ROE
CFL_NUMBER= 10.0
CONV_FIELD= REL_RMS_DENSITY
"""


def main(argv):
    kind, kc, mesh, cycles, spc, out = (
        argv[1],
        float(argv[2]),
        argv[3],
        int(argv[4]),
        int(argv[5]),
        argv[6],
    )
    ampl = kc * WIDTH / (2 * math.pi)
    omega = 2 * math.pi / PERIOD
    common = COMMON.format(
        dt=PERIOD / spc,
        tmax=cycles * PERIOD,
        nsteps=cycles * spc,
        inner=80,
        omega=omega,
        ampl=ampl,
        mesh=mesh,
    )
    if kind == "inc":
        body = INC.format(rho=RHO, mu=MU)
    else:
        rho = 101325.0 / (287.058 * 300.0)
        sound = math.sqrt(1.4 * 287.058 * 300.0)
        body = COMP.format(mach_motion=math.sqrt(1.0 / rho) / sound)
    head = f"% 2D plate, D = {WIDTH} m, T = {PERIOD} s, KC = {kc}, amplitude {ampl:.5f} m, peak speed {ampl * omega:.4f} m/s\n"
    Path(out).write_text(head + body + common)
    beta = WIDTH**2 * RHO / (MU * PERIOD)
    print(f"{out}: KC {kc}, beta {beta:.0f}, Re {kc * beta:.0f}, amplitude {ampl * 1e3:.2f} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

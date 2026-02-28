import sys
import os

# Path to the directory where the file is located
file_path = "/home/wolframmartens/Papers/ECC2025/python"

# Add the directory to sys.path
sys.path.append(file_path)

from line_profiler import LineProfiler
from nl_filter.galerkin_sol import MVBEval, UVBEval
from nl_filter.filter_tools import GalerkinFilter, ParticleFilter
from distance_measurement_static_eval_const_vel import main
import distance_measurement_static_eval
lp = LineProfiler()
lp.add_function(distance_measurement_static_eval.main)
lp.add_function(MVBEval.__init__)
lp.add_function(UVBEval.__init__)
lp.add_function(GalerkinFilter.process_measurements)
lp.add_function(GalerkinFilter.predict)
lp.add_function(ParticleFilter.predict)

lp_wrapper = lp(main)
lp_wrapper()
lp.print_stats()


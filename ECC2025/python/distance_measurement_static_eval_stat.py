import sys
import numpy as np
import shutil
import plot_data_from_file as plot_data
import distance_measurement_static_eval


def main(run_filter=False):
    N_vec_values=[[10, 10], [12, 12]]
    # N_vec_values=[]

    # N_particles_values=[2000, 4000]
    N_particles_values=[1000, 2000]
    # N_particles_values=[2000]
    
    scenario_rel_path = "python/scenarios/distance_measurement_static_eval_stat.yaml"
    
    print(run_filter)

    seeds = np.arange(2)
    
    # Run filter (if needed)
    for seed in seeds:
        distance_measurement_static_eval.main(scenario_rel_path=scenario_rel_path,
                                                  N_vec_values=N_vec_values,
                                                  N_particles_values=N_particles_values,
                                                  seed=seed,
                                                  pdf_data_save_time_delta=100,
                                                  polar_pdf_data_save_time_delta=10)
        # Copy pickle
        shutil.copy("python/generated_data/distance_measurement_static_eval/recorded_data_stat.pkl",
                    "python/generated_data/distance_measurement_static_eval/recorded_data_stat_{}.pkl".format(seed))
    
    num_seeds = 2
    seeds = np.arange(num_seeds)
    plot_seed = num_seeds - 1
    label_maps = {"pf_" + str(i): "N^{\\mathrm{pf}}=" + str(N) for i, N in enumerate(N_particles_values)}
    label_maps = label_maps | {"gal_" + str(i): "N_l^{\\mathrm{gal}}=" + str(N[0]) for i, N in enumerate(N_vec_values)}
    label_maps = label_maps | {"def": "ref"}
    plot_times = np.arange(0, 100, 10)

    plot_data.distance_measurement_static_eval(scenario_rel_path, seeds, plot_seed, plot_times, label_maps)
    
if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_filter = int(sys.argv[1])
    else:
        run_filter = True
    main(run_filter=run_filter)
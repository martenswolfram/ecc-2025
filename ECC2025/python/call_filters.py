import nl_filter_apps.run_filters as run_filters

# # Coupled vdp
# run_filters.main(plot_online=False, scenario_rel_path="python/scenarios/coupled_van_der_pol_w_meas.yaml")
# run_filters.main(plot_online=False, scenario_rel_path="python/scenarios/coupled_van_der_pol_wo_meas.yaml")

# Distance measurement
run_filters.main(plot_online=True, scenario_rel_path="python/scenarios/distance_measurement_moving.yaml")
pass
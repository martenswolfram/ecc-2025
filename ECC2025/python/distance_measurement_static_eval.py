import numpy as np
import copy as cp
from matplotlib import pyplot as plt
import nl_filter.scenario_tools as sct
import nl_filter.system_tools as syst
import nl_filter.eval_tools as et
import nl_filter.galerkin_basis as glb
import nl_filter.galerkin_sol as gls
import nl_filter.filter_tools as flt
import nl_filter.monte_carlo_tools as mct
import nl_filter.simulation_tools as smt

import pdf_plotter.config_tools as plt_ct
import pdf_plotter.plot_tools as plt_plt

def save_polar_densities(range_filter,
                         particle_filter_vec,
                         galerkin_filter_vec,
                         num_distances_gal,
                         num_angles,
                         t,
                         data_mgr: et.DataManager):

    distance_pdf = {}
    azimuth_pdf = {}

    # Range filter
    azimuth_range = np.linspace(0, 2 * np.pi, num_angles)
    distance_range, distance_pdf_df = range_filter.get_current_distance_pdf()
    distance_pdf["df"] = et.PdfData([distance_range], distance_pdf_df)
    azimuth_pdf["df"] = et.PdfData([azimuth_range],
                                   np.ones_like(azimuth_range) / (2 * np.pi))

    distance_tvd = {}
    azimuth_tvd = {}

    # Particle filters
    for i_pf, particle_filter in enumerate(particle_filter_vec):
        particle_filter: flt.ParticleFilter
        name = 'pf_' + str(i_pf)
        distance_pdf[name] = et.PdfData(
            [distance_range],
            particle_filter.marginal_distance_density(distance_range))
        azimuth_pdf[name] = et.PdfData(
            [azimuth_range],
            particle_filter.marginal_azimuth_density(azimuth_range))
        distance_tvd[name] = et.compute_total_variation_distance_1d(
            distance_range, distance_pdf["df"].data, None, distance_pdf[name].data)
        azimuth_tvd[name] = et.compute_total_variation_distance_1d(
            azimuth_range, azimuth_pdf["df"].data, None, azimuth_pdf[name].data)

    # Galerkin filters
    for i_gal, galerkin_filter in enumerate(galerkin_filter_vec):
        galerkin_filter: flt.GalerkinFilter
        name = "gal_" + str(i_gal)
        distance_range_gal = np.linspace(0, distance_range[-1], num_distances_gal)
        distance_pdf[name] = et.PdfData(
            [distance_range_gal],
            galerkin_filter.marginal_distance_density(distance_range_gal))
        azimuth_pdf[name] = et.PdfData(
            [azimuth_range],
            galerkin_filter.marginal_azimuth_density(azimuth_range))
        distance_tvd[name] = et.compute_total_variation_distance_1d(
            distance_range, distance_pdf["df"].data, distance_range_gal, distance_pdf[name].data)
        azimuth_tvd[name] = et.compute_total_variation_distance_1d(
            azimuth_range, azimuth_pdf["df"].data, None, azimuth_pdf[name].data)
    polar_pdf_data = {
        "distance_pdf": distance_pdf,
        "azimuth_pdf": azimuth_pdf,
        "distance_tvd": distance_tvd,
        "azimuth_tvd": azimuth_tvd,
    }
    data_mgr.add_data(t=t, polar_pdf_data=polar_pdf_data)

def main(scenario_rel_path,
         N_vec_values=None,
         N_particles_values=None,
         seed=0,
         pdf_data_save_time_delta=100,
         polar_pdf_data_save_time_delta=10):
        
    # Scenario specification    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs        
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)
    pdf_data_save_times = np.arange(0, eval_specs.t_max, pdf_data_save_time_delta)
    polar_pdf_data_save_times = np.arange(0, eval_specs.t_max, polar_pdf_data_save_time_delta)
    # System
    dynamics_model = syst.DynamicsModel(scenario_spec.dynamics_model)
    dynamics_model_gt = syst.DynamicsModel(scenario_spec.dynamics_model_gt)
    
    sensing_model = None
    if scenario_spec.sensing_model is not None:
        sensing_model = syst.SensingModel(scenario_spec.sensing_model)
    
    # Range Filter
    distance_filter = flt.RangeFilter(
        dynamics_model,
        sensing_model,
        scenario_spec.range_filter,
        scenario_spec.filter)
    
    # Galerkin filter
    galerkin_basis_vec = []
    if scenario_spec.galerkin_basis is not None:
        if N_vec_values is None:
            galerkin_basis_vec.append(glb.GalerkinBasis(scenario_spec.galerkin_basis))
        else:
            for N_vec in N_vec_values:
                for d, N in enumerate(N_vec):
                    scenario_spec.galerkin_basis["uvb_list"][d]["N"] = N
                galerkin_basis_vec.append(glb.GalerkinBasis(scenario_spec.galerkin_basis))
    
    galerkin_filter_vec = []
    if scenario_spec.galerkin_basis is not None:
        for galerkin_basis in galerkin_basis_vec:
            galerkin_sol = gls.GalerkinSol(galerkin_basis, eval_specs, scenario_spec.galerkin_sol)
            galerkin_filter_vec.append(flt.GalerkinFilter(dynamics_model, sensing_model, galerkin_sol, scenario_spec.filter))

    # Particle filter
    particle_filter_vec = []
    if scenario_spec.monte_carlo is not None:
        if N_particles_values is None:
            scenario_spec.monte_carlo["seed"] = seed
            monte_carlo = mct.MonteCarlo(eval_specs.marginal_states_vec, scenario_spec.monte_carlo)
            particle_filter_vec.append(flt.ParticleFilter(dynamics_model, sensing_model, monte_carlo, scenario_spec.filter))
        else:
            for N_particles in N_particles_values:
                scenario_spec.monte_carlo["n_particles"] = N_particles
                monte_carlo = mct.MonteCarlo(eval_specs.marginal_states_vec, scenario_spec.monte_carlo)
                particle_filter_vec.append(flt.ParticleFilter(dynamics_model, sensing_model, monte_carlo, scenario_spec.filter))
    
    # Simulator
    state_simulator = None
    measurement_simulator = None
    state_simulator = smt.StateSimulator(dynamics_model_gt, scenario_spec.simulator)
    scenario_spec.simulator["meas_sim_seed"] = seed
    measurement_simulator = smt.MeasurementSimulator(sensing_model, scenario_spec.simulator)

    num_distances_gal = 100
    num_angles = 30    

    # Initial ground truth
    gt = state_simulator.get_state(0)

    eval_specs.data_mgr.add_data(0, gt=gt)

    # Initial pdfs
    pdf_data = {}
    particles = {}
    
    pdf_data["df"], x_ranges = distance_filter.get_current_pdfs()
            
    for i_pf, particle_filter in enumerate(particle_filter_vec):
        name = "pf_" + str(i_pf)
        particle_filter: flt.ParticleFilter
        pdf_data_pf = particle_filter.get_current_pdfs(x_ranges)
        particles[name] = cp.deepcopy(particle_filter.current_particles)
        pdf_data[name] = pdf_data_pf

    for i_gal, galerkin_filter in enumerate(galerkin_filter_vec):
        galerkin_filter: flt.GalerkinFilter
        pdf_data_gal = galerkin_filter.get_current_pdfs(x_ranges)
        pdf_data["gal_" + str(i_gal)] = pdf_data_gal

    save_polar_densities(distance_filter,
                         particle_filter_vec,
                         galerkin_filter_vec,
                         num_distances_gal,
                         num_angles,
                         0,
                         eval_specs.data_mgr)

    eval_specs.data_mgr.add_data(0, pdf_data=pdf_data, particles=particles)
                
    # pdf prediction
    dt = eval_specs.dt
    t_max = eval_specs.t_max

    leave_out_x_ranges = 1
    for time in np.arange(dt, t_max + dt, dt):
        
        update_x_ranges = (np.isclose(time % leave_out_x_ranges, 0, atol=1e-8) or time == dt)
        # update_x_ranges = True
        
        pdf_data = {}
        particles = {}
        if int(time) % 10 == 0:
            print("Time: " + str(time))
        
        measurements = {}
        # Ground truth
        gt = state_simulator.get_state(time)
        eval_specs.data_mgr.add_data(time, gt=gt)
        
        # simulate measurements
        measurements = measurement_simulator.generate_measurements(gt, time)

        distance_filter.predict(time)
        distance_filter.process_measurements(measurements)
        if update_x_ranges:
            pdf_data["df"], x_ranges = distance_filter.get_current_pdfs()
        else:
            pdf_data["df"] = distance_filter.get_current_pdfs(x_ranges)

        for i_pf, particle_filter in enumerate(particle_filter_vec):
            particle_filter: flt.ParticleFilter
            particle_filter.predict(time)
            particle_filter.process_measurements(measurements)
            if update_x_ranges:
                pdf_data_pf = particle_filter.get_current_pdfs(x_ranges)
            else:
                pdf_data_pf, _ = particle_filter.get_current_pdfs()
            name = "pf_" + str(i_pf)
            particles[name] = cp.deepcopy(particle_filter.current_particles)
            pdf_data[name] = pdf_data_pf

        for i_gal, galerkin_filter in enumerate(galerkin_filter_vec):
            galerkin_filter: flt.GalerkinFilter
            pdf_data_gal = {}
            galerkin_filter.predict(time)
            galerkin_filter.process_measurements(measurements)
            if update_x_ranges:
                pdf_data_gal = galerkin_filter.get_current_pdfs(x_ranges)
            else:
                pdf_data_gal, _ = galerkin_filter.get_current_pdfs()
            pdf_data["gal_" + str(i_gal)] = pdf_data_gal


        if (np.any(np.isclose(pdf_data_save_times, time, atol=1e-8))):
            eval_specs.data_mgr.add_data(time, gt=gt, pdf_data=pdf_data, particles=particles)
        
        if (np.any(np.isclose(polar_pdf_data_save_times, time, atol=1e-8))):
            save_polar_densities(distance_filter,
                                 particle_filter_vec,
                                 galerkin_filter_vec,
                                 num_distances_gal,
                                 num_angles,
                                 time,
                                 eval_specs.data_mgr)


    for N_vec, galerkin_filter in zip(N_vec_values, galerkin_filter_vec):
        print("Galerkin-filter N = {}".format(N_vec[0]))
        print("Average predict and meas time: {:.2e}, {:.2e}".format(
            galerkin_filter.predict_time / galerkin_filter.predict_count,
            galerkin_filter.measurement_update_time / galerkin_filter.measurement_update_count))
        
    for N, particle_filter in zip(N_particles_values, particle_filter_vec):
        print("Particle-filter N = {}".format(N))
        print("Average predict and meas time: {:.2e}, {:.2e}".format(
            particle_filter.predict_time / particle_filter.predict_count,
            particle_filter.measurement_update_time / particle_filter.measurement_update_count))
        

    eval_specs.data_mgr.save_to_file()
    pass

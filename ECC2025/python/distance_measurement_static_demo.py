import shutil
import numpy as np
import copy as cp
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

import plot_data_from_file as plot_data

def run_filter(plot_online):

    # Scenario specification
    scenario_rel_path="python/scenarios/distance_measurement_static_demo.yaml"    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)

    # System
    dynamics_model = syst.DynamicsModel(scenario_spec.dynamics_model)
    dynamics_model_gt = syst.DynamicsModel(scenario_spec.dynamics_model_gt)
    
    sensing_model = None
    if scenario_spec.sensing_model is not None:
        sensing_model = syst.SensingModel(scenario_spec.sensing_model)
    

    grid_density_factor = 1.5
    
    # Galerkin filter
    galerkin_basis = None
    if scenario_spec.galerkin_basis is not None:
        galerkin_basis = glb.GalerkinBasis(scenario_spec.galerkin_basis)
    galerkin_sol = None
    galerkin_filter = None
    if scenario_spec.galerkin_basis is not None:
        galerkin_sol = gls.GalerkinSol(galerkin_basis, eval_specs, scenario_spec.galerkin_sol)
        if scenario_spec.galerkin_sol is not None:
            galerkin_filter = flt.GalerkinFilter(dynamics_model, sensing_model, galerkin_sol, scenario_spec.filter)

    # Particle filter
    particle_filter = None
    if scenario_spec.monte_carlo is not None:
        monte_carlo = mct.MonteCarlo(eval_specs.marginal_states_vec, scenario_spec.monte_carlo)
        particle_filter = flt.ParticleFilter(dynamics_model, sensing_model, monte_carlo, scenario_spec.filter)

    # Range Filter
    distance_filter = None
    if scenario_spec.range_filter is not None:    
        distance_filter = flt.RangeFilter(
            dynamics_model,
            sensing_model,
            scenario_spec.range_filter,
            scenario_spec.filter)


    # Simulator
    state_simulator = None
    measurement_simulator = None
    state_simulator = smt.StateSimulator(dynamics_model_gt, scenario_spec.simulator)
    measurement_simulator = smt.MeasurementSimulator(sensing_model, scenario_spec.simulator)

    # Pdf plotting
    if plot_online:
        pdf_figure_config = plt_ct.PdfFigureConfig(scenario_spec.pdf_figure)
        pdf_figure_config.save_pdfs = None # do not save pdfs online
        
    # Particles for plotting
    particles = None

    # Initial pdfs
    pdf_data = {}
    if particle_filter is not None:
        pdf_data_pf, x_ranges = particle_filter.get_current_pdfs()
        pdf_data["pf"] = pdf_data_pf
        particles = cp.deepcopy(particle_filter.current_particles)
    
        if distance_filter is not None:
            pdf_data_df = distance_filter.get_current_pdfs(x_ranges)
            pdf_data["df"] = pdf_data_df
        
    if galerkin_filter is not None:
        if particle_filter is None:
            # Use own x_ranges
            pdf_data_gal = galerkin_filter.get_current_pdfs()
        else:
            # Use pf's x_ranges
            pdf_data_gal = galerkin_filter.get_current_pdfs(x_ranges)
        pdf_data["gal"] = pdf_data_gal
    
    # Initial ground truth
    gt = state_simulator.get_state(0)

    eval_specs.data_mgr.add_data(0, gt=gt, measurements={}, pdf_data=pdf_data, particles=particles)
    
    if plot_online:
        # Plotting pdfs
        pdf_figure = plt_plt.PdfFigure(pdf_figure_config)

        # Initial pdfs
        for name, data in pdf_data.items():
            pdf_figure.update_pdf(name, data)

        # Initial particles
        pdf_figure.update_particles(particles)

        # Initial ground truth
        pdf_figure.update_gt(gt)

        # Update figure
        pdf_figure.update_figure(t=0)
        pass

    # pdf prediction
    dt = eval_specs.dt
    t_max = eval_specs.t_max
    for time in np.arange(dt, t_max + dt, dt):
        pdf_data = {}
        print("Time: " + str(time))
        
        measurements = {}
        # Ground truth
        gt = state_simulator.get_state(time)
        
        # simulate measurements
        measurements = measurement_simulator.generate_measurements(gt, time)

        # process measurements, compute pdf
        if particle_filter is not None:
            particle_filter.predict(time)
            particle_filter.process_measurements(measurements)
            pdf_data_pf, x_ranges = particle_filter.get_current_pdfs()
            pdf_data["pf"] = pdf_data_pf
            particles = cp.deepcopy(particle_filter.current_particles)
    
            if distance_filter is not None:
                distance_filter.predict(time)
                distance_filter.process_measurements(measurements)
                pdf_data_df = distance_filter.get_current_pdfs(x_ranges)
                pdf_data["df"] = pdf_data_df
                
        if galerkin_filter is not None:
            galerkin_filter.predict(time)
            galerkin_filter.process_measurements(measurements)
            if particle_filter is None:
                # Use own x_ranges
                pdf_data_gal = galerkin_filter.get_current_pdf()
            else:
                # Use pf's x_ranges
                pdf_data_gal = galerkin_filter.get_current_pdfs(x_ranges)
            pdf_data["gal"] = pdf_data_gal
        
        eval_specs.data_mgr.add_data(time, gt=gt, measurements=measurements, pdf_data=pdf_data, particles=particles)

        if plot_online:
            # Update figure
            pdf_figure.update_gt(gt)
            for name, data in pdf_data.items():
                pdf_figure.update_pdf(name, data)     
            pdf_figure.update_particles(particles)
            pdf_figure.update_figure(time)
            pass

    eval_specs.data_mgr.save_to_file()
    pass

if __name__ == "__main__":
    
    # Run filter (if needed)
    run_filter(plot_online=False)
    
    # Plot results
    plot_data.distance_measurement_static_demo(scenario_rel_path="python/scenarios/distance_measurement_static_demo.yaml")
    
    # Copy to figures folder (hard-coded)
    for i in [0, 1, 2, 3]:
        shutil.copy("python/generated_data/distance_measurement_static_demo/pdfs/image_{}.pdf".format(i),
            "figures/results/distance_measurement_static_demo_{}.pdf".format(i))



    
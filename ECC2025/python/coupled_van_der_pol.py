import shutil
import numpy as np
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

def run_filter(plot_online, scenario_rel_path):

    # Scenario specification    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)

    # System
    dynamics_model = syst.DynamicsModel(scenario_spec.dynamics_model)
    sensing_model = None
    if scenario_spec.sensing_model is not None:
        sensing_model = syst.SensingModel(scenario_spec.sensing_model)
    
    # Galerkin filter
    galerkin_basis = glb.GalerkinBasis(scenario_spec.galerkin_basis)
    galerkin_sol = gls.GalerkinSol(galerkin_basis, eval_specs, scenario_spec.galerkin_sol)
    # Stationary pdf
    galerkin_filter = flt.GalerkinFilter(dynamics_model, sensing_model, galerkin_sol, scenario_spec.filter)

    # Particle filter
    monte_carlo = None
    particle_filter = None
    monte_carlo = mct.MonteCarlo(eval_specs.marginal_states_vec, scenario_spec.monte_carlo)
    particle_filter = flt.ParticleFilter(dynamics_model, sensing_model, monte_carlo, scenario_spec.filter)

    # Simulator
    state_simulator = None
    measurement_simulator = None
    state_simulator = smt.StateSimulator(dynamics_model, scenario_spec.simulator)
    measurement_simulator = smt.MeasurementSimulator(sensing_model, scenario_spec.simulator)

    # Pdf plotting
    if plot_online:
        pdf_figure_config = plt_ct.PdfFigureConfig(scenario_spec.pdf_figure)
        
    # Initial pdfs
    pdf_data = {}
    pdf_data_gal, _ = galerkin_filter.get_current_pdfs()
    pdf_data["gal"] = pdf_data_gal
    pdf_data_pf, _ = particle_filter.get_current_pdfs()
    pdf_data["pf"] = pdf_data_pf

    # Initial ground truth
    gt = state_simulator.get_state(0)

    
    if plot_online:
        # Plotting pdfs
        pdf_figure = plt_plt.PdfFigure(pdf_figure_config)

        # Initial pdfs
        for name, data in pdf_data.items():
            pdf_figure.update_pdf(name, data)
        # Initial ground truth
        pdf_figure.update_gt(gt)

        # Update figure
        pdf_figure.update_figure(t=0)

    eval_specs.data_mgr.add_data(0, gt, measurements={}, pdf_data=pdf_data)

    # pdf prediction
    dt = eval_specs.dt
    t_max = eval_specs.t_max
    for time in np.arange(dt, t_max + dt, dt):
        pdf_data = {}
        print("Time: " + str(time))
        
        measurements = {}
        # Ground truth
        gt = state_simulator.get_state(time)
        if plot_online:
            pdf_figure.update_gt(gt)

        # simulate measurements
        measurements = measurement_simulator.generate_measurements(gt, time)

        # process measurements, compute pdf
        galerkin_filter.predict(time)
        # pdf_data_gal, _ = galerkin_filter.get_current_pdfs()
        # pdf_data["gal_prior"] = pdf_data_gal
        galerkin_filter.process_measurements(measurements)
        pdf_data_gal, _ = galerkin_filter.get_current_pdfs()
        pdf_data["gal"] = pdf_data_gal
            
        particle_filter.predict(time)
        particle_filter.process_measurements(measurements)
        pdf_data_pf, _ = particle_filter.get_current_pdfs()
        pdf_data["pf"] = pdf_data_pf

        if plot_online:
            for name, data in pdf_data.items():
                pdf_figure.update_pdf(name, data)
            
            # Update figure
            pdf_figure.update_figure(time)
        eval_specs.data_mgr.add_data(time, gt=gt, measurements=measurements, pdf_data=pdf_data)

    eval_specs.data_mgr.save_to_file()

if __name__ == "__main__":
    
    # Scenario (w or wo measurements)
    for scenario in ["coupled_van_der_pol_wo_meas", "coupled_van_der_pol_w_meas"]:
        scenario_rel_path="python/scenarios/" + scenario + ".yaml"
        
        # Run filter (if needed)
        run_filter(plot_online=True, scenario_rel_path=scenario_rel_path)
        
        # Plot results
        plot_data.coupled_van_der_pol(scenario_rel_path=scenario_rel_path)
        
        # Copy to figures folder (hard-coded)
        shutil.copy("python/generated_data/" + scenario + "/time_plots/time_evol_0.pdf",
                "figures/results/" + scenario + ".pdf")



    
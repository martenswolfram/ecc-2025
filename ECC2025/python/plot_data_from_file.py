import numpy as np
import copy as cp
import shutil
import nl_filter.scenario_tools as sct
import nl_filter.eval_tools as et

import pdf_plotter.config_tools as plt_ct
import pdf_plotter.plot_tools as plt_plt

from matplotlib import pyplot as plt

def coupled_van_der_pol(scenario_rel_path):
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)
        
    if eval_specs.data_mgr is None:
        print("Data Manager was not configured correctly. No data is plotted.")
        return
    
    eval_specs.data_mgr.read_from_file()
    # Plot config
    pdf_time_plot_config = plt_ct.PdfTimePlotConfig(scenario_spec.pdf_figure)

    pdf_time_plot = plt_plt.PdfTimePlot(pdf_time_plot_config)
    pdf_time_plot.plot_1D_time_evol(eval_specs.data_mgr)
    pdf_time_plot.show()
    pass

def distance_measurement_moving():
    scenario_rel_path="python/scenarios/distance_measurement_moving.yaml"
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)
        
    if eval_specs.data_mgr is None:
        print("Data Manager was not configured correctly. No data is plotted.")
        return
    
    eval_specs.data_mgr.read_from_file()

    # Plot config
    pdf_figure_config = plt_ct.PdfFigureConfig(scenario_spec.pdf_figure)
    pdf_figure_config.save_pngs = None # do not overwrite png images
    
    # Pdf figure
    pdf_figure = plt_plt.PdfFigure(pdf_figure_config)
    for t in eval_specs.data_mgr.gt.keys():
        pdf_figure.update_gt(eval_specs.data_mgr.gt[t])
        if t in [0, 5, 10, 15]:
            pdf_figure.update_pdf("gal", eval_specs.data_mgr.pdf_data[t]["gal"])
            pdf_figure.update_pdf("pf", eval_specs.data_mgr.pdf_data[t]["pf"])
            # pdf_figure.update_particles(eval_specs.data_mgr.particles[t])
            pdf_figure.update_figure(t=t)
            pass

def distance_measurement_static_demo(scenario_rel_path):
    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)
        
    if eval_specs.data_mgr is None:
        print("Data Manager was not configured correctly. No data is plotted.")
        return
    
    eval_specs.data_mgr.read_from_file()

    # Plot config
    pdf_figure_config = plt_ct.PdfFigureConfig(scenario_spec.pdf_figure)
    pdf_figure_config.save_pngs = None # do not overwrite png images
    
    # Pdf figure
    pdf_figure = plt_plt.PdfFigure(pdf_figure_config)
    
    delta_t = 200
    for t in eval_specs.data_mgr.pdf_data.keys():
        pdf_figure.update_gt(eval_specs.data_mgr.gt[t])
        if t % delta_t == 0:
            if "gal" in eval_specs.data_mgr.pdf_data[t].keys():
                pdf_figure.update_pdf("gal", eval_specs.data_mgr.pdf_data[t]["gal"])
            if "pf" in eval_specs.data_mgr.pdf_data[t].keys():
                pdf_figure.update_pdf("pf", eval_specs.data_mgr.pdf_data[t]["pf"])
                pdf_figure.update_particles(eval_specs.data_mgr.particles[t])
            # if "df" in eval_specs.data_mgr.pdf_data[t].keys():
            #     pdf_figure.update_pdf("df", eval_specs.data_mgr.pdf_data[t]["df"])
            pdf_figure.update_figure(t=t)
            pass
    pass

def time_evol_pdf_1d(xlabel, ylabel, zlabel, data, gt, gt_label, plot_times, plot_names, plot_attrs, figsize, filename, var_name, z_max=None):
    
    fig = plt.figure(figsize=figsize)
    ah = fig.add_subplot(1, 1, 1, projection="3d")
    ah.set_xlabel(xlabel)
    ah.set_ylabel(ylabel)
    ah.set_zlabel(zlabel)

    t_ticks = []
    t_cat = {name: np.empty([0]) for name in plot_names}
    x_cat = {name: np.empty([0]) for name in plot_names}
    data_cat = {name: np.empty([0]) for name in plot_names}
    
    gt_vals = [value for value in gt.values()]
    t_gt = [t for t in gt.keys()]
    ah.plot(gt_vals, t_gt, 0, color='k', label=gt_label)
    
    for time, time_data in data.items():
        if not np.any(np.isclose(plot_times, time, atol=1e-8)):
            continue
        t_ticks.append(time)
        for name, name_data in time_data.items():
            if name not in plot_names:
                continue
            data_cat[name] = np.concatenate(
                (data_cat[name], np.array([np.nan]), name_data.data), axis=0)
            t_cat[name] = np.concatenate(
                (t_cat[name], np.array([np.nan]), time * np.ones_like(name_data.data)), axis=0)
            x_cat[name] = np.concatenate(
                                (x_cat[name], np.array([np.nan]), name_data.x_ranges[0]), axis=0)
    for name in plot_names:
        method_name = name[:2]
        color = plot_attrs[name].color
        if method_name == "ga":
            method_name = "gal"
            color = [0., 0.75, 0.]
        if method_name == "df":
            method_name = "ref"
        ah.plot(x_cat[name], t_cat[name], data_cat[name],
                color=color,
                zorder=plot_attrs[name].zorder,
                label="$p^\mathrm{" + method_name + "}(t, " + var_name + ")$")
    ah.legend()
    ah.set_yticks(t_ticks)
    if z_max is not None:
        ah.set_zlim([0, z_max])

    if filename is not None:
        fig.savefig(filename,
                    format="pdf",
                    transparent=True,
                    bbox_inches='tight',
                    pad_inches=0.1)
        
def plot_tvd(xlabel, ylabel, times, data, plot_attrs, figsize, filename, label_maps):
    fig = plt.figure(figsize=figsize)
    ah = fig.add_subplot(1, 1, 1)
    ah.set_xlabel(xlabel)
    ah.set_ylabel(ylabel)
    
    for name, tvd_data in data.items():
        ah.plot(times,
                tvd_data,
                label="$" + label_maps[name] + "$",
                color=plot_attrs[name].color)
    ah.legend()
    if filename is not None:
        fig.savefig(filename,
                    format="pdf",
                    transparent=True,
                    bbox_inches='tight',
                    pad_inches=0.1)

def distance_measurement_static_eval(scenario_rel_path, seeds, plot_seed, plot_times, label_maps):
    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)
    
    max_time = eval_specs.t_max
    eval_specs.data_mgr.file_path = "python/generated_data/distance_measurement_static_eval/recorded_data_const_vel_{}.pkl".format(plot_seed)
    eval_specs.data_mgr.read_from_file()    

    # Plot config
    pdf_figure_config = plt_ct.PdfFigureConfig(scenario_spec.pdf_figure)
            

    distance_pdf_data = {t: data["distance_pdf"] for t, data in eval_specs.data_mgr.polar_pdf_data.items()}
    gt_distance = {t: np.sqrt(np.sum(val**2)) for t, val in eval_specs.data_mgr.gt.items()}
    filename="figures/results/distance_pdf_time_evol.pdf"
    time_evol_pdf_1d(xlabel="$r$",
                     ylabel="$t$",
                     zlabel="$p(t, r)$",
                     data=distance_pdf_data,
                     gt=gt_distance,
                     gt_label="$r^{\mathrm{gt}}(t)$",
                     plot_times=plot_times,
                     plot_names=["df", "pf_0", "gal_3"],
                     plot_attrs=pdf_figure_config.plot_attrs_dict,
                     figsize=(4, 4),
                     filename=filename,
                     var_name="r",
                     z_max=None)
    
    azimuth_pdf_data = {t: data["azimuth_pdf"] for t, data in eval_specs.data_mgr.polar_pdf_data.items()}
    gt_azimuth = {t: np.arctan2(val[1], val[0]) for t, val in eval_specs.data_mgr.gt.items()}
    filename="figures/results/azimuth_pdf_time_evol.pdf"
    time_evol_pdf_1d(xlabel="$\\theta$",
                     ylabel="$t$",
                     zlabel="$p(t, \\theta)$",
                     data=azimuth_pdf_data,
                     gt=gt_azimuth,
                     gt_label="$\\theta^{\mathrm{gt}}(t)$",
                     plot_times=plot_times,
                     plot_names=["df", "pf_0", "gal_3"],
                     plot_attrs=pdf_figure_config.plot_attrs_dict,
                     figsize=(4, 4),
                     filename=filename,
                     var_name="\\theta",
                     z_max=0.8)

    tvd_times = np.array([t for t in eval_specs.data_mgr.polar_pdf_data.keys() if t <= max_time])
    tvd_times = tvd_times[::5]
    
    distance_tvd_data_mean = {name: np.zeros_like(tvd_times) for name in \
                              eval_specs.data_mgr.polar_pdf_data[0]["distance_tvd"].keys()}
    azimuth_tvd_data_mean = {name: np.zeros_like(tvd_times) for name in \
                              eval_specs.data_mgr.polar_pdf_data[0]["azimuth_tvd"].keys()}


    for seed in seeds:
        eval_specs.data_mgr.file_path = "python/generated_data/distance_measurement_static_eval/recorded_data_const_vel_{}.pkl".format(seed)
        eval_specs.data_mgr.read_from_file()
        for name in distance_tvd_data_mean.keys():
            distance_tvd = np.array(
                [eval_specs.data_mgr.polar_pdf_data[t]["distance_tvd"][name] for t in tvd_times])
            distance_tvd_data_mean[name] = distance_tvd_data_mean[name] + distance_tvd
            azimuth_tvd = np.array(
                [eval_specs.data_mgr.polar_pdf_data[t]["azimuth_tvd"][name] for t in tvd_times])
            azimuth_tvd_data_mean[name] = azimuth_tvd_data_mean[name] + azimuth_tvd

    for name in distance_tvd_data_mean.keys():
        distance_tvd_data_mean[name] = distance_tvd_data_mean[name] / len(seeds)
    for name in azimuth_tvd_data_mean.keys():
        azimuth_tvd_data_mean[name] = azimuth_tvd_data_mean[name] / len(seeds)
    
    filename="figures/results/distance_tvd.pdf"
    plot_tvd(xlabel="$t$",
             ylabel="$\delta(p^\mathrm{df}, \cdot)$",
             times=tvd_times,
             data=distance_tvd_data_mean,
             plot_attrs=pdf_figure_config.plot_attrs_dict,
             figsize=(4, 4),
             filename=filename,
             label_maps=label_maps)
    
    filename="figures/results/azimuth_tvd.pdf"
    plot_tvd(xlabel="$t$",
             ylabel="$\delta(p^\mathrm{df}, \cdot)$",
             times=tvd_times,
             data=azimuth_tvd_data_mean,
             plot_attrs=pdf_figure_config.plot_attrs_dict,
             figsize=(4, 4),
             filename=filename,
             label_maps=label_maps)
    
    
    for eval_pdf in ["pf_0", "pf_1", "pf_2", "pf_3", "gal_0", "gal_1", "gal_2", "gal_3"]:
        
        if eval_pdf not in eval_specs.data_mgr.pdf_data[0].keys():
            continue

        pdf_figure_config.save_pdfs = {"location": 'python/generated_data/distance_measurement_static_eval/pdfs_{}/'.format(eval_pdf)}

        # pdf_figure_config.plot_attrs_dict[eval_pdf].alpha = 1
        if eval_pdf[:2] == "pf":
            pdf_figure_config.plot_attrs_dict[eval_pdf].color = [1, 0, 0]
            method_name = "pf"
        else:
            pdf_figure_config.plot_attrs_dict[eval_pdf].color = [0, 0.75, 0]
            method_name = "gal"            
        pdf_figure_config.plot_attrs_dict[eval_pdf].label = "$p^\mathrm{" + method_name + "}(x_1, x_2),\ " + label_maps[eval_pdf] + "$"
        

        # Plotting pdf
        pdf_figure = plt_plt.PdfFigure(pdf_figure_config)
        
        eval_pdfs = ["df", eval_pdf]
        t_eval = eval_specs.t_max - 1
        # pdf data
        pdf_data = eval_specs.data_mgr.pdf_data[t_eval]
        pdf_data = {name: pdf_data[name] for name in eval_pdfs}
        for name, data in pdf_data.items():
            pdf_figure.update_pdf(name, data)
        
        # particles
        if eval_pdf[:2] == "pf":
            particles = eval_specs.data_mgr.particles[t_eval]
            particles = {eval_pdf: particles[eval_pdf]}
            pdf_figure.update_particles(particles)


        # Update figure
        pdf_figure.update_figure()

        shutil.copy('python/generated_data/distance_measurement_static_eval/pdfs_{}/image_0.pdf'.format(eval_pdf),
                    "figures/results/distance_measurement_{}.pdf".format(eval_pdf))
    
        
    
    
    pass

    
    
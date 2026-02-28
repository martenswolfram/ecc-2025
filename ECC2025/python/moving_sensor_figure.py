import numpy as np
from matplotlib import pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from scipy.interpolate import CubicSpline
import matplotlib.image as mpimg
from PIL import Image
import nl_filter.scenario_tools as sct
import nl_filter.system_tools as syst
import nl_filter.eval_tools as et
import nl_filter.simulation_tools as smt


plt.rcParams['text.usetex'] = True

def circle(centre, radius, num):
    angles = np.linspace(0, 2 * np.pi, num)
    points = centre[:, np.newaxis] + radius * np.array([np.cos(angles), np.sin(angles)])
    return points

def run_filter():

    # Scenario specification
    scenario_rel_path="python/scenarios/distance_measurement_moving.yaml"    
    scenario_spec = sct.ScenarioSpec(scenario_rel_path)

    # Eval specs
    eval_specs = et.EvalSpecs(scenario_spec.eval_specs)

    # System
    dynamics_model = syst.DynamicsModel(scenario_spec.dynamics_model)
    sensing_model = None
    if scenario_spec.sensing_model is not None:
        sensing_model = syst.SensingModel(scenario_spec.sensing_model)
    

    # Simulator
    state_simulator = None
    measurement_simulator = None
    state_simulator = smt.StateSimulator(dynamics_model, scenario_spec.simulator)
    measurement_simulator = smt.MeasurementSimulator(sensing_model, scenario_spec.simulator)

    # Initial ground truth
    gt = state_simulator.get_state(0)

    eval_specs.data_mgr.add_data(0, gt=gt, measurements={}, pdf_data={})

    # pdf prediction
    dt = 0.02
    t_max = eval_specs.t_max
    for time in np.arange(dt, t_max + dt, dt):
        pdf_data = {}
        print("Time: " + str(time))
        
        measurements = {}
        # Ground truth
        gt = state_simulator.get_state(time)
        
        # simulate measurements
        measurements = measurement_simulator.generate_measurements(gt, time)

        eval_specs.data_mgr.add_data(time, gt=gt, measurements=measurements, pdf_data=pdf_data)

    fig = plt.figure(figsize=(5, 4))
    ah = fig.add_subplot(1, 1, 1)
    range_sensor_icon = Image.open("/home/wolframmartens/Papers/ECC2025/figures/range_sensor_icon.png").convert("L")  # 'L' mode for grayscale
    range_sensor_icon_array = np.array(range_sensor_icon)
    
    gt_x = [val[0] for val in eval_specs.data_mgr.gt.values()]
    gt_y = [val[1] for val in eval_specs.data_mgr.gt.values()]


    ah.plot(gt_x, gt_y, 'k-')
    ah.set_aspect('equal')
    ah.plot(gt_x[0], gt_y[0], 'o',
            markeredgecolor='k', markerfacecolor='k')
    ah.text(gt_x[0] + 0.3, gt_y[0] - 0.6, '$t=0$', color='k',
            bbox=dict(edgecolor='k', facecolor="white"))
    
    meas_locs = [[], []]

    meas_colors = [[0.0, 0.0, 1, 1.], [0., 0.75, 0., 1.], [1., 0., 0., 1.]]
    meas_i = 0
    for t in eval_specs.data_mgr.gt.keys():
        meas = eval_specs.data_mgr.measurements[t].get('distance_sensor', None)
        if meas is not None:
            color = meas_colors[meas_i]
            ah.plot(meas[1], meas[2], 'o', color=color)
            ah.text(meas[1] + 0.75, meas[2] + 0.75, "$t={}$".format(int(t)),
                    color=color,
                    bbox=dict(edgecolor=color, facecolor="white"))
            meas_locs[0].append(meas[1])
            meas_locs[1].append(meas[2])

            # Create an RGBA image by replicating grayscale values across RGB channels
            colored_icon = np.zeros((range_sensor_icon_array.shape[0], range_sensor_icon_array.shape[1], 4))
            for i in range(3):  # For R, G, B channels
                colored_icon[..., i] = color[i] * np.ceil(range_sensor_icon_array / 255.0)
            colored_icon[..., 3] = (255. - range_sensor_icon_array) / 255.0  # Alpha channel based on grayscale intensity

            icon_imagebox = OffsetImage(colored_icon, zoom=0.1)
            ab = AnnotationBbox(icon_imagebox, (meas[1], meas[2]), frameon=False, xycoords='data')
            ah.add_artist(ab)
            
            meas_circle = circle(meas[1:], meas[0], 100)
            gt = eval_specs.data_mgr.gt[t]
            ah.plot(meas_circle[0], meas_circle[1], '--', color=color)
            ah.plot(gt[0], gt[1],  'o',
            markeredgecolor=color, markerfacecolor=color)
            ah.text(gt[0] + 0.3, gt[1] - 0.6, "$t={}$".format(int(t)), color=color,
            bbox=dict(edgecolor=color, facecolor="white"))
            meas_i = meas_i + 1

    x_lim = [-6, 6]
    y_lim = [-4, 6]

    meas_locs[0] = [x_lim[1]] + meas_locs[0] + [x_lim[0]]
    meas_locs[1] = [-0] + meas_locs[1] + [-1]

    spl = CubicSpline(meas_locs[0][::-1], meas_locs[1][::-1])
    meas_points_smooth_x = np.linspace(meas_locs[0][0], meas_locs[0][-1], 200)
    ah.plot(meas_points_smooth_x, spl(meas_points_smooth_x), 'k:')
    
    # spline(meas_locs[0], meas_locs[1], meas_points_smooth_x)
    # ah.plot(meas_points_smooth_x, meas_points_smooth_y)

            
    ah.set_xlim(x_lim)
    ah.set_ylim(y_lim)
    ah.set_xlabel('$x$', fontsize=12)
    ah.set_ylabel('$y$', fontsize=12)
    
    fig.savefig('/home/wolframmartens/Papers/ECC2025/figures/moving_sensor.pdf', format='pdf',
                bbox_inches='tight', pad_inches=0.1)
    plt.show()
    
    pass

if __name__ == "__main__":
    
    # Run filter (if needed)
    run_filter()
    
    # # Plot results
    # plot_data.distance_measurement_moving()
    

    
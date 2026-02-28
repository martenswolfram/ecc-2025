from matplotlib import pyplot as plt
import nl_filter.scenario_tools as sct
import nl_filter.eval_tools as et
import nl_filter.galerkin_basis as glb
import nl_filter.galerkin_sol as gls

plt.rcParams['text.usetex'] = True
plt.rcParams['font.size'] = 12

# Configure
scenario_rel_path = "python/scenarios/example1d.yaml"
scenario_spec = sct.ScenarioSpec(scenario_rel_path)

# Eval specs
eval_specs = et.EvalSpecs(scenario_spec.eval_specs)

# Galerkin filter
galerkin_basis = glb.GalerkinBasis(scenario_spec.galerkin_basis)
galerkin_sol = gls.GalerkinSol(galerkin_basis, eval_specs, scenario_spec.galerkin_sol)

fig, ax = plt.subplots(1, 1)
uvb_eval = galerkin_sol.mvb_eval.uvb_eval_list[0]
for n, u_eval in enumerate(uvb_eval.u_eval[:-1:]):
    ax.plot(uvb_eval.x_eval, u_eval, label="$n = {}$".format(n))
ax.set_xlabel("$x$")
ax.set_ylabel("$a_n(x)$")
ax.set_xlim([-6, 6])
ax.legend()
plt.show()

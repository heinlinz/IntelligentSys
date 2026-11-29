"""Season ticket renewal model, shared by the Flask API and the dashboard.

All inputs and outputs use a 0-1 scale. The default parameters match the
worked example on the Numerical sheet of Renewal_Model_Conceptual_Numerical.xlsx.
Weights are assumptions: the research supports only the direction and the
relative importance of each link.
"""

import numpy as np


INPUT_NAMES = ("X1", "X2", "X3", "X4", "X5")

DEFAULT_PARAMS = {
    "alpha": 0.4,   # weight of team performance (X2) in h1
    "alpha2": 0.6,  # weight of package benefit (X4) in h2
    "w3": 0.4,      # weight of (1 - peer pressure) in the aggregated impact
    "w4": 0.6,      # weight of (1 - turnover) in the aggregated impact
    "eta": 0.5,     # adaptation rate
    "dt": 1.0,      # time step
    "o0": 0.5,      # starting renewal rate O(0)
    "steps": 20,    # number of time steps
}


def hidden_nodes(x1, x2, x3, x4, x5, alpha, alpha2, w3, w4):
    """Return h1-h4 and the aggregated impact for one set of inputs."""
    h1 = (alpha * x2 + (1 - alpha) * x1) * (1 - x3)
    h2 = (alpha2 * x4 + (1 - alpha2) * x5) * (1 - x3)
    # h3 and h4 share one formula for now; giving them distinct drivers is an
    # open modelling decision.
    h3 = (1 - h1) * (1 - h2)
    h4 = (1 - h1) * (1 - h2)
    aggregated = w3 * (1 - h3) + w4 * (1 - h4)
    return {
        "h1": float(h1),
        "h2": float(h2),
        "h3": float(h3),
        "h4": float(h4),
        "aggregated": float(aggregated),
    }


def simulate(
    x1, x2, x3, x4, x5,
    alpha=DEFAULT_PARAMS["alpha"],
    alpha2=DEFAULT_PARAMS["alpha2"],
    w3=DEFAULT_PARAMS["w3"],
    w4=DEFAULT_PARAMS["w4"],
    eta=DEFAULT_PARAMS["eta"],
    dt=DEFAULT_PARAMS["dt"],
    o0=DEFAULT_PARAMS["o0"],
    steps=DEFAULT_PARAMS["steps"],
):
    """Run the model for `steps` time steps.

    The inputs do not change over time, so the hidden nodes are constant and
    O(t) moves toward the aggregated impact:

        O(t+1) = O(t) + eta * (aggregated - O(t)) * dt
    """
    result = hidden_nodes(x1, x2, x3, x4, x5, alpha, alpha2, w3, w4)

    trajectory = np.zeros(int(steps) + 1)
    trajectory[0] = o0
    for t in range(1, int(steps) + 1):
        trajectory[t] = (
            trajectory[t - 1]
            + eta * (result["aggregated"] - trajectory[t - 1]) * dt
        )

    result["trajectory"] = trajectory
    result["final"] = float(trajectory[-1])
    return result

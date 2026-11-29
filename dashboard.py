import os

import numpy as np
import pandas as pd
import requests
import streamlit as st

from model import DEFAULT_PARAMS as D, INPUT_NAMES, simulate
from sources import (
    BASIS_LABELS, LINK_EVIDENCE, PARAMETER_EVIDENCE, REFERENCES, cite,
)


st.set_page_config(
    page_title="Season Ticket Renewal Dashboard",
    page_icon="🎟️",
    layout="wide",
)

API_URL = os.environ.get("RENEWAL_API_URL", "http://localhost:5000")
API_KEY = os.environ.get("RENEWAL_API_KEY", "")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIAGRAM_PATH = os.path.join(BASE_DIR, "docs", "model_diagram.png")

# Definitions and effects come from Variable_Definitions.docx.
INPUT_VARIABLES = [
    {
        "Symbol": "X1",
        "Variable": "Seat quality",
        "Meaning (0–1)": "How good the holder's seat is (comfort, view, location). 0 = poor, 1 = excellent.",
        "Effect in the model": "Raises satisfaction (h1)",
        "Default": 0.7,
    },
    {
        "Symbol": "X2",
        "Variable": "Team performance",
        "Meaning (0–1)": "How well the team is doing on the field. 0 = poor, 1 = excellent.",
        "Effect in the model": "Raises satisfaction (h1), with a smaller weight because research shows a weaker effect",
        "Default": 0.6,
    },
    {
        "Symbol": "X3",
        "Variable": "Expensive price",
        "Meaning (0–1)": "How heavy the renewal price feels. 0 = cheap, 1 = very expensive. Higher is worse for the customer.",
        "Effect in the model": "Lowers satisfaction (h1) and lowers switching cost (h2)",
        "Default": 0.5,
    },
    {
        "Symbol": "X4",
        "Variable": "Package benefit",
        "Meaning (0–1)": "Perks that come with the ticket (discounts, exclusive benefits, priority). 0 = none, 1 = many.",
        "Effect in the model": "Raises switching cost (h2)",
        "Default": 0.6,
    },
    {
        "Symbol": "X5",
        "Variable": "Stadium access",
        "Meaning (0–1)": "How easy it is to get to the stadium. 0 = hard, 1 = easy.",
        "Effect in the model": "Raises switching cost (h2)",
        "Default": 0.5,
    },
]

HIDDEN_VARIABLES = [
    {
        "Symbol": "h1",
        "Variable": "Satisfaction",
        "Meaning (0–1)": "How happy the holder is with the season ticket experience. Built from seat quality and team performance, then reduced by high price.",
        "Effect in the model": "Lowers peer pressure (h3) and turnover (h4)",
    },
    {
        "Symbol": "h2",
        "Variable": "Switching cost",
        "Meaning (0–1)": "How locked-in the holder feels after buying. It comes from package benefit and access. If the renewal price is raised, the lock-in becomes weaker, so price is a negative factor here.",
        "Effect in the model": "Lowers peer pressure (h3) and turnover (h4)",
    },
    {
        "Symbol": "h3",
        "Variable": "Peer pressure",
        "Meaning (0–1)": "Pressure from other people to leave. When satisfaction and switching cost are both high, this is low because the holder no longer cares what others say.",
        "Effect in the model": "Lowers renewal (O)",
    },
    {
        "Symbol": "h4",
        "Variable": "Turnover",
        "Meaning (0–1)": "The tendency to leave (churn). It follows the same logic as peer pressure: low when satisfaction and switching cost are both high.",
        "Effect in the model": "Lowers renewal (O)",
    },
]

OUTPUT_VARIABLES = [
    {
        "Symbol": "O",
        "Variable": "Renewal rate",
        "Meaning (0–1)": "How likely the holder is to renew, from 0 (leaves) to 1 (renews). It depends on two negative factors, so it goes up when peer pressure and turnover go down.",
        "Effect in the model": "Final output",
    },
]


# key, plain name, what 0 means, what 1 means, is a higher value better?
SLIDERS = [
    ("X1", "Seat quality", "poor seat", "excellent seat", True),
    ("X2", "Team performance", "losing", "winning", True),
    ("X3", "Ticket price", "cheap", "very expensive", False),
    ("X4", "Package benefits", "no perks", "many perks", True),
    ("X5", "Stadium access", "hard to reach", "easy to reach", True),
]

# Short action labels for the "What would help most?" chart.
LEVER_LABELS = {
    "X1": "Better seats",
    "X2": "Better team",
    "X3": "Lower price",
    "X4": "More perks",
    "X5": "Easier access",
}

PRESETS = {
    "Excel worked example": {"X1": 0.7, "X2": 0.6, "X3": 0.5, "X4": 0.6, "X5": 0.5},
    "Happy fan, fair price": {"X1": 0.8, "X2": 0.7, "X3": 0.2, "X4": 0.7, "X5": 0.8},
    "Big price hike": {"X1": 0.7, "X2": 0.6, "X3": 0.9, "X4": 0.6, "X5": 0.5},
    "Losing season": {"X1": 0.5, "X2": 0.1, "X3": 0.4, "X4": 0.5, "X5": 0.5},
    "Bare-bones ticket": {"X1": 0.4, "X2": 0.5, "X3": 0.5, "X4": 0.0, "X5": 0.2},
}
DEFAULT_PRESET = "Excel worked example"

PARAM_SLIDERS = [
    # key, label, min, max, step, help
    ("alpha", "α · weight of team performance in satisfaction", 0.0, 1.0, 0.05,
     "0 = only seat quality matters, 1 = only team performance matters."),
    ("alpha2", "α₂ · weight of package benefits in switching cost", 0.0, 1.0, 0.05,
     "0 = only stadium access matters, 1 = only package benefits matter."),
    ("w3", "w3 · weight of peer pressure", 0.0, 1.0, 0.05, None),
    ("w4", "w4 · weight of turnover", 0.0, 1.0, 0.05, None),
    ("eta", "η · how fast the rate adapts", 0.0, 1.0, 0.05, None),
    ("dt", "Δt · time step", 0.1, 2.0, 0.1, None),
    ("o0", "O(0) · starting renewal rate", 0.0, 1.0, 0.01, None),
    ("steps", "Time steps", 5, 100, 1, None),
]


def variable_frame(variables):
    return pd.DataFrame(variables)[
        ["Symbol", "Variable", "Meaning (0–1)", "Effect in the model"]
    ]


def init_state():
    for key, value in PRESETS[DEFAULT_PRESET].items():
        st.session_state.setdefault(key, value)
    for key, value in D.items():
        st.session_state.setdefault(key, value)


def apply_preset():
    name = st.session_state.get("preset")
    if name in PRESETS:
        st.session_state.update(PRESETS[name])
        st.toast(f"Loaded preset: {name}")
    st.session_state["preset"] = None


def reset_parameters():
    st.session_state.update(D)


def current_inputs():
    return {name: st.session_state[name] for name in INPUT_NAMES}


def current_params():
    return {key: st.session_state[key] for key in D}


def run(inputs, params):
    return simulate(*(inputs[name] for name in INPUT_NAMES), **params)


def verdict(rate):
    if rate >= 0.65:
        return "Likely to renew", "green", ":material/thumb_up:"
    if rate >= 0.40:
        return "Undecided", "orange", ":material/help:"
    return "Likely to leave", "red", ":material/thumb_down:"


def lever_frame(inputs, params, base_rate):
    """How much the renewal rate changes if each input improves by 0.1."""
    rows = []
    for key, name, _, _, higher_is_better in SLIDERS:
        moved = dict(inputs)
        step = 0.1 if higher_is_better else -0.1
        moved[key] = min(1.0, max(0.0, moved[key] + step))
        change = (run(moved, params)["final"] - base_rate) * 100
        label = LEVER_LABELS[key]
        if moved[key] == inputs[key]:
            label += " (maxed)"
        rows.append({"Change (by 0.1)": label, "Renewal rate gain (points)": change})
    return pd.DataFrame(rows).sort_values(
        "Renewal rate gain (points)", ascending=False
    )


def api_headers():
    return {"X-API-Key": API_KEY} if API_KEY else {}


def describe_api_error(exc, api_url):
    response = getattr(exc, "response", None)
    if response is not None and response.status_code == 401:
        return (
            "The API rejected the request (401). Set **RENEWAL_API_KEY** to "
            "the same value the API uses, then restart the dashboard."
        )
    if isinstance(exc, (requests.ConnectionError, requests.Timeout)):
        return (
            f"Can't reach the API at {api_url}. Start it in another terminal "
            "with `myenv/bin/python main.py`."
        )
    return f"The API returned an error: {exc}"


@st.cache_data(ttl=30, show_spinner="Loading saved scenarios…")
def load_scenarios(api_url):
    response = requests.get(
        f"{api_url.rstrip('/')}/renewal_rates", headers=api_headers(), timeout=5
    )
    response.raise_for_status()
    return response.json()


def save_scenario(api_url, inputs, params):
    response = requests.post(
        f"{api_url.rstrip('/')}/renewal_rates",
        json={**inputs, **params},
        headers=api_headers(),
        timeout=10,
    )
    response.raise_for_status()
    return next(iter(response.json()))


init_state()
st.session_state.setdefault("api_url", API_URL)


with st.sidebar:
    st.header("About")
    st.markdown(
        "Predicts how likely a **season-ticket holder is to renew**, based on "
        "five things they experience. Every value runs from **0 to 1**."
    )
    st.markdown(
        "1. Set the five inputs in the **simulator**.\n"
        "2. Read the predicted renewal rate and what would raise it.\n"
        "3. **Save** scenarios you want to compare."
    )
    st.info(
        "The weights follow published research on **which factors matter "
        "more**. The papers don't give exact numbers, so the values "
        "themselves are our choice. See **How the model works → Where the "
        "weights come from**.",
        icon=":material/menu_book:",
    )
    st.caption(
        "ICT 338 Intelligent Systems · Week 5  \n"
        "Sources: Renewal_Model_Conceptual_Numerical.xlsx, "
        "Variable_Definitions.docx"
    )

st.title("🎟️ Season Ticket Renewal Model")
st.caption("Will a season-ticket holder renew? Try different situations and see.")

simulator_tab, saved_tab, model_tab = st.tabs(
    [":material/tune: What-if simulator",
     ":material/bookmarks: Saved scenarios",
     ":material/schema: How the model works"]
)


with simulator_tab:
    controls, results = st.columns([1, 1.5], gap="large")

    with controls:
        with st.container(border=True):
            st.markdown("##### The holder's situation")
            st.selectbox(
                "Start from a preset",
                list(PRESETS),
                index=None,
                placeholder="Choose a preset…",
                key="preset",
                on_change=apply_preset,
            )
            for key, name, low, high, higher_is_better in SLIDERS:
                st.slider(
                    f"{name} ({key})",
                    0.0, 1.0, step=0.05, key=key,
                    help=f"0 = {low}, 1 = {high}."
                    + ("" if higher_is_better else " Higher is worse."),
                )

        with st.expander("Model settings (advanced)", icon=":material/settings:"):
            st.caption(
                "Defaults match the Excel worked example. Hover the ? on each "
                "setting to see which research it is based on."
            )
            for key, label, low, high, step, help_text in PARAM_SLIDERS:
                evidence = PARAMETER_EVIDENCE[key]
                source_help = (
                    (help_text + "\n\n" if help_text else "")
                    + evidence["why"]
                    + "\n\n**Source:** " + cite(evidence["refs"])
                )
                st.slider(label, low, high, step=step, key=key, help=source_help)
            st.button("Reset to defaults", on_click=reset_parameters,
                      icon=":material/restart_alt:")

    inputs = current_inputs()
    params = current_params()
    outcome = run(inputs, params)
    rate = outcome["final"]
    label, color, icon = verdict(rate)

    with results:
        with st.container(border=True):
            headline, badge_column = st.columns([2, 1], vertical_alignment="center")
            with headline:
                st.metric(
                    "Predicted renewal rate",
                    f"{rate:.1%}",
                    help="O after the chosen number of time steps. "
                    "0% = will leave, 100% = will renew.",
                )
            with badge_column:
                st.badge(label, icon=icon, color=color)
            st.progress(min(max(rate, 0.0), 1.0))
            st.caption(
                f"Roughly {round(rate * 100)} out of 100 holders in this "
                "situation would renew. Below 40% = likely to leave, "
                "40–65% = undecided, 65% and up = likely to renew."
            )

        st.markdown("##### Why: the four hidden factors")
        factor_columns = [*st.columns(2), *st.columns(2)]
        factors = [
            ("Satisfaction", "h1", True, "How happy the holder is. Comes from seat quality and team performance, reduced by price."),
            ("Switching cost", "h2", True, "How locked-in the holder feels. Comes from package benefits and access, reduced by price."),
            ("Peer pressure", "h3", False, "Pressure from others to leave. Low when satisfaction and switching cost are high."),
            ("Turnover", "h4", False, "Tendency to leave. Currently uses the same formula as peer pressure."),
        ]
        for column, (name, key, good_when_high, help_text) in zip(factor_columns, factors):
            with column:
                st.metric(
                    f"{name} ({key}) · " + (
                        "higher is better" if good_when_high else "lower is better"
                    ),
                    f"{outcome[key]:.2f}",
                    help=help_text,
                    border=True,
                )

        st.markdown("##### What would help most?")
        st.caption("Change in renewal rate if each input improves by 0.1.")
        levers = lever_frame(inputs, params, rate)
        st.bar_chart(
            levers,
            x="Change (by 0.1)",
            y="Renewal rate gain (points)",
            x_label="",
            horizontal=True,
            sort=False,
            height=230,
        )
        best = levers.iloc[0]
        if best["Renewal rate gain (points)"] > 0.05:
            st.info(
                f"**{best['Change (by 0.1)']}** gives the biggest gain "
                "for the same 0.1 step: "
                f"+{best['Renewal rate gain (points)']:.1f} points.",
                icon=":material/lightbulb:",
            )

        with st.expander("How the rate settles over time", icon=":material/show_chart:"):
            steps = params["steps"]
            st.line_chart(
                pd.DataFrame({
                    "Time step": np.arange(steps + 1),
                    "Renewal rate": outcome["trajectory"],
                    "Where it settles": np.full(steps + 1, outcome["aggregated"]),
                }),
                x="Time step",
                y=["Renewal rate", "Where it settles"],
                y_label="Rate (0–1)",
                height=280,
            )
            st.caption(
                "Each step, the renewal rate moves part of the way toward the "
                "value where it settles (the aggregated impact)."
            )

        with st.expander("What if the price changes?", icon=":material/sell:"):
            levels = sorted({round(min(1.0, max(0.0, inputs["X3"] + d)), 2)
                             for d in (-0.2, 0.0, 0.2, 0.4)})
            price_rows = []
            for level in levels:
                moved = dict(inputs, X3=level)
                price_rows.append({
                    "Ticket price (X3)": f"{level:.2f}"
                    + (" (current)" if level == round(inputs["X3"], 2) else ""),
                    "Renewal rate (%)": run(moved, params)["final"] * 100,
                })
            st.bar_chart(
                pd.DataFrame(price_rows),
                x="Ticket price (X3)",
                y="Renewal rate (%)",
                sort=False,
                height=260,
            )
            st.caption(
                "A higher price lowers both satisfaction and switching cost, "
                "so the renewal rate falls."
            )

        if st.button("Save this scenario", type="primary",
                     icon=":material/bookmark_add:"):
            try:
                scenario_id = save_scenario(
                    st.session_state["api_url"], inputs, params
                )
                load_scenarios.clear()
                st.toast(f"Saved as {scenario_id}", icon=":material/check_circle:")
            except requests.RequestException as exc:
                st.error(describe_api_error(exc, st.session_state["api_url"]))


with saved_tab:
    top_left, top_right = st.columns([3, 1], vertical_alignment="bottom")
    with top_left:
        st.markdown("##### Saved scenarios")
        st.caption("Stored in Firestore, read through the Flask API.")
    with top_right:
        if st.button("Refresh", icon=":material/refresh:", width="stretch"):
            load_scenarios.clear()

    with st.expander("Connection settings", icon=":material/link:"):
        st.text_input("API base URL", key="api_url")
        st.caption(
            "API key: " + ("set from RENEWAL_API_KEY" if API_KEY else "not set")
        )

    api_url = st.session_state["api_url"]
    try:
        saved = load_scenarios(api_url)
        saved_error = None
    except requests.RequestException as exc:
        saved, saved_error = None, describe_api_error(exc, api_url)

    if saved_error:
        st.error(saved_error, icon=":material/cloud_off:")
    elif not saved:
        st.info(
            "No scenarios yet. Use **Save this scenario** in the simulator.",
            icon=":material/inbox:",
        )
    else:
        rows = []
        for scenario_id, payload in saved.items():
            stored_inputs = payload.get("inputs", {})
            row = {"Scenario": scenario_id}
            for key, name, *_ in SLIDERS:
                row[f"{name} ({key})"] = payload.get(key, stored_inputs.get(key))
            rate_value = payload.get("renewal_rate")
            row["Renewal rate"] = rate_value * 100 if rate_value is not None else None
            row["Verdict"] = verdict(rate_value)[0] if rate_value is not None else ""
            row["Model"] = "Current" if "parameters" in payload else "Old timing"
            rows.append(row)

        frame = pd.DataFrame(rows)
        frame["_order"] = frame["Scenario"].str.extract(r"(\d+)$").astype(float)
        frame = frame.sort_values("_order").drop(columns="_order")

        summary = st.columns(3)
        summary[0].metric("Scenarios", len(frame), border=True)
        summary[1].metric(
            "Average renewal rate", f"{frame['Renewal rate'].mean():.1f}%", border=True
        )
        best_row = frame.loc[frame["Renewal rate"].idxmax()]
        summary[2].metric(
            "Best scenario", best_row["Scenario"],
            f"{best_row['Renewal rate']:.1f}%", delta_color="off", border=True,
        )

        old_count = int((frame["Model"] == "Old timing").sum())
        if old_count:
            st.warning(
                f"{old_count} scenario(s) were saved with the old API timing, "
                "so their rates are too low. Recompute them with "
                "`myenv/bin/python scripts/recompute_scenarios.py --apply`.",
                icon=":material/history:",
            )

        st.dataframe(
            frame,
            hide_index=True,
            width="stretch",
            column_config={
                "Renewal rate": st.column_config.ProgressColumn(
                    "Renewal rate", min_value=0, max_value=100, format="%.1f%%"
                ),
                **{
                    f"{name} ({key})": st.column_config.NumberColumn(format="%.2f")
                    for key, name, *_ in SLIDERS
                },
            },
        )

        st.bar_chart(
            frame,
            x="Scenario",
            y="Renewal rate",
            y_label="Renewal rate (%)",
            sort=False,
            height=280,
        )


with model_tab:
    st.markdown("##### How the model works")
    st.write(
        "Five inputs shape two feelings: **satisfaction** and **switching "
        "cost** (how locked-in the holder is). When those are low, **peer "
        "pressure** and **turnover** rise, and the **renewal rate** falls. "
        "Price is the only input that pushes renewal down."
    )
    if os.path.exists(DIAGRAM_PATH):
        st.image(DIAGRAM_PATH, width="stretch")

    st.markdown("##### Where the weights come from")
    st.write(
        "Each weight follows what published studies found about **which "
        "factor matters more**. None of the papers gives the exact numbers, "
        "so the values are our assumptions, chosen to match that evidence."
    )
    weight_rows = []
    for key, evidence in PARAMETER_EVIDENCE.items():
        weight_rows.append({
            "Parameter": evidence["name"],
            "Value": D[key],
            "Basis": BASIS_LABELS[evidence["basis"]],
            "Why this value": evidence["why"],
            "Who said it": cite(evidence["refs"]),
        })
    st.dataframe(
        pd.DataFrame(weight_rows),
        hide_index=True,
        width="stretch",
        column_config={
            "Value": st.column_config.NumberColumn(format="%g", width="small"),
            "Why this value": st.column_config.TextColumn(width="large"),
            "Who said it": st.column_config.TextColumn(width="medium"),
        },
    )

    with st.expander("Evidence for each arrow (+/−)", icon=":material/fact_check:"):
        st.dataframe(
            pd.DataFrame(
                [
                    {"Link": link, "Sign": sign, "Support": strength,
                     "Who said it": cite(refs)}
                    for link, sign, strength, refs in LINK_EVIDENCE
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "\"Definition-based\" means the sign comes from how we defined "
            "the variable, not from a paper."
        )

    with st.expander("References", icon=":material/library_books:"):
        st.markdown(
            "\n".join(
                f"{ref_id}. {ref['citation']} [Link]({ref['link']})"
                for ref_id, ref in REFERENCES.items()
            )
        )
        st.caption(
            "From the References sheet of Renewal_Model_Conceptual_Numerical.xlsx. "
            "Check each link before citing."
        )

    with st.expander("What each variable means", icon=":material/menu_book:"):
        st.markdown("**Inputs: X1 to X5**")
        st.dataframe(variable_frame(INPUT_VARIABLES), hide_index=True, width="stretch")
        st.markdown("**Hidden factors: h1 to h4**")
        st.dataframe(variable_frame(HIDDEN_VARIABLES), hide_index=True, width="stretch")
        st.markdown("**Output: O**")
        st.dataframe(variable_frame(OUTPUT_VARIABLES), hide_index=True, width="stretch")

    with st.expander("Equations", icon=":material/function:"):
        left_equations, right_equations = st.columns(2)
        with left_equations:
            st.latex(r"h_1 = (\alpha X_2 + (1-\alpha) X_1)(1-X_3)")
            st.latex(r"h_2 = (\alpha_2 X_4 + (1-\alpha_2) X_5)(1-X_3)")
            st.latex(r"h_3 = h_4 = (1-h_1)(1-h_2)")
        with right_equations:
            st.latex(r"\text{impact} = w_3(1-h_3) + w_4(1-h_4)")
            st.latex(r"O(t+1) = O(t) + \eta \,(\text{impact} - O(t))\,\Delta t")
        st.caption(
            "The (1 − value) parts flip a negative factor: a high price (X3) "
            "lowers both satisfaction and switching cost. h3 and h4 currently "
            "share one formula, so they are always equal."
        )

"""Where each model weight comes from.

Taken from the References sheet and the "Links" table of
Renewal_Model_Conceptual_Numerical.xlsx. The papers support the DIRECTION
of each link and the RELATIVE size of the weights (which input matters more).
None of them gives the exact numbers used here, so every value is still an
assumption that follows that evidence.
"""

REFERENCES = {
    1: {
        "short": "McDonald, Karg & Vocino (2013)",
        "citation": "McDonald, Karg & Vocino (2013). Measuring "
                    "season ticket holder satisfaction: Rationale, scale "
                    "development and longitudinal validation. Sport Management "
                    "Review, 16, 41-53.",
        "link": "https://www.sciencedirect.com/science/article/abs/pii/S1441352312000721",
    },
    2: {
        "short": "Won & Lee (2022)",
        "citation": "Won & Lee (2022). What influences season ticket holders' "
                    "satisfaction and renewal intention? The role of season "
                    "ticket service quality. Managing Sport and Leisure.",
        "link": "https://www.tandfonline.com/doi/abs/10.1080/23750472.2022.2072372",
    },
    3: {
        "short": "Chang, Warren & Katz (2023)",
        "citation": "Chang, Warren & Katz (2023). Determinants of subscription "
                    "renewal behavior in sport spectatorship services: A CHAID "
                    "decision tree modeling approach. Sport Marketing "
                    "Quarterly, 32(2).",
        "link": "https://doi.org/10.32731/SMQ.322.062023.03",
    },
    4: {
        "short": "Katz, Heere & Melton (2020)",
        "citation": "Katz, Heere & Melton (2020). Predicting fan "
                    "behavior through egocentric network analysis: Examining "
                    "season-ticket holder renewal. Journal of Sport "
                    "Management, 34(3), 217-228.",
        "link": "https://journals.humankinetics.com/view/journals/jsm/34/3/article-p217.xml",
    },
    5: {
        "short": "Karg, Tamaddoni, McDonald & Ewing (2021)",
        "citation": "Karg, Tamaddoni, McDonald & Ewing (2021). "
                    "Predicting season ticket holder retention using rich "
                    "behavioral data. Journal of Sport Management, 35(5), "
                    "426-439.",
        "link": "https://journals.humankinetics.com/view/journals/jsm/35/5/article-p426.xml",
    },
    6: {
        "short": "McDonald (2010)",
        "citation": "McDonald (2010). The factors influencing churn rates "
                    "among season ticket holders: An empirical analysis. "
                    "Journal of Sport Management, 24(6), 676-701.",
        "link": "https://doi.org/10.1123/jsm.24.6.676",
    },
    7: {
        "short": "Jones, Mothersbaugh & Beatty (2002)",
        "citation": "Jones, Mothersbaugh & Beatty (2002). "
                    "Why customers stay: Measuring the underlying dimensions of "
                    "services switching costs. Journal of Business Research, "
                    "55(6), 441-450.",
        "link": "https://doi.org/10.1016/S0148-2963(00)00168-5",
    },
    8: {
        "short": "Jones, Reynolds, Mothersbaugh & Beatty (2007)",
        "citation": "Jones, Reynolds, Mothersbaugh & Beatty (2007). The positive and negative effects of "
                    "switching costs on relational outcomes. Journal of Service "
                    "Research, 9(4).",
        "link": "https://journals.sagepub.com/doi/10.1177/1094670507299382",
    },
    9: {
        "short": "Blut, Beatty, Evanschitzky & Brock (2014)",
        "citation": "Blut, Beatty, Evanschitzky & Brock (2014). The impact of service characteristics on the "
                    "switching costs-customer loyalty link. Journal of "
                    "Retailing.",
        "link": "https://www.sciencedirect.com/science/article/abs/pii/S0022435914000281",
    },
    10: {
        "short": "Marketing Letters article",
        "citation": "Strengthening the satisfaction loyalty link: the role of "
                    "relational switching costs. Marketing Letters. "
                    "(Authors not listed in the Excel file - check before citing.)",
        "link": "https://link.springer.com/article/10.1007/s11002-021-09590-8",
    },
    11: {
        "short": "JRFM 15(9), 392",
        "citation": "Season ticketing as a risk management tool in professional "
                    "team sports: A pricing analysis of German soccer and "
                    "basketball. Journal of Risk and Financial Management, "
                    "15(9), 392. (Authors not listed in the Excel file - check "
                    "before citing.)",
        "link": "https://www.mdpi.com/1911-8074/15/9/392",
    },
}

# One entry per model parameter. "basis" says how much the research backs it:
#   "research"   - the papers support the direction / relative size
#   "partial"    - some support, but part of it is our own definition
#   "assumption" - a modelling choice with no paper behind it
PARAMETER_EVIDENCE = {
    "alpha": {
        "name": "α · team performance vs seat quality in satisfaction (h1)",
        "why": "Below 0.5, so team performance counts less than seat quality. "
               "On-field performance is part of satisfaction, but it mattered "
               "less than expected and satisfaction stayed steady when the "
               "team's results swung. Home ground (seat) is one of the five "
               "validated satisfaction constructs.",
        "refs": [1, 3],
        "basis": "research",
    },
    "alpha2": {
        "name": "α₂ · package benefit vs stadium access in switching cost (h2)",
        "why": "Above 0.5, so package benefits count more than access. Lost "
               "benefits are a recognised switching cost, and exclusive "
               "benefits were key branches in renewal decision trees. Access "
               "has only indirect support (a transport ticket as one season-"
               "ticket feature).",
        "refs": [3, 7, 8, 11],
        "basis": "research",
    },
    "w3": {
        "name": "w3 · weight of peer pressure on renewal",
        "why": "The smaller of the two output weights. Peers and networks do "
               "influence renewal, but that study found supportive networks "
               "RAISE renewal; the negative sign (pressure to leave) is our "
               "own definition.",
        "refs": [4],
        "basis": "partial",
    },
    "w4": {
        "name": "w4 · weight of turnover (churn) on renewal",
        "why": "The larger output weight, because churn has the strongest "
               "support: satisfaction predicts renewal intention, and season-"
               "ticket churn often exceeds 20% and relates to attendance and "
               "tenure.",
        "refs": [1, 2, 5, 6],
        "basis": "research",
    },
    "eta": {
        "name": "η · adaptation rate",
        "why": "How fast the renewal rate moves toward its target each step. "
               "The update rule comes from the Week 5 ABMS slides; the value "
               "0.5 is a modelling choice, not from a paper.",
        "refs": [],
        "basis": "assumption",
    },
    "dt": {
        "name": "Δt · time step",
        "why": "Simulation time step. Modelling choice.",
        "refs": [],
        "basis": "assumption",
    },
    "o0": {
        "name": "O(0) · starting renewal rate",
        "why": "Neutral starting point (0.5). Modelling choice; the final "
               "value does not depend on it once the rate has settled.",
        "refs": [],
        "basis": "assumption",
    },
    "steps": {
        "name": "Time steps",
        "why": "Enough steps for the rate to settle. Modelling choice.",
        "refs": [],
        "basis": "assumption",
    },
}

# Evidence for the direction (+/-) of each link: the "Links" table on the
# Conceptual sheet of the Excel file, row for row.
LINK_EVIDENCE = [
    ("X1 Seat quality → h1 Satisfaction", "+", "Moderate", [1, 3]),
    ("X2 Team performance → h1 Satisfaction", "+ (weaker)", "Strong for direction", [1]),
    ("X3 Price → h1 Satisfaction", "−", "Moderate", [3, 11]),
    ("X3 Price → h2 Switching cost", "−", "Definition-based", [7, 8]),
    ("X4 Package benefit → h2 Switching cost", "+", "Good", [3, 7, 8]),
    ("X5 Stadium access → h2 Switching cost", "+", "Weak", [11]),
    ("h1 Satisfaction → h4 Turnover", "−", "Strong", [1, 2]),
    ("h2 Switching cost → h4 Turnover", "−", "Good", [7, 9, 10]),
    ("h1, h2 → h3 Peer pressure", "− (both)", "Definition-based", []),
    ("h3 Peer pressure → O Renewal rate", "−", "Relevance only", [4]),
    ("h4 Turnover → O Renewal rate", "−", "Strong", [5, 6]),
]

BASIS_LABELS = {
    "research": "Backed by research",
    "partial": "Partly backed",
    "assumption": "Modelling choice",
}


def cite(ref_ids):
    """Short in-text citation, e.g. 'McDonald, Karg & Vocino (2013) [1]'."""
    if not ref_ids:
        return "No paper (modelling choice)"
    return "; ".join(
        "{} [{}]".format(REFERENCES[i]["short"], i) for i in ref_ids
    )

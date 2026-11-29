================================================================================
IntelligentSystem - Season Ticket Renewal Model
================================================================================

OVERVIEW
--------
This project implements the season-ticket renewal model from the ICT 338
Intelligent Systems Week 5 material (ABMS for customer behavior).

It has two parts:

  1. A Flask REST API that computes a renewal rate from five 0-1 inputs and
     stores every scenario in Google Cloud Firestore.
  2. A Streamlit dashboard that explains what each variable means, draws the
     model flow, and lets you run what-if simulations.

The model itself is simple:

  Inputs X1-X5 -> hidden nodes h1/h2 -> hidden nodes h3/h4 -> output O

All variables are measured on a 0-1 scale. Each weight follows published
research on the direction of each link and on which factor matters more (see
WHERE THE WEIGHTS COME FROM). The papers do not give exact numbers, so the
values themselves are assumptions chosen to match that evidence.


PROJECT FILES
-------------
model.py                                 The model equations and default
                                         parameters (shared by API + dashboard)
sources.py                               Research evidence and references for
                                         every weight and link
main.py                                  Flask API + Firestore persistence
dashboard.py                             Streamlit dashboard
tests/                                   pytest tests (no Firebase key needed)
docs/model_diagram.svg / .png            Conceptual diagram of the model
requirements.txt                         Python dependencies
requirements-dev.txt                     Test dependencies (pytest)
scripts/recompute_scenarios.py           Recompute scenarios saved with the old
                                         API timing (dry run by default)
deliverables/                            Final submission files:
  1_Graph_Matrix_Representation.xlsx       adjacency + signed matrices
  2_Neural_Network_Graph.png / .svg        neural network graph image
  3_Mathematical_Matrix_Representation.xlsx  weight matrices, live formulas
  4_Equations_Document.docx / .doc         all equations, worked example
  Renewal_Model_Conceptual_Numerical.xlsx  original model concept + references
  Variable_Definitions.docx                original variable definitions
key.json                                 Firebase service account key (NOT in git)
myenv/                                   Local virtual environment (NOT in git)


REQUIREMENTS AND SETUP
----------------------
Python 3.14 was used for this project.

Create and activate the virtual environment, then install the dependencies:

  python3 -m venv myenv
  source myenv/bin/activate
  pip install -r requirements.txt

On this machine (Linux) the environment already exists:

  myenv/bin/python --version
  myenv/bin/pip install -r requirements.txt

Windows (PowerShell):

  py -3.14 -m venv myenv
  .\myenv\Scripts\Activate.ps1
  pip install -r requirements.txt

If PowerShell blocks the activation script, allow it for the current session:

  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Windows (Command Prompt):

  py -3.14 -m venv myenv
  myenv\Scripts\activate.bat
  pip install -r requirements.txt

Use `py -3` instead of `py -3.14` if that is the Python version you have
installed. The rest of this file shows Linux/macOS commands first and the
Windows equivalent next to them.


FIREBASE / FIRESTORE SETUP
--------------------------
1. Create a Firebase project and enable Cloud Firestore.
2. Create a service account key (Firebase console -> Project settings ->
   Service accounts -> Generate new private key) and save it as:

     key.json

   in the project root.

   Alternatively, put the key anywhere and point to it with the
   FIREBASE_CREDENTIALS environment variable.

   Linux/macOS:

     export FIREBASE_CREDENTIALS=/path/to/key.json

   Windows PowerShell:

     $env:FIREBASE_CREDENTIALS = "C:\path\to\key.json"

   Windows Command Prompt:

     set FIREBASE_CREDENTIALS=C:\path\to\key.json

3. The key is already excluded by .gitignore. Never commit or share it.
   Keep its permissions restricted.

   Linux/macOS:

     chmod 600 key.json

   Windows (Command Prompt):

     icacls key.json /inheritance:r /grant:r "%USERNAME%:R"

   You can also use File Explorer -> Properties -> Security to allow only
   your account to read the file.

Firestore layout:

  renewal_rates/{renewal_rateN}
    X1, X2, X3, X4, X5           top-level copies of the inputs
    inputs: {X1..X5}             nested copies of the inputs
    parameters: {alpha, alpha2, w3, w4, eta, dt, o0, steps}
                                 the model parameters used for this scenario
    intermediates: {h1..h4, s}   hidden node values
    renewal_rate: number         final O value

  meta/renewal_rate_counter
    value: number                last used numeric scenario id


WINDOWS QUICK START
-------------------
Open PowerShell in the project folder (the folder containing main.py), then:

  py -3.14 -m venv myenv
  .\myenv\Scripts\Activate.ps1
  pip install -r requirements.txt

Start the API:

  .\myenv\Scripts\python.exe main.py

Open a second PowerShell window in the same folder and start the dashboard:

  .\myenv\Scripts\streamlit.exe run dashboard.py

Then open:

  API:       http://localhost:5000/renewal_rates
  Dashboard: http://localhost:8501

If PowerShell refuses to run the activation script, run this once in the
current window and try again:

  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

If `py -3.14` is not available, use `py -3` or the full path to your Python
executable. On Windows the virtual environment lives in `myenv\Scripts\`, not
`myenv/bin/`.


RUNNING THE PROJECT
-------------------
Linux/macOS - start the API (terminal 1):

  cd /home/niehlz/Projects/IntelligentSystem
  myenv/bin/python main.py

Windows PowerShell - start the API (terminal 1):

  cd C:\path\to\IntelligentSystem
  .\myenv\Scripts\python.exe main.py

Windows Command Prompt - start the API (terminal 1):

  cd C:\path\to\IntelligentSystem
  myenv\Scripts\python.exe main.py

  API: http://localhost:5000

By default the API listens only on this machine (127.0.0.1). Optional
environment variables:

  API_HOST          Address to listen on (default 127.0.0.1)
  API_PORT          Port (default 5000)
  RENEWAL_API_KEY   If set, every request must send it in the X-API-Key
                    header. The dashboard reads the same variable and sends
                    it for you.

The API refuses to start on a non-local address (for example
API_HOST=0.0.0.0) unless RENEWAL_API_KEY is set.

Linux/macOS:

  export RENEWAL_API_KEY=choose-a-long-random-value
  API_HOST=0.0.0.0 myenv/bin/python main.py

Windows PowerShell:

  $env:RENEWAL_API_KEY = "choose-a-long-random-value"
  $env:API_HOST = "0.0.0.0"
  .\myenv\Scripts\python.exe main.py

Linux/macOS - start the dashboard (terminal 2):

  cd /home/niehlz/Projects/IntelligentSystem
  myenv/bin/streamlit run dashboard.py

Windows PowerShell - start the dashboard (terminal 2):

  cd C:\path\to\IntelligentSystem
  .\myenv\Scripts\streamlit.exe run dashboard.py

Windows Command Prompt - start the dashboard (terminal 2):

  cd C:\path\to\IntelligentSystem
  myenv\Scripts\streamlit.exe run dashboard.py

  Dashboard: http://localhost:8501

You can also use `.\myenv\Scripts\python.exe -m streamlit run dashboard.py` on
Windows if the `streamlit.exe` command is not found.

The dashboard's "Saved scenarios" tab reads data through the Flask API, so the
API must be running for that tab. To use a different API address:

  Linux/macOS:

    export RENEWAL_API_URL=http://your-host:5000

  Windows PowerShell:

    $env:RENEWAL_API_URL = "http://your-host:5000"

  Windows Command Prompt:

    set RENEWAL_API_URL=http://your-host:5000


API REFERENCE
-------------
Base URL: http://localhost:5000

  GET    /renewal_rates              List all saved scenarios
  POST   /renewal_rates              Compute and save a new scenario
  GET    /renewal_rates/<id>         Get one scenario
  PUT    /renewal_rates/<id>         Update the renewal_rate value
  DELETE /renewal_rates/<id>         Delete a scenario

POST requires X1, X2, X3, X4 and X5 as numbers between 0 and 1. Both
form-encoded and JSON bodies are accepted.

POST can also override any model parameter. Anything not given uses the
defaults in model.py, and the values used are saved under "parameters":

  alpha, alpha2, w3, w4, eta, o0   0 to 1
  dt                               0.01 to 2
  steps                            integer, 1 to 10000

PUT requires renewal_rate as a number between 0 and 1.

If RENEWAL_API_KEY is set, add the header to every request, for example:

  curl -H "X-API-Key: $RENEWAL_API_KEY" http://localhost:5000/renewal_rates

Form example:

  curl -X POST http://localhost:5000/renewal_rates \
    -d "X1=0.5" -d "X2=0.7" -d "X3=0.1" -d "X4=0.6" -d "X5=0.8"

JSON example:

  curl -X POST http://localhost:5000/renewal_rates \
    -H "Content-Type: application/json" \
    -d '{"X1": 0.5, "X2": 0.7, "X3": 0.1, "X4": 0.6, "X5": 0.8}'

JSON example with parameter overrides:

  curl -X POST http://localhost:5000/renewal_rates \
    -H "Content-Type: application/json" \
    -d '{"X1": 0.5, "X2": 0.7, "X3": 0.1, "X4": 0.6, "X5": 0.8, "steps": 50}'

Windows curl notes:

  Windows 10/11 includes curl.exe. Use `curl.exe` in PowerShell, because
  older PowerShell versions alias `curl` to Invoke-WebRequest.

  PowerShell, form data:

    curl.exe -X POST http://localhost:5000/renewal_rates -d "X1=0.5" -d "X2=0.7" -d "X3=0.1" -d "X4=0.6" -d "X5=0.8"

  PowerShell, JSON (single quotes):

    curl.exe -X POST http://localhost:5000/renewal_rates -H "Content-Type: application/json" -d '{"X1": 0.5, "X2": 0.7, "X3": 0.1, "X4": 0.6, "X5": 0.8}'

  Command Prompt, JSON (escaped double quotes):

    curl.exe -X POST http://localhost:5000/renewal_rates -H "Content-Type: application/json" -d "{\"X1\": 0.5, \"X2\": 0.7, \"X3\": 0.1, \"X4\": 0.6, \"X5\": 0.8}"

  In Command Prompt, use ^ at the end of a line to continue a long command.
  On Windows, use curl.exe instead of curl in the other examples too.

Example response (HTTP 201):

  {
    "renewal_rate1": {
      "X1": 0.5, "X2": 0.7, "X3": 0.1, "X4": 0.6, "X5": 0.8,
      "inputs": {"X1": 0.5, "X2": 0.7, "X3": 0.1, "X4": 0.6, "X5": 0.8},
      "parameters": {
        "alpha": 0.4, "alpha2": 0.6, "w3": 0.4, "w4": 0.6,
        "eta": 0.5, "dt": 1.0, "o0": 0.5, "steps": 20
      },
      "intermediates": {
        "h1": 0.522, "h2": 0.612,
        "h3": 0.185464, "h4": 0.185464, "s": 0.814536
      },
      "renewal_rate": 0.8145357000350952
    }
  }

Other examples:

  curl http://localhost:5000/renewal_rates
  curl http://localhost:5000/renewal_rates/renewal_rate1
  curl -X PUT http://localhost:5000/renewal_rates/renewal_rate1 \
    -H "Content-Type: application/json" -d '{"renewal_rate": 0.9}'
  curl -X DELETE http://localhost:5000/renewal_rates/renewal_rate1

Status codes:

  200  successful read / update
  201  scenario created
  204  scenario deleted
  400  missing, non-numeric or out-of-range input
  401  missing or wrong X-API-Key (only when RENEWAL_API_KEY is set)
  404  scenario id not found
  415  request body was not readable (fixed; form and JSON both work now)

Notes:

  - IDs are sequential: renewal_rate1, renewal_rate2, ...
    The counter in meta/renewal_rate_counter is updated in a Firestore
    transaction so concurrent POSTs cannot reuse an ID.
  - PUT merges the new renewal_rate into the existing document, so the stored
    inputs and intermediates are preserved. It returns the whole updated
    scenario.
  - GET /renewal_rates returns a JSON object keyed by scenario id. It returns
    {} when the collection is empty.


MODEL AND VARIABLES
-------------------
A conceptual diagram of the model is in docs/model_diagram.svg (and a PNG
copy in docs/model_diagram.png).

Input layer:

  X1  Seat quality        Comfort and view of the holder's seat.
                          0 = poor, 1 = excellent. Raises h1.
  X2  Team performance    Recent on-field success.
                          0 = poor, 1 = excellent. Raises h1 (smaller weight).
  X3  Expensive price     Perceived price burden.
                          0 = cheap, 1 = very expensive. Higher is worse.
                          Lowers both h1 and h2.
  X4  Package benefit     Perks, discounts, exclusive benefits.
                          0 = none, 1 = many. Raises h2.
  X5  Stadium access      Ease of getting to the stadium.
                          0 = hard, 1 = easy. Raises h2.

Hidden layer:

  h1  Satisfaction        Overall evaluation of the season ticket experience.
                          Lower when price is high.
  h2  Switching cost      How locked-in the holder feels after buying. Falls
                          when the renewal price is raised.
  h3  Peer pressure       Outside pressure from peers to leave. Low when h1
                          and h2 are both high.
  h4  Turnover            Tendency to leave (churn). Same logic as h3.

Output:

  O   Renewal rate        Likelihood the holder renews.
                          0 = leaves, 1 = renews.

Equations:

  h1 = (alpha * X2 + (1 - alpha) * X1) * (1 - X3)
  h2 = (alpha2 * X4 + (1 - alpha2) * X5) * (1 - X3)
  h3 = (1 - h1) * (1 - h2)
  h4 = (1 - h1) * (1 - h2)
  aggregated_impact = w3 * (1 - h3) + w4 * (1 - h4)
  O(t+1) = O(t) + eta * (aggregated_impact - O(t)) * dt

The (1 - value) terms flip a negative factor. For example, a high price X3
lowers both h1 and h2.

NOTE: h3 and h4 currently use the same formula, so they always have equal
values. The dashboard displays this limitation as well.


WHERE THE WEIGHTS COME FROM
---------------------------
Source: the Links table and References sheet of
Renewal_Model_Conceptual_Numerical.xlsx (kept in sources.py). The papers
support the direction and the relative size of each weight; the exact
numbers are our assumptions.

  α · team performance vs seat quality in satisfaction (h1) = 0.4   [Backed by research]
    Below 0.5, so team performance counts less than seat quality. On-field
    performance is part of satisfaction, but it mattered less than expected
    and satisfaction stayed steady when the team's results swung. Home
    ground (seat) is one of the five validated satisfaction constructs.
    Who said it: McDonald, Karg & Vocino (2013) [1]; Chang, Warren & Katz
    (2023) [3]

  α₂ · package benefit vs stadium access in switching cost (h2) = 0.6   [Backed by research]
    Above 0.5, so package benefits count more than access. Lost benefits are
    a recognised switching cost, and exclusive benefits were key branches in
    renewal decision trees. Access has only indirect support (a transport
    ticket as one season-ticket feature).
    Who said it: Chang, Warren & Katz (2023) [3]; Jones, Mothersbaugh &
    Beatty (2002) [7]; Jones, Reynolds, Mothersbaugh & Beatty (2007) [8];
    JRFM 15(9), 392 [11]

  w3 · weight of peer pressure on renewal = 0.4   [Partly backed]
    The smaller of the two output weights. Peers and networks do influence
    renewal, but that study found supportive networks RAISE renewal; the
    negative sign (pressure to leave) is our own definition.
    Who said it: Katz, Heere & Melton (2020) [4]

  w4 · weight of turnover (churn) on renewal = 0.6   [Backed by research]
    The larger output weight, because churn has the strongest support:
    satisfaction predicts renewal intention, and season-ticket churn often
    exceeds 20% and relates to attendance and tenure.
    Who said it: McDonald, Karg & Vocino (2013) [1]; Won & Lee (2022) [2];
    Karg, Tamaddoni, McDonald & Ewing (2021) [5]; McDonald (2010) [6]

  η · adaptation rate = 0.5   [Modelling choice]
    How fast the renewal rate moves toward its target each step. The update
    rule comes from the Week 5 ABMS slides; the value 0.5 is a modelling
    choice, not from a paper.
    Who said it: No paper (modelling choice)

  Δt · time step = 1   [Modelling choice]
    Simulation time step. Modelling choice.
    Who said it: No paper (modelling choice)

  O(0) · starting renewal rate = 0.5   [Modelling choice]
    Neutral starting point (0.5). Modelling choice; the final value does not
    depend on it once the rate has settled.
    Who said it: No paper (modelling choice)

  Time steps = 20   [Modelling choice]
    Enough steps for the rate to settle. Modelling choice.
    Who said it: No paper (modelling choice)

Evidence for each arrow:

  X1 Seat quality → h1 Satisfaction  (+, Moderate)
    McDonald, Karg & Vocino (2013) [1]; Chang, Warren & Katz (2023) [3]
  X2 Team performance → h1 Satisfaction  (+ (weaker), Strong for direction)
    McDonald, Karg & Vocino (2013) [1]
  X3 Price → h1 Satisfaction  (−, Moderate)
    Chang, Warren & Katz (2023) [3]; JRFM 15(9), 392 [11]
  X3 Price → h2 Switching cost  (−, Definition-based)
    Jones, Mothersbaugh & Beatty (2002) [7]; Jones, Reynolds, Mothersbaugh &
    Beatty (2007) [8]
  X4 Package benefit → h2 Switching cost  (+, Good)
    Chang, Warren & Katz (2023) [3]; Jones, Mothersbaugh & Beatty (2002)
    [7]; Jones, Reynolds, Mothersbaugh & Beatty (2007) [8]
  X5 Stadium access → h2 Switching cost  (+, Weak)
    JRFM 15(9), 392 [11]
  h1 Satisfaction → h4 Turnover  (−, Strong)
    McDonald, Karg & Vocino (2013) [1]; Won & Lee (2022) [2]
  h2 Switching cost → h4 Turnover  (−, Good)
    Jones, Mothersbaugh & Beatty (2002) [7]; Blut, Beatty, Evanschitzky &
    Brock (2014) [9]; Marketing Letters article [10]
  h1, h2 → h3 Peer pressure  (− (both), Definition-based)
    No paper (modelling choice)
  h3 Peer pressure → O Renewal rate  (−, Relevance only)
    Katz, Heere & Melton (2020) [4]
  h4 Turnover → O Renewal rate  (−, Strong)
    Karg, Tamaddoni, McDonald & Ewing (2021) [5]; McDonald (2010) [6]

"Definition-based" means the sign comes from how we defined the variable,
not from a paper.

References (check each link before citing):

  [1] McDonald, Karg & Vocino (2013). Measuring season ticket holder
      satisfaction: Rationale, scale development and longitudinal
      validation. Sport Management Review, 16, 41-53.
      https://www.sciencedirect.com/science/article/abs/pii/S1441352312000721
  [2] Won & Lee (2022). What influences season ticket holders' satisfaction
      and renewal intention? The role of season ticket service quality.
      Managing Sport and Leisure.
      https://www.tandfonline.com/doi/abs/10.1080/23750472.2022.2072372
  [3] Chang, Warren & Katz (2023). Determinants of subscription renewal
      behavior in sport spectatorship services: A CHAID decision tree
      modeling approach. Sport Marketing Quarterly, 32(2).
      https://doi.org/10.32731/SMQ.322.062023.03
  [4] Katz, Heere & Melton (2020). Predicting fan behavior through
      egocentric network analysis: Examining season-ticket holder renewal.
      Journal of Sport Management, 34(3), 217-228.
      https://journals.humankinetics.com/view/journals/jsm/34/3/article-p217.xml
  [5] Karg, Tamaddoni, McDonald & Ewing (2021). Predicting season ticket
      holder retention using rich behavioral data. Journal of Sport
      Management, 35(5), 426-439.
      https://journals.humankinetics.com/view/journals/jsm/35/5/article-p426.xml
  [6] McDonald (2010). The factors influencing churn rates among season
      ticket holders: An empirical analysis. Journal of Sport Management,
      24(6), 676-701.
      https://doi.org/10.1123/jsm.24.6.676
  [7] Jones, Mothersbaugh & Beatty (2002). Why customers stay: Measuring the
      underlying dimensions of services switching costs. Journal of Business
      Research, 55(6), 441-450.
      https://doi.org/10.1016/S0148-2963(00)00168-5
  [8] Jones, Reynolds, Mothersbaugh & Beatty (2007). The positive and
      negative effects of switching costs on relational outcomes. Journal of
      Service Research, 9(4).
      https://journals.sagepub.com/doi/10.1177/1094670507299382
  [9] Blut, Beatty, Evanschitzky & Brock (2014). The impact of service
      characteristics on the switching costs-customer loyalty link. Journal
      of Retailing.
      https://www.sciencedirect.com/science/article/abs/pii/S0022435914000281
  [10] Strengthening the satisfaction loyalty link: the role of relational
      switching costs. Marketing Letters. (Authors not listed in the Excel
      file - check before citing.)
      https://link.springer.com/article/10.1007/s11002-021-09590-8
  [11] Season ticketing as a risk management tool in professional team
      sports: A pricing analysis of German soccer and basketball. Journal of
      Risk and Financial Management, 15(9), 392. (Authors not listed in the
      Excel file - check before citing.)
      https://www.mdpi.com/1911-8074/15/9/392

PARAMETER DEFAULTS
------------------
The equations and defaults live in one place, model.py, and both the API and
the dashboard use them. They match the Excel worked example:

  alpha  = 0.4    alpha2 = 0.6
  w3     = 0.4    w4     = 0.6
  eta    = 0.5    dt     = 1.0
  O(0)   = 0.5    steps  = 20

With these settings O(t) settles at the aggregated impact within 20 steps,
so the API and the dashboard give the same renewal rate for the same inputs.

Scenarios saved before this change were computed with older API timing
(eta = 0.03, dt = 0.02, O(0) = 0.1, 800 steps). That run stopped well short
of the settled value, so those stored renewal rates are lower. They have no
"parameters" field. Re-POST their inputs to recompute them.

With the Excel sample values (X1=0.7, X2=0.6, X3=0.5, X4=0.6, X5=0.5) the
dashboard reproduces the worked example:

  h1 = 0.330
  h2 = 0.280
  h3 = h4 = 0.482
  aggregated impact = 0.518
  O converges to 0.518


TESTS
-----
The tests use an in-memory store instead of Firestore, so they need no key.

Linux/macOS:

  myenv/bin/pip install -r requirements-dev.txt
  myenv/bin/python -m pytest

Windows PowerShell:

  .\myenv\Scripts\pip.exe install -r requirements-dev.txt
  .\myenv\Scripts\python.exe -m pytest

tests/test_model.py checks the Excel worked example, convergence, the
direction of every input, and that all values stay between 0 and 1.
tests/test_api.py checks every endpoint, input validation, parameter
overrides and the API key.


DASHBOARD
---------
Run on Linux/macOS:

  myenv/bin/streamlit run dashboard.py

Run on Windows PowerShell:

  .\myenv\Scripts\streamlit.exe run dashboard.py

Run on Windows Command Prompt:

  myenv\Scripts\streamlit.exe run dashboard.py

Tabs:

  Model overview      Visual flow diagram and all equations.
  Variable dictionary Definitions and effects of X1-X5, h1-h4 and O.
  What-if simulator   Sliders for the inputs and model parameters, live
                      metrics for the hidden nodes, a convergence chart, and
                      a price-sensitivity comparison.
  Saved scenarios     Reads renewal_rates through the Flask API and shows a
                      table plus a renewal-rate bar chart.

The simulator defaults match the Excel worked example. The saved-scenarios tab
needs the API to be running; click "Load saved scenarios" after starting it.


TROUBLESHOOTING
---------------
"Firebase service account key not found at ..."
  Put key.json in the project root, or set FIREBASE_CREDENTIALS to its path.

Permission denied / 403 from Firestore
  Check that Firestore is enabled for the project and that the service account
  has access to it.

Dashboard's Saved scenarios tab cannot reach the API
  Start the Flask API.

  Linux/macOS:

    myenv/bin/python main.py

  Windows PowerShell:

    .\myenv\Scripts\python.exe main.py

  Or set RENEWAL_API_URL to the correct address before starting Streamlit
  (see the Windows and Linux examples in the RUNNING THE PROJECT section).

PowerShell says "running scripts is disabled on this system"
  Activate the environment for the current window only:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\myenv\Scripts\Activate.ps1

"streamlit is not recognized" on Windows
  Use the full path, or run it through Python:

    .\myenv\Scripts\streamlit.exe run dashboard.py
    .\myenv\Scripts\python.exe -m streamlit run dashboard.py

POST returns 415
  This was a Flask 3.1 / Flask-RESTful reqparse incompatibility. The API now
  reads request.form or request.get_json() directly, so both form data and
  JSON work. If you still see it, check that you are running the current
  main.py.

Dashboard starts but shows an import error
  Install the dependencies into the same environment.

  Linux/macOS:

    myenv/bin/pip install -r requirements.txt

  Windows PowerShell:

    .\myenv\Scripts\pip.exe install -r requirements.txt

  Windows Command Prompt:

    myenv\Scripts\pip.exe install -r requirements.txt


SECURITY NOTES
--------------
- key.json and other credential files are excluded by .gitignore
  (key.json, serviceAccount.json, *credentials*.json, *.pem, *.key, .env).
- Never commit or share the service account key.
- If the key is ever exposed, revoke it in the Firebase console and generate a
  new one.
- The API listens on 127.0.0.1 by default. To reach it from other machines,
  set RENEWAL_API_KEY (a long random value) and API_HOST. Without a key it
  refuses to start on a non-local address.
- The API key is a shared secret sent over plain HTTP. Before exposing the
  API to the internet, put it behind HTTPS (for example a reverse proxy).

================================================================================
Sources: Renewal_Model_Conceptual_Numerical.xlsx, Variable_Definitions.docx
(ICT 338 Intelligent Systems, Week 5)
================================================================================

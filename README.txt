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

All variables are measured on a 0-1 scale. All weights and input values are
ASSUMPTIONS, not values taken from the research papers. The papers support the
direction and relative importance of the links only.


PROJECT FILES
-------------
model.py                                 The model equations and default
                                         parameters (shared by API + dashboard)
main.py                                  Flask API + Firestore persistence
dashboard.py                             Streamlit dashboard
tests/                                   pytest tests (no Firebase key needed)
docs/model_diagram.svg / .png            Conceptual diagram of the model
requirements.txt                         Python dependencies
requirements-dev.txt                     Test dependencies (pytest)
Renewal_Model_Conceptual_Numerical.xlsx  Model concept, equations, sample values
Variable_Definitions.docx                Plain-language variable definitions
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

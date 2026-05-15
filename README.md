
# VentureMatch Intelligence MVP — Commented Learning Version

This is a simple but serious MVP for an AI-assisted VC matching product.

The product idea:

> A founder pastes their pitchbook or startup description.  
> The system extracts venture-relevant variables.  
> The system matches the founder to VCs using an explainable scoring engine.  
> The UI shows ranked VC matches with reasons and gaps.

This version is intentionally written in a clear, heavily commented way so you can understand it, edit it, and talk about it confidently.

---

## 1. What this MVP does

The app has four main parts:

### 1. Founder extraction

It takes messy founder text like:

```text
We are building an AI agent platform for hospital operations.
We are pre-seed, based in London, have £8k MRR, and are raising £750k.
```

Then it extracts:

```json
{
  "stage": "Pre-seed",
  "geography": "UK",
  "arr_usd_k": 96,
  "raise_amount_usd_k": 750,
  "sector_tags": ["AI/ML", "Health/Biotech", "B2B SaaS"]
}
```

### 2. VC profile database

For the demo, the VC database is a CSV file:

```text
data/vc_profiles_demo.csv
```

In production, this would become a Supabase/Postgres table.

### 3. Matching engine

The matching engine compares the founder profile against each VC profile using:

- stage fit
- theme fit
- geography fit
- cheque size fit
- revenue maturity fit
- thesis similarity
- data confidence

### 4. Tatcard UI

The UI shows investor cards with:

- match score
- investment stage
- cheque size
- theme score bars
- reasons for the match
- gaps or risks

---

## 2. Run the app

From the project folder:

```bash
python -m venv .venv
```

On Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

On Mac/Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

---

## 3. Run the tests

The tests check that the important logic is working.

```bash
pytest -q
```

You should see something like:

```text
5 passed
```

---

## 4. The simple architecture

```text
Founder pitchbook text
        ↓
Founder extractor
        ↓
Structured founder profile
        ↓
VC profile database
        ↓
Matching engine
        ↓
Ranked VC cards in the UI
```

Later production version:

```text
VC websites
        ↓
Scraper / reader
        ↓
Raw text storage
        ↓
LLM extraction worker
        ↓
JSON validation
        ↓
Supabase/Postgres database
        ↓
Matching engine
        ↓
Founder / incubator dashboard
```

---

## 5. Why the architecture is strong

This is not just “ask an LLM to rank VCs.”

That would be weak because:

- it is hard to explain
- it can hallucinate
- it is hard to debug
- it is hard to improve with data
- it is risky with scraped web content

Instead, this MVP uses a safer architecture:

1. Extract structured variables.
2. Validate the variables.
3. Run a transparent matching algorithm.
4. Show reasons and gaps.

That makes it easier to pitch to investors, incubators, and government clients.

---

## 6. Files to understand first

Read these files first:

```text
app.py
src/extractor.py
src/matcher.py
data/vc_profiles_demo.csv
tests/test_extractor.py
tests/test_matcher.py
```

Read these docs after:

```text
docs/architecture_explained.md
docs/matching_algorithm_simple.md
docs/how_to_test.md
docs/security_notes.md
```

---

## 7. Important product framing

Do not pitch this as:

> “We scrape VC sites and train a model.”

Pitch it as:

> “We turn messy founder pitchbooks and public VC thesis pages into structured investment profiles, then use an explainable matching engine to recommend the most relevant investors.”

The scraper is plumbing.

The product is the intelligence layer.

---

## 8. What to build next

After this MVP works, the next steps are:

1. Add real VC profiles from verified sources.
2. Add source URLs and evidence snippets.
3. Add Supabase.
4. Add login/authentication.
5. Add saved founder profiles.
6. Add intro tracking.
7. Add feedback labels like “good match,” “meeting booked,” and “invested.”
8. Train a ranking model only after enough feedback data exists.


---

# New: Scraper + Card UI Version

This version adds:

- a bigger VC seed list
- a local scraper/database builder
- public directory source expansion
- rule-based investment sentiment tagging
- generated VC database loading
- rounded sidebar
- big card-game style VC match cards
- S/A/B/C/D match grades

## Build a generated VC database

Fast smoke test:

```bash
python scripts/build_vc_database.py --minutes 2 --max-firms 10
```

Longer run:

```bash
python scripts/build_vc_database.py --minutes 30 --max-firms 150 --include-directories
```

Then run the app:

```bash
streamlit run app.py
```

The app automatically uses:

```text
data/vc_profiles_generated.csv
```

if it exists. Otherwise, it uses:

```text
data/vc_profiles_demo.csv
```

## Why the scraper is a CLI job

A scrape can take a long time and can partially fail.

So the right workflow is:

```text
Run scraper in terminal
  ↓
Generate CSV database
  ↓
Open UI
  ↓
Test matching
```

Do not hide a 30-minute scraping process inside the Streamlit UI.

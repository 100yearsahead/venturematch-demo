
# How To Test the MVP

## Test 1 — Run automated tests

```bash
pytest -q
```

Expected:

```text
8 passed
```

The exact number may change if you add more tests.

## Test 2 — Test extraction manually

Run:

```bash
streamlit run app.py
```

Paste this:

```text
We are building an AI agent platform for hospital operations.
We are pre-seed, based in London, have £8k MRR, and are raising £750k.
```

Expected:

- Stage: Pre-seed
- Geography: UK
- ARR: around $96k
- Raise: around $750k
- Themes: AI/ML, Health/Biotech, B2B SaaS

## Test 3 — Test matching quality

Use the same pitch.

Expected top matches should include:

- Health AI Catalyst
- London Seed Collective

If Consumer Spark Ventures is top, the scoring logic probably needs adjustment.

## Test 4 — Test a climate startup

Paste:

```text
We are a seed stage climate software startup in London building grid optimisation tools for renewable energy operators. We have $40k MRR and are raising $1.5m.
```

Expected:

- Climate Systems Fund should rank highly.

## Test 5 — Test a consumer startup

Paste:

```text
We are a pre-seed consumer marketplace for creators in the US. We are pre-revenue and raising $300k.
```

Expected:

- Consumer Spark Ventures should rank highly.

## Test 6 — Test cheque size sensitivity

Try the same startup but change the raise amount:

```text
raising $20m
```

Expected:

- Early-stage micro funds should get a lower cheque fit score.

## Test 7 — Test geography sensitivity

Try:

```text
based in Dubai
```

Expected:

- MENA Frontier Ventures should improve in ranking.

## Test 8 — Test bad data

Remove stage, revenue, and geography from the pitch.

Expected:

- The app should still run.
- Some fields should be Unknown.
- Matching should be less confident.

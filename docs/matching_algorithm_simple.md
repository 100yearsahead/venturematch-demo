
# Matching Algorithm Explained Simply

The goal is to answer:

> Which VCs are the best fit for this founder?

The MVP uses a hybrid scoring system.

## 1. Stage fit

Does the VC invest at this stage?

Example:

```text
Founder: Pre-seed
VC: Pre-seed and Seed
Result: strong fit
```

## 2. Theme fit

Does the VC invest in this kind of company?

Example:

```text
Founder themes:
AI/ML = 8
Health/Biotech = 7
B2B SaaS = 5

VC themes:
AI/ML = 9
Health/Biotech = 10
B2B SaaS = 7

Result: strong fit
```

## 3. Geography fit

Does the VC invest in this market?

Example:

```text
Founder: UK
VC: UK and Europe
Result: strong fit
```

## 4. Cheque size fit

Is the founder raising the right amount for this VC?

Example:

```text
Founder raising: $750k
VC cheque range: $250k to $4m
Result: strong fit
```

## 5. Revenue maturity fit

Does the founder have the level of traction the VC expects?

Example:

```text
VC says: pre-revenue ok
Founder has: £8k MRR
Result: strong fit
```

## 6. Thesis similarity

Does the founder description sound like the VC thesis?

Example:

```text
Founder: AI agents for hospital workflows
VC thesis: health AI and clinical workflow automation
Result: strong fit
```

## 7. Rank fusion

The system creates several rankings:

- best by theme
- best by thesis similarity
- best by structured score

Then it combines them.

This avoids relying too much on one imperfect score.

## 8. Why not train a model immediately?

Because at the start, there is not enough labelled data.

A trained model needs examples like:

```text
Founder X matched with VC Y.
VC Y took the meeting.
VC Y invested.
VC Z passed.
```

Until that data exists, explainable matching is better.

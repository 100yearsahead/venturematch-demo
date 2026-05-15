
# Architecture Explained in Simple Language

## The simplest version

```text
Founder pitch
  ↓
Extractor
  ↓
Founder profile
  ↓
VC database
  ↓
Matching engine
  ↓
Ranked VC results
```

## What each part means

### Founder pitch

This is the messy input.

Example:

```text
We are a London pre-seed AI healthtech startup with £8k MRR raising £750k.
```

### Extractor

The extractor turns text into structured data.

Example:

```json
{
  "stage": "Pre-seed",
  "geography": "UK",
  "arr_usd_k": 96,
  "raise_amount_usd_k": 750,
  "sector_tags": ["AI/ML", "Health/Biotech"]
}
```

### VC database

This stores structured VC profiles.

Example:

```json
{
  "firm_name": "Health AI Catalyst",
  "stage_focus": ["Pre-seed", "Seed", "Series A"],
  "geo_focus": ["UK", "US", "Europe", "Global"],
  "check_size_min_usd_k": 250,
  "check_size_max_usd_k": 4000
}
```

### Matching engine

This compares the founder to every VC.

It asks:

- Is the stage right?
- Is the sector right?
- Is the geography right?
- Is the raise amount right?
- Does the VC thesis language match the startup?
- Is the VC profile reliable enough?

### UI

The UI shows the result in a way a founder or incubator can understand.

It does not just say:

```text
Match score: 82
```

It also explains:

```text
Theme fit: AI/ML, Health/Biotech
Stage fit: Pre-seed
Geography fit: UK
Raise amount fits cheque range
```

## Production architecture

```text
VC websites
  ↓
Scraper / reader
  ↓
Raw text storage
  ↓
LLM extraction worker
  ↓
JSON schema validation
  ↓
Human review
  ↓
Supabase/Postgres
  ↓
Matching engine
  ↓
Dashboard
```

## Why this is better than one big AI agent

A big agent is risky because it may hallucinate or make decisions you cannot explain.

This architecture is better because each step is separate:

- scraping collects data
- extraction structures data
- validation checks data
- matching scores data
- UI explains data

That makes the system safer, clearer, and easier to improve.

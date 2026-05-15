
# VC Scraper Database Plan

## Goal

Build a larger investor database that is useful for testing founder-to-VC matching.

The database should include diversity across:
- AI/ML
- climate
- fintech
- health/biotech
- B2B SaaS
- consumer
- deep tech
- marketplace
- edtech
- govtech/legaltech
- future of work
- defence/security
- space

## Important product decision

The scraper is not the product.

The product is:

```text
public investor text
  → structured VC profile
  → theme sentiment scorecard
  → explainable founder match
```

## Recommended scrape sources

1. London Venture Capital Network partner firms
2. VC Beast London directory
3. OpenVC London investor list
4. Innovate UK investor partner directory
5. UK Private Capital member directory
6. Direct VC websites

## Command

```powershell
python scripts/build_vc_database.py --minutes 30 --max-firms 150 --include-directories
```

## Why this runs outside the UI

A scraper can:
- take a long time
- fail on individual websites
- get rate-limited
- create partial results

So it should run as a CLI job with logs.

The app then loads the generated CSV if it exists.

## Open-source LLM plan

For the MVP, rule-based tagging is already included.

Next:
- run Ollama/Qwen/Llama locally
- ask the model to extract VC profile JSON
- validate with Pydantic
- fallback to rules if the LLM fails

## Data quality

Do not trust scraped output blindly.

Show:
- confidence score
- data gaps
- source URL
- thesis snippet
- evidence snippets later

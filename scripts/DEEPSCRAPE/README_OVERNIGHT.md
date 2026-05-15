# VentureMatch Overnight Extensive Scrape Pack

This pack enriches your scraper sources for an overnight run across Europe, UK, US, and UAE.

## What is inside

- `data/vc_seed_urls_overnight_extensive_app.csv`  
  Drop-in replacement for `data/vc_seed_urls.csv`.

- `data/vc_seed_urls_overnight_extensive_detailed.csv`  
  Same sources with theme buckets, priority, and notes.

- `data/theme_coverage_map.csv`  
  High-impact theme map for testing coverage.

- `scripts/run_overnight_scrape.ps1`  
  PowerShell runner that backs up data, installs the seed file, runs the scrape, validates, and promotes approved profiles.

## Source count

Total seed/source rows: 283

This is not 1,000 fake investors. It is a high-quality scrape network:
- direct firm seeds from the previous expanded list
- OpenVC theme-specific lists
- official ecosystem directories
- Innovate UK, Invest Europe, LVCN, UK Private Capital
- UAE official incubator and ecosystem sources

## Recommended overnight run

From your project root:

```powershell
Copy-Item "$env:USERPROFILE\Downloads\vc_seed_urls_overnight_extensive_app.csv" "data\vc_seed_urls.csv" -Force

python scripts\build_vc_database.py --minutes 240 --max-firms 1200 --include-directories --page-delay 0.45 --max-pages-per-firm 3

python scripts\validate_vc_profiles.py --input data\vc_profiles_generated.csv

Copy-Item data\vc_profiles_approved.csv data\vc_profiles_generated.csv -Force

streamlit run app.py
```

## High-impact themes covered

- AI/ML
- Generative AI
- AI agents / applied AI
- Bio-inspired AI
- Robotics
- Quantum computing
- Deep tech
- MedTech
- Medical devices
- HealthTech / digital health
- Biotech
- Genomics
- Climate tech
- Cleantech
- Sustainability / energy
- Fintech / banking apps
- RegTech
- InsurTech
- WealthTech
- Cybersecurity / fraud / identity
- B2B SaaS
- Enterprise software
- Developer tools
- Data infrastructure
- PropTech
- LegalTech
- GovTech
- EdTech
- Marketplace
- Consumer
- Future of work
- Mobility / transport
- Aerospace / space tech
- AgriFood
- FoodTech
- Semiconductors
- Materials
- Gaming
- Creator economy

## Safety and quality

The scraper can produce messy rows. Always run:

```powershell
python scripts\validate_vc_profiles.py --input data\vc_profiles_generated.csv
```

Only use `vc_profiles_approved.csv` for the app.

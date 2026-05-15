# run_overnight_scrape.ps1
# Run this from your project root:
# C:\Users\omari\OneDrive\Desktop\VCAPP\venturematch_intelligence_mvp_scraper_ui

conda activate venturematch

Write-Host "Creating backup folder..."
$stamp = Get-Date -Format "yyyyMMdd_HHmm"
New-Item -ItemType Directory -Force "data\runs\$stamp" | Out-Null

if (Test-Path "data\vc_profiles_generated.csv") {
  Copy-Item "data\vc_profiles_generated.csv" "data\runs\$stamp\vc_profiles_generated_backup.csv" -Force
}
if (Test-Path "data\vc_profiles_approved.csv") {
  Copy-Item "data\vc_profiles_approved.csv" "data\runs\$stamp\vc_profiles_approved_backup.csv" -Force
}
if (Test-Path "data\scrape_log.csv") {
  Copy-Item "data\scrape_log.csv" "data\runs\$stamp\scrape_log_backup.csv" -Force
}

Write-Host "Installing overnight seed file..."
Copy-Item ".\vc_seed_urls_overnight_extensive_app.csv" "data\vc_seed_urls.csv" -Force

Write-Host "Smoke check seed file..."
python -c "import pandas as pd; df=pd.read_csv('data/vc_seed_urls.csv'); print(df.shape); print(df.head(10).to_string())"

Write-Host "Starting overnight scrape..."
python scripts\build_vc_database.py --minutes 240 --max-firms 1200 --include-directories --page-delay 0.45 --max-pages-per-firm 3

Write-Host "Validating scraped profiles..."
python scripts\validate_vc_profiles.py --input data\vc_profiles_generated.csv

Write-Host "Using approved profiles as app database..."
Copy-Item "data\vc_profiles_approved.csv" "data\vc_profiles_generated.csv" -Force

Write-Host "Done. Start the app with:"
Write-Host "streamlit run app.py"

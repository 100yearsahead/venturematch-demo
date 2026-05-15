#!/usr/bin/env python3
"""
patch_founder_theme_keywords.py

Add this file to:

    scripts/patch_founder_theme_keywords.py

Purpose:
    Improve founder pitch theme extraction.

Why:
    Your screenshots show that some pitches are under-detected.
    Example:
        "autonomous inspection robots for offshore wind farms"
    should trigger:
        AI/ML, Climate, Deep Tech, Robotics/Industrial Tech

This script patches src/theme_taxonomy.py by adding more high-impact keywords.
Run once:

    python scripts/patch_founder_theme_keywords.py
"""

from pathlib import Path

path = Path("src/theme_taxonomy.py")
text = path.read_text(encoding="utf-8")

replacements = {
    '"robotics",': '"robotics", "robot", "robots", "autonomous robot", "autonomous robots", "inspection robot", "inspection robots",',
    '"renewable",': '"renewable", "renewables", "offshore wind", "wind farm", "solar", "grid optimisation", "grid optimization",',
    '"clinical",': '"clinical", "diagnostic", "diagnostics", "pathology", "histology", "medical imaging", "medtech", "medical device",',
    '"quantum",': '"quantum", "quantum computing", "quantum-inspired", "quantum optimisation", "quantum optimization",',
    '"banking",': '"banking", "bank", "banks", "underwriting", "sme loans", "loan", "loans", "open banking",',
    '"regtech",': '"regtech", "regulatory", "compliance automation", "kyc", "aml",',
    '"cybersecurity",': '"cybersecurity", "cyber", "identity", "account takeover", "fraud detection", "insider threat",',
    '"government",': '"government", "public sector", "nhs", "procurement", "local authority",',
    '"workflow",': '"workflow", "workflows", "admin", "operations", "triage", "agentic workflow",',
    '"space",': '"space", "spacetech", "satellite", "satellite imagery", "earth observation",',
}

changed = False
for old, new in replacements.items():
    if old in text and new not in text:
        text = text.replace(old, new)
        changed = True

path.write_text(text, encoding="utf-8")

if changed:
    print("Patched src/theme_taxonomy.py with expanded keywords.")
else:
    print("No changes made. Keywords may already be patched.")

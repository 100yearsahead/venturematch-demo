
"""
theme_taxonomy.py

This file defines the venture themes that our product understands.

Think of this as the "language" of the matching system.

For example, if a founder says:
    "We are building AI agents for hospital admin workflows"

The system should understand that this is probably:
    - AI/ML
    - Health/Biotech
    - B2B SaaS
    - Future of Work / Workflow automation

In a production system, this taxonomy could become more advanced.
For the MVP, a clear manually defined taxonomy is better than a black box.
"""

# These are the internal keys used by the code.
# They are lower-case and machine-friendly.
THEME_KEYS = [
    "ai_ml",
    "climate_sustainability",
    "fintech",
    "health_biotech",
    "b2b_saas",
    "consumer",
    "deep_tech",
    "web3_crypto",
    "marketplace",
    "edtech",
    "proptech",
    "govtech_legaltech",
    "future_of_work",
    "defence_security",
    "space", "spacetech", "satellite", "satellite imagery", "earth observation",
]

# These are the human-friendly names shown in the UI.
DISPLAY_NAMES = {
    "ai_ml": "AI/ML",
    "climate_sustainability": "Climate",
    "fintech": "Fintech",
    "health_biotech": "Health/Biotech",
    "b2b_saas": "B2B SaaS",
    "consumer": "Consumer",
    "deep_tech": "Deep Tech",
    "web3_crypto": "Web3/Crypto",
    "marketplace": "Marketplace",
    "edtech": "EdTech",
    "proptech": "PropTech",
    "govtech_legaltech": "Gov/LegalTech",
    "future_of_work": "Future of Work",
    "defence_security": "Defence/Security",
    "space": "Space",
}

# Keyword lists are the simple MVP way of detecting themes.
# Example:
# - If the pitch contains "hospital", "clinical", "diagnostic", "diagnostics", "pathology", "histology", "medical imaging", "medtech", "medical device", or "patient",
#   the health_biotech score increases.
#
# This is not perfect, but it is explainable and easy to improve.
KEYWORDS = {
    "ai_ml": [
        "ai", "artificial intelligence", "machine learning", "ml", "deep learning",
        "llm", "large language model", "agent", "agents", "computer vision",
        "nlp", "automation", "copilot", "foundation model", "generative ai"
    ],
    "climate_sustainability": [
        "climate", "carbon", "sustainability", "renewable", "renewables", "offshore wind", "wind farm", "solar", "grid optimisation", "grid optimization", "energy", "grid",
        "battery", "decarbonisation", "decarbonization", "clean energy", "net zero"
    ],
    "fintech": [
        "fintech", "payments", "banking", "bank", "banks", "underwriting", "sme loans", "loan", "loans", "open banking", "lending", "credit", "wealth",
        "insurance", "regtech", "regulatory", "compliance automation", "kyc", "aml", "compliance", "financial infrastructure"
    ],
    "health_biotech": [
        "health", "healthcare", "clinical", "diagnostic", "diagnostics", "pathology", "histology", "medical imaging", "medtech", "medical device", "hospital", "patient", "medical",
        "biotech", "biology", "genomics", "diagnostics", "therapeutics", "nhs"
    ],
    "b2b_saas": [
        "b2b", "saas", "enterprise", "workflow", "workflows", "admin", "operations", "triage", "agentic workflow", "subscription", "software",
        "platform", "cloud", "api", "sales", "operations"
    ],
    "consumer": [
        "consumer", "b2c", "creator", "brand", "community", "social",
        "commerce", "retail", "media", "entertainment"
    ],
    "deep_tech": [
        "deeptech", "deep tech", "hardware", "robotics", "robot", "robots", "autonomous robot", "autonomous robots", "inspection robot", "inspection robots", "semiconductor",
        "materials", "quantum", "quantum computing", "quantum-inspired", "quantum optimisation", "quantum optimization", "scientific", "research", "frontier"
    ],
    "web3_crypto": [
        "web3", "crypto", "blockchain", "token", "defi", "nft", "wallet",
        "on-chain", "dao"
    ],
    "marketplace": [
        "marketplace", "two-sided", "buyers", "sellers", "supply and demand",
        "platform marketplace"
    ],
    "edtech": [
        "education", "edtech", "learning", "training", "upskilling",
        "school", "university", "course", "curriculum"
    ],
    "proptech": [
        "property", "real estate", "proptech", "construction", "built environment",
        "mortgage", "housing"
    ],
    "govtech_legaltech": [
        "government", "public sector", "nhs", "procurement", "local authority", "public sector", "civic", "legal", "law", "contract",
        "policy", "procurement", "compliance"
    ],
    "future_of_work": [
        "future of work", "hr", "talent", "recruitment", "productivity",
        "workforce", "workplace", "employee", "admin"
    ],
    "defence_security": [
        "defence", "defense", "security", "cybersecurity", "cyber", "identity", "account takeover", "fraud detection", "insider threat", "cyber", "fraud",
        "identity", "threat", "intelligence"
    ],
    "space": [
        "space", "spacetech", "satellite", "satellite imagery", "earth observation", "satellite", "aerospace", "orbital", "launch", "earth observation"
    ],
}

# Venture stages in rough order.
# This lets the matching engine understand that Seed is closer to Pre-seed
# than Seed is to Growth.
STAGE_ORDER = {
    "Idea": 0,
    "Stealth": 1,
    "Pre-seed": 2,
    "Seed": 3,
    "Series A": 4,
    "Series B": 5,
    "Series C": 6,
    "Growth": 7,
    "Late": 8,
}

# These aliases help normalize messy text.
# Example: "pre seed", "pre-seed", and "preseed" all become "Pre-seed".
STAGE_ALIASES = {
    "idea": "Idea",
    "stealth": "Stealth",
    "pre seed": "Pre-seed",
    "pre-seed": "Pre-seed",
    "preseed": "Pre-seed",
    "seed": "Seed",
    "series a": "Series A",
    "series b": "Series B",
    "series c": "Series C",
    "growth": "Growth",
    "late": "Late",
}

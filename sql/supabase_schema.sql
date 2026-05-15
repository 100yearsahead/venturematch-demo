
-- Supabase/Postgres schema sketch.
-- This is not required for the local Streamlit MVP.
-- It shows how the system could move into production.

create extension if not exists vector with schema extensions;

create table if not exists vc_profiles (
  id uuid primary key default gen_random_uuid(),
  firm_name text not null,
  website text,
  region text[],
  headquarters text,
  fund_size_usd_m numeric,
  stage_focus text[],
  check_size_min_usd_k numeric,
  check_size_max_usd_k numeric,
  thesis_themes text[],
  sector_blacklist text[],
  geo_focus text[],
  founder_profile_preference text[],
  revenue_requirement text,
  lead_investor boolean,
  portfolio_companies text[],
  notable_partners text[],
  lp_type_signals text[],
  scorecard jsonb not null default '{}'::jsonb,
  stage_scorecard jsonb not null default '{}'::jsonb,
  thesis_text text,
  thesis_embedding vector(384),
  confidence_score int default 0 check (confidence_score between 0 and 10),
  data_gaps text[],
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists founder_profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid,
  company_name text,
  stage text,
  sector_tags text[],
  sector_vector jsonb,
  raise_amount_usd_k numeric,
  geography text,
  revenue text,
  arr_usd_k numeric,
  description text,
  business_model text[],
  traction_signals text[],
  risk_flags text[],
  created_at timestamptz default now()
);

create table if not exists match_feedback (
  id uuid primary key default gen_random_uuid(),
  founder_profile_id uuid references founder_profiles(id) on delete cascade,
  vc_profile_id uuid references vc_profiles(id) on delete cascade,
  user_id uuid,
  label text check (
    label in (
      'good_match',
      'bad_match',
      'maybe',
      'intro_requested',
      'meeting_booked',
      'passed',
      'invested'
    )
  ),
  notes text,
  created_at timestamptz default now()
);

-- Turn on row-level security before exposing these tables to a frontend.
alter table vc_profiles enable row level security;
alter table founder_profiles enable row level security;
alter table match_feedback enable row level security;

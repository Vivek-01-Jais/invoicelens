-- InvoiceLens DB schema (from docs/SCHEMA.md section D). Run in Supabase SQL editor.
create extension if not exists "pgcrypto";

create table if not exists vendors (
  id uuid primary key default gen_random_uuid(),
  name text unique not null,
  gstin text,
  aliases_json jsonb default '[]'::jsonb,
  created_at timestamptz default now()
);

-- Primary table used by backend/app/store.py over PostgREST (single-row JSONB fields contract).
create table if not exists invoices (
  id uuid primary key,
  vendor text default 'unknown',
  fields jsonb default '{}'::jsonb,
  warnings jsonb default '[]'::jsonb,
  raw_text text default '',
  field_details jsonb default '[]'::jsonb,
  status text default 'extracted',
  created_at timestamptz default now()
);

create table if not exists invoice_fields (
  id uuid primary key default gen_random_uuid(),
  invoice_id uuid references invoices(id) on delete cascade,
  canonical text not null,
  raw_key text,
  raw_value text,
  confidence numeric,
  status text,
  unique (invoice_id, canonical)
);

create table if not exists line_items (
  id uuid primary key default gen_random_uuid(),
  invoice_id uuid references invoices(id) on delete cascade,
  description text,
  quantity numeric,
  rate numeric,
  amount numeric
);

create table if not exists vendor_templates (
  id uuid primary key default gen_random_uuid(),
  vendor text unique not null,
  field_map_json jsonb default '{}'::jsonb,
  updated_at timestamptz default now()
);

create table if not exists audit_log (
  id uuid primary key default gen_random_uuid(),
  invoice_id uuid references invoices(id) on delete cascade,
  field text,
  old_value text,
  new_value text,
  changed_at timestamptz default now()
);

create index if not exists idx_invoices_created on invoices(created_at desc);
create index if not exists idx_fields_invoice on invoice_fields(invoice_id);
create index if not exists idx_templates_vendor on vendor_templates(vendor);

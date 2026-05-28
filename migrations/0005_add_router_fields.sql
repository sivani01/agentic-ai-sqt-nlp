-- 0005_add_router_fields.sql
-- Add intent metadata fields to query_templates

ALTER TABLE query_templates
  ADD COLUMN IF NOT EXISTS intent_keywords jsonb DEFAULT '[]'::jsonb;

ALTER TABLE query_templates
  ADD COLUMN IF NOT EXISTS columns_used jsonb DEFAULT '[]'::jsonb;

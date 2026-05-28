ALTER TABLE query_templates
ADD COLUMN IF NOT EXISTS intent_keywords jsonb DEFAULT '[]';

ALTER TABLE query_templates
ADD COLUMN IF NOT EXISTS columns_used jsonb DEFAULT '[]';

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = 'query_templates'
          AND column_name = 'columns'
    ) THEN
        UPDATE query_templates
        SET columns_used = CASE
            WHEN columns_used IS NULL OR columns_used = '[]'::jsonb THEN COALESCE(columns, '[]'::jsonb)
            ELSE columns_used
        END;

        ALTER TABLE query_templates DROP COLUMN IF EXISTS columns;
    END IF;
END $$;

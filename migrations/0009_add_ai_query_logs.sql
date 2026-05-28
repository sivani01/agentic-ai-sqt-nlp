-- Track AI query executions and human feedback labels
CREATE TABLE IF NOT EXISTS ai_query_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_query TEXT NOT NULL,
    generated_sql TEXT,
    params JSONB NOT NULL DEFAULT '{}'::jsonb,
    intent TEXT,
    status TEXT NOT NULL,
    error_message TEXT,
    row_count INTEGER,
    feedback_label TEXT,
    feedback_note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ai_query_logs_status_check CHECK (status IN ('success', 'validation_failed', 'execution_failed', 'generation_failed', 'verification_failed')),
    CONSTRAINT ai_query_logs_feedback_check CHECK (feedback_label IS NULL OR feedback_label IN ('good', 'bad'))
);

CREATE INDEX IF NOT EXISTS idx_ai_query_logs_created_at ON ai_query_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_ai_query_logs_feedback_label ON ai_query_logs(feedback_label);

CREATE OR REPLACE FUNCTION set_ai_query_logs_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_ai_query_logs_updated_at ON ai_query_logs;
CREATE TRIGGER trg_ai_query_logs_updated_at
BEFORE UPDATE ON ai_query_logs
FOR EACH ROW
EXECUTE FUNCTION set_ai_query_logs_updated_at();

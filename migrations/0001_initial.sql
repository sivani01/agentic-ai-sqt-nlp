-- Enable uuid generation if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS query_templates (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name          TEXT NOT NULL UNIQUE,
    description   TEXT,
    sql_template  TEXT NOT NULL,
    parameters    JSONB NOT NULL,
    sample_phrases JSONB,
    created_at    TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS address (
    id SERIAL PRIMARY KEY,
    client_name TEXT NOT NULL,
    address_line TEXT NOT NULL,
    zipcode TEXT NOT NULL
);

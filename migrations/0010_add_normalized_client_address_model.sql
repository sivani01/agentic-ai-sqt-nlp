-- Non-breaking scalability upgrade:
-- Introduce normalized tables while keeping legacy `address` table intact.

CREATE TABLE IF NOT EXISTS clients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_clients_name_lower
ON clients (LOWER(client_name));

CREATE TABLE IF NOT EXISTS client_addresses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    address_line TEXT NOT NULL,
    city TEXT,
    state TEXT,
    country TEXT DEFAULT 'India',
    zipcode TEXT NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT TRUE,
    source TEXT NOT NULL DEFAULT 'migration_backfill',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (client_id, address_line, zipcode)
);

CREATE INDEX IF NOT EXISTS idx_client_addresses_client_id
ON client_addresses (client_id);

CREATE INDEX IF NOT EXISTS idx_client_addresses_city_lower
ON client_addresses (LOWER(city));

CREATE INDEX IF NOT EXISTS idx_client_addresses_zipcode
ON client_addresses (zipcode);

CREATE INDEX IF NOT EXISTS idx_client_addresses_address_line_lower
ON client_addresses (LOWER(address_line));

-- Trigger to keep updated_at fresh
CREATE OR REPLACE FUNCTION set_normalized_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_clients_updated_at ON clients;
CREATE TRIGGER trg_clients_updated_at
BEFORE UPDATE ON clients
FOR EACH ROW
EXECUTE FUNCTION set_normalized_updated_at();

DROP TRIGGER IF EXISTS trg_client_addresses_updated_at ON client_addresses;
CREATE TRIGGER trg_client_addresses_updated_at
BEFORE UPDATE ON client_addresses
FOR EACH ROW
EXECUTE FUNCTION set_normalized_updated_at();

-- Backfill clients from legacy address table.
INSERT INTO clients (client_name)
SELECT DISTINCT a.client_name
FROM address a
WHERE a.client_name IS NOT NULL
ON CONFLICT (LOWER(client_name)) DO NOTHING;

-- Backfill normalized addresses from legacy address table.
INSERT INTO client_addresses (
    client_id,
    address_line,
    city,
    zipcode,
    source,
    is_primary
)
SELECT
    c.id,
    a.address_line,
    NULLIF(BTRIM(SPLIT_PART(a.address_line, ',', -1)), ''),
    a.zipcode,
    'migration_backfill',
    TRUE
FROM address a
JOIN clients c ON LOWER(c.client_name) = LOWER(a.client_name)
WHERE a.address_line IS NOT NULL
  AND a.zipcode IS NOT NULL
ON CONFLICT (client_id, address_line, zipcode) DO NOTHING;

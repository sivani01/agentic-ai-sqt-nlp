-- ===========================================
-- MIGRATION: Add All Query Templates
-- ===========================================

-- 1️⃣ Template: get_address_by_name
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'get_address_by_name',
    'Fetch full address of client by name',
    'SELECT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name',
    '["name"]',
    '[
        "address of {name}",
        "what is {name}''s address",
        "{name} address",
        "where does {name} live",
        "location of {name}",
        "show address for {name}",
        "{name} cha address",
        "give me address of {name}",
        "please provide address for {name}"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- 2️⃣ Template: get_zipcode_by_name
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'get_zipcode_by_name',
    'Fetch only zipcode/pincode of a client by name',
    'SELECT zipcode FROM address WHERE client_name ILIKE :name',
    '["name"]',
    '[
        "zipcode of {name}",
        "{name} zipcode",
        "pincode of {name}",
        "postal code for {name}",
        "what is {name}''s pin code",
        "tell me pincode of {name}",
        "{name} cha pincode"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- 3️⃣ Template: get_city_by_name
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'get_city_by_name',
    'Extract city from address of client by name',
    'SELECT SPLIT_PART(address_line, '','', -1) AS city FROM address WHERE client_name ILIKE :name',
    '["name"]',
    '[
        "city of {name}",
        "{name} city",
        "which city does {name} live in",
        "what is the city for {name}",
        "{name} stays in which city",
        "{name} cha shehar"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- 4️⃣ Template: get_all_clients
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'get_all_clients',
    'List all clients with address and zipcode',
    'SELECT client_name, address_line, zipcode FROM address',
    '[]',
    '[
        "list all clients",
        "show all clients",
        "get all customers",
        "show all addresses",
        "display all records",
        "all client data"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- 5️⃣ Template: get_clients_by_city
-- Get clients by city (address_line contains city substring)
-- Client must pass city parameter as e.g. "%Pune%"
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'get_clients_by_city',
    'Get all clients living in a specific city or address containing given city string',
    'SELECT client_name, address_line, zipcode FROM address WHERE address_line ILIKE :city',
    '["city"]',
    '[
        "clients in {city}",
        "people living in {city}",
        "users from {city}",
        "addresses in {city}",
        "show all clients in {city}",
        "{city} customers",
        "{city} madhle lok"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- 6️⃣ Template: search_client_by_partial_name
-- Search client by partial name (prefix match)
-- NOTE: expects client to pass name parameter *with wildcard*, e.g. name='P%'
INSERT INTO query_templates
(id, name, description, sql_template, parameters, sample_phrases)
VALUES (
    uuid_generate_v4(),
    'search_client_by_partial_name',
    'Search client using partial name (prefix match)',
    'SELECT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name',
    '["name"]',
    '[
        "search client {name}",
        "find client starting with {name}",
        "clients beginning with {name}",
        "match name {name}",
        "{name} pasun suru hote"
    ]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases;

-- ===========================================
-- END MIGRATION
-- ===========================================

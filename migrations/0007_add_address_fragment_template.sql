INSERT INTO query_templates (
    id,
    name,
    description,
    sql_template,
    parameters,
    sample_phrases,
    created_at,
    intent_keywords,
    columns_used
)
VALUES (
    uuid_generate_v4(),
    'get_clients_by_address_fragment',
    'Find clients whose address contains a given street/road/lane/area substring.',
    'SELECT client_name, address_line, zipcode
     FROM address
     WHERE address_line ILIKE CONCAT(''%'', :fragment, ''%'')',
    '["fragment"]',
    '[
        "who lives on {fragment}",
        "people living on {fragment}",
        "residents on {fragment}",
        "clients on {fragment}",
        "addresses on {fragment}",
        "show people on {fragment}",
        "{fragment} address",
        "who stays on {fragment}",
        "which client lives on {fragment}",
        "find people on {fragment}"
    ]',
    NOW(),
    '["on", "street", "road", "lane", "drive", "avenue", "park", "beach", "area", "colony"]',
    '["client_name", "address_line", "zipcode"]'
)
ON CONFLICT (name) DO UPDATE SET
    description = EXCLUDED.description,
    sql_template = EXCLUDED.sql_template,
    parameters = EXCLUDED.parameters,
    sample_phrases = EXCLUDED.sample_phrases,
    intent_keywords = EXCLUDED.intent_keywords,
    columns_used = EXCLUDED.columns_used;

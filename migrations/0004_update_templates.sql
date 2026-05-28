UPDATE query_templates
SET sql_template = 'SELECT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name'
WHERE name = 'get_address_by_name';

UPDATE query_templates
SET sql_template = 'SELECT zipcode FROM address WHERE client_name ILIKE :name'
WHERE name = 'get_zipcode_by_name';

UPDATE query_templates
SET sql_template = 'SELECT SPLIT_PART(address_line, '','', -1) AS city FROM address WHERE client_name ILIKE :name'
WHERE name = 'get_city_by_name';

UPDATE query_templates
SET sql_template = 'SELECT client_name, address_line, zipcode FROM address'
WHERE name = 'get_all_clients';

UPDATE query_templates
SET sql_template = 'SELECT client_name, address_line, zipcode FROM address WHERE address_line ILIKE :city'
WHERE name = 'get_clients_by_city';

UPDATE query_templates
SET sql_template = 'SELECT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name'
WHERE name = 'search_client_by_partial_name';

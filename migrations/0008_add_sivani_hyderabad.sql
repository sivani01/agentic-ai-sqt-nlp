-- Add Sivani Hyderabad record (idempotent)
INSERT INTO address (client_name, address_line, zipcode)
SELECT 'Sivani', 'Jaya Lakshmi Towers', '500080'
WHERE NOT EXISTS (
    SELECT 1
    FROM address
    WHERE client_name = 'Sivani'
      AND address_line = 'Jaya Lakshmi Towers'
      AND zipcode = '500080'
);

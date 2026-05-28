-- seed sample address data
INSERT INTO address (client_name, address_line, zipcode)
SELECT * FROM (
  VALUES
    ('Pravin', '123 Main Street, Pune', '411001'),
    ('Akash', '456 MG Road, Mumbai', '400001'),
    ('Maya', '789 Park Lane, Delhi', '110001'),
    ('Priya', '12 Church Street, Bangalore', '560001'),
    ('Rohit', '34 Riverside Drive, Nashik', '422001'),
    ('Aman', '56 Lake View, Kolkata', '700001'),
    ('Sunita', '78 Hilltop Road, Jaipur', '302001'),
    ('Deepak', '90 Sea View, Goa', '403001')
) AS v(client_name, address_line, zipcode)
WHERE NOT EXISTS (
  SELECT 1
  FROM address a
  WHERE a.client_name = v.client_name
    AND a.address_line = v.address_line
    AND a.zipcode = v.zipcode
);

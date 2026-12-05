INSERT INTO employees (full_name, email) VALUES
    ('Sample current holder 01', 'current-holder-01@demo.invalid'),
    ('Sample current holder 02', 'current-holder-02@demo.invalid'),
    ('Sample current holder 03', 'current-holder-03@demo.invalid'),
    ('Sample current holder 04', 'current-holder-04@demo.invalid'),
    ('Sample current holder 05', 'current-holder-05@demo.invalid'),
    ('Sample current holder 06', 'current-holder-06@demo.invalid'),
    ('Sample current holder 07', 'current-holder-07@demo.invalid'),
    ('Sample current holder 08', 'current-holder-08@demo.invalid');

INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-01', 'VIP 01', 'North garage · Level 1', 'occupied', id FROM employees WHERE email = 'current-holder-01@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-02', 'VIP 02', 'North garage · Level 1', 'occupied', id FROM employees WHERE email = 'current-holder-02@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-03', 'VIP 03', 'Main entrance · Covered', 'occupied', id FROM employees WHERE email = 'current-holder-03@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-04', 'VIP 04', 'Main entrance · Covered', 'occupied', id FROM employees WHERE email = 'current-holder-04@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-05', 'VIP 05', 'East garage · Level 1', 'occupied', id FROM employees WHERE email = 'current-holder-05@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-06', 'VIP 06', 'East garage · Level 1', 'occupied', id FROM employees WHERE email = 'current-holder-06@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-07', 'VIP 07', 'Executive row · Covered', 'occupied', id FROM employees WHERE email = 'current-holder-07@demo.invalid';
INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id)
SELECT 'VIP-08', 'VIP 08', 'Executive row · Covered', 'occupied', id FROM employees WHERE email = 'current-holder-08@demo.invalid';

INSERT INTO parking_spots (spot_code, display_name, location_description, status, employee_id) VALUES
    ('VIP-09', 'VIP 09', 'Visitor wing · Level 1', 'available', NULL),
    ('VIP-10', 'VIP 10', 'Visitor wing · Level 1', 'available', NULL);

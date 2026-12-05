CREATE TABLE IF NOT EXISTS employees (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS parking_spots (
    id TINYINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    spot_code VARCHAR(12) NOT NULL UNIQUE,
    display_name VARCHAR(80) NOT NULL,
    location_description VARCHAR(255) NOT NULL,
    status ENUM('available', 'occupied') NOT NULL DEFAULT 'available',
    employee_id BIGINT UNSIGNED NULL,
    CONSTRAINT fk_spot_employee FOREIGN KEY (employee_id) REFERENCES employees(id),
    INDEX idx_spots_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS waitlist_entries (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    employee_id BIGINT UNSIGNED NOT NULL,
    status ENUM('active', 'awarded', 'withdrawn') NOT NULL DEFAULT 'active',
    joined_at DATETIME NOT NULL,
    expires_at DATETIME NOT NULL,
    CONSTRAINT fk_waitlist_employee FOREIGN KEY (employee_id) REFERENCES employees(id),
    INDEX idx_waitlist_draw (status, expires_at),
    INDEX idx_waitlist_employee (employee_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    waitlist_entry_id BIGINT UNSIGNED NOT NULL,
    amount_cents INT UNSIGNED NOT NULL,
    payment_type ENUM('annual_fee') NOT NULL,
    period_start DATETIME NOT NULL,
    period_end DATETIME NOT NULL,
    paid_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payment_waitlist FOREIGN KEY (waitlist_entry_id) REFERENCES waitlist_entries(id),
    INDEX idx_payments_entry (waitlist_entry_id, paid_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS vehicles (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    employee_id BIGINT UNSIGNED NOT NULL,
    model_year SMALLINT UNSIGNED NOT NULL,
    make VARCHAR(80) NOT NULL,
    model VARCHAR(80) NOT NULL,
    plate VARCHAR(7) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    CONSTRAINT fk_vehicle_employee FOREIGN KEY (employee_id) REFERENCES employees(id),
    CONSTRAINT uq_vehicle_plate UNIQUE (plate),
    INDEX idx_vehicles_employee (employee_id, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

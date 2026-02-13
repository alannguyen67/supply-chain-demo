-- Initialize Supply Chain Database Schema
-- =========================================

-- Personnel Tables
CREATE TABLE IF NOT EXISTS personnel (
    person_id UUID PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    ssn_hash VARCHAR(64) NOT NULL,
    rank VARCHAR(10) NOT NULL,
    ship_name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL,
    batch_id UUID NOT NULL,
    load_time_utc TIMESTAMP NOT NULL
);

-- Recipes Table
CREATE TABLE IF NOT EXISTS recipes (
    recipe_id INTEGER NOT NULL,
    recipe_name VARCHAR(255) NOT NULL,
    step_number INTEGER NOT NULL,
    step_text TEXT NOT NULL,
    ingredient_id INTEGER NOT NULL,
    ingredient_name VARCHAR(255) NOT NULL,
    amount NUMERIC(10, 3) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    PRIMARY KEY (recipe_id, step_number, ingredient_id)
);

-- Inventory Table
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id UUID PRIMARY KEY,
    ship_name VARCHAR(100) NOT NULL,
    location_id INTEGER NOT NULL,
    ingredient_id INTEGER NOT NULL,
    ingredient_name VARCHAR(255) NOT NULL,
    quantity NUMERIC(10, 2) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    load_date DATE NOT NULL
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_personnel_ship ON personnel(ship_name);
CREATE INDEX IF NOT EXISTS idx_recipes_name ON recipes(recipe_name);
CREATE INDEX IF NOT EXISTS idx_recipes_ingredient ON recipes(ingredient_id);
CREATE INDEX IF NOT EXISTS idx_inventory_ingredient ON inventory(ingredient_id);
CREATE INDEX IF NOT EXISTS idx_inventory_ship ON inventory(ship_name);

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin;

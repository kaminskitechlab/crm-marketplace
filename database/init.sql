-- Create database
CREATE DATABASE crm_marketplace;

-- Use the database
\c crm_marketplace;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create enum types
CREATE TYPE user_role AS ENUM ('admin', 'real_estate_agent', 'automotive_dealer', 'customer');
CREATE TYPE property_type AS ENUM ('house', 'apartment', 'condo', 'townhouse', 'land', 'commercial');
CREATE TYPE vehicle_type AS ENUM ('car', 'truck', 'suv', 'motorcycle', 'boat', 'rv');
CREATE TYPE listing_status AS ENUM ('active', 'pending', 'sold', 'rented', 'inactive');

-- Create users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role user_role NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create real estate listings table
CREATE TABLE real_estate_listings (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    property_type property_type NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    bedrooms INTEGER,
    bathrooms INTEGER,
    square_feet INTEGER,
    lot_size DECIMAL(10, 2),
    address VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(50) NOT NULL,
    zip_code VARCHAR(10) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    status listing_status DEFAULT 'active',
    agent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create automotive listings table
CREATE TABLE automotive_listings (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    vehicle_type vehicle_type NOT NULL,
    make VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    mileage INTEGER,
    color VARCHAR(50),
    vin VARCHAR(17) UNIQUE,
    status listing_status DEFAULT 'active',
    dealer_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create customers table
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(10),
    notes TEXT,
    agent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create leads table
CREATE TABLE leads (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
    listing_id INTEGER,
    listing_type VARCHAR(20), -- 'real_estate' or 'automotive'
    status VARCHAR(20) DEFAULT 'new', -- new, contacted, qualified, converted
    source VARCHAR(100), -- website, referral, walk-in, etc.
    notes TEXT,
    agent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);

CREATE INDEX idx_real_estate_agent_id ON real_estate_listings(agent_id);
CREATE INDEX idx_real_estate_status ON real_estate_listings(status);
CREATE INDEX idx_real_estate_property_type ON real_estate_listings(property_type);
CREATE INDEX idx_real_estate_price ON real_estate_listings(price);
CREATE INDEX idx_real_estate_city_state ON real_estate_listings(city, state);
CREATE INDEX idx_real_estate_bedrooms_bathrooms ON real_estate_listings(bedrooms, bathrooms);

CREATE INDEX idx_automotive_dealer_id ON automotive_listings(dealer_id);
CREATE INDEX idx_automotive_status ON automotive_listings(status);
CREATE INDEX idx_automotive_vehicle_type ON automotive_listings(vehicle_type);
CREATE INDEX idx_automotive_make_model ON automotive_listings(make, model);
CREATE INDEX idx_automotive_year ON automotive_listings(year);
CREATE INDEX idx_automotive_price ON automotive_listings(price);
CREATE INDEX idx_automotive_vin ON automotive_listings(vin);

CREATE INDEX idx_customers_agent_id ON customers(agent_id);
CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_name ON customers(first_name, last_name);

CREATE INDEX idx_leads_agent_id ON leads(agent_id);
CREATE INDEX idx_leads_customer_id ON leads(customer_id);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_source ON leads(source);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_real_estate_listings_updated_at BEFORE UPDATE ON real_estate_listings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_automotive_listings_updated_at BEFORE UPDATE ON automotive_listings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_leads_updated_at BEFORE UPDATE ON leads
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data
INSERT INTO users (email, username, hashed_password, first_name, last_name, role) VALUES
('admin@example.com', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s8i2', 'Admin', 'User', 'admin'),
('agent@example.com', 'agent', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s8i2', 'John', 'Agent', 'real_estate_agent'),
('dealer@example.com', 'dealer', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s8i2', 'Jane', 'Dealer', 'automotive_dealer');

-- Insert sample real estate listings
INSERT INTO real_estate_listings (title, description, property_type, price, bedrooms, bathrooms, square_feet, address, city, state, zip_code, agent_id) VALUES
('Beautiful Family Home', 'Spacious 3-bedroom home with modern amenities', 'house', 450000.00, 3, 2, 1800, '123 Main St', 'Springfield', 'IL', '62701', 2),
('Downtown Apartment', 'Modern apartment in the heart of downtown', 'apartment', 250000.00, 2, 1, 1200, '456 Oak Ave', 'Springfield', 'IL', '62701', 2),
('Luxury Condo', 'High-end condo with city views', 'condo', 350000.00, 2, 2, 1500, '789 Pine St', 'Springfield', 'IL', '62701', 2);

-- Insert sample automotive listings
INSERT INTO automotive_listings (title, description, vehicle_type, make, model, year, price, mileage, color, dealer_id) VALUES
('Reliable Family Sedan', 'Well-maintained family car with low mileage', 'car', 'Toyota', 'Camry', 2020, 25000.00, 25000, 'Silver', 3),
('Powerful Pickup Truck', 'Heavy-duty truck perfect for work or play', 'truck', 'Ford', 'F-150', 2019, 35000.00, 30000, 'Blue', 3),
('Luxury SUV', 'Premium SUV with all the latest features', 'suv', 'BMW', 'X5', 2021, 55000.00, 15000, 'Black', 3);

-- Insert sample customers
INSERT INTO customers (first_name, last_name, email, phone, address, city, state, zip_code, agent_id) VALUES
('Alice', 'Johnson', 'alice@example.com', '555-0101', '100 Elm St', 'Springfield', 'IL', '62701', 2),
('Bob', 'Smith', 'bob@example.com', '555-0102', '200 Maple Ave', 'Springfield', 'IL', '62701', 2),
('Carol', 'Davis', 'carol@example.com', '555-0103', '300 Cedar Ln', 'Springfield', 'IL', '62701', 3);

-- Insert sample leads
INSERT INTO leads (customer_id, listing_id, listing_type, status, source, notes, agent_id) VALUES
(1, 1, 'real_estate', 'new', 'website', 'Interested in family home', 2),
(2, 2, 'real_estate', 'contacted', 'referral', 'Looking for downtown property', 2),
(3, 4, 'automotive', 'qualified', 'walk-in', 'Serious buyer for pickup truck', 3);

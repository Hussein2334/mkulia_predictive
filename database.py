import sqlite3
import hashlib
import os

DB_PATH = "farmer_system.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Users table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT,
        email TEXT,
        phone TEXT,
        region TEXT,
        role TEXT DEFAULT 'farmer',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Crops table
    c.execute("""
    CREATE TABLE IF NOT EXISTS crops (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        crop_name TEXT NOT NULL,
        area_hectares REAL,
        planting_date TEXT,
        expected_harvest TEXT,
        soil_type TEXT,
        irrigation TEXT,
        fertilizer TEXT,
        season TEXT,
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    # Predictions table
    c.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        crop_id INTEGER,
        crop_name TEXT,
        area_hectares REAL,
        predicted_yield REAL,
        predicted_revenue REAL,
        predicted_cost REAL,
        predicted_profit REAL,
        risk_level TEXT,
        risk_score REAL,
        weather_score REAL,
        soil_score REAL,
        market_score REAL,
        recommendation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    # Market prices table
    c.execute("""
    CREATE TABLE IF NOT EXISTS market_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT,
        price_per_kg REAL,
        region TEXT,
        date_recorded TEXT,
        created_by INTEGER
    )
    """)

    # Weather records
    c.execute("""
    CREATE TABLE IF NOT EXISTS weather_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        region TEXT,
        rainfall_mm REAL,
        temperature_c REAL,
        humidity_percent REAL,
        date_recorded TEXT,
        season TEXT
    )
    """)

    # Insert default admin with hidden password indicator
    try:
        c.execute("""
        INSERT INTO users (username, password, full_name, email, role)
        VALUES (?, ?, ?, ?, ?)
        """, ('admin', hash_password('admin123'), 'Msimamizi Mkuu', 'admin@kilimo.go.tz', 'admin'))
    except:
        pass

    # Insert sample market prices
    sample_prices = [
        ('Mahindi', 450, 'Dar es Salaam', '2024-01-15', 1),
        ('Mpunga', 800, 'Morogoro', '2024-01-15', 1),
        ('Mtama', 350, 'Dodoma', '2024-01-15', 1),
        ('Viazi', 500, 'Iringa', '2024-01-15', 1),
        ('Ndizi', 600, 'Kagera', '2024-01-15', 1),
        ('Kahawa', 3200, 'Kilimanjaro', '2024-01-15', 1),
        ('Pamba', 700, 'Mwanza', '2024-01-15', 1),
        ('Alizeti', 1200, 'Singida', '2024-01-15', 1),
        ('Mihogo', 300, 'Pwani', '2024-01-15', 1),
        ('Maharagwe', 1800, 'Arusha', '2024-01-15', 1),
    ]

    for price in sample_prices:
        try:
            c.execute("""
            INSERT INTO market_prices (crop_name, price_per_kg, region, date_recorded, created_by)
            VALUES (?, ?, ?, ?, ?)
            """, price)
        except:
            pass

    # Insert sample weather
    sample_weather = [
        ('Dar es Salaam', 85, 28, 75, '2024-01-15', 'Masika'),
        ('Morogoro', 120, 25, 80, '2024-01-15', 'Masika'),
        ('Dodoma', 45, 30, 55, '2024-01-15', 'Kiangazi'),
        ('Iringa', 95, 22, 70, '2024-01-15', 'Masika'),
        ('Arusha', 110, 20, 72, '2024-01-15', 'Masika'),
    ]
    for w in sample_weather:
        try:
            c.execute("""
            INSERT INTO weather_records (region, rainfall_mm, temperature_c, humidity_percent, date_recorded, season)
            VALUES (?, ?, ?, ?, ?, ?)
            """, w)
        except:
            pass

    conn.commit()
    conn.close()

# CRUD Functions for Users
def get_all_users():
    conn = get_connection()
    users = conn.execute("SELECT * FROM users WHERE role='farmer' ORDER BY created_at DESC").fetchall()
    conn.close()
    return users

def get_user_by_id(user_id):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return user

def update_user(user_id, full_name, email, phone, region):
    conn = get_connection()
    conn.execute("""
    UPDATE users SET full_name=?, email=?, phone=?, region=?
    WHERE id=?
    """, (full_name, email, phone, region, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM crops WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM predictions WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

# CRUD Functions for Crops
def get_all_crops():
    conn = get_connection()
    crops = conn.execute("""
        SELECT c.*, u.username FROM crops c JOIN users u ON c.user_id = u.id
        ORDER BY c.created_at DESC
    """).fetchall()
    conn.close()
    return crops

def get_crop_by_id(crop_id):
    conn = get_connection()
    crop = conn.execute("SELECT * FROM crops WHERE id=?", (crop_id,)).fetchone()
    conn.close()
    return crop

def update_crop(crop_id, crop_name, area_hectares, planting_date, expected_harvest, soil_type, irrigation, fertilizer, season):
    conn = get_connection()
    conn.execute("""
    UPDATE crops SET crop_name=?, area_hectares=?, planting_date=?, expected_harvest=?,
    soil_type=?, irrigation=?, fertilizer=?, season=?
    WHERE id=?
    """, (crop_name, area_hectares, planting_date, expected_harvest, soil_type, irrigation, fertilizer, season, crop_id))
    conn.commit()
    conn.close()

def delete_crop(crop_id):
    conn = get_connection()
    conn.execute("DELETE FROM crops WHERE id=?", (crop_id,))
    conn.commit()
    conn.close()

# CRUD Functions for Predictions
def get_all_predictions():
    conn = get_connection()
    preds = conn.execute("""
        SELECT p.*, u.username, u.full_name 
        FROM predictions p JOIN users u ON p.user_id = u.id 
        ORDER BY p.created_at DESC
    """).fetchall()
    conn.close()
    return preds

def delete_prediction(pred_id):
    conn = get_connection()
    conn.execute("DELETE FROM predictions WHERE id=?", (pred_id,))
    conn.commit()
    conn.close()

# CRUD Functions for Market Prices
def get_market_prices():
    conn = get_connection()
    prices = conn.execute("SELECT * FROM market_prices ORDER BY date_recorded DESC").fetchall()
    conn.close()
    return prices

def update_market_price(price_id, crop_name, price_per_kg, region, date_recorded):
    conn = get_connection()
    conn.execute("""
    UPDATE market_prices SET crop_name=?, price_per_kg=?, region=?, date_recorded=?
    WHERE id=?
    """, (crop_name, price_per_kg, region, date_recorded, price_id))
    conn.commit()
    conn.close()

def delete_market_price(price_id):
    conn = get_connection()
    conn.execute("DELETE FROM market_prices WHERE id=?", (price_id,))
    conn.commit()
    conn.close()

def get_weather_records():
    conn = get_connection()
    records = conn.execute("SELECT * FROM weather_records").fetchall()
    conn.close()
    return records

def save_prediction(user_id, data):
    conn = get_connection()
    conn.execute("""
    INSERT INTO predictions (user_id, crop_id, crop_name, area_hectares, predicted_yield,
        predicted_revenue, predicted_cost, predicted_profit, risk_level, risk_score,
        weather_score, soil_score, market_score, recommendation)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, data.get('crop_id'), data['crop_name'], data['area_hectares'],
          data['predicted_yield'], data['predicted_revenue'], data['predicted_cost'],
          data['predicted_profit'], data['risk_level'], data['risk_score'],
          data['weather_score'], data['soil_score'], data['market_score'],
          data['recommendation']))
    conn.commit()
    conn.close()

def save_crop(user_id, data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    INSERT INTO crops (user_id, crop_name, area_hectares, planting_date, expected_harvest,
        soil_type, irrigation, fertilizer, season, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, data['crop_name'], data['area_hectares'], data['planting_date'],
          data['expected_harvest'], data['soil_type'], data['irrigation'],
          data['fertilizer'], data['season'], 'active'))
    conn.commit()
    crop_id = c.lastrowid
    conn.close()
    return crop_id

def get_user_crops(user_id):
    conn = get_connection()
    crops = conn.execute("SELECT * FROM crops WHERE user_id=? ORDER BY created_at DESC", (user_id,)).fetchall()
    conn.close()
    return crops

def get_user_predictions(user_id):
    conn = get_connection()
    preds = conn.execute("SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC", (user_id,)).fetchall()
    conn.close()
    return preds

def add_market_price(crop_name, price, region, date, user_id):
    conn = get_connection()
    conn.execute("""
    INSERT INTO market_prices (crop_name, price_per_kg, region, date_recorded, created_by)
    VALUES (?, ?, ?, ?, ?)
    """, (crop_name, price, region, date, user_id))
    conn.commit()
    conn.close()
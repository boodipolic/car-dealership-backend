from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

# Initialize database
def init_db():
    conn = sqlite3.connect('car_dealership.db')
    cursor = conn.cursor()
    
    # Cars table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS cars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        year INTEGER NOT NULL,
        price REAL NOT NULL,
        mileage INTEGER,
        transmission TEXT,
        fuel_type TEXT,
        color TEXT,
        description TEXT,
        image_url TEXT,
        featured BOOLEAN DEFAULT 0,
        sold BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Inquiries table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        car_id INTEGER,
        message TEXT,
        status TEXT DEFAULT 'new',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (car_id) REFERENCES cars (id)
    )
    ''')
    
    # Test drives table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS test_drives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        car_id INTEGER,
        preferred_date DATE,
        preferred_time TEXT,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Insert sample data if empty
    cursor.execute('SELECT COUNT(*) FROM cars')
    if cursor.fetchone()[0] == 0:
        sample_cars = [
            ('Porsche', '911 Turbo S', 2023, 215999, 1200, 'Automatic', 'Premium', 'GT Silver Metallic', 'The pinnacle of Porsche performance with 640 hp. Includes Sport Chrono Package, Burmester Sound System, and Porsche Ceramic Composite Brakes.', 'https://images.unsplash.com/photo-1553440569-bcc63803a83d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 1),
            ('Tesla', 'Model S Plaid', 2023, 129990, 3500, 'Automatic', 'Electric', 'Pearl White', '0-60 mph in 1.99 seconds. 390 miles range. Tri-motor AWD. Full Self-Driving capability included.', 'https://images.unsplash.com/photo-1555212697-194d092e3b8f?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 1),
            ('Mercedes-Benz', 'GLE 450 SUV', 2023, 78500, 8200, 'Automatic', 'Hybrid', 'Obsidian Black', 'EQ Boost mild hybrid, AIRMATIC suspension, MBUX infotainment, panoramic sunroof, and premium package.', 'https://images.unsplash.com/photo-1563720223486-3294265d5a6c?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 1),
            ('BMW', 'M8 Competition', 2023, 142995, 5500, 'Automatic', 'Premium', 'Sao Paulo Yellow', '617 hp V8, Carbon Fiber roof, M Sport exhaust, Executive Package, Bowers & Wilkins Diamond sound.', 'https://images.unsplash.com/photo-1555353540-64580b51c258?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 0),
            ('Audi', 'RS e-tron GT', 2023, 147900, 2800, 'Automatic', 'Electric', 'Tactical Green', '637 hp electric supercar. 0-60 in 3.1s. 238 miles range. Carbon ceramic brakes, massaging seats.', 'https://images.unsplash.com/photo-1553440569-bcc63803a83d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 0),
            ('Land Rover', 'Range Rover SV', 2023, 225000, 3200, 'Automatic', 'Premium', 'Carpathian Grey', 'SV Autobiography edition. 4.4L V8, 606 hp. Executive seating, rear seat entertainment, champagne cooler.', 'https://images.unsplash.com/photo-1562911791-c7a97b729ec5?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 1),
            ('Ferrari', 'Roma', 2023, 247310, 1800, 'Automatic', 'Premium', 'Rosso Corsa', '3.9L twin-turbo V8, 612 hp. 8-speed DCT. Ferrari Dynamic Enhancer, Advanced Driver Assistance Systems.', 'https://images.unsplash.com/photo-1580273916550-e323be2ae537?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 0),
            ('Lamborghini', 'Huracán EVO', 2023, 274390, 1200, 'Automatic', 'Premium', 'Arancio Borealis', '5.2L V10, 631 hp. 0-62 mph in 2.9s. Top speed 202 mph. Carbon-ceramic brakes, magnetic suspension.', 'https://images.unsplash.com/photo-1549399542-7e3f8b79c341?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80', 1)
        ]
        cursor.executemany('''
            INSERT INTO cars (brand, model, year, price, mileage, transmission, fuel_type, color, description, image_url, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_cars)
    
    conn.commit()
    conn.close()

# Database connection helper
def get_db():
    conn = sqlite3.connect('car_dealership.db')
    conn.row_factory = sqlite3.Row
    return conn

# API Routes
@app.route('/')
def serve_frontend():
    return send_from_directory('static', 'index.html')

@app.route('/api/cars')
def get_cars():
    featured = request.args.get('featured', '').lower() == 'true'
    limit = request.args.get('limit')
    
    conn = get_db()
    query = 'SELECT * FROM cars WHERE sold = 0'
    
    if featured:
        query += ' AND featured = 1'
    
    query += ' ORDER BY created_at DESC'
    
    if limit:
        query += ' LIMIT ?'
        cars = conn.execute(query, (int(limit),)).fetchall()
    else:
        cars = conn.execute(query).fetchall()
    
    conn.close()
    return jsonify([dict(car) for car in cars])

@app.route('/api/cars/<int:car_id>')
def get_car(car_id):
    conn = get_db()
    car = conn.execute('SELECT * FROM cars WHERE id = ?', (car_id,)).fetchone()
    conn.close()
    
    if car:
        return jsonify(dict(car))
    return jsonify({'error': 'Car not found'}), 404

@app.route('/api/inventory/stats')
def get_inventory_stats():
    conn = get_db()
    
    total = conn.execute('SELECT COUNT(*) FROM cars WHERE sold = 0').fetchone()[0]
    featured = conn.execute('SELECT COUNT(*) FROM cars WHERE sold = 0 AND featured = 1').fetchone()[0]
    avg_price = conn.execute('SELECT AVG(price) FROM cars WHERE sold = 0').fetchone()[0]
    total_value = conn.execute('SELECT SUM(price) FROM cars WHERE sold = 0').fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_cars': total,
        'featured_cars': featured,
        'average_price': round(avg_price, 2) if avg_price else 0,
        'inventory_value': round(total_value, 2) if total_value else 0
    })

@app.route('/api/inquiry', methods=['POST'])
def submit_inquiry():
    try:
        data = request.json
        required = ['name', 'email', 'message']
        
        for field in required:
            if field not in data or not data[field].strip():
                return jsonify({'error': f'{field} is required'}), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO inquiries (name, email, phone, car_id, message)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['name'].strip(),
            data['email'].strip(),
            data.get('phone', '').strip(),
            data.get('car_id'),
            data['message'].strip()
        ))
        
        inquiry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # In production, send email here
        print(f"[INQUIRY #{inquiry_id}] New inquiry from {data['name']}")
        
        return jsonify({
            'success': True,
            'message': 'Inquiry submitted successfully!',
            'inquiry_id': inquiry_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/test-drive', methods=['POST'])
def schedule_test_drive():
    try:
        data = request.json
        required = ['name', 'email', 'phone', 'car_id']
        
        for field in required:
            if field not in data or not str(data[field]).strip():
                return jsonify({'error': f'{field} is required'}), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Check if car exists
        car = conn.execute('SELECT brand, model FROM cars WHERE id = ?', (data['car_id'],)).fetchone()
        if not car:
            return jsonify({'error': 'Car not found'}), 404
        
        cursor.execute('''
            INSERT INTO test_drives (name, email, phone, car_id, preferred_date, preferred_time)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['name'].strip(),
            data['email'].strip(),
            data['phone'].strip(),
            data['car_id'],
            data.get('preferred_date'),
            data.get('preferred_time', 'Anytime')
        ))
        
        drive_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # In production, send email/calendar invite here
        print(f"[TEST DRIVE #{drive_id}] Scheduled for {data['name']} - {car['brand']} {car['model']}")
        
        return jsonify({
            'success': True,
            'message': 'Test drive scheduled! We will confirm shortly.',
            'drive_id': drive_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/summary')
def admin_summary():
    # Basic admin stats (in real app, add authentication)
    conn = get_db()
    
    total_cars = conn.execute('SELECT COUNT(*) FROM cars').fetchone()[0]
    available_cars = conn.execute('SELECT COUNT(*) FROM cars WHERE sold = 0').fetchone()[0]
    new_inquiries = conn.execute('SELECT COUNT(*) FROM inquiries WHERE status = "new"').fetchone()[0]
    pending_drives = conn.execute('SELECT COUNT(*) FROM test_drives WHERE status = "pending"').fetchone()[0]
    
    recent_inquiries = conn.execute('''
        SELECT i.*, c.brand, c.model 
        FROM inquiries i 
        LEFT JOIN cars c ON i.car_id = c.id 
        ORDER BY i.created_at DESC 
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return jsonify({
        'stats': {
            'total_cars': total_cars,
            'available_cars': available_cars,
            'new_inquiries': new_inquiries,
            'pending_test_drives': pending_drives
        },
        'recent_inquiries': [dict(row) for row in recent_inquiries]
    })

if __name__ == '__main__':
    init_db()
    print("🚗 Car Dealership Backend Running!")
    print("📍 API: http://localhost:5000")
    print("📍 Frontend: http://localhost:5000")
    print("📍 API Documentation:")
    print("   GET  /api/cars - Get all cars")
    print("   GET  /api/cars?featured=true - Get featured cars")
    print("   POST /api/inquiry - Submit contact form")
    print("   POST /api/test-drive - Schedule test drive")
    app.run(debug=True, port=5000)
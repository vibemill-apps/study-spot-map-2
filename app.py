import os
from flask import Flask, render_template, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///study_spots.db')
default_colors = {
    'library': '#4a90e2',
    'cafe': '#e2a64a',
    'dorm': '#8e44ad',
    'other': '#27ae60'
}

db = SQLAlchemy(app)

class StudySpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    noise_level = db.Column(db.Integer, default=3)  # 1-5
    wifi_speed = db.Column(db.Integer, default=3)   # 1-5
    outlets = db.Column(db.Integer, default=3)      # 1-5
    occupancy = db.Column(db.Integer, default=1)    # 1-5
    description = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def seed_data():
    if StudySpot.query.count() == 0:
        seed = [
            {"name":"Science Library 24h","lat":40.7295,"lng":-73.9965,"category":"library","noise_level":1,"wifi_speed":5,"outlets":4,"occupancy":3,"description":"Open 24h during finals. Quiet floors."},
            {"name":"Blue Bottle Cafe","lat":40.7300,"lng":-73.9970,"category":"cafe","noise_level":3,"wifi_speed":4,"outlets":2,"occupancy":4,"description":"Good coffee, crowded afternoons."},
            {"name":"Third North Dorm Lounge","lat":40.7285,"lng":-73.9955,"category":"dorm","noise_level":2,"wifi_speed":3,"outlets":5,"occupancy":2,"description":"Quiet lounge with many outlets."},
            {"name":"Bobst Library","lat":40.7292,"lng":-73.9978,"category":"library","noise_level":1,"wifi_speed":5,"outlets":3,"occupancy":5,"description":"Large library, often full."},
            {"name":"Think Coffee","lat":40.7310,"lng":-73.9950,"category":"cafe","noise_level":4,"wifi_speed":4,"outlets":2,"occupancy":3,"description":"Lively cafe with fast WiFi."},
            {"name":"Rubin Hall Study Room","lat":40.7280,"lng":-73.9940,"category":"dorm","noise_level":1,"wifi_speed":3,"outlets":4,"occupancy":1,"description":"Small room, rarely crowded."},
            {"name":"Strand Bookstore Cafe","lat":40.7308,"lng":-73.9985,"category":"cafe","noise_level":3,"wifi_speed":2,"outlets":1,"occupancy":2,"description":"Cafe inside bookstore, limited outlets."},
            {"name":"Kimmel Center","lat":40.7298,"lng":-73.9960,"category":"other","noise_level":3,"wifi_speed":4,"outlets":3,"occupancy":3,"description":"Student center, lots of seating."}
        ]
        for s in seed:
            spot = StudySpot(**s)
            db.session.add(spot)
        db.session.commit()

with app.app_context():
    db.create_all()
    seed_data()

@app.route('/')
def index():
    return render_template('index.html', default_colors=default_colors)

@app.route('/api/points')
def get_points():
    category = request.args.get('category')
    min_noise = request.args.get('min_noise', type=int)
    max_noise = request.args.get('max_noise', type=int)
    min_wifi = request.args.get('min_wifi', type=int)
    min_outlets = request.args.get('min_outlets', type=int)
    query = StudySpot.query
    if category and category != 'all':
        query = query.filter(StudySpot.category == category)
    if min_noise:
        query = query.filter(StudySpot.noise_level >= min_noise)
    if max_noise:
        query = query.filter(StudySpot.noise_level <= max_noise)
    if min_wifi:
        query = query.filter(StudySpot.wifi_speed >= min_wifi)
    if min_outlets:
        query = query.filter(StudySpot.outlets >= min_outlets)
    spots = query.all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'lat': s.lat,
        'lng': s.lng,
        'category': s.category,
        'noise_level': s.noise_level,
        'wifi_speed': s.wifi_speed,
        'outlets': s.outlets,
        'occupancy': s.occupancy,
        'description': s.description
    } for s in spots])

@app.route('/api/points', methods=['POST'])
def add_point():
    data = request.get_json()
    if not data:
        abort(400, 'No data provided')
    name = data.get('name')
    lat = data.get('lat')
    lng = data.get('lng')
    category = data.get('category', 'other')
    if not name or lat is None or lng is None:
        abort(400, 'Missing required fields: name, lat, lng')
    spot = StudySpot(
        name=name,
        lat=lat,
        lng=lng,
        category=category,
        noise_level=data.get('noise_level', 3),
        wifi_speed=data.get('wifi_speed', 3),
        outlets=data.get('outlets', 3),
        occupancy=data.get('occupancy', 1),
        description=data.get('description', '')
    )
    db.session.add(spot)
    db.session.commit()
    return jsonify({'id': spot.id, 'name': spot.name, 'lat': spot.lat, 'lng': spot.lng}), 201

@app.route('/api/points/<int:point_id>', methods=['PUT'])
def update_point(point_id):
    spot = db.session.get(StudySpot, point_id)
    if not spot:
        abort(404)
    data = request.get_json()
    if data.get('noise_level') is not None:
        spot.noise_level = data['noise_level']
    if data.get('occupancy') is not None:
        spot.occupancy = data['occupancy']
    if data.get('description') is not None:
        spot.description = data['description']
    db.session.commit()
    return jsonify({'id': spot.id, 'name': spot.name})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
# nudge
# hmm

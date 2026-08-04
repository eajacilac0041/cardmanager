import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DATABASE'] = 'database.db'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                position TEXT,
                school TEXT,
                years TEXT,
                years_in_nba TEXT,
                start TEXT,
                end TEXT,
                end_year TEXT,
                jersey_number TEXT,
                status_base INTEGER DEFAULT 0,
                status_auto INTEGER DEFAULT 0,
                status_patch INTEGER DEFAULT 0,
                notes TEXT,
                attachments TEXT,
                location TEXT,
                price REAL,
                origin TEXT,
                process_required TEXT,
                signed_url TEXT,
                auto_url TEXT,
                updated_name TEXT
            )
        ''')
        conn.commit()

@app.route('/', methods=['GET', 'POST'])
def index():
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form['name']
        position = request.form['position']
        school = request.form['school']
        years = request.form['years']
        years_in_nba = request.form['years_in_nba']
        start = request.form['start']
        end = request.form['end']
        end_year = request.form['end_year']
        jersey_number = request.form['jersey_number']
        
        status_base = 1 if request.form.get('status_base') else 0
        status_auto = 1 if request.form.get('status_auto') else 0
        status_patch = 1 if request.form.get('status_patch') else 0
        
        notes = request.form['notes']
        location = request.form['location']
        
        price_val = request.form['price']
        price = float(price_val) if price_val else None
        
        origin = request.form['origin']
        process_required = request.form['process_required']
        signed_url = request.form['signed_url']
        auto_url = request.form['auto_url']
        updated_name = request.form['updated_name']
        
        files = request.files.getlist('attachments')
        saved_paths = []
        for file in files:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                saved_paths.append(f"uploads/{filename}")
        
        attachments_str = ";".join(saved_paths) if saved_paths else ""
            
        conn.execute('''
            INSERT INTO cards (
                name, position, school, years, years_in_nba, start, end, end_year, 
                jersey_number, status_base, status_auto, status_patch, notes, 
                attachments, location, price, origin, process_required, signed_url, 
                auto_url, updated_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            name, position, school, years, years_in_nba, start, end, end_year,
            jersey_number, status_base, status_auto, status_patch, notes,
            attachments_str, location, price, origin, process_required, signed_url,
            auto_url, updated_name
        ))
        conn.commit()
        return redirect(url_for('index'))

    db_cards = conn.execute('SELECT * FROM cards').fetchall()
    conn.close()
    
    cards = []
    for row in db_cards:
        card_dict = dict(row)
        if card_dict['attachments']:
            card_dict['image_list'] = card_dict['attachments'].split(';')
        else:
            card_dict['image_list'] = []
        cards.append(card_dict)
        
    return render_template('index.html', cards=cards)

# NEW: Edit Route handling updating fields and appending new images
@app.route('/edit/<int:card_id>', methods=['POST'])
def edit_card(card_id):
    conn = get_db_connection()
    card = conn.execute('SELECT * FROM cards WHERE id = ?', (card_id,)).fetchone()
    
    if card:
        name = request.form['name']
        position = request.form['position']
        school = request.form['school']
        years = request.form['years']
        years_in_nba = request.form['years_in_nba']
        start = request.form['start']
        end = request.form['end']
        end_year = request.form['end_year']
        jersey_number = request.form['jersey_number']
        
        status_base = 1 if request.form.get('status_base') else 0
        status_auto = 1 if request.form.get('status_auto') else 0
        status_patch = 1 if request.form.get('status_patch') else 0
        
        notes = request.form['notes']
        location = request.form['location']
        
        price_val = request.form['price']
        price = float(price_val) if price_val else None
        
        origin = request.form['origin']
        process_required = request.form['process_required']
        signed_url = request.form['signed_url']
        auto_url = request.form['auto_url']
        updated_name = request.form['updated_name']
        
        # Handle appending new images to existing ones
        existing_attachments = card['attachments'] or ""
        files = request.files.getlist('attachments')
        saved_paths = []
        
        for file in files:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                saved_paths.append(f"uploads/{filename}")
        
        if saved_paths:
            if existing_attachments:
                attachments_str = existing_attachments + ";" + ";".join(saved_paths)
            else:
                attachments_str = ";".join(saved_paths)
        else:
            attachments_str = existing_attachments
            
        conn.execute('''
            UPDATE cards SET
                name = ?, position = ?, school = ?, years = ?, years_in_nba = ?, 
                start = ?, end = ?, end_year = ?, jersey_number = ?, status_base = ?, 
                status_auto = ?, status_patch = ?, notes = ?, attachments = ?, 
                location = ?, price = ?, origin = ?, process_required = ?, 
                signed_url = ?, auto_url = ?, updated_name = ?
            WHERE id = ?
        ''', (
            name, position, school, years, years_in_nba, start, end, end_year,
            jersey_number, status_base, status_auto, status_patch, notes,
            attachments_str, location, price, origin, process_required, signed_url,
            auto_url, updated_name, card_id
        ))
        conn.commit()
    
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
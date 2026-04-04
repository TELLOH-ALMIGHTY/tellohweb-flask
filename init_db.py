import sqlite3

conn = sqlite3.connect('tellohweb.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT    NOT NULL,
        category   TEXT    NOT NULL,
        price      REAL    NOT NULL,
        stock      INTEGER NOT NULL DEFAULT 0,
        img        TEXT    NOT NULL DEFAULT 'img/placeholder.jpg',
        extra_info TEXT    NOT NULL DEFAULT ''
    )
''')

sample_products = [
    ('Organic Verbena Shower Gel 500ml', 'shower',    12.50, 45, 'img/savon.jpg',    'Exp: Dec 2027'),
    ('Bamboo Bath Towel Set',            'shower',    29.99, 20, 'img/towel.jpg',    'Exp: N/A'),
    ('Professional Dumbbell Set 20kg',   'sports',    89.99,  8, 'img/dumbbells.jpg','Warranty: 2 years'),
    ('Yoga Mat Premium 6mm',             'sports',    34.99, 15, 'img/yoga.jpg',     'Warranty: 1 year'),
    ('Minimalist Oak Desk',              'furniture', 349.00,  3, 'img/desk.jpg',    'Warranty: 5 years'),
    ('Ergonomic Office Chair',           'furniture', 249.00,  5, 'img/chair.jpg',   'Warranty: 3 years'),
    ('Organic Herb Seed Kit',            'gardening', 18.99, 30, 'img/seeds.jpg',    'Exp: Jun 2026'),
    ('Garden Tool Set 8-Piece',          'gardening', 44.99, 12, 'img/tools.jpg',    'Warranty: 1 year'),
    ('Wireless Noise-Cancelling Headphones', 'hitech', 199.99, 10, 'img/headphones.jpg', 'Warranty: 2 years'),
    ('4K Webcam USB-C',                  'hitech',   79.99,  7, 'img/webcam.jpg',   'Warranty: 1 year'),
]

cursor.executemany(
    'INSERT INTO products (name, category, price, stock, img, extra_info) VALUES (?, ?, ?, ?, ?, ?)',
    sample_products
)

conn.commit()
conn.close()
print("Database initialized with sample products.")

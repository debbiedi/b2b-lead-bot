import sqlite3
import os

DB_PATH = "leads.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Şirketler tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        website TEXT UNIQUE,
        industry TEXT,
        country TEXT,
        source TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # E-postalar tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER,
        email_address TEXT UNIQUE,
        is_generic BOOLEAN, -- info@, contact@ vs için true
        FOREIGN KEY (company_id) REFERENCES companies (id)
    )
    ''')
    
    # Gönderim durumları (Outreach) tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS outreach (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER,
        email_address TEXT,
        status TEXT DEFAULT 'pending', -- pending, sent, failed, replied
        sent_at TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies (id)
    )
    ''')
    
    conn.commit()
    conn.close()

def add_company(name, website, industry, country, source):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
        INSERT INTO companies (name, website, industry, country, source)
        VALUES (?, ?, ?, ?, ?)
        ''', (name, website, industry, country, source))
        conn.commit()
        company_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        # Website zaten ekli
        cursor.execute("SELECT id FROM companies WHERE website = ?", (website,))
        company_id = cursor.fetchone()[0]
    
    conn.close()
    return company_id

def add_email(company_id, email_address, is_generic=False):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
        INSERT INTO emails (company_id, email_address, is_generic)
        VALUES (?, ?, ?)
        ''', (company_id, email_address, is_generic))
        
        # Outreach tablosuna pending olarak ekle
        cursor.execute('''
        INSERT INTO outreach (company_id, email_address, status)
        VALUES (?, ?, 'pending')
        ''', (company_id, email_address))
        
        conn.commit()
    except sqlite3.IntegrityError:
        pass # Email zaten var
    finally:
        conn.close()

def get_pending_emails():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    SELECT o.id, c.name, o.email_address, c.website
    FROM outreach o
    JOIN companies c ON o.company_id = c.id
    WHERE o.status = 'pending'
    ''')
    results = cursor.fetchall()
    conn.close()
    return results

def update_outreach_status(outreach_id, status):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    UPDATE outreach 
    SET status = ?, sent_at = CURRENT_TIMESTAMP
    WHERE id = ?
    ''', (status, outreach_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Veritabanı başlatıldı.")

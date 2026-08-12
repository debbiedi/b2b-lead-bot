import pandas as pd
import sqlite3
import os

# Masaüstü yolu
DESKTOP_PATH = os.path.expanduser("~/Desktop")
REPORT_FILE = os.path.join(DESKTOP_PATH, "b2b_rapor.csv")

def generate_report(db_path="leads.db"):
    """
    Veritabanındaki TÜM gönderim verilerini masaüstüne tek bir CSV olarak kaydeder.
    Her çalıştırmada dosyanın üstüne yazar (güncel hali).
    """
    try:
        if not os.path.exists(db_path):
            return False, "Veritabanı bulunamadı."
            
        conn = sqlite3.connect(db_path)
        query = '''
            SELECT 
                c.name as "Company Name",
                c.website as "Website",
                c.country as "Country/City",
                c.industry as "Service Type",
                o.email_address as "Email Address",
                o.status as "Delivery Status",
                o.sent_at as "Sent At",
                c.source as "Found Via"
            FROM outreach o
            JOIN companies c ON o.company_id = c.id
            ORDER BY o.sent_at DESC
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Masaüstüne kaydet (her seferinde tüm veritabanını güncel şekilde yazar)
        os.makedirs(DESKTOP_PATH, exist_ok=True)
        df.to_csv(REPORT_FILE, index=False, encoding='utf-8')
        
        return True, len(df)
    except Exception as e:
        return False, str(e)

if __name__ == "__main__":
    success, result = generate_report()
    if success:
        print(f"Rapor oluşturuldu: {REPORT_FILE} ({result} kayıt)")
    else:
        print(f"Hata: {result}")

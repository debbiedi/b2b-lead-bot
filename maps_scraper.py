import requests
from bs4 import BeautifulSoup
import re

EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"

def search_local_businesses_without_website(query, max_results=5):
    """
    Web sitesi olmayan yerel işletmeleri (Facebook/Instagram sayfaları üzerinden) bulur.
    Örn: 'digital marketing agency in berlin facebook'
    """
    search_url = "https://html.duckduckgo.com/html/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    }
    
    # Sadece Facebook sayfalarını hedefliyoruz çünkü iletişim bilgileri genelde açıktır.
    data = {"q": f"{query} site:facebook.com"}
    
    results = []
    
    try:
        response = requests.post(search_url, headers=headers, data=data, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        for a_tag in soup.find_all('a', class_='result__url'):
            if len(results) >= max_results:
                break
                
            href = a_tag.get('href', '').strip()
            if href.startswith('//'):
                href = 'https:' + href
                
            # Basit bir şirket adı çıkarımı (Facebook sayfa adından)
            name_part = href.split('facebook.com/')[-1].split('/')[0].split('-')[0].capitalize()
            if name_part and name_part not in ['Groups', 'Events', 'Pages', 'Public']:
                results.append({
                    'name': name_part,
                    'website': href # Burada web sitesi olarak FB profilini kaydediyoruz
                })
                
        return results

    except Exception as e:
        return []

def extract_email_from_social(url):
    """
    Sosyal medya sayfasının HTML'ini tarayarak e-posta bulmaya çalışır.
    (Genelde public Facebook sayfalarının meta etiketlerinde veya about kısımlarında bulunur)
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        # Sosyal medya siteleri botları engelleyebilir, basit bir Regex taraması yapıyoruz
        emails = set(re.findall(EMAIL_REGEX, response.text))
        
        # Filtreleme (Facebook'un kendi sistem maillerini alma)
        valid_emails = [e for e in emails if not e.endswith('facebook.com') and not e.endswith('fb.com')]
        return valid_emails
    except:
        return []

if __name__ == "__main__":
    businesses = search_local_businesses_without_website("digital agency berlin", 2)
    for b in businesses:
        print(f"Bulundu: {b['name']} - {b['website']}")
        emails = extract_email_from_social(b['website'])
        print(f"E-postalar: {emails}")

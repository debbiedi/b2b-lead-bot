import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time
import random

def get_random_user_agent():
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
    ]
    return random.choice(user_agents)

def search_companies(query, max_results=10):
    """
    Bing arama motoru üzerinden şirketleri arar (Google/DuckDuckGo rate limitlerine takılmamak için).
    """
    print(f"[{query}] için Bing üzerinde şirketler aranıyor (Engel Aşma Modu)...")
    results = []
    
    url = f"https://www.bing.com/search?q={query}"
    headers = {
        "User-Agent": get_random_user_agent(),
        "Accept-Language": "en-US,en;q=0.9",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Bing sonuçları genelde 'b_algo' class'ı içindeki <h2> -> <a> etiketlerinde bulunur
        for item in soup.find_all('li', class_='b_algo'):
            if len(results) >= max_results:
                break
                
            a_tag = item.find('a')
            if not a_tag:
                continue
                
            href = a_tag.get('href', '').strip()
            
            # İstemediğimiz popüler siteleri filtreliyoruz (Designrush vb. eklendi)
            if any(domain in href for domain in ['linkedin.com', 'clutch.co', 'facebook.com', 'instagram.com', 'upcity.com', 'yelp.com', 'trustpilot.com', 'glassdoor.com', 'sortlist.com', 'designrush.com', 'techbehemoths.com', 'upwork.com', 'fiverr.com', 'goodfirms.co']):
                continue
                
            # Şirket adı çıkarımı
            try:
                domain = urlparse(href).netloc
                name = domain.replace('www.', '').split('.')[0].capitalize()
                
                results.append({
                    'name': name,
                    'website': href
                })
            except Exception:
                continue
                
        print(f"Toplam {len(results)} potansiyel şirket sitesi bulundu.")
        return results

    except Exception as e:
        print(f"Arama sırasında hata oluştu: {e}")
        return []

if __name__ == "__main__":
    companies = search_companies("digital marketing agency in berlin", 5)
    for c in companies:
        print(c)

import warnings
warnings.filterwarnings("ignore")

from duckduckgo_search import DDGS
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import time

def scrape_lite_duckduckgo(query, max_results):
    """Eğer ana gizli tarayıcı engellenirse, DuckDuckGo Lite (eski sürüm) üzerinden acil durum taraması yapar."""
    print("   [dim]↳ Ana ağ engellendi, Lite ağına geçiliyor...[/dim]")
    results = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {"q": query}
    try:
        res = requests.post("https://lite.duckduckgo.com/lite/", headers=headers, data=data, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        
        for a_tag in soup.find_all('a', class_='result-url'):
            if len(results) >= max_results * 2:
                break
            href = a_tag.get('href', '')
            results.append({"href": href, "title": href})
        return results
    except:
        return []

def search_companies_stealth(query, max_results=10):
    results = []
    
    print(f"[{query}] için Gizli Tarayıcı (Stealth Scraper) ile internet derinlemesine taranıyor...")
    
    banned_domains = [
        'linkedin.com', 'clutch.co', 'facebook.com', 'instagram.com', 
        'upcity.com', 'yelp.com', 'trustpilot.com', 'glassdoor.com', 
        'sortlist.com', 'designrush.com', 'techbehemoths.com', 
        'upwork.com', 'fiverr.com', 'goodfirms.co', 'pinterest.com',
        'wikipedia.org', 'microsoft.com', 'howtogeek.com', 'medium.com',
        'forbes.com', 'techcrunch.com', 'bloomberg.com', 'youtube.com'
    ]

    search_results = []
    try:
        with DDGS() as ddgs:
            # DDGS ile arama yap
            for r in ddgs.text(query, max_results=max_results * 3):
                search_results.append(r)
    except Exception as e:
        pass
        
    # Eğer DDGS engellendiyse (0 sonuç döndüyse), Lite versiyona geç
    if not search_results:
        search_results = scrape_lite_duckduckgo(query, max_results)

    for r in search_results:
        if len(results) >= max_results:
            break
            
        href = r.get("href", "")
        title = r.get("title", "")
        
        # Filtreleme
        if any(domain in href for domain in banned_domains):
            continue
            
        # Şirket adı çıkarımı
        name = title.split('-')[0].split('|')[0].strip()
        if not name or len(name) > 30 or "http" in name:
            try:
                domain = urlparse(href).netloc
                name = domain.replace('www.', '').split('.')[0].capitalize()
            except:
                pass
        
        results.append({
            "name": name,
            "website": href,
            "source": "Stealth Scraper"
        })
            
    print(f"Gizli Tarayıcı toplam {len(results)} uygun şirket sitesi buldu.")
    return results

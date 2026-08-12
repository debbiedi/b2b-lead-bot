import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from rich.console import Console
import time

console = Console()

TOR_PROXIES = {
    'http': 'socks5h://127.0.0.1:9050',
    'https': 'socks5h://127.0.0.1:9050'
}

TOR_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/115.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

# Rehber/Blog/Haber/Sosyal Medya siteleri — şirket DEĞİL, şirketleri listeleyen siteler
BANNED_DOMAINS = [
    # Sosyal medya
    'linkedin.com', 'facebook.com', 'instagram.com', 'twitter.com', 'x.com',
    'pinterest.com', 'youtube.com', 'reddit.com', 'quora.com', 'tiktok.com',
    # Rehber/Dizin siteleri
    'clutch.co', 'upcity.com', 'yelp.com', 'trustpilot.com', 'glassdoor.com',
    'sortlist.com', 'designrush.com', 'techbehemoths.com', 'goodfirms.co',
    'crunchbase.com', 'g2.com', 'capterra.com', 'appfutura.com',
    # Freelancer platformları
    'upwork.com', 'fiverr.com', 'toptal.com', 'freelancer.com',
    # Blog/Haber/Makale siteleri
    'wikipedia.org', 'microsoft.com', 'howtogeek.com', 'medium.com',
    'forbes.com', 'techcrunch.com', 'bloomberg.com', 'entrepreneur.com',
    'businessinsider.com', 'inc.com', 'wired.com', 'theverge.com',
    # Startup/Şirket LİSTELEYEN siteler (gerçek şirket değil)
    'failory.com', 'topstartups.io', 'builtin.com', 'startupranking.com',
    'f6s.com', 'angellist.com', 'wellfound.com', 'producthunt.com',
    'startupjobs.com', 'eu-startups.com', 'fundz.net', 'tracxn.com',
    'startupblink.com', 'seedtable.com', 'dealroom.co',
    'fundraiseinsider.com', 'startupgenome.com', 'venturebeat.com',
    'explodingTopics.com', 'explodingtopics.com',
    # Genel bilgi/araç siteleri
    'amazon.com', 'apple.com', 'google.com', 'tripadvisor.com',
    'booking.com', 'airbnb.com',
]

# URL yolunda (path) bunlar varsa, o link bir blog/rehber yazısıdır, şirket değil
BANNED_URL_PATTERNS = [
    '/blog/', '/article/', '/news/', '/list/', '/top-', '/best-',
    '/companies/', '/startups/', '/resources/', '/guide/', '/review/',
    '/ranking/', '/directory/', '/comparison/', '/vs-', '/alternatives/',
    '/how-to', '/what-is', '/tips/', '/trends/',
]


def verify_tor_connection():
    """Tor bağlantısının aktif olduğunu doğrular."""
    try:
        res = requests.get("https://check.torproject.org/api/ip", proxies=TOR_PROXIES, timeout=15)
        data = res.json()
        ip = data.get("IP", "Bilinmiyor")
        is_tor = data.get("IsTor", False)
        
        if is_tor:
            console.print(f"[bold green]✔ Tor Bağlantısı Doğrulandı![/bold green] Çıkış IP: [cyan]{ip}[/cyan] (Kimliğiniz gizli)")
            return True
        else:
            console.print(f"[yellow]⚠ Bağlantı var ama Tor üzerinden DEĞİL. IP: {ip}[/yellow]")
            return True
    except Exception as e:
        console.print(f"[bold red]❌ Tor bağlantısı kurulamadı![/bold red] Hata: {e}")
        console.print("[red]   Lütfen 'sudo systemctl start tor' komutunu çalıştırın.[/red]")
        return False


def is_real_company_url(href):
    """URL'nin gerçek bir şirket sitesine mi yoksa bir blog/rehber sitesine mi ait olduğunu kontrol eder."""
    href_lower = href.lower()
    
    # Yasaklı domainleri kontrol et
    if any(domain in href_lower for domain in BANNED_DOMAINS):
        return False
    
    # URL yolunda blog/rehber paterni var mı
    if any(pattern in href_lower for pattern in BANNED_URL_PATTERNS):
        return False
    
    # URL çok uzunsa genelde bir makale/blog yazısıdır (şirket siteleri kısa URL kullanır)
    path = urlparse(href).path
    if path.count('/') > 3:
        return False
    
    return True


def fetch_ddg_page(query, offset=0):
    """DuckDuckGo Lite'ın tek bir sayfasını çeker."""
    data = {
        "q": query,
        "s": str(offset),
        "o": "json",
        "api": "d.js",
    }
    try:
        response = requests.post(
            "https://lite.duckduckgo.com/lite/",
            headers=TOR_HEADERS,
            data=data,
            proxies=TOR_PROXIES,
            timeout=20
        )
        response.raise_for_status()
        return response.text
    except Exception as e:
        console.print(f"[red]   Sayfa çekme hatası (offset={offset}): {e}[/red]")
        return None


def parse_links_from_html(html_text):
    """DuckDuckGo Lite HTML'inden linkleri çıkarır."""
    links = []
    soup = BeautifulSoup(html_text, 'html.parser')
    
    for a_tag in soup.find_all('a', class_='result-link'):
        href = a_tag.get('href', '').strip()
        title = a_tag.text.strip()
        if href and href.startswith('http'):
            links.append({"href": href, "title": title})

    if not links:
        for a_tag in soup.find_all('a'):
            href = a_tag.get('href', '').strip()
            title = a_tag.text.strip()
            if href.startswith('http') and 'duckduckgo.com' not in href and title:
                links.append({"href": href, "title": title})

    return links


def search_companies_tor(query, max_results=10):
    """
    DuckDuckGo Lite üzerinden Tor SOCKS5 tüneli ile anonim arama yapar.
    Blog/rehber sitelerini agresif şekilde filtreler, sadece gerçek şirket sitelerini döndürür.
    """
    if not verify_tor_connection():
        return []

    results = []
    seen_domains = set()
    offset = 0
    max_pages = (max_results // 5) + 5  # Daha fazla sayfa tara çünkü çoğu filtrelenecek
    page_count = 0

    console.print(f"[cyan]🔍 [{query}] için Tor tüneli ile aranıyor...[/cyan]")
    console.print(f"[dim]   Hedef: {max_results} GERÇEK şirket | Blog/rehber siteleri otomatik elenecek[/dim]")

    while len(results) < max_results and page_count < max_pages:
        page_count += 1
        console.print(f"[dim]   📄 Sayfa {page_count} taranıyor (offset={offset})...[/dim]")

        html = fetch_ddg_page(query, offset)
        if not html:
            break

        links = parse_links_from_html(html)
        
        if not links:
            console.print(f"[dim]   ↳ Sayfa {page_count}: Yeni sonuç yok, arama tamamlandı.[/dim]")
            break

        new_found = 0
        filtered_count = 0
        
        for link in links:
            if len(results) >= max_results:
                break

            href = link["href"]
            title = link["title"]

            # GERÇEK şirket mi yoksa blog/rehber mi kontrol et
            if not is_real_company_url(href):
                filtered_count += 1
                continue

            # Aynı domain'i tekrar ekleme
            try:
                domain = urlparse(href).netloc
            except:
                continue
                
            if domain in seen_domains:
                continue
            seen_domains.add(domain)

            # Şirket adı çıkarımı (başlıktan veya domain'den)
            name = title.split('-')[0].split('|')[0].strip()
            if not name or len(name) > 40 or "http" in name.lower():
                name = domain.replace('www.', '').split('.')[0].capitalize()

            results.append({
                "name": name,
                "website": href,
                "source": "Tor Network"
            })
            new_found += 1

        console.print(f"[dim]   ↳ Sayfa {page_count}: {new_found} şirket eklendi, {filtered_count} blog/rehber elendi (Toplam: {len(results)}/{max_results})[/dim]")

        offset += 30
        time.sleep(1.5)

    console.print(f"[bold green]Tor Ağı üzerinden toplam {len(results)} GERÇEK şirket sitesi başarıyla çekildi.[/bold green]")
    return results


if __name__ == "__main__":
    res = search_companies_tor("digital marketing agency in berlin", 5)
    for r in res:
        print(f"  {r['name']} -> {r['website']}")

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

# Daha temiz e-posta yakalayan Regex (sahte olanları eleyen)
EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,}"

# Geçersiz/gereksiz e-posta uzantıları
JUNK_EXTENSIONS = ['.png', '.jpg', '.gif', '.svg', '.css', '.js', '.woff', '.webp']
JUNK_DOMAINS = ['example.com', 'email.com', 'yourdomain.com', 'domain.com', 
                'sentry.io', 'wixpress.com', 'wordpress.com', 'gravatar.com',
                'schema.org', 'w3.org', 'googleapis.com', 'jquery.com']

# E-posta bulma şansı yüksek alt sayfalar
CONTACT_PATHS = [
    '/contact', '/contact-us', '/about', '/about-us', '/team',
    '/impressum', '/kontakt', '/contacto', '/contactez-nous',
    '/get-in-touch', '/reach-us'
]


def is_valid_email(email):
    """E-posta adresinin gerçek olup olmadığını kontrol eder."""
    email = email.lower().strip()
    
    # Çok kısa veya çok uzun
    if len(email) < 6 or len(email) > 60:
        return False
    
    # Dosya uzantısı içeriyor mu (sahte match)
    if any(email.endswith(ext) for ext in JUNK_EXTENSIONS):
        return False
    
    # Bilinen gereksiz domainler
    if any(domain in email for domain in JUNK_DOMAINS):
        return False
    
    # Sayı ile biten domainler genelde sahte (ör: user@site123456)
    local_part = email.split('@')[0]
    if len(local_part) > 30:
        return False
    
    # @ işaretinden sonra en az bir nokta olmalı
    domain_part = email.split('@')[1] if '@' in email else ''
    if '.' not in domain_part:
        return False
    
    return True


def extract_emails_from_html(html_text):
    """HTML metninden temiz e-postaları çıkarır."""
    raw_emails = set(re.findall(EMAIL_REGEX, html_text))
    return {e.lower().strip() for e in raw_emails if is_valid_email(e)}


def scrape_single_page(url, headers, timeout=8):
    """Tek bir sayfayı tarar ve e-postaları döndürür."""
    found = set()
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        if response.status_code != 200:
            return found
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Yöntem 1: Mailto linklerini ara
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            if href.startswith('mailto:'):
                email = href.replace('mailto:', '').split('?')[0].strip().lower()
                if is_valid_email(email):
                    found.add(email)
        
        # Yöntem 2: Sayfa metninde Regex ile ara
        text = soup.get_text(separator=' ')
        found.update(extract_emails_from_html(text))
        
        # Yöntem 3: HTML kaynak kodunda da ara (bazı siteler e-postayı gizler)
        found.update(extract_emails_from_html(response.text))
        
    except Exception:
        pass
    
    return found


def scrape_website_for_emails(url, timeout=8):
    """
    Verilen URL'nin ana sayfası + iletişim/hakkında sayfalarını tarayarak e-posta bulur.
    """
    print(f"[{url}] taranıyor...")
    all_emails = set()
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    # 1. Ana sayfayı tara
    all_emails.update(scrape_single_page(url, headers, timeout))
    
    # 2. Eğer ana sayfada e-posta bulunamadıysa, iletişim sayfalarını dene
    if not all_emails:
        for path in CONTACT_PATHS:
            contact_url = urljoin(url, path)
            new_emails = scrape_single_page(contact_url, headers, timeout)
            all_emails.update(new_emails)
            if all_emails:
                break  # İlk bulduğumuzda dur (gereksiz istek atma)
    
    return list(all_emails)


if __name__ == "__main__":
    test_url = "https://kurgunet.com/"
    emails = scrape_website_for_emails(test_url)
    print(f"Bulunan e-postalar: {emails}")

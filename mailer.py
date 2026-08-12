import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import random
import os
import requests
from rich.console import Console
from dotenv import load_dotenv

load_dotenv()
console = Console()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def generate_ai_email(company_name, company_website="", has_website=True, service_type="mobile_app"):
    """
    Google Gemini Pro kullanarak her firmaya özel, kişiselleştirilmiş e-posta içeriği üretir.
    service_type: 'mobile_app', 'website', 'both'
    """
    if not GEMINI_API_KEY:
        console.print("[yellow]   ⚠ Gemini API anahtarı bulunamadı, şablon mail kullanılıyor.[/yellow]")
        return get_fallback_body(company_name, has_website, service_type)

    # Hizmet türüne göre prompt oluştur
    if service_type == "website":
        service_desc = "website design and development services"
        offer_detail = """You noticed they don't have a professional website yet. 
Offer to build them a modern, mobile-friendly website that will help them attract more customers online. 
Mention that you handle everything from design to hosting."""
    elif service_type == "both":
        service_desc = "web and mobile app development services"
        offer_detail = """Offer both website development and mobile app development. 
If they don't have a website, offer to build one. If they already have one, offer to build a mobile app. 
Mention that you can be their complete digital partner."""
    else:  # mobile_app
        service_desc = "white-label mobile app development services"
        offer_detail = """Offer to be their behind-the-scenes technical partner for mobile app development.
Many agencies get requests for mobile apps but don't have in-house developers.
You build and maintain apps entirely under their brand."""

    prompt = f"""You are a professional freelance developer named Kadir Nergiz.
Write a short, personalized cold outreach email to {company_name} (website: {company_website}).

The goal: Offer {service_desc}.
{offer_detail}

Rules:
- Write in English
- Keep it under 150 words
- Be professional but warm and conversational, NOT robotic or salesy
- Start with a personalized opening referencing something about their company
- Emphasize you are a solo independent developer with competitive prices
- End with a soft call-to-action (quick 10-min chat)
- Sign off as "Kadir Nergiz, Independent Developer"
- Do NOT include a subject line, only the body
- Do NOT use placeholder brackets like [Name] or [Company]"""

    try:
        # Gemini kota aşımını önlemek için her çağrıdan önce 4 saniye bekle
        time.sleep(4)
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 400
            }
        }

        response = requests.post(url, json=payload, timeout=20)
        data = response.json()

        if response.status_code == 200:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            console.print("[green]   🤖 Gemini AI ile kişiselleştirilmiş mail üretildi![/green]")
            return text.strip()
        else:
            error_msg = data.get("error", {}).get("message", "Bilinmeyen hata")
            console.print(f"[yellow]   ⚠ Gemini hatası, şablon mail kullanılıyor.[/yellow]")
            return get_fallback_body(company_name, has_website, service_type)

    except Exception as e:
        console.print(f"[yellow]   ⚠ Gemini bağlantı hatası, şablon mail kullanılıyor.[/yellow]")
        return get_fallback_body(company_name, has_website, service_type)


def get_fallback_body(company_name, has_website=True, service_type="mobile_app"):
    """Gemini çalışmazsa kullanılacak yedek şablon."""
    
    if service_type == "website":
        return f"""Hi there,

I came across {company_name} and noticed you don't seem to have a dedicated website yet. In today's digital world, a professional website is often the first impression potential customers get of your business.

I'm Kadir Nergiz, an independent web developer. I specialize in building modern, mobile-friendly websites that help businesses like yours attract more customers and establish credibility online. I handle everything — design, development, and even hosting setup.

Since I work independently, I can offer premium quality at much more competitive prices than a full agency.

Would you be open to a quick 10-minute chat to discuss how a website could benefit {company_name}?

Best regards,
Kadir Nergiz
Independent Developer"""

    elif service_type == "both":
        if has_website:
            return f"""Hi there,

I've been looking at {company_name}'s online presence and I'm impressed by what you've built so far.

I'm Kadir Nergiz, an independent developer specializing in both web and mobile app development. I work as a behind-the-scenes technical partner for businesses and agencies — building custom websites, web apps, and mobile apps under your brand.

Whether you need to refresh your website, build a mobile app for your clients, or create a custom digital solution, I can handle it all. As a solo developer, I offer competitive pricing without the overhead of a large agency.

Would you be open to a quick chat this week?

Best regards,
Kadir Nergiz
Independent Developer"""
        else:
            return f"""Hi there,

I came across {company_name} and noticed you might benefit from a stronger digital presence. A professional website and mobile app can dramatically increase your customer reach.

I'm Kadir Nergiz, an independent developer. I build modern websites and mobile apps for businesses at competitive prices. I handle everything from design to deployment.

Would you be interested in a quick 10-minute chat to explore how I can help {company_name} grow digitally?

Best regards,
Kadir Nergiz
Independent Developer"""
    else:
        return f"""Hi there,

I've been following {company_name}'s work and I'm really impressed by your approach.

I'm an independent mobile app developer. I work as a "white-label" technical partner for agencies just like yours. Many digital marketing agencies get requests for mobile apps but don't have an in-house mobile developer.

That's where I step in. I can build and maintain mobile apps for your clients, entirely under your brand, without the overhead of hiring a full-time developer.

Would you be open to a quick 10-minute chat this week to see if we'd be a good fit?

Best regards,
Kadir Nergiz
Independent Mobile Developer"""


def get_subject(company_name, service_type="mobile_app"):
    """Hizmet türüne göre mail konusu belirler."""
    if service_type == "website":
        return f"Website Development for {company_name}"
    elif service_type == "both":
        return f"Digital Development Partnership - {company_name}"
    else:
        return f"Mobile App Partnership - {company_name}"


def send_email(to_email, company_name, company_website="", has_website=True, service_type="mobile_app"):
    subject = get_subject(company_name, service_type)
    body = generate_ai_email(company_name, company_website, has_website, service_type)
    
    msg = MIMEMultipart()
    msg['From'] = SMTP_USER
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        console.print(f"[red]   ❌ E-posta hatası ({to_email}): {e}[/red]")
        return False


def process_outreach(pending_emails, db_module, service_type="mobile_app"):
    """
    Bekleyen e-postalara rastgele aralıklarla AI ile kişiselleştirilmiş mail atar.
    """
    for outreach_id, company_name, email, website in pending_emails:
        has_website = bool(website and website.strip() != "")
        
        console.print(f"\n[cyan]➤ İletişim Kuruluyor:[/cyan] [bold]{company_name}[/bold] ({email})")
        console.print(f"[dim]   🤖 Gemini Pro ile kişiselleştirilmiş mail hazırlanıyor...[/dim]")
        
        success = send_email(email, company_name, website, has_website, service_type)
        
        if success:
            db_module.update_outreach_status(outreach_id, 'sent')
            console.print(f"[green]   ✅ E-posta başarıyla gönderildi![/green]")
        else:
            db_module.update_outreach_status(outreach_id, 'failed')
            
        sleep_time = random.uniform(3, 6)
        console.print(f"[dim]   ⏳ Anti-spam beklemesi: {sleep_time:.1f} saniye...[/dim]")
        time.sleep(sleep_time)

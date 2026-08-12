import database
import scraper
import mailer
import tor_searcher
import reporter
import time
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.table import Table

console = Console()

SERVICE_TYPES = {
    "1": ("mobile_app", "📱 Mobil Uygulama Geliştirme (White-Label)"),
    "2": ("website", "🌐 Web Sitesi Tasarım & Geliştirme"),
    "3": ("both", "📱🌐 Hem Mobil Hem Web Geliştirme"),
}

def interactive_menu():
    """Kullanıcıdan arama parametrelerini alır."""
    console.print(Panel.fit(
        "[bold green]B2B Lead Bot v5.0 - Tor + Gemini AI Sürümü[/bold green]\n"
        "[dim]Dünya çapında müşteri bulan ve AI ile kişiselleştirilmiş mail atan bot[/dim]",
        border_style="green"
    ))
    
    # Hizmet türü seçimi
    console.print("\n[bold cyan]Hangi hizmeti teklif etmek istiyorsunuz?[/bold cyan]")
    for key, (_, label) in SERVICE_TYPES.items():
        console.print(f"  [bold]{key}.[/bold] {label}")
    
    service_choice = Prompt.ask("\n[cyan]Seçiminiz[/cyan]", choices=["1", "2", "3"], default="3")
    service_type, service_label = SERVICE_TYPES[service_choice]
    
    # Arama parametreleri
    keyword = Prompt.ask("\n[cyan]Hangi sektörü arıyorsunuz?[/cyan] (Örn: digital marketing agency, restaurant, startup)")
    country = Prompt.ask("[cyan]Hangi ülkede arıyorsunuz?[/cyan] (Örn: Germany, Turkey, USA, UK)")
    city = Prompt.ask("[cyan]Hangi şehirde arıyorsunuz?[/cyan] (Örn: Berlin, Istanbul, London)")
    max_results = IntPrompt.ask("[cyan]Kaç adet firma bulunsun?[/cyan] (Örn: 50)", default=20)
    
    query = f"{keyword} in {city}, {country}"
    
    # Özet tablosu göster
    table = Table(title="Arama Özeti", border_style="cyan")
    table.add_column("Parametre", style="bold")
    table.add_column("Değer", style="green")
    table.add_row("Hizmet", service_label)
    table.add_row("Sektör", keyword)
    table.add_row("Lokasyon", f"{city}, {country}")
    table.add_row("Hedef Firma Sayısı", str(max_results))
    console.print(table)
    
    return query, max_results, service_type, f"{city}, {country}"

def run_bot():
    query, max_companies, service_type, location = interactive_menu()
    
    console.rule(f"[bold cyan]Arama Başlatılıyor: [{query}][/bold cyan]")
    database.init_db()
    
    # ----------------------------------------------------------------
    # FAZ 1: TOR İLE ŞİRKETLERİ BULMA
    # ----------------------------------------------------------------
    console.print(Panel("[bold yellow]FAZ 1: Şirketleri Arama (Tor Ağı)[/bold yellow]"))
    
    companies = tor_searcher.search_companies_tor(query, max_results=max_companies)

    if not companies:
        console.print("[red]Tor ağı şirket bulamadı veya bağlantı sağlanamadı.[/red]")
        return
    
    email_count = 0
    for comp in companies:
        name = comp['name']
        website = comp['website']
        
        # Şirketi Veritabanına Ekle
        company_id = database.add_company(name, website, service_type, location, "Tor Network")
        
        console.print(f"[green]✔ Firma Eklendi:[/green] {name} ({website})")
        
        # Web sitesi olanların e-postalarını tara
        emails = scraper.scrape_website_for_emails(website)
        if emails:
            for email in emails:
                database.add_email(company_id, email, is_generic=False)
                email_count += 1
                console.print(f"   [dim]↳ Bulunan E-posta:[/dim] {email}")
        else:
            console.print("   [red]↳ Sitede e-posta bulunamadı.[/red]")

        time.sleep(0.5)
    
    console.print(f"\n[bold cyan]📊 Toplam {len(companies)} firma tarandı, {email_count} e-posta bulundu.[/bold cyan]")
        
    # ----------------------------------------------------------------
    # FAZ 2: E-POSTA GÖNDERİMİ (OUTREACH)
    # ----------------------------------------------------------------
    console.print(Panel("[bold yellow]FAZ 2: Akıllı E-posta Gönderimi (Gemini AI)[/bold yellow]"))
    pending_emails = database.get_pending_emails()
    
    if not pending_emails:
        console.print("[bold red]Gönderilecek yeni e-posta bulunmuyor (tüm mailler daha önce gönderilmiş).[/bold red]")
    else:
        console.print(f"[bold cyan]Toplam {len(pending_emails)} adet YENİ bekleyen gönderim var.[/bold cyan]")
        mailer.process_outreach(pending_emails, database, service_type)
        
    # ----------------------------------------------------------------
    # FAZ 3: RAPORLAMA (MASAÜSTÜNE KAYDET)
    # ----------------------------------------------------------------
    console.print(Panel("[bold yellow]FAZ 3: Raporlama (Masaüstüne Kayıt)[/bold yellow]"))
    success, result = reporter.generate_report()
    if success:
        console.print(f"[bold green]✔ Rapor masaüstüne kaydedildi:[/bold green] ~/Desktop/b2b_rapor.csv ({result} kayıt)")
    else:
        console.print(f"[bold red]❌ Rapor hatası:[/bold red] {result}")

    console.rule("[bold cyan]B2B Bot İşlemini Tamamladı[/bold cyan]")
    
    # Tekrar çalıştırma seçeneği
    again = Prompt.ask("\n[cyan]Başka bir arama yapmak ister misiniz?[/cyan]", choices=["evet", "hayır"], default="hayır")
    if again == "evet":
        run_bot()

if __name__ == "__main__":
    run_bot()

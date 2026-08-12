import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

def search_companies_via_places(query, max_results=10):
    """
    Google Places API (New) kullanarak, tamamen bloklanmayan profesyonel arama yapar.
    Yeni nesil API kullanılarak tüm bilgiler (web sitesi dahil) tek istekte çekilir.
    """
    if not API_KEY or API_KEY == "buraya_yapisitirin":
        raise ValueError("Google Places API Anahtarı bulunamadı! Lütfen .env dosyasını güncelleyin.")

    print(f"[{query}] için Google Places API (New) üzerinde aranıyor...")
    
    # Yeni nesil Places API endpoint'i
    url = "https://places.googleapis.com/v1/places:searchText"
    
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        # Hangi alanları (isim, websitesi, telefon) istediğimizi FieldMask ile belirtiyoruz
        "X-Goog-FieldMask": "places.displayName.text,places.websiteUri,places.nationalPhoneNumber"
    }
    
    data = {
        "textQuery": query,
        "pageSize": max_results if max_results <= 20 else 20
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        response_data = response.json()
        
        results = []
        
        if response.status_code != 200:
            print(f"API Hatası: {response_data.get('error', {}).get('message', 'Bilinmeyen hata')}")
            return results

        # Gelen veriyi işle
        places = response_data.get("places", [])
        
        for place in places:
            name = place.get("displayName", {}).get("text", "Bilinmeyen Şirket")
            website = place.get("websiteUri", "")
            phone = place.get("nationalPhoneNumber", "")
            
            results.append({
                "name": name,
                "website": website,
                "phone": phone,
                "source": "Google Places API (New)"
            })
            
        print(f"Places API ile {len(results)} işletme bulundu.")
        return results

    except Exception as e:
        print(f"Places API sorgusunda hata: {e}")
        return []

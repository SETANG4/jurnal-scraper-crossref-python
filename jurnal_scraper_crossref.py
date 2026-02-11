import requests
import pandas as pd
from datetime import datetime
import time

class CrossRefScraper:
    def __init__(self):
        self.base_url = "https://api.crossref.org/works"
        print("=" * 60)
        print("JURNAL SCRAPER - CROSSREF API")
        print("=" * 60)
        print()
        print("✅ KEUNGGULAN:")
        print("   • Tidak ada rate limiting")
        print("   • Bisa ambil ribuan jurnal")
        print("   • Legal dan official")
        print("   • Lebih cepat dan stabil")
        print("=" * 60)
        print()
        
    def get_user_input(self):
        """Meminta input dari user"""
        keyword = input("Masukkan judul atau konteks yang akan dicari: ").strip()
        
        year_start = int(input("Masukkan tahun mulai (contoh: 2021): ").strip())
        year_end = int(input("Masukkan tahun akhir (contoh: 2026): ").strip())
        max_results = int(input("Masukkan jumlah maksimal hasil (contoh: 100): ").strip())
        
        print()
        print("=" * 60)
        print("RINGKASAN PENCARIAN")
        print("=" * 60)
        print(f"📚 Keyword      : {keyword}")
        print(f"📅 Range Tahun  : {year_start} - {year_end}")
        print(f"🔢 Max Hasil    : {max_results}")
        print("=" * 60)
        print()
        
        confirm = input("Lanjutkan pencarian? (y/n): ").strip().lower()
        if confirm != 'y':
            return None
        
        return {
            'keyword': keyword,
            'year_start': year_start,
            'year_end': year_end,
            'max_results': max_results
        }
    
    def search_journals(self, keyword, year_start, year_end, max_results):
        """Scraping menggunakan CrossRef API"""
        results = []
        offset = 0
        rows_per_request = 100
        
        print(f"\n🔍 Mencari di CrossRef API: '{keyword}'")
        print(f"⏳ Mohon tunggu...\n")
        
        while len(results) < max_results:
            params = {
                'query': keyword,
                'filter': f'from-pub-date:{year_start},until-pub-date:{year_end}',
                'rows': min(rows_per_request, max_results - len(results)),
                'offset': offset,
                'mailto': 'researcher@example.com'
            }
            
            try:
                response = requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                items = data['message']['items']
                
                if not items:
                    print("⚠️  Tidak ada hasil lebih lanjut")
                    break
                
                for item in items:
                    if len(results) >= max_results:
                        break
                    
                    # Extract data
                    title = item.get('title', ['No Title'])[0] if item.get('title') else 'No Title'
                    
                    # Authors
                    authors = []
                    for author in item.get('author', [])[:3]:
                        given = author.get('given', '')
                        family = author.get('family', '')
                        authors.append(f"{given} {family}".strip())
                    if len(item.get('author', [])) > 3:
                        authors.append('et al.')
                    authors_str = ', '.join(authors) if authors else 'No Authors'
                    
                    # Year
                    year = self._get_year(item)
                    
                    # Other fields
                    doi = item.get('DOI', 'No DOI')
                    publisher = item.get('publisher', 'Unknown')
                    journal = item.get('container-title', ['Unknown'])[0] if item.get('container-title') else 'Unknown'
                    url = item.get('URL', f'https://doi.org/{doi}')
                    citations = item.get('is-referenced-by-count', 0)
                    
                    results.append({
                        'Title': title,
                        'Authors': authors_str,
                        'Year': year,
                        'Journal': journal,
                        'Publisher': publisher,
                        'DOI': doi,
                        'Citations': citations,
                        'URL': url
                    })
                    
                    print(f"✅ Found: {len(results)}/{max_results}")
                
                offset += rows_per_request
                time.sleep(0.5)
                
                if len(items) < rows_per_request:
                    break
                    
            except requests.exceptions.RequestException as e:
                print(f"\n❌ Error koneksi: {e}")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                break
        
        print(f"\n✨ Total: {len(results)} jurnal berhasil diambil")
        return results
    
    def _get_year(self, item):
        """Extract tahun publikasi"""
        try:
            if 'published-print' in item and 'date-parts' in item['published-print']:
                return item['published-print']['date-parts'][0][0]
            elif 'published-online' in item and 'date-parts' in item['published-online']:
                return item['published-online']['date-parts'][0][0]
            elif 'issued' in item and 'date-parts' in item['issued']:
                return item['issued']['date-parts'][0][0]
        except:
            pass
        return "Unknown"
    
    def save_results(self, results, keyword):
        """Simpan hasil"""
        if not results:
            print("\n⚠️  Tidak ada hasil untuk disimpan.")
            return
        
        safe_keyword = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in keyword)
        safe_keyword = safe_keyword.replace(' ', '_')[:30]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        csv_filename = f"crossref_{safe_keyword}_{timestamp}.csv"
        excel_filename = f"crossref_{safe_keyword}_{timestamp}.xlsx"
        
        df = pd.DataFrame(results)
        
        # Save
        df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
        print(f"\n💾 Data disimpan ke: {csv_filename}")
        
        try:
            df.to_excel(excel_filename, index=False)
            print(f"💾 Data disimpan ke: {excel_filename}")
        except:
            print(f"⚠️  Excel tidak tersimpan (install: pip install openpyxl)")
        
        # Stats
        print("\n" + "=" * 60)
        print("STATISTIK")
        print("=" * 60)
        print(f"📊 Total        : {len(results)}")
        print(f"📅 Range Tahun  : {df['Year'].min()} - {df['Year'].max()}")
        print(f"📚 Jurnal Unik  : {df['Journal'].nunique()}")
        print(f"📈 Total Sitasi : {df['Citations'].sum()}")

def main():
    scraper = CrossRefScraper()
    user_input = scraper.get_user_input()
    
    if user_input:
        results = scraper.search_journals(**user_input)
        scraper.save_results(results, user_input['keyword'])
        print("\n✅ Selesai!")

if __name__ == "__main__":
    main()
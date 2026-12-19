from bs4 import BeautifulSoup
import requests
import csv
from urllib.parse import urljoin
import argparse

URL = 'https://quotes.toscrape.com/'

def fetch_url(base_url: str, timeout=5):
    # IN: url, timeout
    # OUT: response.text or None

    if not base_url.startswith(('http://', 'https://')): # used tuple here to specify both prefixes
        base_url = 'https://' + base_url

    session = requests.sessions.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    try:
        response = session.get(url=base_url, timeout=timeout)
        response.raise_for_status()
        return response.text
    except (requests.exceptions.ConnectionError, requests.exceptions.ConnectTimeout, requests.exceptions.HTTPError):
        return None
    except requests.exceptions.RequestException:
        return None

def scrape_result(html_text: str, base_url: str):
    # IN: raw HTML string, base URL for urljoin
    # OUT: List of quote dictionaries from ONE page

    if html_text is None:
        return []

    result = []

    soup = BeautifulSoup(html_text, 'html.parser')

    all_divs = soup.find_all("div", class_='quote')
    for div in all_divs:
        quote = div.find('span', class_='text')
        author = div.find('small', class_='author')
        link = div.find('a',href=True)

        if not quote or not author or not link:
            continue
        result.append({
            'quote': quote.get_text(strip=True),
            'author': author.get_text(strip=True),
            'author_link': urljoin(base_url, link.get('href'))
        })

    return result


def display_single_page(result: list):
    # IN: list of dictionaries
    # OUT: print main screen or error screen (if result is None)

    print("=== News Headlines Scraper ===")
    print("\u2500" * 38)
    print(f"🕸️  Target  : {URL} ")
    print("\u2500" * 38)

    if not result:
        print("❌ Error: Could not fetch that URL, Check your Internet Connection")
        print("Exiting...")
        return

    for item in result:
        print() # to give a newline
        print(f"📢 Quotes : {item.get('quote') if len(item.get('quote')) < 60 else item.get('quote')[:60] + '...'}")
        print(f"✍️  Author   : {item.get('author')}")
        print(f"🔗 link     : {item.get('author_link')}")
        print('---'*14)

        
def _fetched_single_page(base_url: str, timeout: int, page: int):
    # IN: base_url, timeout, page
    # OUT: response.text of fetch_url function
    page_url = urljoin(base_url.rstrip("/") + "/", f"page/{page}/") 
    return fetch_url(base_url=page_url, timeout=timeout)

def multiple_pages(base_url: str, max_page=10, timeout=5):
    # IN: base url, max page count, timeout
    # OUT: combined list of dictionries

    all_result = []

    for page in range(1, max_page + 1):

        html_text = _fetched_single_page(
            base_url=base_url,
            timeout=timeout,
            page=page
        )

        if not html_text:
            raise RuntimeError(
                f"Could not fetch page {page}. "
                "Check you connection on target website."
            )

        page_result = scrape_result(
            html_text=html_text,
            base_url=base_url
        )

        if not page_result:
            break

        all_result.append(page_result)
    return all_result
        


def write_csv(results: list):
    # IN: list of dictionaries
    # OUT: write file - quotes_report.csv
    if not results:
        return

    with open('quotes_report.csv', 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=['Quote', 'Author', 'Author_link'])
        writer.writeheader()

        for parent_list in results: # matrix logic applied here
            for child_list in parent_list:
                writer.writerow({
                    'Quote': child_list.get('quote'),
                    'Author': child_list.get('author'),
                    'Author_link': child_list.get('author_link')
                })

def display_summary(results: list):
    # IN: list of dictionaries
    # OUT: print summary dashboard
    
    print("=== Summary Of Headlines Scraper ===")
    print("\u2500" * 38)
    print(f"🕸️  Target  : {URL} ")
    print("\u2500" * 38)
    print(f"Total Quotes: {sum(1 for page in results for item in page if 'quote' in item)}")
    print(f"Total Pages fetched: {len(results)}")
    print(f"Total URLs fetched: {sum(1 for page in results for item in page if 'author_link' in item)}")
    print("[quotes_report.csv file saved ✅]")
    print("\u2500" * 38)


def main():
    parser = argparse.ArgumentParser(description='Scrape quotes/headlines and export to CSV.')
    parser.add_argument(
        '--url',
        default=URL,
        help=f"Target base URL (default: {URL})",
    )
    parser.add_argument(
        '--fetch-all',
        action="store_true",
        help="Fetch multiple pages and save quotes_report.csv",
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        default=10,
        help="Safety cap on pages when using --fetch-all (default: 10)",
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=5,
        help="Request timeout in seconds (default: 5)",
    )
    args = parser.parse_args()

    max_pages = min(max(args.max_pages, 1), 50)

    if args.url != URL:
        print(f"⚠️ At that time, this project only supported that specific URL: {URL}")
        return
    
    if args.fetch_all:
        try:
            results = multiple_pages(
                base_url=args.url,
                max_page=max_pages,
                timeout=args.timeout,
            )
        except RuntimeError as err:
            print(f"❌ Error: {err}")
            return
        if not results:
            display_single_page(None)
            return
        
        write_csv(results)
        display_summary(results)
    else:
        html = fetch_url(base_url=args.url, timeout=args.timeout)
        page_result = scrape_result(html_text=html, base_url=args.url)
        display_single_page(result=page_result)

if __name__ == '__main__':
    main()
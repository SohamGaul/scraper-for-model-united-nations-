import os
import sys
import requests
from serpapi import GoogleSearch
from bs4 import BeautifulSoup
import re

# List of allowed domains
ALLOWED_DOMAINS = [
    'un.org',
    'who.int',
    'bbc.com',
    'reuters.com',
    'sabcnews.com',
    'kbc.co.ke',
    'gbcghana.com',
    

    # Add more official state media domains as needed
]

SERPAPI_API_KEY = os.getenv('SERPAPI_API_KEY')

if not SERPAPI_API_KEY:
    print('Please set your SERPAPI_API_KEY environment variable.')
    sys.exit(1)

def build_site_query(query):
    site_filters = ' OR '.join([f"site:{domain}" for domain in ALLOWED_DOMAINS])
    return f"{query} {site_filters}"

def search_google(query):
    params = {
        "engine": "google",
        "q": build_site_query(query),
        "api_key": SERPAPI_API_KEY,
        "num": 5  # Number of results to fetch
    }
    search = GoogleSearch(params)
    results = search.get_dict()
    return [r['link'] for r in results.get('organic_results', []) if any(domain in r['link'] for domain in ALLOWED_DOMAINS)]

def extract_sentences_with_keywords(text, keywords):
    sentences = re.split(r'(?<=[.!?]) +', text)
    keyword_sentences = []
    for sentence in sentences:
        for kw in keywords:
            if re.search(rf'\\b{re.escape(kw)}\\b', sentence, re.IGNORECASE):
                keyword_sentences.append(sentence.strip())
                break
    return keyword_sentences

def extract_factual_sentences(text, keywords):
    sentences = re.split(r'(?<=[.!?]) +', text)
    factual_sentences = []
    for sentence in sentences:
        # Skip if already in keyword_sentences
        if any(re.search(rf'\\b{re.escape(kw)}\\b', sentence, re.IGNORECASE) for kw in keywords):
            continue
        # Heuristic: contains a number, date, or percentage
        if re.search(r'\\d{4}|\\d+%|\\d+\\.?\\d*|January|February|March|April|May|June|July|August|September|October|November|December', sentence):
            factual_sentences.append(sentence.strip())
    return factual_sentences

def scrape_and_extract(url, keywords):
    try:
        resp = requests.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        paragraphs = soup.find_all(['p', 'li'])
        text = ' '.join([p.get_text(separator=' ', strip=True) for p in paragraphs])
        keyword_quotes = extract_sentences_with_keywords(text, keywords)
        factual_quotes = extract_factual_sentences(text, keywords)
        return keyword_quotes, factual_quotes
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return [], []

def main():
    if len(sys.argv) < 3:
        print('Usage: python scraper.py "your query here" keyword1 keyword2 ...')
        sys.exit(1)
    query = sys.argv[1]
    keywords = sys.argv[2:]
    print(f"Searching for: {query}\nWith keywords: {keywords}\n")
    urls = search_google(query)
    for url in urls:
        print(f"\nSource: {url}")
        keyword_quotes, factual_quotes = scrape_and_extract(url, keywords)
        if keyword_quotes:
            print("\nQuotes with keywords:")
            for quote in keyword_quotes:
                print(f"- {quote}")
        else:
            print("\nNo relevant keyword quotes found.")
        if factual_quotes:
            print("\nAdditional factual quotes:")
            for quote in factual_quotes:
                print(f"- {quote}")
        else:
            print("\nNo additional factual quotes found.")

if __name__ == "__main__":
    main() 
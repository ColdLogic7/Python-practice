# 📰 News Headline Scraper

A Python web scraping tool that extracts quotes, authors, and author links from a website using BeautifulSoup. It can scrape multiple pages and export the collected data to a CSV file.

## ✨ Features
- Scrape quotes and author details from a webpage.
- Fetch multiple pages with a page limit.
- Display results in the terminal.
- Export collected data to `quotes_report.csv`.
- Configure URL, timeout, and page limit using CLI arguments.

## 🛠 Skills Practiced
- Web scraping with `BeautifulSoup`
- HTTP requests using `requests`
- Pagination and URL handling
- CSV file handling
- CLI arguments with `argparse`

## 🚀 How To Run

Install dependencies:

```bash
pip install requests beautifulsoup4
```

Run for a single page:

```bash
python news_headline_scraper.py
```

Scrape multiple pages:

```bash
python news_headline_scraper.py --fetch-all --max-pages 10
```

## 📂 Project Structure

```text
news-headline-scraper/
├── news_headline_scraper.py
├── quotes_report.csv
└── README.md
```

## 📈 Roadmap Progress

**15 / 26 Projects Completed** — 58%

## 👨‍💻 Author

**ColdLogic7 (Nakul Malviy)**
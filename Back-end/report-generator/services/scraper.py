import httpx
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
from typing import List, Dict
import sys
import os

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.logging import setup_logging

logger = setup_logging()

class Scraper:
    def __init__(self):
        self.sources = [
            "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
            "https://www.cert-in.org.in/feed",
            "https://blog.talosintelligence.com/rss.xml",
            "https://otx.alienvault.com/api/v1/pulses/recent",
            "https://therecord.media/rss.xml",
            "https://www.bleepingcomputer.com/feed/",
            "https://www.securityweek.com/rss.xml",
            "https://hackerone.com/hacktivity.atom",
            "https://www.virustotal.com/api/v3/intelligence/hunting_notifications",
            "https://mb-api.abuse.ch/api/v1/"
        ]
        self.client = httpx.AsyncClient(timeout=30.0)

    async def fetch_data(self) -> List[Dict]:
        all_data = []
        cutoff = datetime.utcnow() - timedelta(hours=24)

        for url in self.sources:
            try:
                logger.info(f"Fetching from {url}")
                response = await self.client.get(url)
                response.raise_for_status()

                if url.endswith('.json'):
                    data = response.json()
                    items = self._parse_json(data, url)
                elif url.endswith('.xml') or url.endswith('.rss') or url.endswith('.atom'):
                    feed = feedparser.parse(response.text)
                    items = self._parse_rss(feed)
                else:
                    # Try to parse as JSON or HTML
                    try:
                        data = response.json()
                        items = self._parse_json(data, url)
                    except:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        items = self._parse_html(soup, url)

                # Filter for last 24 hours and high impact
                filtered = [item for item in items if self._is_recent_and_high_impact(item, cutoff)]
                all_data.extend(filtered)

            except Exception as e:
                logger.error(f"Error fetching from {url}: {e}")
                continue

        await self.client.aclose()
        return all_data

    def _parse_json(self, data: Dict, url: str) -> List[Dict]:
        items = []
        if 'vulnerabilities' in data:  # CISA KEV
            for vuln in data['vulnerabilities']:
                items.append({
                    'title': vuln.get('cveID', ''),
                    'description': vuln.get('shortDescription', ''),
                    'date': vuln.get('dateAdded', ''),
                    'source': url,
                    'severity': 'high' if vuln.get('knownRansomwareCampaignUse') == 'Known' else 'medium'
                })
        elif 'pulses' in data:  # OTX
            for pulse in data['pulses']:
                items.append({
                    'title': pulse.get('name', ''),
                    'description': pulse.get('description', ''),
                    'date': pulse.get('created', ''),
                    'source': url,
                    'severity': 'high'  # Assume high for OTX
                })
        # Add more parsing for other APIs
        return items

    def _parse_rss(self, feed) -> List[Dict]:
        items = []
        for entry in feed.entries:
            items.append({
                'title': entry.get('title', ''),
                'description': entry.get('description', ''),
                'date': entry.get('published', ''),
                'source': feed.feed.get('link', ''),
                'severity': 'medium'  # Default
            })
        return items

    def _parse_html(self, soup, url: str) -> List[Dict]:
        # Basic HTML parsing, assume articles
        articles = soup.find_all('article') or soup.find_all('div', class_='post')
        items = []
        for article in articles[:10]:  # Limit to 10
            title = article.find('h2') or article.find('h3')
            desc = article.find('p')
            items.append({
                'title': title.text.strip() if title else '',
                'description': desc.text.strip() if desc else '',
                'date': datetime.utcnow().isoformat(),  # Assume recent
                'source': url,
                'severity': 'medium'
            })
        return items

    def _is_recent_and_high_impact(self, item: Dict, cutoff: datetime) -> bool:
        try:
            item_date = datetime.fromisoformat(item['date'].replace('Z', '+00:00'))
            if item_date < cutoff:
                return False
        except:
            return False  # If no date, skip

        # Ignore low-impact
        low_keywords = ['consumer', 'low', 'minor', 'patch', 'update']
        title_desc = (item.get('title', '') + item.get('description', '')).lower()
        if any(kw in title_desc for kw in low_keywords):
            return False

        return item.get('severity', 'medium') in ['high', 'critical']
import scrapy
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
from crawler.items import LegalDocumentItem
import os
from datetime import datetime
from urllib.parse import urlparse

class BroadLegalSpider(CrawlSpider):
    name = "broad_legal_spider"
    
    # Load seed URLs
    seed_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "seed_urls.txt")
    start_urls = []
    allowed_domains = []
    if os.path.exists(seed_file):
        with open(seed_file, "r") as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]
            start_urls.extend(urls)
            for url in urls:
                domain = urlparse(url).netloc
                if domain.startswith("www."):
                    domain = domain[4:]
                if domain not in allowed_domains:
                    allowed_domains.append(domain)
    
    # Define rules for the crawler to follow links
    # We follow any links within the allowed domains, and call parse_item on each page
    rules = (
        Rule(LinkExtractor(allow=()), callback="parse_item", follow=True),
    )

    def parse_item(self, response):
        # We only want HTML pages
        if not hasattr(response, 'text'):
            return

        item = LegalDocumentItem()
        item['url'] = response.url
        
        # Try to extract the title
        title = response.css('title::text').get()
        item['title'] = title.strip() if title else ""
        
        # Extract main text
        # We remove script and style tags, then extract text
        text_elements = response.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]').getall()
        text = ' '.join([t.strip() for t in text_elements if t.strip()])
        item['text'] = text
        
        item['domain'] = urlparse(response.url).netloc
        item['timestamp'] = datetime.utcnow().isoformat()
        
        yield item

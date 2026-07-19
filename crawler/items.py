import scrapy

class LegalDocumentItem(scrapy.Item):
    url = scrapy.Field()
    title = scrapy.Field()
    text = scrapy.Field()
    domain = scrapy.Field()
    timestamp = scrapy.Field()

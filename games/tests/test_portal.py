import unittest
from html.parser import HTMLParser
from pathlib import Path

class PortalParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.landmarks = 0
        self.skip_target = False
    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            self.ids.append(attr["id"])
        if tag == "a" and "href" in attr:
            self.links.append(attr["href"])
        if tag == "main":
            self.landmarks += 1
        if attr.get("id") == "main-content":
            self.skip_target = attr.get("tabindex") == "-1"

class PortalTests(unittest.TestCase):
    def test_keyboard_navigation_and_local_links(self):
        parser = PortalParser()
        parser.feed((Path(__file__).resolve().parents[2]/"web/index.html").read_text())
        self.assertEqual(parser.landmarks,1)
        self.assertEqual(len(parser.ids),len(set(parser.ids)))
        self.assertTrue(parser.skip_target)
        self.assertIn("#main-content",parser.links)
        for href in parser.links:
            if href.startswith("#") and len(href)>1:
                self.assertIn(href[1:],parser.ids)

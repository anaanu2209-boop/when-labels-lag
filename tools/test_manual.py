"""Documentation contract. No external programs, server or network access required."""
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Manual(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.sources = set()
        self.digest = None

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            self.ids.add(props["id"])
        if "href" in props:
            self.links.add(props["href"])
        if "src" in props:
            self.sources.add(props["src"])
        if props.get("name") == "readme-sha256":
            self.digest = props["content"]


class ReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT/"README.md").read_bytes().replace(b"\r\n",b"\n")
        cls.page = Manual()
        cls.page.feed((ROOT/"START-HERE.html").read_text(encoding="utf-8"))
        cls.spec = json.loads((ROOT/"tools/tour.json").read_text(encoding="utf-8"))

    def test_manual_matches_readme_and_local_files(self):
        self.assertEqual(self.page.digest, sha256(self.readme).hexdigest(),
                         "Update the HTML reader with python3 tools/build_manual.py")
        self.assertEqual(self.page.sources, {"docs/experiment.png"})
        for url in self.page.links | self.page.sources:
            target = urlsplit(url)
            if target.scheme:
                continue
            if target.path:
                self.assertTrue((ROOT/target.path).is_file(), url)
            elif target.fragment:
                self.assertIn(target.fragment, self.page.ids, url)

    def test_complete_manual_tour(self):
        spec = self.spec
        base = f"http://127.0.0.1:{spec['port']}"
        root = base + "/" + spec["slug"]
        for url in [base+"/map",base+"/health",base+"/api/"+spec["slug"]]:
            self.assertIn(url, self.page.links)
        for part in ("idea","poc","references","thesis","knowledge","future"):
            self.assertIn(root+"/"+part, self.page.links)
        for case in spec["cases"]:
            args = urlencode(case["controls"])
            link = root+"/poc"+("?" + args if args else "")
            self.assertIn(link, self.page.links)
            self.assertIn(link.encode(), self.readme)
        for phrase in (b"docker compose up --build -d --wait", b"docker compose down",
                       b"tools/setup.py", b"wsgiref.simple_server", b"PowerShell"):
            self.assertIn(phrase, self.readme)

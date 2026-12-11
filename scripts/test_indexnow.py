import unittest
from indexnow import select, urls, ROOT

class SelectionTests(unittest.TestCase):
    def test_selection(self):
        a,b,c = ROOT+"/",ROOT+"/en/",ROOT+"/de/"
        self.assertEqual(select({a,b},{a,b},["en/index.html"]),{b})
        self.assertEqual(select({a,b},{a,c},["sitemap.xml"]),{b,c})
        self.assertEqual(select({a,b},{a,b},["styles.css"]),{a,b})
        self.assertEqual(select({a,b},{a,b},["scripts/indexnow.py"]),set())

if __name__ == "__main__":
    unittest.main()

import unittest
from mcp_config import parse, inspect, merge


class ProfileTests(unittest.TestCase):
    def test_merge(self):
        a=parse('{"servers":{"one":{"command":"demo"}}}')
        b=parse('{"servers":{"two":{"url":"https://example.org"}}}')
        result=inspect(*merge([a,b]))
        self.assertEqual(len(result["servers"]),2)
        self.assertFalse(result["findings"])
        self.assertRaises(ValueError,merge,[a,a])

    def test_duplicates(self):
        self.assertRaises(ValueError,parse,'{"servers":{},"servers":{}}')

    def test_redaction(self):
        obj=parse('{"mcpServers":{"private":{"command":"example","env":{"API_KEY":"fake-secret"}}}}')
        result=inspect(*obj)
        self.assertTrue(result["findings"])
        self.assertNotIn("fake-secret",str(result))

    def test_http(self):
        self.assertTrue(inspect(*parse('{"servers":{"x":{"url":"http://example.org"}}}'))["findings"])

    def test_format(self):
        self.assertRaises(ValueError,merge,[parse('{"servers":{}}'),parse('{"mcpServers":{}}')])

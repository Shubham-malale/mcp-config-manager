import unittest
from mcp_config import parse, inspect, merge


class ProfileTests(unittest.TestCase):
    def test_reference_and_bearer(self):
        ref = "$" + "{input:token}"
        cfg = {"servers":{"x":{"url":"https://example.org","headers":{"Authorization":"Bearer "+ref}}}}
        self.assertTrue(inspect(cfg,"servers")["findings"])
        cfg["inputs"] = [{"id":"token"}]
        self.assertFalse(inspect(cfg,"servers")["findings"])
        cfg["servers"]["x"]["headers"]["Authorization"] = "bearer " + ref
        self.assertFalse(inspect(cfg,"servers")["findings"])
        cfg["inputs"].append({"id":"token"})
        self.assertTrue(inspect(cfg,"servers")["findings"])

    def test_direct_secret_field_redacted(self):
        cfg = {"servers":{"x":{"url":"https://example.org","apiKey":"fake-direct-secret"}}}
        result = inspect(cfg,"servers")
        self.assertTrue(result["findings"])
        self.assertNotIn("fake-direct-secret",str(result))

    def test_argument_redaction(self):
        for args in [["--api-key=private-marker"], ["--token","private-marker"]]:
            cfg = {"servers":{"x":{"command":"tool","args":args}}}
            result = inspect(cfg,"servers")
            self.assertTrue(result["findings"])
            self.assertNotIn("private-marker",str(result))

    def test_nonfinite_number(self):
        self.assertRaises(ValueError,parse,'{"servers":{},"value":1e9999}')

    def test_mixed_transport(self):
        result = inspect(*parse('{"servers":{"x":{"url":"https://example.org","args":[]}}}'))
        self.assertTrue(result["findings"])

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

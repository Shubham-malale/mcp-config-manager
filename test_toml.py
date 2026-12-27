from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import io
import sys
import unittest
import mcp_config as m


class CodexProfile(unittest.TestCase):
    def test_cannot_write(self):
        with TemporaryDirectory() as d, redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            m.main(["codex-example.toml", "--write-new", str(Path(d)/"out")])

    @unittest.skipUnless(sys.version_info >= (3, 11), "requires tomllib")
    def test_redacted_findings(self):
        with TemporaryDirectory() as d:
            p = Path(d)/"test.toml"
            for text, expected in [
                ("[mcp_servers.demo]\nurl='https://example.org/mcp'\nhttp_headers.X='PRIVATE'", 1),
                ("[mcp_servers.demo]\ncommand='PRIVATE'", 0),
                ("[mcp_servers.demo]\ncommand='PRIVATE'\ncommand='b'", 2),
            ]:
                p.write_text(text, encoding="utf8")
                stream = io.StringIO()
                with redirect_stdout(stream), redirect_stderr(stream):
                    try:
                        actual = m.main([str(p)])
                    except SystemExit as e:
                        actual = e.code
                self.assertEqual(actual, expected)
                self.assertNotIn("PRIVATE", stream.getvalue())

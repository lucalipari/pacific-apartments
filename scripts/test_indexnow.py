import unittest
from indexnow import select, urls, ROOT

import contextlib
import io
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, call
import indexnow as app


class SelectionTests(unittest.TestCase):
    def test_selection(self):
        a, b, c = ROOT + "/", ROOT + "/en/", ROOT + "/de/"
        self.assertEqual(select({a, b}, {a, b}, ["en/index.html"]), {b})
        self.assertEqual(select({a, b}, {a, c}, ["sitemap.xml"]), {b, c})
        self.assertEqual(select({a, b}, {a, b}, ["styles.css"]), {a, b})
        self.assertEqual(select({a, b}, {a, b}, ["scripts/indexnow.py"]), set())


class OfflineTests(unittest.TestCase):
    def setUp(self):
        for target in ("socket.socket.connect", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("Network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)
        self.sleep = patch("indexnow.time.sleep").start()
        self.addCleanup(patch.stopall)
        self.pages = urls(Path("sitemap.xml").read_bytes())
        self.token = "fake-private-value"
        patch.dict(
            os.environ, NETLIFY_AUTH_TOKEN=self.token, NETLIFY_SITE_ID="test"
        ).start()
        self.output = io.StringIO()
        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def tearDown(self):
        self.assertNotIn(self.token, self.output.getvalue())

    def test_six_languages(self):
        self.assertEqual(
            self.pages,
            {ROOT + path for path in ("/", "/en/", "/de/", "/nl/", "/fr/", "/es/")},
        )
        for url in self.pages:
            self.assertTrue(Path(app.page(url)).is_file())
            self.assertEqual(select(self.pages, self.pages, [app.page(url)]), {url})

    def test_invalid_sitemap(self):
        xml = Path("sitemap.xml").read_text()
        for data in (
            "<urlset/>",
            xml.replace(ROOT, "http://other.example"),
            xml.replace("/en/", "/../"),
        ):
            with self.assertRaises(ValueError):
                urls(data)

    def run_cli(self, *args):
        with patch("sys.argv", ["indexnow", *args]):
            app.main()

    def test_dry(self):
        with patch.object(app, "request") as http:
            self.run_cli()
            self.run_cli("--base", "0" * 40)
            self.run_cli(
                "--base", app.git("rev-parse", "HEAD").decode().strip(), "--send"
            )
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(
                SystemExit
            ):
                self.run_cli("--base", "bad", "--send")
            http.assert_not_called()

    def response(self, url, data=None, headers=None):
        if url == "https://api.netlify.com/api/v1/sites/test":
            self.assertEqual(headers, {"Authorization": "Bearer " + self.token})
            return (
                200,
                json.dumps(
                    {
                        "published_deploy": {
                            "state": "ready",
                            "commit_ref": app.git("rev-parse", "HEAD").decode().strip(),
                        }
                    }
                ).encode(),
            )
        self.assertNotIn(self.token, repr((url, data, headers)))
        if url == "https://api.indexnow.org/indexnow":
            self.payload = json.loads(data)
            return 202, b""
        self.assertTrue(url.startswith(ROOT + "/"))
        path = Path(app.page(url))
        return (200, path.read_bytes()) if path.exists() else (410, b"")

    def test_recover_across_pushes(self):
        xml = Path("sitemap.xml").read_text()
        key = app.KEY + ".txt"
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            app.git("init", "-q")
            Path(key).write_text(app.KEY)
            for url in self.pages:
                path = Path(app.page(url))
                path.parent.mkdir(exist_ok=True)
                path.write_text("page")

            def commit():
                app.git("add", ".")
                app.git(
                    "-c",
                    "user.name=test",
                    "-c",
                    "user.email=test@example.org",
                    "commit",
                    "-qm",
                    "fixture",
                )
                return app.git("rev-parse", "HEAD").decode().strip()

            Path("sitemap.xml").write_text(xml.replace("/es/", "/old/"))
            Path("old").mkdir()
            Path("old/index.html").write_text("old")
            base = commit()
            Path("en/index.html").write_text("edited")
            Path("old/index.html").unlink()
            Path("sitemap.xml").write_text(xml)
            previous = commit()
            Path("fr/index.html").write_text("edited")
            commit()
            with patch.object(app, "request", side_effect=self.response):
                self.run_cli("--base", previous)
                self.assertIn("Selected: ['" + ROOT + "/fr/']", self.output.getvalue())
                self.run_cli("--base", base, "--send")
                self.assertEqual(
                    self.payload,
                    {
                        "host": app.HOST,
                        "key": app.KEY,
                        "keyLocation": ROOT + "/" + key,
                        "urlList": sorted(
                            ROOT + p for p in ("/en/", "/fr/", "/es/", "/old/")
                        ),
                    },
                )

    def test_deploy_blocked(self):
        for status in (401, 403, 404, 302):
            with patch.object(app, "request", return_value=(status, b"")) as http:
                with self.assertRaises(RuntimeError):
                    self.run_cli("--send")
                self.assertEqual(http.call_count, 1)
                os.environ["NETLIFY_AUTH_TOKEN"] = self.token
        for body in (
            b"{}",
            b'{"published_deploy":{"state":"ready","commit_ref":"old"}}',
            b'{"published_deploy":{"state":"building"}}',
            b"bad",
        ):
            with patch.object(app, "request", return_value=(200, body)) as http:
                with self.assertRaises(RuntimeError):
                    self.run_cli("--send")
                self.assertEqual(http.call_count, 30)
                os.environ["NETLIFY_AUTH_TOKEN"] = self.token

    def test_netlify_forms(self):
        source = b"before" + app.SOURCE_FORM + b"after"
        live = b"before" + app.PUBLISHED_FORM + b"after"
        with patch.object(app, "request", return_value=(200, live)):
            self.assertTrue(app.matches_public(ROOT + "/", source, True))
            self.assertFalse(app.matches_public(ROOT + "/", source, False))
            self.assertFalse(app.matches_public(ROOT + "/", source + b"edited", True))
        for bad in (
            live.replace(b"POST", b"GET"),
            live.replace(b"action='/'", b"action='/other/'"),
        ):
            with patch.object(app, "request", return_value=(200, bad)):
                self.assertFalse(app.matches_public(ROOT + "/", source, True))

    def test_public_mismatch(self):
        for bad in ("/sitemap.xml", "/" + app.KEY + ".txt", "/en/", "/removed/"):

            def serve(url, **kwargs):
                return (
                    (200, b"stale")
                    if url == ROOT + bad
                    else self.response(url, **kwargs)
                )

            with patch.object(app, "request", side_effect=serve), self.assertRaises(
                RuntimeError
            ):
                app.verify(
                    app.git("rev-parse", "HEAD").decode().strip(),
                    self.pages,
                    {ROOT + "/removed/"},
                )
            os.environ["NETLIFY_AUTH_TOKEN"] = self.token

    def test_deploy_retry(self):
        replies = [TimeoutError(), (503, b""), (429, b""), (200, b"{}")]

        def serve(url, **kwargs):
            if replies:
                result = replies.pop(0)
                if isinstance(result, Exception):
                    raise result
                return result
            if url.endswith("/removed/"):
                return 404, b""
            return self.response(url, **kwargs)

        with patch.object(app, "request", side_effect=serve):
            app.verify(
                app.git("rev-parse", "HEAD").decode().strip(),
                self.pages,
                {ROOT + "/removed/"},
            )
        self.assertEqual(self.sleep.call_args_list, [call(20)] * 4)

    def test_no_token(self):
        os.environ["NETLIFY_AUTH_TOKEN"] = ""
        with patch.object(app, "request") as http, self.assertRaises(RuntimeError):
            self.run_cli("--send")
        http.assert_not_called()

    def test_redirect(self):
        handler = app.NoRedirect()
        self.assertIsNone(
            handler.redirect_request(None, None, 302, "", {}, "https://other.example")
        )

    def test_http_redirect_blocked(self):
        from email.message import Message

        headers = Message()
        headers["Location"] = "https://other.example/"

        # Exercise urllib's normal HTTP error processing with a synthetic response.
        def respond(handler, req):
            response = io.BytesIO()
            response.code = response.status = 302
            response.msg = "Moved"
            response.info = lambda: headers
            return response

        with patch(
            "urllib.request.HTTPSHandler.https_open", autospec=True, side_effect=respond
        ) as transport:
            self.assertEqual(
                app.request(
                    "https://api.netlify.com/", headers={"Authorization": self.token}
                ),
                (302, b""),
            )
            self.assertEqual(transport.call_count, 1)

    def test_submit_retry(self):
        with patch.object(
            app, "request", side_effect=[TimeoutError(), (502, b""), (200, b"")]
        ):
            app.submit(self.pages)
        self.assertEqual(self.sleep.call_args_list, [call(30), call(60)])
        for status in (400, 403, 422, 429, 500, 502, 503, 504):
            with patch.object(app, "request", return_value=(status, b"")) as http:
                with self.assertRaises(RuntimeError):
                    app.submit(self.pages)
                self.assertEqual(http.call_count, 3 if status >= 500 else 1)


if __name__ == "__main__":
    unittest.main()

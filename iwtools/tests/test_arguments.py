import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from lib.arguments import parse_args


class TestArguments(unittest.TestCase):

    def test_valid_targets(self):
        cases = (
            ("ssl", "example.com:443"),
            ("ssl", "mail.example.com:25"),
            ("darkweb", "example.com"),
            ("cloud", "example.com"),
            ("email", "example.com"),
            ("websec", "https://example.com"),
            ("mobile", "https://example.com/app.apk"),
        )

        for service, target in cases:
            with self.subTest(service=service, target=target):
                with patch("sys.argv", ["iwtools.py", service, target]):
                    args = parse_args()

                self.assertEqual(args.type, service)
                self.assertEqual(args.target, target)

    def test_invalid_targets(self):
        cases = (
            ("ssl", "example.com"),
            ("ssl", "example.com:abc"),
            ("darkweb", "localhost"),
            ("darkweb", "192.0.2.1"),
            ("cloud", "localhost"),
            ("cloud", "192.0.2.1"),
            ("websec", "localhost"),
            ("mobile", "invalid"),
        )

        for service, target in cases:
            with self.subTest(service=service, target=target):
                with patch("sys.argv", ["iwtools.py", service, target]):
                    with redirect_stderr(io.StringIO()):
                        with self.assertRaises(SystemExit) as error:
                            parse_args()

                self.assertEqual(error.exception.code, 2)

    def test_recheck_requires_api_key(self):
        with patch(
            "sys.argv",
            ["iwtools.py", "ssl", "example.com:443", "--recheck"],
        ):
            with redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    parse_args()

        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

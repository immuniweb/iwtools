import asyncio
import logging
import threading
import unittest
from unittest.mock import AsyncMock, Mock, patch

from services.cloud import Cloud
from services.darkweb import Darkweb
from services.email import Email
from services.mobile import Mobile
from services.ssl import Ssl
from services.websec import Websec


SERVICES = (
    (Cloud, ()),
    (Darkweb, ("test-id",)),
    (Email, ("test-id",)),
    (Mobile, ("test-id",)),
    (Ssl, ("test-id",)),
    (Websec, ("test-id",)),
)


class TestServicePolling(unittest.TestCase):

    def make_service(self, service_class, quiet):
        service = object.__new__(service_class)
        service.quiet = quiet
        service.test_results = None
        service.wait_test_results = Mock()
        service.test_loader = AsyncMock()
        return service

    def test_quiet_mode(self):
        for service_class, args in SERVICES:
            with self.subTest(service=service_class.__name__):
                service = self.make_service(service_class, True)
                expected = {"status": "completed"}
                service.wait_test_results.return_value = expected

                result = asyncio.run(service.watch(*args))

                self.assertEqual(result, expected)
                self.assertEqual(service.test_results, expected)
                service.wait_test_results.assert_called_once_with(*args)
                service.test_loader.assert_not_called()

    def test_debug_mode(self):
        for service_class, args in SERVICES:
            with self.subTest(service=service_class.__name__):
                service = self.make_service(service_class, False)
                expected = {"status": "completed"}
                service.wait_test_results.return_value = expected

                with patch.object(logging.root, "level", logging.DEBUG):
                    result = asyncio.run(service.watch(*args))

                self.assertEqual(result, expected)
                self.assertEqual(service.test_results, expected)
                service.wait_test_results.assert_called_once_with(*args)
                service.test_loader.assert_not_called()

    def check_interactive_polling(self, service_class, args, fail):
        service = self.make_service(service_class, False)
        expected = {"status": "completed"}

        started = threading.Event()
        stopped = threading.Event()

        async def loader(*unused):
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                stopped.set()

        def poll(*unused):
            if not started.wait(timeout=5):
                raise AssertionError("Loader did not start")

            if fail:
                raise RuntimeError("Polling failed")

            return expected

        service.test_loader.side_effect = loader
        service.wait_test_results.side_effect = poll

        with patch.object(logging.root, "level", logging.INFO):
            if fail:
                with self.assertRaisesRegex(RuntimeError, "Polling failed"):
                    asyncio.run(service.watch(*args))

                self.assertIsNone(service.test_results)
            else:
                result = asyncio.run(service.watch(*args))
                self.assertEqual(result, expected)
                self.assertEqual(service.test_results, expected)

        self.assertTrue(started.is_set())
        self.assertTrue(stopped.is_set())
        service.wait_test_results.assert_called_once_with(*args)
        service.test_loader.assert_awaited_once()

    def test_interactive_mode(self):
        for service_class, args in SERVICES:
            with self.subTest(service=service_class.__name__):
                self.check_interactive_polling(
                    service_class, args, fail=False
                )

    def test_polling_failure(self):
        for service_class, args in SERVICES:
            with self.subTest(service=service_class.__name__):
                self.check_interactive_polling(
                    service_class, args, fail=True
                )


if __name__ == "__main__":
    unittest.main()

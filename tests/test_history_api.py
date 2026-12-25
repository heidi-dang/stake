import unittest
from unittest.mock import patch, MagicMock
from decimal import Decimal
from stake_api.history import HistoricalPreview, PreviewError, validate_record, URL

class HistoryTests(unittest.TestCase):
    def test_completed(self):
        r=validate_record({"bet":{"game":{"active":False,"currency":"btc","amount":Decimal("0.01"),"payout":Decimal("0.015"),"payoutMultiplier":Decimal("1.5")}}})
        self.assertEqual(r["net"],"0.005")
    def test_active_and_malformed(self):
        for data in ({},{"bet":{"game":{"active":True}}},{"bet":{"game":{"active":False,"currency":"btc","amount":True}}}):
            with self.assertRaises(PreviewError): validate_record(data)
    def test_missing_token_and_bad_id(self):
        with patch.dict("os.environ",{},clear=True):
            c=HistoricalPreview()
            with self.assertRaises(PreviewError): c.preview("https://example.com")
            with self.assertRaises(PreviewError): c.preview("00000000-0000-0000-0000-000000000000")
    def test_fixed_request_and_cooldown(self):
        with patch.dict("os.environ",{"GORK_HISTORY_API_TOKEN":"test-only"}), patch("stake_api.history.PROVIDER_CONTRACT_VERIFIED",True):
            c=HistoricalPreview()
            c._opener=MagicMock()
            r=c._opener.open.return_value.__enter__.return_value
            r.status=200
            r.headers.get_content_type.return_value="application/json"
            r.read.return_value=b'{"bet":{"id":"00000000-0000-0000-0000-000000000000","game":{"active":false,"currency":"btc","amount":1,"payout":0,"payoutMultiplier":0}}}'
            self.assertEqual(c.preview("00000000-0000-0000-0000-000000000000")["net"],"-1")
            req=c._opener.open.call_args.args[0]
            self.assertEqual(req.full_url,URL)
            self.assertEqual(req.get_method(),"POST")
            with self.assertRaises(PreviewError): c.preview("00000000-0000-0000-0000-000000000000")

    def test_transport_errors_offline_only(self):
        from urllib.error import HTTPError, URLError
        from stake_api.history import NoRedirect
        self.assertIsNone(NoRedirect().redirect_request(None,None,None,None,None,None))
        record_id="00000000-0000-0000-0000-000000000000"
        with patch.dict("os.environ",{"GORK_HISTORY_API_TOKEN":"test-only"}), patch("stake_api.history.PROVIDER_CONTRACT_VERIFIED",True):
            for status, expected in ((401,"unauthorized"),(403,"forbidden"),(404,"not_found"),(429,"rate_limited"),(302,"upstream_error")):
                with self.subTest(status=status):
                    c=HistoricalPreview()
                    c._opener=MagicMock()
                    c._opener.open.side_effect=HTTPError(URL,status,"fixture",{},None)
                    with self.assertRaisesRegex(PreviewError,expected):
                        c.preview(record_id)
            for failure in (URLError("fixture"), OSError("fixture")):
                c=HistoricalPreview()
                c._opener=MagicMock()
                c._opener.open.side_effect=failure
                with self.assertRaisesRegex(PreviewError,"invalid_or_unavailable_response"):
                    c.preview(record_id)
            for media,raw in (("text/html",b"{}"),("application/json",b" "*65537)):
                c=HistoricalPreview()
                c._opener=MagicMock()
                response=c._opener.open.return_value.__enter__.return_value
                response.status=200
                response.headers.get_content_type.return_value=media
                response.read.return_value=raw
                with self.assertRaises(PreviewError):
                    c.preview(record_id)
        with patch.dict("os.environ",{"GORK_HISTORY_API_TOKEN":"test-only"}):
            c=HistoricalPreview()
            c._opener=MagicMock()
            with self.assertRaisesRegex(PreviewError,"provider_contract_unverified"):
                c.preview(record_id)
            c._opener.open.assert_not_called()

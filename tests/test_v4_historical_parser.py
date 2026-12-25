import unittest
from stake_api.history import parse_completed_response, PreviewError


class HistoricalParserTests(unittest.TestCase):
    def test_valid_offline_fixture(self):
        raw = b'{"bet":{"game":{"active":false,"currency":"VU","amount":1.01,"payout":1.02,"payoutMultiplier":1}}}'
        self.assertEqual(parse_completed_response(raw)["net"], "0.01")

    def test_ambiguous_and_malformed_json_fails_closed(self):
        for raw in (b'{"bet":{},"bet":{}}',
                    b'{"bet":{"game":{"active":false,"active":true}}}',
                    b'{"bet":{"game":{"active":false,"currency":"VU","amount":NaN}}}',
                    b'{"bet":{"game":{"active":false,"currency":"VU","amount":Infinity}}}',
                    b'{} trailing', b'\xff', b' ' * 65537, None):
            with self.subTest(raw=str(raw)[:80]), self.assertRaises(PreviewError):
                parse_completed_response(raw)

    def test_active_or_out_of_range_record(self):
        for raw in (b'{"bet":{"game":{"active":true,"currency":"VU","amount":1,"payout":2,"payoutMultiplier":2}}}',
                    b'{"bet":{"game":{"active":false,"currency":"VU","amount":1e19,"payout":2,"payoutMultiplier":2}}}',
                    b'{"bet":{"game":{"active":false,"currency":"VU","amount":1e-19,"payout":2,"payoutMultiplier":2}}}',
                    b'{"bet":{"game":{"active":false,"currency":"VU","amount":true,"payout":2,"payoutMultiplier":2}}}'):
            with self.subTest(raw=raw), self.assertRaises(PreviewError):
                parse_completed_response(raw)

    def test_candidate_identity_and_exact_schema(self):
        import json
        record_id="00000000-0000-0000-0000-000000000000"
        fixture={"bet":{"id":record_id,"game":{"active":False,"currency":"VU","amount":1,"payout":0,"payoutMultiplier":0}}}
        raw=json.dumps(fixture).encode()
        self.assertEqual(parse_completed_response(raw,record_id)["net"],"-1")
        with self.assertRaises(PreviewError):
            parse_completed_response(raw,"11111111-1111-1111-1111-111111111111")
        fixture["bet"]["game"]["unexpected"]=1
        with self.assertRaises(PreviewError):
            parse_completed_response(json.dumps(fixture).encode(),record_id)

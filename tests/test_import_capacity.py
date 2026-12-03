"""Regression checks for typical larger BloodHound export capacity."""
import unittest
from data_import import MAX_UPLOAD_BYTES, MAX_JSON_BYTES, MAX_EXPANDED_BYTES, MAX_RELATIONSHIPS

class ImportCapacityTests(unittest.TestCase):
    def test_larger_uncompressed_json_supported(self):
        self.assertGreaterEqual(MAX_JSON_BYTES, 49 * 1024 * 1024)
    def test_total_expanded_payload_supported(self):
        self.assertGreaterEqual(MAX_EXPANDED_BYTES, 80 * 1024 * 1024)
    def test_relationship_capacity_supports_larger_exports(self):
        self.assertGreaterEqual(MAX_RELATIONSHIPS, 500000)
    def test_uploaded_archive_limit_remains_bounded(self):
        self.assertEqual(MAX_UPLOAD_BYTES, 25 * 1024 * 1024)

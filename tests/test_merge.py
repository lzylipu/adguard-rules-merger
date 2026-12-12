import unittest
import merge


class TestAdGuardRulesMerger(unittest.TestCase):
    def test_sanitize_filename(self):
        self.assertEqual(merge.sanitize_filename("AdGuard/DNS filter"), "AdGuard-DNS_filter.txt")

    def test_is_dns_compatible_filters_browser_only(self):
        self.assertTrue(merge.is_dns_compatible("||ads.example.com^"))
        self.assertTrue(merge.is_dns_compatible("||ads.example.com^$important"))
        self.assertFalse(merge.is_dns_compatible("||ads.example.com^$script"))
        self.assertFalse(merge.is_dns_compatible("example.com##.ad-banner"))

    def test_extract_and_normalize_rule(self):
        self.assertEqual(merge.extract_domain("||ads.example.com^"), "ads.example.com")
        self.assertIsNotNone(merge.normalize_rule("||ads.example.com^"))
        self.assertIsNone(merge.normalize_rule("! comment line"))
        self.assertIsNone(merge.normalize_rule(""))

    def test_whitelist_and_subdomain_dedup(self):
        domain_map = {
            "ads.example.com": "||ads.example.com^",
            "sub.ads.example.com": "||sub.ads.example.com^",
            "keep.example.org": "||keep.example.org^",
        }
        deduped = merge.drop_subdomain_redundancy(dict(domain_map))
        self.assertIn("ads.example.com", deduped)
        self.assertNotIn("sub.ads.example.com", deduped)
        self.assertIn("keep.example.org", deduped)

        filtered = merge.apply_whitelist(dict(deduped), {"ads.example.com"})
        self.assertNotIn("ads.example.com", filtered)
        self.assertIn("keep.example.org", filtered)


if __name__ == "__main__":
    unittest.main()

"""Rule tests for the due-diligence agent.

Run with:  python -m unittest discover -s tests -v

The point of these tests is not coverage theatre: the risk rules are the product.
If a rule silently stops firing, the memo starts lying, which is the one thing
this tool promises not to do.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import agent      # noqa: E402
import report     # noqa: E402


def base(**over):
    """A boring, healthy token profile that no rule should fire on."""
    prof = {
        "name": "Example",
        "symbol": "EXM",
        "categories": ["Smart Contract Platform"],
        "mint": "So11111111111111111111111111111111111111112",
        "price": 1.0,
        "mcap": 10_000_000,
        "fdv": 11_000_000,
        "volume": 2_000_000,
        "rank": 300,
        "chg": {"24h": 1.0, "7d": 2.0, "30d": 3.0},
        "onchain": {"decimals": 6, "supply_raw": "1000000000000",
                    "mint_authority": None, "freeze_authority": None},
        "holders": [],
    }
    prof.update(over)
    return prof


def levels(flags):
    return [f[0] for f in flags]


def titles(flags):
    return [f[1] for f in flags]


class TestMintAndFreeze(unittest.TestCase):
    def test_live_mint_authority_is_high(self):
        prof = base(onchain={"mint_authority": "ABC123", "freeze_authority": None,
                             "supply_raw": "1000"})
        flags = agent.score(prof)
        self.assertIn("HIGH", levels(flags))
        self.assertIn("Mint authority is still live", titles(flags))

    def test_live_mint_authority_is_only_low_for_stablecoins(self):
        prof = base(categories=["Stablecoins"],
                    onchain={"mint_authority": "ABC123", "freeze_authority": None,
                             "supply_raw": "1000"})
        flags = agent.score(prof)
        mint_flag = [f for f in flags if f[1] == "Mint authority is still live"][0]
        self.assertEqual(mint_flag[0], "LOW")

    def test_live_freeze_authority_is_medium(self):
        prof = base(onchain={"mint_authority": None, "freeze_authority": "DEF456",
                             "supply_raw": "1000"})
        flags = agent.score(prof)
        self.assertIn("MEDIUM", levels(flags))
        self.assertIn("Freeze authority is still live", titles(flags))

    def test_revoked_authorities_raise_nothing(self):
        flags = agent.score(base())
        self.assertEqual(flags, [])


class TestConcentration(unittest.TestCase):
    def test_top10_over_80pct_is_high(self):
        holders = [{"pct": 8.5} for _ in range(10)]
        flags = agent.score(base(holders=holders))
        self.assertIn("Top 10 accounts hold most of the supply", titles(flags))
        self.assertIn("HIGH", levels(flags))

    def test_top10_between_half_and_80_is_medium(self):
        holders = [{"pct": 5.5} for _ in range(10)]
        flags = agent.score(base(holders=holders))
        self.assertIn("Concentrated holder base", titles(flags))
        self.assertNotIn("HIGH", levels(flags))

    def test_concentration_falls_back_to_raw_amounts(self):
        holders = [{"amount_raw": "100"} for _ in range(10)]   # 1000 of 1000 supply
        prof = base(holders=holders,
                    onchain={"supply_raw": "1000", "mint_authority": None,
                             "freeze_authority": None})
        flags = agent.score(prof)
        self.assertAlmostEqual(prof["top10_share"], 100.0, places=3)
        self.assertIn("Top 10 accounts hold most of the supply", titles(flags))


class TestMarketRules(unittest.TestCase):
    def test_thin_volume_relative_to_cap(self):
        flags = agent.score(base(mcap=10_000_000, volume=10_000))   # 0.1%
        self.assertIn("Thin trading relative to market cap", titles(flags))

    def test_dilution_overhang(self):
        flags = agent.score(base(mcap=10_000_000, fdv=40_000_000))
        self.assertIn("Large dilution overhang", titles(flags))

    def test_sharp_drawdown(self):
        flags = agent.score(base(chg={"24h": -30.0, "7d": 0, "30d": 0}))
        self.assertIn("Sharp 24h drawdown", titles(flags))

    def test_unranked_and_no_mint_are_low(self):
        flags = agent.score(base(rank=None, mint=None))
        self.assertIn("Not ranked by market cap", titles(flags))
        self.assertIn("No Solana mint found", titles(flags))
        self.assertEqual(set(levels(flags)), {"LOW"})


class TestOrdering(unittest.TestCase):
    def test_flags_are_sorted_by_severity(self):
        prof = base(rank=None, mint=None, chg={"24h": -30.0, "7d": 0, "30d": 0},
                    onchain={"mint_authority": "ABC", "freeze_authority": None,
                             "supply_raw": "1000"})
        flags = agent.score(prof)
        order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        ranks = [order[f[0]] for f in flags]
        self.assertEqual(ranks, sorted(ranks))


class TestFormatting(unittest.TestCase):
    def test_money(self):
        self.assertEqual(report._money(None), "n/a")
        self.assertEqual(report._money(0), "$0")
        self.assertEqual(report._money(1_500_000), "$1.50M")
        self.assertEqual(report._money(2_500_000_000), "$2.50B")
        self.assertEqual(report._money(1_234), "$1.2K")
        self.assertEqual(report._money(0.5), "$0.5000")

    def test_pct(self):
        self.assertEqual(report._pct(None), "n/a")
        self.assertEqual(report._pct(1.234), "+1.23%")
        self.assertEqual(report._pct(-5), "-5.00%")


class TestRender(unittest.TestCase):
    def test_memo_has_every_section_and_cites_sources(self):
        prof = base()
        prof["query"] = "EXM"
        prof["resolved_by"] = "ticker"
        prof["flags"] = agent.score(prof)
        prof["sources"] = [
            {"label": "coin detail", "url": "https://api.coingecko.com/api/v3/coins/example",
             "status": 200, "fetched_at": "2026-12-02T00:00:00Z"},
        ]
        memo = report.render(prof)
        for heading in ("## 1. Market snapshot", "## 2. Liquidity and venues",
                        "## 3. Solana onchain facts", "## 4. Holder concentration",
                        "## 5. Risk flags", "## 6. Sources"):
            self.assertIn(heading, memo)
        self.assertIn("https://api.coingecko.com/api/v3/coins/example", memo)
        self.assertIn("HTTP 200", memo)
        self.assertIn("Verdict: NO MAJOR RED FLAGS", memo)

    def test_missing_data_renders_as_na_never_as_a_guess(self):
        prof = base(price=None, mcap=None, volume=None, rank=None, fdv=None)
        prof["query"] = "EXM"
        prof["resolved_by"] = "ticker"
        prof["flags"] = agent.score(prof)
        prof["sources"] = []
        memo = report.render(prof)
        self.assertIn("n/a", memo)
        self.assertNotIn("$0.00", memo)


if __name__ == "__main__":
    unittest.main()

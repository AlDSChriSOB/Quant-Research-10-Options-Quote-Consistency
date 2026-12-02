# Options quote-slice consistency

This uses the Cboe public market-data sample. Groups are same root, underlying, quote timestamp, expiry, and option type; adjacent-strike monotonicity and convexity are screened with spreads. Quotes with no two-sided positive size, invalid prices or duplicate strikes are excluded. Flags do not establish executable arbitrage: size, fees, timing, fills and exercise constraints matter. No calendar or IV calibration claims.

Run `python refresh.py` from this folder (Python standard library; provider access required) or pass `--archive path/to/official.zip`. Open `index.html`; `results.json` is machine-readable and pins the input hash. Only derived results are included, not the market-data ZIP. Check provider licence before reusing or redistributing the underlying rows.

[Provider documentation](https://datashop.cboe.com/option-quote-intervals) · [Download source](https://datashop.cboe.com/download/sample/215)

Run `python run.py --test` for the mathematical checks.


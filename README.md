Russian Oil & Gas Comparable Company Analysis Tool
A Python tool for relative valuation of major Russian oil & gas companies, built to automate the comps workflow used in equity research and investment banking.

What it does:

The tool pulls live market capitalization data for six Russian oil & gas majors (Rosneft, Lukoil, Novatek, Gazprom, Gazprom Neft, Tatneft) from the MOEX      ISS API, combines it with fundamental data (EBITDA, revenue, net income, net debt) maintained in a CSV file, and calculates:

 - Enterprise Value (EV) and key valuation multiples: EV/EBITDA, EV/Revenue, P/E

 - Leverage ratio (NetDebt/EBITDA)

 - Peer-group medians for each metric, with each company's premium/discount vs. median

Implied valuation:

For a user-selected company, the tool calculates a peer-implied market capitalization by applying peer median multiples to the target company's own fundamentals — blending the result across EV/EBITDA, EV/Revenue, and P/E. The target company is excluded from its own peer median to avoid circular benchmarking. The tool also flags leverage differences (NetDebt/EBITDA vs. peer median) as a caveat, since a single valuation multiple doesn't fully capture balance sheet risk. 

Output:

 - formatted comparison table across all six companies

 - 4-panel matplotlib dashboard visualizing each multiple vs. peer median

 - written valuation summary for the selected company (premium/discount, leverage caveat)

How to run:

```
pip install pandas requests matplotlib tabulate
python comps.py
```

The tool will print the comps table, prompt for a company to analyze, then output the implied valuation and chart.

_Libraries:
pandas, requests, matplotlib, tabulate_

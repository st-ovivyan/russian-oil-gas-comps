import pandas as pd
import requests
import matplotlib.pyplot as plt
from tabulate import tabulate

def get_market_cap(ticker):
    url = f"https://iss.moex.com/iss/engines/stock/markets/shares/securities/{ticker}.json"

    response = requests.get(url)

    data = response.json()

    columns = data["marketdata"]["columns"]
    values = data["marketdata"]["data"][0]

    market_data = dict(zip(columns, values))

    return market_data["ISSUECAPITALIZATION"] / 1_000_000_000

def implied_valuation(company_name, df):
    row = df[df["Company"].str.lower().replace(" ","") == company_name]
    proper_name = row["Company"].values[0]
    ebitda = row["EBITDA"].values[0]
    revenue = row["Revenue"].values[0]
    net_profit = row["NetProfit"].values[0]
    net_debt = row["NetDebt"].values[0]
    market_cap = row["MarketCap (₽bn)"].values[0]
    peers = df[(df["Company"] != proper_name)]
    peer_median_ev_ebitda = peers["EV/EBITDA"].median().round(2)
    peer_median_ev_rev = peers["EV/Revenue"].median().round(2)
    peer_median_pe = peers["P/E"].median().round(2)
    implied_ev_ebitda = int(round(peer_median_ev_ebitda * ebitda))
    implied_mc_ebitda = int(round(implied_ev_ebitda - net_debt))
    implied_mc_rev = int(round(peer_median_ev_rev * revenue - net_debt))
    if net_profit > 0:
        implied_mc_pe = int(round(peer_median_pe * net_profit))
    else:
        implied_mc_pe = None
    if implied_mc_pe is not None:
        blend_avg = int(round((implied_mc_ebitda + implied_mc_rev + implied_mc_pe) / 3))
    else:
        blend_avg = int(round((implied_mc_ebitda + implied_mc_rev) / 2))
    pct_diff = round(((blend_avg - market_cap) / market_cap) * 100, 2)
    leverage = round(net_debt / ebitda, 2)
    peer_lvrg_median = peers["NetDebt/EBITDA"].median().round(2)
    return proper_name, ebitda, revenue, net_profit, net_debt, market_cap, implied_ev_ebitda, implied_mc_ebitda, implied_mc_rev, implied_mc_pe, blend_avg, pct_diff, leverage, peer_lvrg_median

def main():
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", None)

    df = pd.read_csv("oil_gas_comps.csv", sep=";")

    df["MarketCap (₽bn)"] = df["Ticker"].apply(get_market_cap).round(0).astype("Int64")

    df["EV (₽bn)"] = df["MarketCap (₽bn)"] + df["NetDebt"].round(0).astype("Int64")

    df["EV/EBITDA"] = (df["EV (₽bn)"] / df["EBITDA"]).round(2)
    median_ev_ebitda = df["EV/EBITDA"].median().round(2)

    df["EV/EBITDA vs Median"] = ((df["EV/EBITDA"] / median_ev_ebitda - 1) * 100).round(1).astype(str) + "%"

    df["EV/Revenue"] = (df["EV (₽bn)"] / df["Revenue"]).round(2)
    median_ev_revenue = df["EV/Revenue"].median().round(2)

    df["NetDebt/EBITDA"] = (df["NetDebt"] / df["EBITDA"]).round(2)
    median_netdebt_ebitda = df["NetDebt/EBITDA"].median().round(2)

    df["P/E"] = (df["MarketCap (₽bn)"] / df["NetProfit"]).round(0)
    median_pe = df["P/E"].median().round(2)

    print(tabulate(df[["Company", "Ticker", "MarketCap (₽bn)", "EV (₽bn)", "EV/EBITDA", "EV/Revenue", "NetDebt/EBITDA", "P/E", "EV/EBITDA vs Median"]], headers="keys", tablefmt="grid", showindex=False))
    print(f"Median EV/EBITDA: {median_ev_ebitda}x")
    print(f"Median NetDebt/EBITDA: {median_netdebt_ebitda}x")
    print(f"Median EV/Revenue: {median_ev_revenue}x")
    print(f"Median P/E: {median_pe}")

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    colors = ["green" if x > median_ev_ebitda else "red" for x in df["EV/EBITDA"]]
    axes[0, 0].bar(df["Company"], df["EV/EBITDA"], color=colors)
    axes[0, 0].axhline(median_ev_ebitda, color="black", linestyle="--", label="Median")
    axes[0, 0].set_ylabel("EV/EBITDA")
    axes[0, 0].set_title("Russian Oil&Gas EV/EBITDA Comparison 2025FY")
    axes[0, 0].legend()
    axes[0, 0].tick_params(axis='x', rotation=15)

    colors = ["green" if x < median_netdebt_ebitda else "red" for x in df["NetDebt/EBITDA"]]
    axes[0, 1].bar(df["Company"], df["NetDebt/EBITDA"], color=colors)
    axes[0, 1].axhline(median_netdebt_ebitda, color="black", linestyle="--", label="Median")
    axes[0, 1].set_ylabel("NetDebt/EBITDA")
    axes[0, 1].set_title("Russian Oil&Gas NetDebt/EBITDA Comparison 2025FY")
    axes[0, 1].legend()
    axes[0, 1].tick_params(axis='x', rotation=15)

    colors = ["green" if x > median_ev_revenue else "red" for x in df["EV/Revenue"]]
    axes[1, 0].bar(df["Company"], df["EV/Revenue"], color=colors)
    axes[1, 0].axhline(median_ev_revenue, color="black", linestyle="--", label="Median")
    axes[1, 0].set_ylabel("EV/Revenue")
    axes[1, 0].set_title("Russian Oil&Gas EV/Revenue Comparison 2025FY")
    axes[1, 0].legend()
    axes[1, 0].tick_params(axis='x', rotation=15)

    colors = ["green" if x > median_pe else "red" for x in df["P/E"]]
    axes[1, 1].bar(df["Company"], df["P/E"], color=colors)
    axes[1, 1].axhline(median_pe, color="black", linestyle="--", label="Median")
    axes[1, 1].set_ylabel("P/E")
    axes[1, 1].set_title("Russian Oil&Gas P/E Comparison 2025FY")
    axes[1, 1].legend()
    axes[1, 1].tick_params(axis='x', rotation=15)

    plt.show()

    target_company = input("Select a company from the table above to analyze: ").strip().lower().replace(" ", "")

    proper_name, ebitda, revenue, net_profit, net_debt, market_cap, implied_ev_ebitda, implied_mc_ebitda, implied_mc_rev, implied_mc_pe, blend_avg, pct_diff, leverage, peer_lvrg_median = implied_valuation(target_company, df)

    print(f"{proper_name} - EBITDA: {ebitda}, NetDebt: {net_debt}, MarketCap: {market_cap}, ImpliedEV: {implied_ev_ebitda}, ValuationGap: {pct_diff}%")

    if implied_mc_pe is not None:
        pe_display = f"{implied_mc_pe} (₽bn)"
    else:
        pe_display = "N/A (negative earnings)"

    print(f"ImpliedMarketCap (EV/EBITDA): {implied_mc_ebitda} (₽bn)")
    print(f"ImpliedMarketCap (EV/Revenue): {implied_mc_rev} (₽bn)")
    print(f"ImpliedMarketCap (P/E): {pe_display}")
    print(f"Blended Avg ImpliedMarketCap: {blend_avg} (₽bn)")

    if pct_diff > 0:
        print(f"{proper_name} trades at a {abs(pct_diff)}% discount to its peer-implied valuation based on EV/EBITDA, suggesting it is undervalued relative to peers.")
    else:
        print(f"{proper_name} trades at a {abs(pct_diff)}% premium to its peer-implied valuation based on EV/EBITDA, suggesting it is overvalued relative to peers.")

    print(f"Note: {proper_name}'s NetDebt/EBITDA is {leverage}x vs. a peer median of {peer_lvrg_median}x - leverage differences may explain part of the valuation gap.")

if __name__ == "__main__":
    main()



import csv
from pathlib import Path

try:
    import yfinance as yf  # type: ignore
except ImportError:
    yf = None


def load_constituents(csv_path: str = "constituents.csv") -> dict[str, dict[str, str]]:
    path = Path(csv_path)
    if not path.exists():
        return {}

    constituents: dict[str, dict[str, str]] = {}
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            symbol = (row.get("Symbol") or "").strip().upper()
            if symbol:
                constituents[symbol] = {
                    "security": (row.get("Security") or "").strip(),
                    "sector": (row.get("GICS Sector") or "").strip(),
                }
    return constituents


def get_current_price(ticker: str) -> float | None:
    if yf is not None:
        try:
            stock = yf.Ticker(ticker)
            info = stock.fast_info
            price = info.get("lastPrice") or info.get("previousClose")
            if price is not None and float(price) > 0:
                return float(price)
        except Exception:
            pass

    while True:
        raw = input(f"Enter current market price for {ticker}: ").strip().lstrip("$")
        try:
            val = float(raw)
            if val > 0:
                return val
            print("Price must be greater than 0.")
        except ValueError:
            print("Enter a valid numeric price.")


def prompt_positive_float(label: str) -> float:
    while True:
        raw = input(label).strip().lstrip("$")
        try:
            val = float(raw)
            if val > 0:
                return val
            print("Value must be greater than 0.")
        except ValueError:
            print("Enter a valid number.")


def collect_portfolio(constituents: dict[str, dict[str, str]]) -> dict[str, dict[str, float | str]]:
    portfolio: dict[str, dict[str, float | str]] = {}
    print("Enter your stock positions. Leave ticker blank to finish.\n")

    while True:
        ticker = input("Ticker symbol (e.g., AAPL): ").strip().upper()
        if not ticker:
            if portfolio:
                break
            print("Add at least one position first.")
            continue

        if constituents and ticker not in constituents:
            print(f"Note: '{ticker}' was not found in constituents.csv (proceeding anyway).")

        shares = prompt_positive_float(f"Shares held for {ticker}: ")
        buy_price = prompt_positive_float(f"Buy price per share for {ticker}: ")

        portfolio[ticker] = {
            "security": constituents.get(ticker, {}).get("security", ticker),
            "shares": shares,
            "buy_price": buy_price,
        }
        print(f"Added {shares:g} shares of {ticker} @ ${buy_price:.2f}\n")

    return portfolio


def evaluate_portfolio(portfolio: dict[str, dict[str, float | str]]) -> tuple[list[dict[str, float | str]], dict[str, float]]:
    rows: list[dict[str, float | str]] = []
    total_invested = 0.0
    total_current = 0.0

    for ticker, pos in portfolio.items():
        shares = float(pos["shares"])
        buy_price = float(pos["buy_price"])
        current_price = get_current_price(ticker) or buy_price

        invested = shares * buy_price
        current_value = shares * current_price
        gain_loss = current_value - invested
        gain_loss_pct = ((current_price - buy_price) / buy_price * 100.0) if buy_price > 0 else 0.0

        total_invested += invested
        total_current += current_value

        rows.append(
            {
                "ticker": ticker,
                "security": pos["security"],
                "shares": shares,
                "buy_price": buy_price,
                "current_price": current_price,
                "invested": invested,
                "current_value": current_value,
                "gain_loss": gain_loss,
                "gain_loss_pct": gain_loss_pct,
            }
        )

    net_gain_loss = total_current - total_invested
    net_gain_loss_pct = ((total_current - total_invested) / total_invested * 100.0) if total_invested > 0 else 0.0

    totals = {
        "total_invested": total_invested,
        "total_current": total_current,
        "net_gain_loss": net_gain_loss,
        "net_gain_loss_pct": net_gain_loss_pct,
    }
    return rows, totals


def print_summary(rows: list[dict[str, float | str]], totals: dict[str, float]) -> None:
    print("\n=== Portfolio Performance Summary ===")
    for r in rows:
        print(
            f"{r['ticker']:6s} | Shares: {float(r['shares']):8.4f} | "
            f"Buy: ${float(r['buy_price']):8.2f} | Curr: ${float(r['current_price']):8.2f} | "
            f"Invested: ${float(r['invested']):10.2f} | Value: ${float(r['current_value']):10.2f} | "
            f"P/L: ${float(r['gain_loss']):+9.2f} ({float(r['gain_loss_pct']):+6.2f}%)"
        )

    print("-" * 92)
    print(
        f"TOTAL  | Invested: ${totals['total_invested']:10.2f} | "
        f"Current Value: ${totals['total_current']:10.2f} | "
        f"Net P/L: ${totals['net_gain_loss']:+9.2f} ({totals['net_gain_loss_pct']:+6.2f}%)"
    )


def save_summary_csv(rows: list[dict[str, float | str]], totals: dict[str, float], output_path: str = "portfolio_summary.csv") -> Path:
    path = Path(output_path)
    fieldnames = [
        "ticker",
        "security",
        "shares",
        "buy_price",
        "current_price",
        "invested_value",
        "current_value",
        "gain_loss_usd",
        "gain_loss_pct",
    ]

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(
                {
                    "ticker": r["ticker"],
                    "security": r["security"],
                    "shares": f"{float(r['shares']):.4f}",
                    "buy_price": f"{float(r['buy_price']):.2f}",
                    "current_price": f"{float(r['current_price']):.2f}",
                    "invested_value": f"{float(r['invested']):.2f}",
                    "current_value": f"{float(r['current_value']):.2f}",
                    "gain_loss_usd": f"{float(r['gain_loss']):.2f}",
                    "gain_loss_pct": f"{float(r['gain_loss_pct']):.2f}",
                }
            )
        writer.writerow(
            {
                "ticker": "TOTAL",
                "security": "Portfolio Total",
                "shares": "",
                "buy_price": "",
                "current_price": "",
                "invested_value": f"{totals['total_invested']:.2f}",
                "current_value": f"{totals['total_current']:.2f}",
                "gain_loss_usd": f"{totals['net_gain_loss']:.2f}",
                "gain_loss_pct": f"{totals['net_gain_loss_pct']:.2f}",
            }
        )

    return path


def main() -> None:
    constituents = load_constituents("constituents.csv")
    portfolio = collect_portfolio(constituents)
    rows, totals = evaluate_portfolio(portfolio)
    print_summary(rows, totals)
    saved_path = save_summary_csv(rows, totals, "portfolio_summary.csv")
    print(f"\nSaved summary CSV to: {saved_path.resolve()}")


if __name__ == "__main__":
    main()
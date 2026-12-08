import ccxt


def get_price(symbol="BTC/USDT"):
    exchange = ccxt.binance()

    ticker = exchange.fetch_ticker(symbol)

    return ticker["last"]


if __name__ == "__main__":
    price = get_price()
    print(f"BTC/USDT цена: {price}")
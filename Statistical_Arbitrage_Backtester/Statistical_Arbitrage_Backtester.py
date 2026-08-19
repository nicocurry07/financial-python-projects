import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
import yfinance as yf

#correlated stocks
universe = list(dict.fromkeys(["JPM", "BAC", "C", "GS", "MS", "NVDA", "AMD", "INTC", "QCOM", "TXN", "XOM", "CVX", "COP", "PEP", "MSFT", "AAPL", "GOOGL", "AMZN", "META", "TSLA", "NFLX", "ADBE", "CRM", "ORCL", "IBM", "CSCO", "SAP", "NOW", "WDAY", "ADP", "PAYC", "INTU", "V", "MA", "AXP"]))

print(f'Testing {len(universe)} stocks for cointegration and statistical arbitrage opportunities...\n')

raw_data = yf.download(tickers=universe, start="2021-08-01", end="2026-08-01", auto_adjust=False, progress=False)

prices = raw_data["Adj Close"] #adjusted close price accounts for splits and dividends

# cleaning the time series
# ffill() carries the previous day's price forward if a stock is missing
# dropna() removes weekends and market holidays where all stocks are missing
clean_prices = prices.ffill().dropna()

if clean_prices.empty:
    raise ValueError("clean_prices is empty after cleaning. Check ticker list or date range.")

print(clean_prices)

# split the data exactly in half (2.5 years each) the in-sample and out-of-sample periods
split_index = len(clean_prices) // 2
train_prices = clean_prices.iloc[:split_index]
test_prices = clean_prices.iloc[split_index:]

from statsmodels.tsa.stattools import adfuller

print(f"Training Period: {train_prices.index[0].date()} to {train_prices.index[-1].date()}")
print(f"Testing Period:  {test_prices.index[0].date()} to {test_prices.index[-1].date()}\n")


print("Testing Individual Stocks for Stationarity:")
non_stationary_stocks = []

for ticker in train_prices.columns:
    p_value = adfuller(train_prices[ticker])[1]
    
    # p-value to be > 0.05 means it is non-stationary and we dont reject the null hypothesis of a unit root
    if p_value >= 0.05:
        non_stationary_stocks.append(ticker)
        
print(f"Found {len(non_stationary_stocks)} non-stationary stocks out of {len(train_prices.columns)}:")
for stock in non_stationary_stocks:
    print(f"  - {stock}") # these are all the candidate pairs for cointegration testing

from statsmodels.tsa.stattools import coint
from itertools import combinations

#this is the engle granger test

print("Finding Cointegrated Pairs (from those that are non-stationary):")
# We only generate pairs using the stocks that passed the ADF test
all_pairs = list(combinations(non_stationary_stocks, 2))
cointegrated_pairs = []

for pair in all_pairs:
    asset_y = train_prices[pair[0]]
    asset_x = train_prices[pair[1]]
    
    # Run the Engle-Granger test
    coint_stat, p_value, crit_values = coint(asset_y, asset_x)
    
    # p-value < 0.05 means the pair is cointegrated so the error term from the regression is stationary
    if p_value < 0.05:
        cointegrated_pairs.append((pair, p_value))

if not cointegrated_pairs:
    print("No cointegrated pairs found in the training period.")
else:
    # Pick the best 10 pairs from the training set
    cointegrated_pairs.sort(key=lambda x: x[1])
    top_pairs = cointegrated_pairs[:10]
    print(f"Testing the Top {len(top_pairs)} pairs out-of-sample...\n")
    
    # empty DataFrame to store the PnL of each pair
    portfolio_pnl = pd.DataFrame(index=test_prices.index)

    Cum_Profit = pd.DataFrame(index=range(len(top_pairs)))
    
    #loop through each of the top pairs
    for rank, item in enumerate(top_pairs, 1):
        pair = item[0]
        asset_y_name = pair[0]
        asset_x_name = pair[1]
        train_p_val = item[1]
            
        print(f"Rank #{rank}: {asset_y_name} & {asset_x_name} (Train p-value: {train_p_val:.4f})")
    
        # calculate Hedge Ratio of Training Data with the OLS regression of Y on X (Y = beta * X + error)
        Y_train = train_prices[asset_y_name]
        X_train = train_prices[asset_x_name]
            
        X_train_const = sm.add_constant(X_train)
        model = sm.OLS(Y_train, X_train_const).fit()
        beta = model.params[asset_x_name]
        print(f"Hedge ratio between {asset_y_name} and {asset_x_name}: {beta:.4f}")
    
        # spread is Y - beta * X
        Y_test = test_prices[asset_y_name]
        X_test = test_prices[asset_x_name]
        spread_test = Y_test - (beta * X_test)
    
        #rolling Z-Score and the signals
        window = 30
        spread_mean = spread_test.rolling(window=window).mean()
        spread_std = spread_test.rolling(window=window).std()
        z_score = (spread_test - spread_mean) / spread_std

        #this is the sigma threshold to indicate when to enter a trade (long or short) which weve updated to 2
        strategy = pd.DataFrame(index=spread_test.index)
        strategy['Position'] = 0
        strategy.loc[z_score < -2, 'Position'] = 1
        strategy.loc[z_score > 2, 'Position'] = -1
    
        # calculate the PnL
        strategy['Spread_Diff'] = spread_test.diff()
        strategy['Daily_PnL'] = strategy['Position'].shift(1) * strategy['Spread_Diff']
        strategy['Cumulative_Profit'] = strategy['Daily_PnL'].cumsum()
            
        final_profit = strategy['Cumulative_Profit'].iloc[-1]
        print(f"Out-of-Sample Profit: ${final_profit:.2f}\n")

        Cum_Profit.loc[rank - 1, f"{asset_y_name} / {asset_x_name}"] = final_profit # add this to my cumulative profit DataFrame for later
            
        # save pair's profit to portfolio DataFrame
        pair_label = f"{asset_y_name} / {asset_x_name}"
        portfolio_pnl[pair_label] = strategy['Cumulative_Profit']
    
        # plot thhe pair results
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    
        ax1.plot(strategy.index, spread_test, label='Test Spread', color='blue', linewidth=1)
        ax1.plot(strategy.index, spread_mean, label='30-Day Mean', color='orange', linestyle='--', linewidth=1.5)
        ax1.set_title(f'#{rank} Spread: {asset_y_name} & {asset_x_name}')
        ax1.set_ylabel('Spread Value ($)')
        ax1.legend(loc='upper left')
    
        ax2.plot(strategy.index, strategy['Cumulative_Profit'], label=f'PnL (${final_profit:.2f})', color='purple', linewidth=2)
        ax2.set_title('Cumulative Profit')
        ax2.set_ylabel('PnL ($)')
        ax2.legend(loc='upper left')
            
        plt.tight_layout()
        plt.show()
    
    #now plot them all on the same graph for comparison  
    plt.figure(figsize=(12, 6))
    for column in portfolio_pnl.columns:
        plt.plot(portfolio_pnl.index, portfolio_pnl[column], label=column, linewidth=2)
            
    plt.title('Portfolio Comparison: Top Pairs Out-of-Sample')
    plt.ylabel('Cumulative PnL ($)')
    plt.xlabel('Date')
    plt.axhline(0, color='black', linestyle='-', linewidth=1)
    plt.legend(loc='upper left')
    plt.tight_layout()
    print("Out-of-Sample Profit Summary:", flush=True)
    print(Cum_Profit, flush=True)
    print(f"\nMean Cumulative Profit of Top Pairs: ${Cum_Profit.mean().mean():.2f}", flush=True) # this tells us the average profit across the 10 pairs
    plt.show()




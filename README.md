# financial-python-projects
A few of my Python Projects
## 📁 [Multi-Period Binomial Black-Scholes](./Multi-Period_Binomial_Black-Scholes)
This code prices American put options and tells you when to early exefcise and also prices american call options at an increasing granularity (the model is split into more time periods) and then plots a graph showing that these converge to the analytical solution from the Black-Scholes equation

**Comparison of binomial model and Black-Schole prices as the number of periods increases:**
![Black-Scholes Model Output](./Multi-Period_Binomial_Black-Scholes/Multi-Period-Black-Scholes-approximation.png)

---

## 📁 [Statistical Arbitrage Backtester](./Statistical_Arbitrage_Backtester)
This uses a variety of statistical tests such as the Augmented Dickey-Fuller test and the Engle-Granger test to search 35 stocks for cointegrated pairs and then performs a statistical arbitrage strategy on the top 10 most cointegrated stocks and outputs the mean per-trade profit

**These graphs show the spread price for each pair, the rolling mean and the cumulative PnL throughout:**
![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_1_JPM&SAP.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_2_MA&NVDA.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_3_META&NOW.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_4_GS&NFLX.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_5_C&CVX.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_6_AXP&WDAY.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_7_ABDE&CRM.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_8_MA&V.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_9_MA&ORCL.png)

![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Spread_10_BAC&XOM.png)

**This graphs compares the overall PnL for each pair:**
![Arbitrage Backtest Results](./Statistical_Arbitrage_Backtester/Comparison_of_cumulative_PnL.png)


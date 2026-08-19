import numpy as np
import matplotlib.pyplot as plt
#Black Scholes Parametres
n=100 #periods
T=0.25 #years
S_0=100 #initial stock price
r=0.02 #risk free rate
sigma=0.3 #volatility
c=0.01 #cost of dividends

#Callibrated multi period binomial tree parameters
R=np.exp(r*T/n) #growth factor
u=np.exp(sigma*np.sqrt(T/n)) #up factor
d=1/u #down factor
K=110 #strike price
q=(np.exp((r-c)*(T/n))-d)/(u-d) #risk neutral probability

import pandas as pd

#Ex-dividend stock price tree

df1= pd.DataFrame(np.zeros((n+1,n+1), dtype=float),index=range(n+1),columns=range(n+1))

for i in range(n+1):
    for j in range(i+1):
        df1.iloc[n-j,i]=S_0*(u**(j))*(d**(i-j))
print("Ex-dividend stock price tree")
print(df1)

#American Put Option Price Tree

df3= pd.DataFrame(np.zeros((n+1,n+1), dtype=float),index=range(n+1),columns=range(n+1))

for i in range(n+1):
    df3.iloc[n-i,n]=max(0.0,float(K)-float(df1.iloc[n-i,n]))

for i in range(n-1,-1,-1):
    for j in range(i+1):
        df3.iloc[n-j,i]=max(max(0.0,float(K)-float(df1.iloc[n-j,i])),float((q*df3.iloc[n-j-1,i+1]+(1-q)*df3.iloc[n-j,i+1])/R))
print("American Put Option Price Tree")
print(df3)
print("The American Put Option Price is: $",df3.iloc[n,0])

#When to exercise the American Put Option
min_time={n+1}
for i in range(n+1):
    for j in range(i+1):
        if df3.iloc[n-j,i]==max(0.0,float(K)-float(df1.iloc[n-j,i])):
            min_time.add(i)

print("The American Put Option can be exercised after a minimum of", min(min_time),"periods")

#American Call Option Price Tree for various granularities of the binomial tree (N values)
Nvalues = [15,30,45,60,75,90,130,170,250,310,390,480,600,850]
prices = {}
for N in Nvalues:
    n=N #periods
    T=0.25 #years
    S_0=100 #initial stock price
    r=0.02 #risk free rate
    sigma=0.3 #volatility
    c=0.01 #cost of dividends

    #Callibrated multi period binomial tree parameters
    R=np.exp(r*T/n) #growth factor
    u=np.exp(sigma*np.sqrt(T/n)) #up factor
    d=1/u #down factor
    K=110 #strike price
    q=(np.exp((r-c)*(T/n))-d)/(u-d) #risk neutral probability
    df4= pd.DataFrame(np.zeros((N+1,N+1), dtype=float),index=range(N+1),columns=range(N+1))

    for i in range(N+1):
        for j in range(i+1):
            df4.iloc[N-j,i]=S_0*(u**(j))*(d**(i-j))
    print("Ex-dividend stock price tree")
    print(df4)

    df5= pd.DataFrame(np.zeros((N+1,N+1), dtype=float),index=range(N+1),columns=range(N+1))

    for i in range(N+1):
        df5.iloc[N-i,N]=max(0.0,float(df4.iloc[N-i,N])-float(K))

    for i in range(N-1,-1,-1):
        for j in range(i+1):
            df5.iloc[N-j,i]=max(max(0.0,float(df4.iloc[N-j,i])-float(K)),float((q*df5.iloc[N-j-1,i+1]+(1-q)*df5.iloc[N-j,i+1])/R))
    prices[N] = df5.iloc[N,0]
    
from scipy.stats import norm
d1=(np.log(S_0/K)+(r-c+0.5*sigma**2)*T)/(sigma*np.sqrt(T))
d2=d1-sigma*np.sqrt(T)
N_d1 = norm.cdf(d1)
N_d2=norm.cdf(d2)
BS_price_call = S_0*np.exp(-c*T)*N_d1-K*np.exp(-r*T)*N_d2
print('The American call option priced with the Black Scholes Formula is: $', BS_price_call)

print("American Call Option Price Tree")
print(df5)
print(f"The American Call Option Price for {Nvalues[-1]} periods is: $",df5.iloc[Nvalues[-1],0])

option_prices = list(prices.values())

plt.plot(Nvalues, option_prices, marker='o', label='Binomial American call price')
plt.axhline(BS_price_call, color='red', linestyle='--', label='Black-Scholes price')

plt.xlabel('Number of periods (N)')
plt.ylabel('Price')
plt.title('American call price by number of periods')
plt.legend()
plt.grid(True)
plt.show()
import pandas as pd
import numpy as np

np.random.seed(42)
n = 1500

cities = {
    'Austin, TX':      {'base': 520000, 'sqft_base': 1900, 'growth': 0.12},
    'Phoenix, AZ':     {'base': 390000, 'sqft_base': 1800, 'growth': 0.09},
    'Denver, CO':      {'base': 560000, 'sqft_base': 1750, 'growth': 0.08},
    'Nashville, TN':   {'base': 450000, 'sqft_base': 1850, 'growth': 0.10},
    'Charlotte, NC':   {'base': 370000, 'sqft_base': 1950, 'growth': 0.07},
    'Raleigh, NC':     {'base': 400000, 'sqft_base': 1800, 'growth': 0.09},
    'Tampa, FL':       {'base': 360000, 'sqft_base': 1700, 'growth': 0.11},
    'Seattle, WA':     {'base': 780000, 'sqft_base': 1600, 'growth': 0.06},
}

property_types = ['Single Family', 'Condo', 'Townhouse', 'Multi-Family']
type_multipliers = {'Single Family': 1.0, 'Condo': 0.75, 'Townhouse': 0.88, 'Multi-Family': 1.15}

rows = []
city_list = list(cities.keys())
city_probs = [0.18, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.07]

for i in range(n):
    city = np.random.choice(city_list, p=city_probs)
    cfg = cities[city]
    ptype = np.random.choice(property_types, p=[0.55, 0.20, 0.15, 0.10])
    mult = type_multipliers[ptype]

    bedrooms = np.random.choice([1,2,3,4,5], p=[0.05, 0.20, 0.40, 0.25, 0.10])
    bathrooms = round(np.random.choice([1, 1.5, 2, 2.5, 3, 3.5, 4], p=[0.08,0.10,0.30,0.18,0.20,0.09,0.05]), 1)
    sqft = int(np.random.normal(cfg['sqft_base'] * (0.7 + bedrooms * 0.15), 250))
    sqft = max(500, min(sqft, 5000))

    year_built = int(np.random.choice(range(1950, 2024), p=np.concatenate([
        np.linspace(0.002, 0.010, 37),
        np.linspace(0.010, 0.022, 37)
    ]) / np.sum(np.concatenate([np.linspace(0.002, 0.010, 37), np.linspace(0.010, 0.022, 37)]))))

    age = 2024 - year_built
    age_discount = max(0.70, 1.0 - age * 0.003)

    list_year = np.random.choice([2021, 2022, 2023, 2024], p=[0.15, 0.25, 0.35, 0.25])
    appreciation = (1 + cfg['growth']) ** (list_year - 2020)

    price = int(cfg['base'] * mult * (sqft / cfg['sqft_base']) * age_discount * appreciation * np.random.normal(1.0, 0.08))
    price = max(80000, price)

    days_on_market = int(np.random.exponential(22)) + 1
    days_on_market = min(days_on_market, 180)

    garage = np.random.choice([0, 1, 2, 3], p=[0.15, 0.25, 0.45, 0.15])
    pool = np.random.choice([0, 1], p=[0.72, 0.28])
    hoa_fee = int(np.random.choice([0, np.random.randint(50, 600)], p=[0.55, 0.45]))

    zestimate = int(price * np.random.normal(1.0, 0.04))
    price_per_sqft = round(price / sqft, 2)

    # inject a few realistic missing values
    if np.random.rand() < 0.04:
        hoa_fee = np.nan
    if np.random.rand() < 0.02:
        year_built = np.nan

    rows.append({
        'listing_id': f'ZL{100000+i}',
        'city': city,
        'property_type': ptype,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'sqft': sqft,
        'year_built': year_built,
        'garage_spaces': garage,
        'has_pool': pool,
        'hoa_monthly_fee': hoa_fee,
        'list_price': price,
        'zestimate': zestimate,
        'price_per_sqft': price_per_sqft,
        'days_on_market': days_on_market,
        'list_year': list_year,
    })

df = pd.DataFrame(rows)
df.to_csv('/home/claude/zillow_listings.csv', index=False)
print(f"Dataset created: {df.shape}")
print(df.dtypes)
print(df.head(3))

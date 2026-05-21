import pandas as pd
import numpy as np

from yahooquery import Ticker
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import warnings
warnings.filterwarnings('ignore')


def fetch_stock_data(symbol):
    """Fetch historical stock data using yahooquery"""

    try:
        ticker = Ticker(symbol)

        # Fetch historical data
        df = ticker.history(period='2y')

        if df.empty:
            raise ValueError(f"No data found for symbol '{symbol}'")

        # Reset index because yahooquery returns multi-index
        df = df.reset_index()

        # Keep required columns
        df = df[['date', 'open', 'high', 'low', 'close', 'volume']]

        # Rename columns
        df.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']

        # Set Date index
        df.set_index('Date', inplace=True)

        # Feature engineering
        df['Returns'] = df['Close'].pct_change()

        # Remove missing values
        df.dropna(inplace=True)

        return df

    except Exception as e:
        raise ValueError(f"Failed to fetch data for symbol '{symbol}': {e}")


def engineer_features(df, lags=3):
    data = df.copy()

    for i in range(1, lags + 1):
        data[f'lag_{i}'] = data['Close'].shift(i)
        data[f'ma_{i}'] = data['Close'].rolling(window=i).mean()

    data.dropna(inplace=True)

    X = data[
        [f'lag_{i}' for i in range(1, lags + 1)] +
        ['Volume', 'Returns']
    ]

    y = data['Close']

    return X, y, data


def train_and_predict(symbol, horizon=10):

    # Fetch data
    df = fetch_stock_data(symbol)

    # Create features
    X, y, full_data = engineer_features(df)

    # Train-test split
    split_idx = int(len(X) * 0.8)

    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    # Scale data
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Linear Regression Model
    lr = LinearRegression()

    lr.fit(X_train_scaled, y_train)

    lr_pred = lr.predict(X_test_scaled)

    lr_metrics = (
        mean_absolute_error(y_test, lr_pred),
        np.sqrt(mean_squared_error(y_test, lr_pred)),
        r2_score(y_test, lr_pred)
    )

    # Random Forest Model
    rf = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    rf.fit(X_train_scaled, y_train)

    rf_pred = rf.predict(X_test_scaled)

    rf_metrics = (
        mean_absolute_error(y_test, rf_pred),
        np.sqrt(mean_squared_error(y_test, rf_pred)),
        r2_score(y_test, rf_pred)
    )

    # Select Best Model
    best_model = (
        'RandomForest'
        if rf_metrics[2] > lr_metrics[2]
        else 'LinearRegression'
    )

    model = rf if best_model == 'RandomForest' else lr

    metrics_vals = (
        rf_metrics
        if best_model == 'RandomForest'
        else lr_metrics
    )

    metrics = {
        'mae': metrics_vals[0],
        'rmse': metrics_vals[1],
        'r2': metrics_vals[2]
    }

    # Future prediction
    last_features = X.iloc[-1].values.reshape(1, -1).copy()  # ✅ Added .copy()

    predicted = []

    current_close = full_data['Close'].iloc[-1]

    for i in range(horizon):

        pred_val = model.predict(
            scaler.transform(last_features)
        )[0]

        predicted.append(pred_val)

        # Update lag values
        last_features[0, :-2] = np.roll(
            last_features[0, :-2],
            1
        )

        last_features[0, 0] = pred_val

        # Simulated volume decay
        last_features[0, -2] = (
            full_data['Volume'].iloc[-1] * 0.95
        )

        # Update returns
        last_features[0, -1] = (
            (pred_val - current_close) / current_close
            if current_close != 0 else 0
        )

        current_close = pred_val

    # Confidence logic
    confidence = max(
        0.95 - (horizon * 0.03),
        0.60
    )

    trend_up = predicted[-1] > predicted[0]

    volatility = (
        metrics['rmse'] / np.mean(y_test) * 100
    )

    rec = (
        "BUY"
        if trend_up and volatility < 2.5
        else "HOLD"
        if volatility < 2.5
        else "CAUTION/SELL"
    )

    return {
        'model': best_model,
        'metrics': metrics,
        'predicted': [
            round(float(p), 2)
            for p in predicted
        ],
        'actual_history': [
            round(float(x), 2)
            for x in y_test.values[-horizon:]
        ],
        'confidence': round(confidence, 3),
        'recommendation': rec
    }


# Example Usage
if __name__ == "__main__":

    symbol = input("Enter Stock Symbol: ")

    result = train_and_predict(
        symbol=symbol,
        horizon=10
    )

    print("\n========== STOCK PREDICTION ==========")

    print(f"\nBest Model: {result['model']}")

    print("\nMetrics:")
    print(f"MAE  : {result['metrics']['mae']:.2f}")
    print(f"RMSE : {result['metrics']['rmse']:.2f}")
    print(f"R2   : {result['metrics']['r2']:.2f}")

    print("\nPredicted Prices:")
    print(result['predicted'])

    print("\nConfidence:")
    print(result['confidence'])

    print("\nRecommendation:")
    print(result['recommendation'])
# Stock Prediction System – Project Information

## 📖 Overview
The **AI‑Based Stock Price Prediction System** is a full‑stack web application that provides short‑term (10‑20 days) forecasts for a curated list of US and Indian stocks. It combines a Flask backend, a SQLite database, and machine‑learning models (Linear Regression and Random Forest) to generate predictions, confidence scores, and actionable recommendations. The UI follows a modern glassmorphism design with interactive dashboards powered by Plotly.js.

## 🛠️ Tech Stack
- **Backend**: Python 3.11, Flask, Flask‑Login, SQLAlchemy
- **Database**: SQLite (embedded, easy to deploy)
- **ML / Data**: `yahooquery` for data retrieval, `pandas`, `numpy`, `scikit‑learn`
- **Frontend**: HTML5, CSS (glassmorphism, dark theme), Jinja2 templates, Plotly.js for charts
- **Utilities**: `werkzeug` for password hashing, custom utils for CSV export and AI‑generated insights

## 📂 Repository Structure
```
StockPredictionSystem/
├─ app.py                 # Flask application entry point & route definitions
├─ ml_engine.py           # Data fetching, feature engineering, model training/prediction
├─ models.py              # SQLAlchemy ORM definitions (User, StockPrediction)
├─ utils.py               # Helper functions (formatting, CSV export, AI insights)
├─ requirements.txt       # Python dependencies
├─ README.md              # High‑level project description
├─ PROJECT_INFO.md        # **This** document – detailed project info
├─ static/                # CSS, JS, images (charts, icons)
└─ templates/             # Jinja2 HTML templates (auth, dashboard, predict)
```

## ⚙️ Setup & Installation
1. **Clone the repository** (already on your machine).
2. **Create a virtual environment** and activate it:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure environment variables** (optional):
   - `DATABASE_URL` – defaults to `sqlite:///stock_predictions.db`
   - `SECRET_KEY` – Flask secret, defaults to a hard‑coded fallback
5. **Run the application**:
   ```bash
   python app.py
   ```
6. Open your browser at `http://127.0.0.1:5001` (or the port set in `PORT`).

## 🚀 Usage Workflow
1. **Register / Login** – secure authentication via Flask‑Login.
2. **Navigate to Dashboard** – view recent predictions stored in the DB.
3. **Make a Prediction** – select a ticker and horizon (days). The system:
   - Fetches 2‑year historical data with `yahooquery`.
   - Engineers lag & moving‑average features.
   - Splits data (80/20) and scales it.
   - Trains Linear Regression **and** Random Forest models.
   - Picks the model with the higher `R²` score.
   - Generates future prices, a confidence score, and a recommendation (`BUY / HOLD / CAUTION/SELL`).
4. **Export CSV** – download the actual vs. predicted price series.

## 📡 API Endpoints (Flask Routes)
| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/` | Redirects to login or dashboard based on authentication |
| `GET/POST` | `/login` | User login form and authentication |
| `GET/POST` | `/signup` | New user registration |
| `GET` | `/logout` | Log out the current user |
| `GET` | `/dashboard` | Show recent predictions for the logged‑in user |
| `GET/POST` | `/predict` | Form to select ticker & horizon, returns prediction result |
| `GET` | `/export_csv/<int:pred_id>` | Download CSV of a specific prediction (owner‑only) |

## 🧠 Machine‑Learning Details
- **Feature Engineering** – lags (1‑3 days), moving averages, volume, daily returns.
- **Models**:
  - *Linear Regression* – fast baseline.
  - *Random Forest* – ensemble of 100 trees, generally higher `R²`.
- **Metrics** – MAE, RMSE, R² (reported to the user).
- **Confidence** – starts at 0.95 and degrades with horizon (`0.95 - horizon*0.03`, min 0.60).
- **Recommendation Logic** – based on trend direction and volatility (`RMSE / mean(y_test) * 100`).

## 🎨 UI / UX Design
- Dark‑mode layout with glass‑styled cards.
- Interactive Plotly charts for historical vs. predicted price visualisation.
- Responsive design for desktop and tablets.
- Real‑time toast notifications for success/error messages.

## 📦 Future Enhancements (Ideas)
- Add more sophisticated models (LSTM, Prophet) for longer‑term forecasts.
- Support user‑specific watchlists stored in the database.
- Integrate a real‑time data streaming service for live updates.
- Deploy to a cloud platform (Docker + Kubernetes) with PostgreSQL.
- Implement role‑based access (admin, analyst).

---
*Generated on 2026‑05‑20 by Antigravity (GPT‑OSS 120B).*

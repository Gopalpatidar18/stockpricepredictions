from flask import Flask, render_template, request, redirect, url_for, flash, make_response


from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, StockPrediction
from ml_engine import train_and_predict
from utils import format_metrics, generate_ai_insights, export_to_csv
import os, json

app = Flask(__name__)

# Register a custom Jinja filter to parse JSON strings in templates
@app.template_filter('fromjson')
def fromjson_filter(value):
    """Convert a JSON string to a Python object for use in Jinja templates."""
    try:
        return json.loads(value)
    except Exception:
        return {}

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///stock_predictions.db')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'supersecretkey')

# pyrefly: ignore [missing-import]
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
# (kept – imports Flask‑Login after the config)
db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user and check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials', 'error')
    return render_template('auth/login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = generate_password_hash(request.form.get('password'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
        else:
            new_user = User(email=email, username=username, password=password)
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            flash('Account created!', 'success')
            return redirect(url_for('dashboard'))
    return render_template('auth/signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    recent_preds = StockPrediction.query.filter_by(user_id=current_user.id).order_by(StockPrediction.created_at.desc()).limit(5).all()
    return render_template('dashboard.html', recent_preds=recent_preds)

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    symbols = ['AAPL','TSLA','MSFT','AMZN','NVDA','META','GOOG','NFLX','AMD','INTC',
               'RELIANCE.NS','TCS.NS','INFY.NS','HDFCBANK.NS','ICICIBANK.NS','SBIN.NS',
               'WIPRO.NS','ITC.NS','LT.NS','BHARTIARTL.NS']
    if request.method == 'POST':
        symbol = request.form.get('symbol')
        horizon = int(request.form.get('horizon', 10))
        try:
            result = train_and_predict(symbol, horizon)
            result['metrics'] = format_metrics(result['metrics'])
            new_pred = StockPrediction(user_id=current_user.id, symbol=symbol, horizon=horizon,
                                       model_used=result['model'], predicted_prices=json.dumps(result['predicted']),
                                       actual_prices=json.dumps(result['actual_history']), accuracy_metrics=json.dumps(result['metrics']),
                                       confidence_score=result['confidence'], recommendation=result['recommendation'])
            db.session.add(new_pred)
            db.session.commit()
            insights = generate_ai_insights(symbol, result)
            return render_template('predict.html', symbols=symbols, symbol=symbol, horizon=horizon, 
                                   result=result, insights=insights, show_result=True)
        except Exception as e:
            flash(f"Error: {str(e)}", 'error')
    return render_template('predict.html', symbols=symbols)

@app.route('/export_csv/<int:pred_id>')
@login_required
def export_csv(pred_id):
    pred = StockPrediction.query.get_or_404(pred_id)
    if pred.user_id != current_user.id: return redirect(url_for('dashboard'))
    data = {'actual_history': json.loads(pred.actual_prices), 'predicted': json.loads(pred.predicted_prices)}
    response = make_response(export_to_csv(data))
    response.headers["Content-Disposition"] = f"attachment; filename={pred.symbol}_prediction.csv"
    response.headers["Content-type"] = "text/csv"
    return response

# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#     app.run(debug=True, host='0.0.0.0', port=int(os.getenv('PORT', 5001)))
import os

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )
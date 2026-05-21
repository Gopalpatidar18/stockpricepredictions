import csv
from io import StringIO

def format_metrics(metrics):
    return {k: round(float(v), 4) for k, v in metrics.items()}

def generate_ai_insights(symbol, prediction_data):
    pred_start = prediction_data['predicted'][0]
    pred_end = prediction_data['predicted'][-1]
    change_pct = ((pred_end - pred_start) / pred_start) * 100

    insights = []
    if change_pct > 2:
        insights.append("📈 Strong upward momentum expected over the prediction horizon.")
    elif change_pct < -2:
        insights.append("📉 Bearish trend detected. Risk mitigation recommended.")
    else:
        insights.append("⚖️ Stock is likely to consolidate within current range.")

    insights.append(f"📊 Volatility index: {round(prediction_data['metrics']['rmse'], 2)} (Lower is more stable)")
    insights.append(f"🤖 Model used: {prediction_data['model']} with R² = {prediction_data['metrics']['r2']}")
    insights.append(f"🎯 AI Confidence: {prediction_data['confidence']*100}%")
    return insights

def export_to_csv(data):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Day', 'Actual', 'Predicted'])
    for i, (act, pred) in enumerate(zip(data['actual_history'], data['predicted'])):
        writer.writerow([i+1, act, pred])
    output.seek(0)
    return output.getvalue()

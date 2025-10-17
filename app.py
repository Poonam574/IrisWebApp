from flask import Flask, render_template, request
import matplotlib.pyplot as plt
import io, base64

app = Flask(__name__)

# === Investment Data & Assumptions ===
# Average monthly returns in %
investment_types = {
    "Mutual Funds": 1.0,   # 1% monthly
    "Stocks": 2.0,         # 2% monthly
    "Real Estate": 0.8,    # 0.8% monthly
    "Crypto": 5.0,         # 5% monthly
    "Credit Card": 0.5     # 0.5% monthly
}

# === Plot functions ===
def plot_investment_pie(invest_amount, profit, title):
    labels = ['Invested Amount', 'Expected Profit']
    sizes = [invest_amount, profit]
    colors = ['skyblue', 'orange']
    fig, ax = plt.subplots(figsize=(5,5))
    ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    ax.set_title(title)
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode()
    plt.close(fig)
    return img_base64

def plot_investment_bar(invest_amount, profit, title):
    labels = ['Invested Amount', 'Expected Profit']
    values = [invest_amount, profit]
    colors = ['skyblue', 'orange']
    fig, ax = plt.subplots(figsize=(5,5))
    ax.bar(labels, values, color=colors)
    ax.set_title(title)
    ax.set_ylabel("₹ Amount")
    for i, v in enumerate(values):
        ax.text(i, v + (max(values)*0.01), f"₹{v}", ha='center', fontweight='bold')
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode()
    plt.close(fig)
    return img_base64

# === Home Page ===
@app.route("/")
def home():
    news = [
        "💡 Tip: Always diversify your investments!",
        "📈 Stocks can grow faster, but Real Estate is safer.",
        "💳 Use Credit Card wisely to maximize rewards!"
    ]
    news_text = " &nbsp;&nbsp; ".join(news)
    return render_template("index.html", news_text=news_text)

# === Predict Route ===
@app.route("/predict", methods=["POST"])
def predict():
    salary = float(request.form["salary"])
    target_profit = float(request.form["goal"])
    invest_type = request.form.get("investment_type")
    cc_amount = request.form.get("cc_amount")
    cc_interest = request.form.get("cc_interest")

    # === Required Investment to reach target profit ===
    monthly_return = investment_types[invest_type] / 100
    required_invest = target_profit / (monthly_return * 12)
    if required_invest > salary:
        note = "⚠ You cannot reach target profit with this salary and investment type in 1 year."
        invest_amount = salary
    else:
        note = ""
        invest_amount = required_invest

    estimated_profit = invest_amount * monthly_return * 12
    remaining_salary = salary - invest_amount

    # Credit Card special calculation
    profit_cc = 0
    interest_cost = 0
    net_profit_cc = 0
    if invest_type == "Credit Card" and cc_amount and cc_interest:
        monthly_invest_cc = float(cc_amount)
        interest_rate = float(cc_interest) / 100 / 12
        profit_cc = monthly_invest_cc * 0.005 * 12
        interest_cost = monthly_invest_cc * interest_rate * 12
        net_profit_cc = profit_cc - interest_cost

    # Best investment suggestion (max achievable profit)
    best_option = {}
    best_profit = 0
    for key, rate in investment_types.items():
        monthly_return_key = rate / 100
        invest_amt = min(salary, target_profit / (monthly_return_key * 12))
        profit = invest_amt * monthly_return_key * 12
        if profit > best_profit:
            best_profit = profit
            best_option = {"type": key, "invest_amount": round(invest_amt,2), "profit": round(profit,2)}

    # Add Credit Card if entered
    if cc_amount and cc_interest:
        cc_amt = float(cc_amount)
        cc_rate = float(cc_interest)/100/12
        cc_profit_calc = cc_amt * 0.005 * 12 - cc_amt*cc_rate*12
        if cc_profit_calc > best_profit:
            best_option = {"type": "Credit Card", "invest_amount": round(cc_amt,2), "profit": round(cc_profit_calc,2)}

    return render_template("result.html",
        salary=salary,
        goal=target_profit,
        invest_amount=round(invest_amount,2),
        remaining_salary=round(remaining_salary,2),
        invest_type=invest_type,
        estimated_profit=round(estimated_profit,2),
        note=note,
        profit_cc=round(profit_cc,2),
        interest_cost=round(interest_cost,2),
        net_profit_cc=round(net_profit_cc,2),
        best_option=best_option
    )
@app.route("/ai_chart/<float:salary>/<float:goal>")
def ai_chart(salary, goal):
    # Pick the best AI suggested investment
    best_investment = max(investment_types.items(), key=lambda x: x[1])[0]  # highest monthly return

    monthly_return = investment_types[best_investment] / 100
    invest_amount = min(goal/12, salary)
    estimated_profit = invest_amount * monthly_return * 12

    img = plot_investment_pie(invest_amount, estimated_profit, f"AI Prediction: {best_investment}")
    return f'<img src="data:image/png;base64,{img}"/> <br><a href="/">Back</a>'

@app.route("/best_chart/<float:salary>/<float:goal>")
def best_chart(salary, goal):
    best_option = {}
    best_profit = 0
    for key, rate in investment_types.items():
        monthly_return_key = rate / 100
        invest_amt = min(goal / (monthly_return_key*12), salary)
        profit = invest_amt * monthly_return_key * 12
        if profit > best_profit:
            best_profit = profit
            best_option = {"type": key, "invest_amount": round(invest_amt,2), "profit": round(profit,2)}
    img = plot_investment_bar(best_option["invest_amount"], best_option["profit"], f"Best Investment: {best_option['type']}")
    return f'<img src="data:image/png;base64,{img}"/> <br><a href="/">Back</a>'

if __name__ == "__main__":
    app.run(debug=True)

from flask import Flask, render_template, request, send_file
import io
from xhtml2pdf import pisa

app = Flask(__name__)

# -------------------------------
# Comparison Function
# -------------------------------
def compare_case_studies(case1, case2):
    keywords = {
        "Scrum": ["scrum", "sprint", "backlog"],
        "Kanban": ["kanban", "board", "flow"],
        "Iterations": ["iteration", "cycle", "sprint"],
        "Feedback": ["feedback", "review", "retrospective"],
        "Collaboration": ["team", "collaboration", "communication"],
        "Delivery Speed": ["fast", "quick", "rapid", "speed"],
        "Adaptability": ["adapt", "change", "flexible"]
    }

    results = {}
    descriptions = []

    for key, terms in keywords.items():
        c1_score = sum(1 for word in terms if word in case1.lower())
        c2_score = sum(1 for word in terms if word in case2.lower())
        results[key] = (c1_score, c2_score)

        if c1_score > c2_score:
            descriptions.append(f"For **{key}**, Case Study 1 performs better.")
        elif c2_score > c1_score:
            descriptions.append(f"For **{key}**, Case Study 2 performs better.")
        else:
            descriptions.append(f"For **{key}**, both Case Studies perform equally.")

    return results, descriptions


def decide_best(comparison):
    score1, score2 = 0, 0
    for _, value in comparison.items():
        if value[0] > value[1]:
            score1 += 1
        elif value[1] > value[0]:
            score2 += 1

    if score1 > score2:
        return "📌 Conclusion: Case Study 1 is better overall ✅"
    elif score2 > score1:
        return "📌 Conclusion: Case Study 2 is better overall ✅"
    else:
        return "📌 Conclusion: Both Case Studies perform equally ⚖️"


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/compare', methods=['POST'])
def compare():
    case1 = request.form['case1']
    case2 = request.form['case2']

    results, descriptions = compare_case_studies(case1, case2)
    conclusion = decide_best(results)

    return render_template('result.html',
                           case1=case1,
                           case2=case2,
                           descriptions=descriptions,
                           conclusion=conclusion)


@app.route('/download_pdf', methods=['POST'])
def download_pdf():
    case1 = request.form['case1']
    case2 = request.form['case2']
    results, descriptions = compare_case_studies(case1, case2)
    conclusion = decide_best(results)

    html = render_template("pdf_template.html",
                           case1=case1,
                           case2=case2,
                           descriptions=descriptions,
                           conclusion=conclusion)

    result = io.BytesIO()
    pisa.CreatePDF(io.StringIO(html), dest=result)
    result.seek(0)

    return send_file(result, mimetype="application/pdf",
                     download_name="comparison_result.pdf", as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)

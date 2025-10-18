# ai_functions.py
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from environment
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize client (only if key exists)
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


def simple_explanation(principal: float, rate_percent: float, years: float, n: int,
                       contribution: float, final_amount: float, total_interest: float) -> str:
    """Fallback text-only explanation without AI."""
    growth = final_amount - principal
    apy_est = ((final_amount / principal) ** (1 / (years if years > 0 else 1)) - 1) * 100 if principal > 0 and years > 0 else 0.0

    parts = [
        f"Principal: ₹{principal:,.2f}",
        f"Annual rate: {rate_percent:.2f}%",
        f"Compounded: {n} times/year",
        f"Years: {years}",
        f"Periodic contribution per period: ₹{contribution:,.2f}",
        f"Final amount: ₹{final_amount:,.2f}",
        f"Total interest earned: ₹{total_interest:,.2f}",
        f"Approx. annualized growth (geometric): {apy_est:.2f}%"
    ]

    insights = []
    if total_interest <= 0:
        insights.append("No interest gained — check rate or time.")
    if years < 1 and rate_percent <= 0:
        insights.append("Short term or non-positive rate; growth minimal.")
    if contribution > 0:
        insights.append("Regular contributions boosted the final value substantially.")
    else:
        if years >= 10 and rate_percent >= 5:
            insights.append("Long-term compounding is powerful — consider staying invested.")

    return "\n".join(parts) + "\n\nInsights:\n- " + "\n- ".join(insights)


def ai_explain(principal: float, rate_percent: float, years: float, n: int,
               contribution: float, final_amount: float, total_interest: float) -> str:
    """Use OpenAI if API key present; otherwise fallback to simple_explanation."""
    if client is None:
        return simple_explanation(principal, rate_percent, years, n, contribution, final_amount, total_interest)

    prompt = f"""
You are a concise finance assistant. Explain the following compound interest result in 4 parts:
1) A one-sentence summary of the result.
2) 3–6 bullet insights (e.g., on contributions, compounding, or long-term growth).
3) A simple 'what if' example (e.g., increasing contribution by 10%).
4) A risk/assumption note.

Data:
- Principal: {principal}
- Annual rate (%): {rate_percent}
- Years: {years}
- Compounding per year: {n}
- Contribution per period: {contribution}
- Final amount: {final_amount}
- Total interest: {total_interest}

Return plain text only.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=400
     # new SDK uses max_output_tokens, not max_tokens
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        fallback = simple_explanation(principal, rate_percent, years, n, contribution, final_amount, total_interest)
        return f"(OpenAI failed: {e})\n\nFallback explanation:\n{fallback}"

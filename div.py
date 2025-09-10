import streamlit as st
import datetime
import json
from typing import Dict, Tuple

class CreditScoreCalculator:
    def __init__(self):
        self.weights = {
            'payment_history': 0.40,      # 40%
            'credit_utilization': 0.35,   # 35%
            'credit_age': 0.15,           # 15%
            'total_accounts': 0.10        # 10%
        }
        self.min_score = 300
        self.max_score = 850

    def calculate_payment_history_score(self, total_accounts, missed_payments, bankruptcies, late_payments):
        if total_accounts == 0:
            return 0
        base_score = 100
        missed_payment_penalty = (missed_payments / total_accounts) * 40
        late_payment_penalty = (late_payments / total_accounts) * 20
        bankruptcy_penalty = bankruptcies * 30
        score = base_score - missed_payment_penalty - late_payment_penalty - bankruptcy_penalty
        return max(0, min(100, score))

    def calculate_credit_utilization_score(self, total_credit_used, total_credit_available):
        if total_credit_available <= 0:
            return 0
        utilization_ratio = (total_credit_used / total_credit_available) * 100
        if utilization_ratio <= 10:
            return 100
        elif utilization_ratio <= 30:
            return 90 - (utilization_ratio - 10) * 1.5
        elif utilization_ratio <= 50:
            return 60 - (utilization_ratio - 30) * 1.5
        elif utilization_ratio <= 70:
            return 30 - (utilization_ratio - 50) * 1
        else:
            return max(0, 10 - (utilization_ratio - 70) * 0.5)

    def calculate_credit_age_score(self, oldest_account_months, average_account_age_months):
        oldest_score = min(50, oldest_account_months / 2)
        average_score = min(50, average_account_age_months / 2)
        return oldest_score + average_score

    def calculate_total_accounts_score(self, num_accounts, credit_mix_diversity):
        if num_accounts < 2:
            account_score = num_accounts * 20
        elif num_accounts <= 10:
            account_score = 40 + (num_accounts - 2) * 7.5
        else:
            account_score = 100 - (num_accounts - 10) * 2
        diversity_score = min(30, credit_mix_diversity * 5)
        total_score = account_score * 0.7 + diversity_score
        return max(0, min(100, total_score))

    def calculate_credit_score(self, payment_data, utilization_data, age_data, accounts_data):
        payment_score = self.calculate_payment_history_score(
            payment_data['total_accounts'],
            payment_data['missed_payments'],
            payment_data['bankruptcies'],
            payment_data['late_payments']
        )
        utilization_score = self.calculate_credit_utilization_score(
            utilization_data['total_used'],
            utilization_data['total_available']
        )
        age_score = self.calculate_credit_age_score(
            age_data['oldest_account_months'],
            age_data['average_age_months']
        )
        accounts_score = self.calculate_total_accounts_score(
            accounts_data['num_accounts'],
            accounts_data['credit_mix_diversity']
        )
        weighted_score = (
            payment_score * self.weights['payment_history'] +
            utilization_score * self.weights['credit_utilization'] +
            age_score * self.weights['credit_age'] +
            accounts_score * self.weights['total_accounts']
        )
        final_score = int(self.min_score + (weighted_score / 100) * (self.max_score - self.min_score))
        breakdown = {
            'payment_history': {
                'score': payment_score,
                'weight': self.weights['payment_history']
            },
            'credit_utilization': {
                'score': utilization_score,
                'weight': self.weights['credit_utilization']
            },
            'credit_age': {
                'score': age_score,
                'weight': self.weights['credit_age']
            },
            'total_accounts': {
                'score': accounts_score,
                'weight': self.weights['total_accounts']
            },
            'final_score': final_score
        }
        return final_score, breakdown

    def get_score_interpretation(self, score: int) -> str:
        if score >= 800:
            return "✅ Excellent (800-850): Best rates and terms"
        elif score >= 740:
            return "👍 Very Good (740-799): Good rates"
        elif score >= 670:
            return "🙂 Good (670-739): Most products available"
        elif score >= 580:
            return "😐 Fair (580-669): Higher interest rates likely"
        else:
            return "❌ Poor (300-579): Difficult to get approved"

# ---------------- STREAMLIT APP ----------------
def main():
    st.set_page_config(page_title="Credit Score Calculator", layout="centered")
    st.title("📊 Credit Score Calculator")
    st.write("Estimate your credit score based on **payment history, utilization, age, and accounts.**")

    calc = CreditScoreCalculator()

    # --- Payment History ---
    st.subheader("1️⃣ Payment History")
    total_accounts = st.number_input("Total Credit Accounts", min_value=0, value=5)
    missed_payments = st.number_input("Missed Payments (last 2 years)", min_value=0, value=0)
    late_payments = st.number_input("Late Payments (last 2 years)", min_value=0, value=1)
    bankruptcies = st.number_input("Bankruptcies", min_value=0, value=0)

    payment_data = {
        'total_accounts': total_accounts,
        'missed_payments': missed_payments,
        'bankruptcies': bankruptcies,
        'late_payments': late_payments
    }

    # --- Utilization ---
    st.subheader("2️⃣ Credit Utilization")
    total_credit_used = st.number_input("Total Credit Used (₹)", min_value=0.0, value=2500.0, step=100.0)
    total_credit_available = st.number_input("Total Credit Available (₹)", min_value=1.0, value=12000.0, step=100.0)

    utilization_data = {
        'total_used': total_credit_used,
        'total_available': total_credit_available
    }

    # --- Credit Age ---
    st.subheader("3️⃣ Credit Age")
    oldest_account_years = st.number_input("Oldest Account (years)", min_value=0.0, value=8.0, step=0.5)
    average_account_years = st.number_input("Average Account Age (years)", min_value=0.0, value=4.0, step=0.5)

    age_data = {
        'oldest_account_months': int(oldest_account_years * 12),
        'average_age_months': int(average_account_years * 12)
    }

    # --- Accounts ---
    st.subheader("4️⃣ Total Accounts & Mix")
    credit_mix_diversity = st.slider("Credit Mix Diversity (1-6 types)", 1, 6, 3)

    accounts_data = {
        'num_accounts': total_accounts,
        'credit_mix_diversity': credit_mix_diversity
    }

    if st.button("🔎 Calculate Credit Score"):
        final_score, breakdown = calc.calculate_credit_score(payment_data, utilization_data, age_data, accounts_data)

        st.success(f"🎯 Your Estimated Credit Score: **{final_score}**")
        st.write(calc.get_score_interpretation(final_score))

        st.subheader("📊 Breakdown by Factors")
        for factor, details in breakdown.items():
            if factor != "final_score":
                st.write(f"**{factor.replace('_', ' ').title()}** → {details['score']:.1f}/100 "
                         f"(Weight {details['weight']*100:.0f}%)")

if __name__ == "__main__":
    main()

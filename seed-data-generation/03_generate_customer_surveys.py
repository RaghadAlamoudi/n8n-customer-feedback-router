import pandas as pd
from datetime import datetime, timedelta
import random
import os

OUTPUT_PATH = "../data/customer_surveys.csv"

# (survey_type, score, feedback_text, category)
SURVEYS = [
    ("NPS", 2, "Too many ads and the hearts system is basically forcing me to pay.", "Monetization/Paywall"),
    ("NPS", 3, "App keeps crashing when I open a lesson.", "Bug/Technical"),
    ("NPS", 4, "Content difficulty jumps around too much between levels.", "Content/Curriculum Quality"),
    ("NPS", 9, "Really enjoy it, use it daily.", "Positive/No Action"),
    ("NPS", 1, "Charged me after I cancelled my subscription.", "Monetization/Paywall"),
    ("NPS", 6, "", "Uncategorized"),
    ("NPS", 10, "Best language app I've used.", "Positive/No Action"),
    ("NPS", 3, "Support never got back to me about my ticket.", "Customer Service"),
    ("NPS", 5, "fine i guess", "Uncategorized"),
    ("NPS", 2, "Speaking exercises never pick up my voice.", "Bug/Technical"),
    ("NPS", 8, "Good app, wish there were less ads.", "Monetization/Paywall"),
    ("NPS", 4, "Hard to find basic settings like streak freeze.", "UX/Usability"),
    ("NPS", 7, "", "Uncategorized"),
    ("NPS", 1, "Lost all my progress after the last update.", "Bug/Technical"),
    ("NPS", 9, "Love the gamification, keeps me motivated.", "Positive/No Action"),
    ("NPS", 3, "Feels like the app is designed to push subscriptions constantly.", "Monetization/Paywall"),
    ("NPS", 6, "n/a", "Uncategorized"),
    ("NPS", 2, "Waited weeks for a reply to my billing question.", "Customer Service"),
    ("NPS", 10, "", "Positive/No Action"),
    ("NPS", 5, "Some lessons feel repetitive after a while.", "Content/Curriculum Quality"),

    ("CSAT", 2, "Payment issue still not resolved after contacting support twice.", "Customer Service"),
    ("CSAT", 4, "Pretty happy overall, occasional ad annoyance.", "Monetization/Paywall"),
    ("CSAT", 1, "App froze on the loading screen for two days straight.", "Bug/Technical"),
    ("CSAT", 5, "Great experience, no complaints.", "Positive/No Action"),
    ("CSAT", 3, "Wish the courses had more practical everyday vocabulary.", "Content/Curriculum Quality"),
    ("CSAT", 2, "The app isn't very accessible with a screen reader.", "UX/Usability"),
    ("CSAT", 5, "", "Positive/No Action"),
    ("CSAT", 1, "Got charged for a plan I never signed up for.", "Monetization/Paywall"),
    ("CSAT", 3, "ok", "Uncategorized"),
    ("CSAT", 4, "Enjoying the new music feature.", "Positive/No Action"),
    ("CSAT", 2, "Audio doesn't play half the time during lessons.", "Bug/Technical"),
    ("CSAT", 3, "Ticket got closed without actually fixing my issue.", "Customer Service"),
    ("CSAT", 5, "Simple and effective, exactly what I needed.", "Positive/No Action"),
    ("CSAT", 2, "Too many taps required just to finish one lesson.", "UX/Usability"),
    ("CSAT", 4, "", "Uncategorized"),
]


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    random.seed(22)

    start_date = datetime(2024, 9, 1)
    rows = []
    for i, (survey_type, score, feedback, category) in enumerate(SURVEYS, start=1):
        submitted = start_date + timedelta(days=random.randint(0, 220))
        rows.append({
            "response_id": f"SUR-{2000+i}",
            "survey_type": survey_type,
            "score": score,
            "feedback_text": feedback,
            "category": category,
            "submitted_at": submitted.strftime("%Y-%m-%d"),
        })

    df = pd.DataFrame(rows).sort_values("submitted_at").reset_index(drop=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT_PATH}")
    print(df["survey_type"].value_counts())
    print(df["category"].value_counts())


if __name__ == "__main__":
    main()

import pandas as pd
from datetime import datetime, timedelta
import random
import os

OUTPUT_PATH = "../data/support_tickets.csv"

# (subject, description, category, priority)
TICKETS = [
    # Monetization/Paywall
    ("Charged for subscription I cancelled", "I cancelled my Super Duolingo plan last month but was charged again on my card this week. Please refund immediately.", "Monetization/Paywall", "High"),
    ("Free trial converted without warning", "I signed up for the 7 day free trial and was charged the full annual price two days early. This needs to be reversed.", "Monetization/Paywall", "High"),
    ("Lifetime purchase no longer honored", "I bought a lifetime subscription years ago and the app is now asking me to pay again. My account should still show lifetime access.", "Monetization/Paywall", "Medium"),
    ("Confused about Super vs Max pricing", "I upgraded to Super expecting the features shown in the ad, but they turn out to be Max only. Can someone clarify the actual tier differences before I pay more?", "Monetization/Paywall", "Low"),
    ("Regional pricing seems unfair", "I noticed my subscription costs almost double compared to friends in other countries for the same plan. Is this intentional?", "Monetization/Paywall", "Low"),
    ("Refund request for accidental purchase", "My child tapped the upgrade button and it charged my card for the annual plan. Requesting a refund within your return window.", "Monetization/Paywall", "High"),
    ("Hearts system pushing me to pay", "Ever since the hearts update I can barely do lessons without running out. It feels designed to force a subscription. Is there any workaround for free users?", "Monetization/Paywall", "Medium"),
    ("Can't find where to cancel subscription", "I've been trying to cancel my plan for 20 minutes and can't find the option anywhere in the app. Please point me to the correct steps.", "Monetization/Paywall", "Medium"),
    # Bug/Technical
    ("App crashes on lesson start", "Every time I try to start a lesson in the Spanish course the app crashes immediately. Reinstalling did not help.", "Bug/Technical", "High"),
    ("Progress reset after update", "After the latest app update my entire course progress and streak were reset to zero. This has never happened before.", "Bug/Technical", "High"),
    ("Microphone not detecting speech", "The speaking exercises are not picking up my voice at all even though my microphone works fine in other apps.", "Bug/Technical", "Medium"),
    ("Cannot sync progress across devices", "My progress on my phone doesn't match what shows on the web version. I'm losing streak days because of this sync issue.", "Bug/Technical", "Medium"),
    ("Payment went through but no premium access", "I paid for Super Duolingo and the payment confirmation email arrived but my app still shows the free version.", "Bug/Technical", "High"),
    ("Audio not playing during lessons", "Words and sentences aren't playing audio during my French lessons, only the text shows. Tried restarting the app twice.", "Bug/Technical", "Medium"),
    ("Stuck on loading screen", "The app has been stuck on the Duolingo loading screen for the past two days no matter what I try.", "Bug/Technical", "High"),
    ("Incorrect answers marked as correct", "I've noticed a few times the app marks clearly wrong answers as correct in the German course. Might be a scoring bug.", "Bug/Technical", "Low"),
    # Content/Curriculum Quality
    ("Course content jumps difficulty too fast", "After finishing the beginner unit I was thrown into content that assumes intermediate grammar knowledge. There's a big gap.", "Content/Curriculum Quality", "Medium"),
    ("Wrong dialect being taught", "The Spanish course seems to teach vocabulary specific to Spain, but I need Latin American Spanish for my trip. Is there a way to choose dialect?", "Content/Curriculum Quality", "Low"),
    ("Requesting stories feature back", "The old stories section was removed for my course and I relied on it heavily for reading comprehension practice. Please bring it back.", "Content/Curriculum Quality", "Low"),
    ("Sentences don't make logical sense", "A number of the example sentences in my course read like they were poorly translated and don't make sense grammatically.", "Content/Curriculum Quality", "Low"),
    ("Repetitive review content", "I've completed my course but the daily review keeps repeating the exact same handful of words for months. Doesn't feel adaptive at all.", "Content/Curriculum Quality", "Low"),
    ("Missing practical vocabulary", "Lessons cover a lot of abstract sentences but skip common travel phrases I actually need, like ordering food or asking directions.", "Content/Curriculum Quality", "Low"),
    # UX/Usability
    ("Dark mode not working properly", "Dark mode was removed or broken in the latest update. My eyes hurt using this app at night now.", "UX/Usability", "Low"),
    ("App unusable for screen reader", "As a blind user relying on a screen reader, several buttons in the app are unlabeled and impossible to navigate independently.", "UX/Usability", "High"),
    ("Too many taps to finish a lesson", "After every single lesson I have to tap continue about five times before returning to the home screen. This is unnecessarily tedious.", "UX/Usability", "Low"),
    ("Confusing navigation on desktop site", "The desktop version behaves completely differently from the mobile app, which makes switching between them frustrating.", "UX/Usability", "Low"),
    ("Streak freeze setting hard to find", "I wanted to use a streak freeze before a trip but couldn't figure out where that setting lives in the app.", "UX/Usability", "Low"),
    ("Ad close button impossible to find", "The close button on video ads is tiny and hidden, I keep accidentally opening the advertiser's site instead of closing it.", "UX/Usability", "Medium"),
    # Customer Service
    ("No response to my ticket in 3 months", "I submitted a ticket about a billing issue in January and it is now April with no reply at all. Please escalate this.", "Customer Service", "High"),
    ("Asked for bank statement for old purchase", "Support is asking me to provide a years old bank statement to verify a lifetime purchase, which I no longer have access to. This feels unreasonable.", "Customer Service", "Medium"),
    ("Received an automated reply only", "My detailed question about my subscription got a generic canned response that didn't address anything I asked.", "Customer Service", "Medium"),
    ("Support closed my ticket without resolving it", "My ticket was marked resolved but the actual bug I reported is still happening. Reopening this request.", "Customer Service", "High"),
    ("Requesting escalation to a human agent", "I've been going back and forth with what seems like a bot and I need to speak to an actual support agent about my account.", "Customer Service", "Medium"),
    ("Long wait time for ticket reply", "It's been two weeks since I submitted my ticket about a failed payment and haven't heard back yet.", "Customer Service", "Medium"),
    ("Great support experience, thank you", "Just wanted to say the agent who helped me with my account issue yesterday was fast and genuinely helpful.", "Positive/No Action", "Low"),
    # Positive/No Action
    ("Loving the new features", "Just wanted to say the new music feature is really fun and adds a nice break from regular lessons. Great addition!", "Positive/No Action", "Low"),
    ("Quick question about course order", "Not a complaint, just curious if there's a recommended order to take multiple courses at once. Loving the app overall.", "Positive/No Action", "Low"),
    ("Thank you for the accessibility improvements", "Noticed some accessibility tweaks in the last update and wanted to say thank you, it made a real difference for me.", "Positive/No Action", "Low"),
]


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    random.seed(11)

    start_date = datetime(2024, 9, 1)
    rows = []
    for i, (subject, description, category, priority) in enumerate(TICKETS, start=1):
        created = start_date + timedelta(days=random.randint(0, 220))
        rows.append({
            "ticket_id": f"TCK-{1000+i}",
            "subject": subject,
            "description": description,
            "category": category,
            "priority": priority,
            "created_at": created.strftime("%Y-%m-%d"),
        })

    df = pd.DataFrame(rows).sort_values("created_at").reset_index(drop=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT_PATH}")
    print(df["category"].value_counts())


if __name__ == "__main__":
    main()

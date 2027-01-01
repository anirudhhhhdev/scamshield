"""SYNTHETIC genuine messages that look like scams, next to scams on the same subject.

Why: the model learned "KYC", "selected" and "recharge" as scam words, because genuine Indian messages with
these words are missing from public data. Each subject below has genuine wording (go to your own branch, use
the official app, nothing to do) and scam wording (a link, a stranger's number, a fee, a secret code), so the
model has to learn the difference and not the subject.

Written by hand for this project, filled with the same slots as ml/data/synthetic.py. NOT real messages.
Kept apart from synthetic_in so that the synthetic_in test set stays the same between model versions.
Only train and validation parts exist: a test written by the same author would look better than reality.
"""
from __future__ import annotations

import random

from .schema import Record, validate
from .synthetic import add_noise, fill

NAME = "lookalike_pairs"
SEED = 43
PER_TEMPLATE = 30

TEMPLATES: dict[str, list[str]] = {
    "legit_transactional": [
        # KYC and bank branch
        "Dear Customer, periodic KYC updation is pending for your {bank} account. Please visit your home branch with Aadhaar and PAN.",
        "{bank_short}: KYC of a/c {acct} falls due on {date}. Carry your original documents to any {bank_short} branch. We never ask for KYC by link or call.",
        "As per RBI norms your account needs KYC renewal. Kindly meet the branch staff with a photo and address proof. -{bank}",
        "Dear {name}, there is no change in your KYC details. You can give a self declaration at your branch. -{bank_short}",
        "Your KYC documents have been received at our branch and are under process. -{bank_short}",
        "Your nominee details are not registered in a/c {acct}. Please add a nominee at your branch or in the {bank_short} app.",
        "Aapke {bank_short} khate ka KYC {date} tak hona hai. Kripya apni branch mein Aadhaar aur PAN lekar aayein.",
        "Your locker rent of {small_amt} is due on {date}. Please keep balance in your account. -{bank}",
        "Your new cheque book for a/c {acct} has been sent by {courier} to your registered address. -{bank_short}",
        "Your {bank_short} debit card ending {otp} will expire this month. A new card will be posted to your registered address.",
        "{bank_short} will carry out system maintenance on {date} from 1 AM to 4 AM. Some services will not be available.",
        "Your account {acct} has become inactive as there were no transactions in two years. Visit your branch to activate it. -{bank}",
        # jobs, college, selection
        "Congratulations {name}! You have been selected for the internship. Your joining date is {date}. Please bring your college ID.",
        "Dear {name}, you are shortlisted for the second round at {company}. The interview is at {time} on {date} in the placement hall.",
        "We are pleased to offer you the position of trainee engineer. The offer letter is sent to your registered email. HR, {company}",
        "Congratulations! You have cleared the written test. Certificate verification is on {date} at the college office.",
        "Dear student, your scholarship of {amt} is sanctioned and will be credited to your bank account. -Scholarship cell",
        "Dear {name}, your application for the workshop is accepted. The session starts at {time} on {date}.",
        "You have won first prize in the quiz competition. Please collect the prize from the college office on {date}.",
        "Your exam hall ticket is available with the class teacher. Exam starts at {time} on {date}.",
        # recharge, bills, services
        "Jio: Your plan ends on {date}. Recharge with {small_amt} in the MyJio app to continue your services.",
        "Airtel: Your validity expires today. Recharge now with {small_amt} to enjoy unlimited calls and data.",
        "Dear customer, your Vi pack expires tomorrow. Recharge from the Vi app or your nearest store.",
        "You have used 100% of today's data. High speed data will be back after midnight.",
        "Your FASTag balance is low. Please recharge in the {bank_short} app before your next trip.",
        "{discom}: Power will be off in your area on {date} from 10 AM to 2 PM for maintenance work. Sorry for the trouble.",
        "{discom}: your bill of {amt} is overdue. Please pay at the nearest bill counter or in the official app to avoid disconnection.",
        "Water tax for this year is due by {date}. Pay at the municipal office or the ward counter.",
        "Your gas booking is confirmed. Cylinder delivery is expected on {date}. Please pay the delivery person {small_amt}.",
        "Your broadband complaint is registered. Our engineer will visit your home on {date}.",
        # parcels
        "We missed you today! {courier} could not deliver your parcel as nobody was at home. We will try again tomorrow.",
        "{courier}: Your shipment {awb} has reached the nearest hub and will be delivered by {date}.",
        "{company}: Your order is delayed because of heavy rain. New delivery date is {date}. Sorry for the delay.",
        "Your return for {item} is picked up. Refund will reach your original payment method in 5 days. -{company}",
        "{company}: The address on your order is incomplete. Please update it under My Orders in the app.",
        # government
        "Your PF claim is settled. {amt} will reach your bank account in 3 working days. -EPFO",
        "Income Tax Department: Your return is under processing. No action is needed from your side.",
        "Your passport application is granted. The passport will reach you by Speed Post.",
        "Your driving licence {awb} has been printed and will be sent by post to your address. -Transport Department",
        "Your PAN card application is received. The card will be posted in 15 days.",
        "Traffic police: please wear a helmet and follow the speed limit. Drive safe.",
        "Cyber police: nobody can arrest you on a video call. Never pay anyone who threatens you on the phone.",
        "{bank_short} alert: fraudsters are sending fake KYC messages. Do not open unknown links or share your PIN.",
        "RBI says: nobody can double your money. Stay away from schemes that promise very high returns.",
    ],
    "personal": [
        "Hi {name}, this is my new number. Please save it, the old one will stop next week.",
        "Mummy, can you send {small_amt} on GPay? I have to buy a record book.",
        "{name}, I lost my wallet, can you lend me {small_amt} till Monday? I am near the canteen.",
        "Urgent da, please bring my ID card when you come to college.",
        "Anna, bus late ayindi. Inko 20 minutes lo vastha.",
        "Nanna, fees kattadaniki {amt} kavali. Saturday lopu pampinchu.",
        "Guys, we got selected for the finals! Practice tomorrow at {time} on the ground.",
        "I got the job {name}! Joining on {date}. Treat this weekend.",
    ],
    "kyc_bank": [
        "Dear Customer, KYC updation is pending for your {bank} account. Update now at {scam_url} or it will be blocked today.",
        "{bank_short}: your KYC is due. Our officer will complete it on phone, call {phone} with Aadhaar and PAN ready.",
        "As per RBI norms your account needs KYC renewal today. Click {scam_url} and enter your card details. -{bank}",
        "Your {bank_short} debit card will expire today. To get a new card tell us the card number and CVV on {phone}.",
        "Your account {acct} has become inactive. Activate it in 10 minutes at {scam_url}",
        "Aapke {bank_short} khate ka KYC aaj khatam ho raha hai. Turant {phone} par call karein warna khata band ho jayega.",
    ],
    "job_task": [
        "Congratulations {name}! You have been selected for the internship. Pay {small_amt} registration fee to {scam_upi} to confirm.",
        "You are shortlisted at {company} without interview. Salary {amt} per month. Send documents and {small_amt} deposit on WhatsApp {phone}.",
        "We are pleased to offer you a part time job. Like videos and earn {small_amt} daily. Message us on Telegram {tg_link}",
        "Your offer letter is ready. Pay the laptop security deposit of {small_amt} today to receive it. HR {phone}",
    ],
    "lottery_prize": [
        "You have won first prize in the {company} lucky draw! Pay the tax of {small_amt} to collect it. Call {phone}",
        "Dear student, your government scholarship of {amt} is ready. Enter your bank details at {scam_url} to receive it.",
    ],
    "electricity_bill": [
        "{discom}: power will be off at 9.30 PM tonight because your bill is not updated. Call our officer on {phone}.",
        "Your bill is overdue. Pay {small_amt} immediately at {scam_url} to avoid disconnection. -{discom}",
    ],
    "delivery_courier": [
        "We missed you today! {courier} could not deliver your parcel. Pay {small_amt} for a second delivery at {scam_url}",
        "The address on your order is incomplete. Update it within 12 hours at {scam_url} or the parcel goes back. -{courier}",
        "Your return is picked up but the refund failed. Call {phone} and share the OTP to receive {amt}.",
    ],
    "otp_harvest": [
        "Airtel: your validity expires today. Call {phone} and tell the OTP to keep your number active.",
        "Your SIM will be upgraded to 5G today. Share the code we sent you on {phone} or your number will stop.",
    ],
    "sextortion_threat": [
        "Traffic police: a challan of {small_amt} is pending on your vehicle. Pay now at {scam_url} or face a court case.",
    ],
    "investment_crypto": [
        "RBI approved scheme: double your money in 30 days. Invest {amt} today, contact {phone} on WhatsApp.",
    ],
    "upi_collect": [
        "Your PF claim of {amt} is approved. Accept the request on your UPI app and enter your PIN to receive it.",
        "Hi, this is my new number, phone is broken. Please send {amt} to {scam_upi} now, I will explain later.",
    ],
}


def template_split(i: int) -> str:
    return "val" if i % 6 == 4 else "train"


def build() -> list[Record]:
    r = random.Random(SEED)
    rows: list[Record] = []
    for cat, templates in TEMPLATES.items():
        for i, t in enumerate(templates):
            seen: set[str] = set()
            for _ in range(PER_TEMPLATE):
                text = fill(r, t)
                if r.random() < 0.5:
                    text = add_noise(r, text)
                if text not in seen:
                    seen.add(text)
                    rows.append(Record(text=text, label_binary=int(cat not in ("legit_transactional", "personal")), category=cat,
                                       source=NAME, split=template_split(i), group=f"{NAME}:{cat}:{i}"))
    validate(rows)
    return rows


INFO = {
    "name": NAME,
    "version": "1.0",
    "kind": "synthetic",
    "source_url": None,
    "licence": "MIT (generated by this repository)",
    "description": "Hand-written templates of genuine Indian messages that look like scams, next to scams on the same subject. NOT real messages.",
    "labels": "label_binary + category",
    "split": "by template: index % 6 == 4 -> val, else train; no test part",
}

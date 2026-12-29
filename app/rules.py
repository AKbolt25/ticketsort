"""Keyword sorter. Used when the AI service is off or fails, and as the score the AI has to beat."""

import re

from .schema import Triage

KEYWORDS = {
    "refund": "refund refunded return money back paise wapas wapsi रिफंड वापस",
    "payment": "payment paid charged card upi deducted debit invoice bill kat gaye kaat पेमेंट भुगतान कट",
    "delivery": "deliver delivery delivered parcel package courier shipping order tracking kab aayega pahuncha डिलीवरी पार्सल ऑर्डर",
    "account": "account password login log in sign otp email locked khata खाता पासवर्ड लॉगिन",
    "technical": "error crash crashes bug app loading slow broken working blank chal nahi hang ऐप एरर बंद",
}
URGENT = "urgent immediately asap today now fraud twice legal cancel turant jaldi abhi aaj do baar तुरंत जल्दी आज दो बार"
HINGLISH = "hai hain nahi mera meri mujhe kya kab kar karo gaya gaye raha rahi hua ho aur ka ki ke se bhai kripya"
REPLIES = {
    "english": "Thank you for writing to us. We have received your message and a member of our team will check it.",
    "hindi": "हमें लिखने के लिए धन्यवाद। आपका संदेश मिल गया है और हमारी टीम इसे देखेगी।",
    "hinglish": "Humein likhne ke liye dhanyavaad. Aapka message mil gaya hai aur hamari team ise dekhegi.",
}


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+|[\u0900-\u097f]+", text.lower()))


def classify(text: str) -> Triage:
    found = words(text)
    hits = {category: len(found & set(keys.split())) for category, keys in KEYWORDS.items()}
    best = max(hits, key=hits.get)  # on a tie the first in KEYWORDS wins
    if re.search(r"[\u0900-\u097f]", text):
        language = "hindi"
    else:
        language = "hinglish" if len(found & set(HINGLISH.split())) >= 2 else "english"
    return Triage(
        category=best if hits[best] else "other",
        urgent=bool(found & set(URGENT.split())),
        language=language,
        summary=" ".join(text.split())[:300],
        reply=REPLIES[language],
    )

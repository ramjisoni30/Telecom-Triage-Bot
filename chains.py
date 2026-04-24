import json,re
from dotenv import load_dotenv
from groq import Groq
import os
load_dotenv()
client=Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL="llama-3.3-70b-versatile"

def run_classification(text):
    p=f"Classify into: NETWORK ISSUE|BILLING ISSUE|SIM PROBLEM|RECHARGE ISSUE|OTHER. Urgency: HIGH|MEDIUM|LOW. Text: {text}. Return JSON only."
    try:
        r=client.chat.completions.create(model=MODEL,messages=[{"role":"user","content":p}],temperature=0,max_tokens=512).choices[0].message.content.strip()
        if r.startswith("```"): r=r.split("```")[1][5:].strip() if "json" in r else r.split("```")[1].strip()
        return json.loads(r)
    except:
        tl=text.lower()
        if any(w in tl for w in ['bill','charge','payment','refund','amount','fee']): return {"category":"Billing Issue","urgency":"Medium"}
        if any(w in tl for w in ['internet','slow','signal','coverage','data','call','text']): return {"category":"Network Issue","urgency":"High" if any(w in tl for w in ['emergency','blocked','no service']) else "Medium"}
        if any(w in tl for w in ['sim','card','activation','replace']): return {"category":"SIM Problem","urgency":"Medium"}
        if any(w in tl for w in ['recharge','top-up','voucher','balance']): return {"category":"Recharge Issue","urgency":"Medium"}
        return {"category":"Other","urgency":"Low"}


def run_ner(text):
    p=f"Extract: phone_number, date, issue. Text: {text}. Return JSON only."
    try:
        r=client.chat.completions.create(model=MODEL,messages=[{"role":"user","content":p}],temperature=0,max_tokens=512).choices[0].message.content.strip()
        if r.startswith("```"): r=r.split("```")[1][5:].strip() if "json" in r else r.split("```")[1].strip()
        d=json.loads(r)
    except:
        d={"phone_number":"","date":"","issue":text[:100]}
    ph=re.search(r"(\+?\d[\d ()\-]{7,}\d)",text);d["phone_number"]=ph.group(1).strip() if ph and not d.get("phone_number") else d.get("phone_number","")
    return d


def generate_response(text,category,urgency):
    p=f"Telecom support: Reply to '{text[:50]}' (Cat:{category}, Urg:{urgency}). Be brief, helpful, include apology & action."
    try:
        return client.chat.completions.create(model=MODEL,messages=[{"role":"user","content":p}],temperature=0,max_tokens=512).choices[0].message.content
    except:
        return "Technical issue. Please try again."

def analyze_sentiment(text):
    p=f"Classify sentiment as: Positive|Neutral|Negative|Frustrated|Angry. Text: {text}. Return only the word."
    try:
        return client.chat.completions.create(model=MODEL,messages=[{"role":"user","content":p}],temperature=0,max_tokens=50).choices[0].message.content.strip()
    except:
        return "Neutral"


def suggest_follow_up_actions(category,urgency,entities):
    acts=[]
    if urgency=="High": acts+=["🚨 Escalate immediately","📞 Call within 1 hour"]+([(f"📱 Contact {entities['phone_number']}")]if entities.get("phone_number") else [])
    if category=="Network Issue": acts+=["🔍 Check network status","📡 Run diagnostics","📊 Monitor signal"]+([(f"📱 Test signal for {entities['phone_number']}")]if entities.get("phone_number") else [])
    elif category=="Billing Issue": acts+=["💳 Review billing history","📄 Check for errors","💰 Process refund if needed","📧 Send bill breakdown"]
    elif category=="SIM Problem": acts+=["🆔 Check SIM status","🔄 Process SIM replacement","📱 Test in different devices"]+([(f"📞 Verify for {entities['phone_number']}")]if entities.get("phone_number") else [])
    elif category=="Recharge Issue": acts+=["💸 Check recharge status","🔄 Manual balance update","📧 Send confirmation"]
    return acts or ["📋 Document issue","📧 Email customer","📞 Follow-up 24h"]


def get_quick_responses(category):
    r={"Network Issue":["We're investigating network issues in your area.","Restart your device & we'll monitor the status.","Maintenance work may affect coverage. Updates coming soon."],"Billing Issue":["We'll review your bill within 24 hours via email.","Check account for charges. We can refund if it's an error.","Provide account # for faster billing investigation."],"SIM Problem":["Remove/reinsert SIM card. We'll replace if needed.","Your SIM may need reactivation. We'll check & update.","SIM replacement will arrive in 2-3 business days."],"Recharge Issue":["Your recharge is processing. Balance updates shortly.","Check transaction ID & balance. Manual recharge available.","We'll verify the recharge & update your balance."],"Other":["We'll investigate & get back to you.","Thanks for your question. Team will review soon.","We're here to help. Please provide more details."]}
    return r.get(category,["We'll investigate this issue soon."])
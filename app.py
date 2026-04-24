import streamlit as st
from agent import telecom_agent_pipeline
from datetime import datetime

st.set_page_config(page_title="Telecom AI Agent", layout="wide", page_icon="📞")

# Custom CSS for a modern UI
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; padding: 1rem; font-size: clamp(14px, 1.5vw, 20px); }
    html { font-size: 100%; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    .stTextArea>div>div>textarea { border-radius: 10px; }
    .metric-card { background-color: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .status-tag { padding: 4px 8px; border-radius: 4px; font-weight: bold; }
    .sidebar .sidebar-content { background-image: linear-gradient(#2e7bcf,#2e7bcf); color: white; }
    h1, h2, h3 { font-size: revert !important; }
    img, .stIcon { max-width: 100%; height: auto; }
        </style>
    """, unsafe_allow_html=True)

st.markdown("""
    <div style="background: linear-gradient(90deg, #007bff, #00d4ff); padding: 20px; border-radius: 10px; margin-bottom: 20px;">
        <h1 style="color: white; margin: 0;">📞 Telecom Support Triage Agent</h1>
    </div>
    """, unsafe_allow_html=True)
st.markdown("---")

if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'analytics' not in st.session_state:
    st.session_state.analytics = {'total_queries': 0, 'categories': {}, 'urgencies': {}, 'sentiments': {}}

with st.sidebar:
    st.header("📊 Real-time Analytics")
    st.metric("Total Queries", st.session_state.analytics['total_queries'])

    sent = st.session_state.analytics['sentiments']
    st.metric("Common Sentiment", max(sent, key=sent.get) if sent else "N/A")

    st.markdown("---")
    st.subheader("📁 Category Distribution")
    for cat, cnt in st.session_state.analytics['categories'].items():
        st.write(f"**{cat}**")
        st.progress(min(cnt/max(st.session_state.analytics['categories'].values() or [1]), 1.0))
        st.caption(f"Count: {cnt}")

    st.markdown("---")
    st.subheader("⚖️ Urgency Levels")
    for urg, cnt in st.session_state.analytics['urgencies'].items():
        st.write(f"**{urg}**: {cnt}")

if 'user_input' not in st.session_state:
    st.session_state.user_input = ''
c1, c2 = st.columns([2, 1])
with c1:
    st.subheader("Customer Query")
    user_input = st.text_area("Enter customer query:", height=100, value=st.session_state.user_input)
    st.session_state.user_input = user_input
    st.subheader("Quick Templates")
    tpl = {"Network Issue": "My internet is slow & keeps disconnecting", "Billing Issue": "I was charged twice", "SIM Problem": "SIM not working in new phone", "Recharge Issue": "Recharge didn't reflect"}
    cols = st.columns(2)
    for i, (cat, tmp) in enumerate(tpl.items()):
        if cols[i % 2].button(f"📝 {cat}", key=f"t_{i}"):
            st.session_state.user_input = tmp
            st.rerun(scope="app")
with c2:
    st.subheader("📜 Recent History")
    if st.session_state.conversation_history:
        for i, conv in enumerate(reversed(st.session_state.conversation_history[-5:])):
            with st.expander(f"{conv['timestamp']} - {conv['category']}"):
                st.write(f"**Query:** {conv['input'][:100]}...")
                st.write(f"**Urgency:** {conv['urgency']} | **Sentiment:** {conv['sentiment']}")
    else: st.info("No conversation history yet")

if st.button("🔍 Analyze Query", type="primary"):
    if user_input:
        if len(user_input) > 2000:
            st.error("⚠️ Input too long. Max 2000 characters.")
        else:
            try:
                res = telecom_agent_pipeline(user_input)
                st.session_state.analytics['total_queries'] += 1
                st.session_state.analytics['categories'][res['category']] = st.session_state.analytics['categories'].get(res['category'], 0) + 1
                st.session_state.analytics['urgencies'][res['urgency']] = st.session_state.analytics['urgencies'].get(res['urgency'], 0) + 1
                st.session_state.analytics['sentiments'][res['sentiment']] = st.session_state.analytics['sentiments'].get(res['sentiment'], 0) + 1
                st.session_state.conversation_history.append({'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 'input': user_input, 'category': res['category'], 'urgency': res['urgency'], 'sentiment': res['sentiment'], 'response': res['response']})
                st.success("✅ Analysis Complete!")
                t1, t2, t3, t4 = st.tabs(["📊 Analysis", "💬 Response", "🔧 Actions", "⚡ Quick Replies"])
                with t1:
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        {
                            'High': st.error,
                            'Medium': st.warning,
                            'Low': st.info
                        }.get(res['urgency'], st.info)(f"{'🚨' if res['urgency']=='High' else '⚠️' if res['urgency']=='Medium' else 'ℹ️'} **{res['category']}**")
                    with c2: st.metric("Urgency", res['urgency'])
                    with c3: st.metric("Sentiment", f"{'🟢' if res['sentiment']=='Positive' else '🟡' if res['sentiment'] in ['Neutral', 'Other'] else '🟠' if res['sentiment']=='Negative' else '🔴'} {res['sentiment']}")
                    st.subheader("📌 Extracted Information")
                    ent = res['entities']
                    col_e1, col_e2, col_e3 = st.columns(3)
                    col_e1.markdown(f"**Phone:** <span style='color:#007bff'>{ent.get('phone_number') or 'N/A'}</span>", unsafe_allow_html=True)
                    col_e2.markdown(f"**Date:** <span style='color:#28a745'>{ent.get('date') or 'N/A'}</span>", unsafe_allow_html=True)
                    col_e3.markdown(f"**Issue:** <span style='color:#dc3545'>{ent.get('issue') or 'N/A'}</span>", unsafe_allow_html=True)
                with t2:
                    st.subheader("🤖 AI Response")
                    st.info(res['response'])
                with t3:
                    st.subheader("🔧 Follow-up Actions")
                    for a in res['follow_up_actions']: st.write(f"• {a}")
                with t4:
                    st.subheader("⚡ Quick Responses")
                    for i, r in enumerate(res['quick_responses']):
                        if st.button(f"Use: {r[:40]}...", key=f"q_{i}"): st.code(r); st.success("Copied!")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Try again - may be API rate limit.")
    else: st.warning("Enter a query first")

st.divider()
with st.expander("❓ FAQ - Frequently Asked Questions"):
    faqs = [
        ("Why is my internet so slow?", "This bot checks for network issues in your area, signal problems, and connection slowdowns to help identify the cause."),
        ("Why was I charged extra on my bill?", "The bot can classify your query as a billing issue and suggest the next steps to resolve unexpected charges."),
        ("My SIM is not working. What should I do?", "It can identify SIM problems and recommend actions like testing the SIM or requesting a replacement."),
        ("I recharged but my balance did not update.", "This bot handles recharge issues and helps determine whether your transaction needs manual verification."),
        ("How quickly will my issue be resolved?", "Urgent issues are flagged for faster follow-up, while less severe problems are handled through normal support channels."),
        ("Can I get updates on my case?", "The tool records your query and helps the support team follow up with the right response and next steps."),
        ("What information should I provide?", "Provide your phone number, a short description of the problem, and any error messages or billing details if available."),
        ("How do I know if my issue is urgent?", "Issues like no service, blocked calls, or large billing disputes are treated as high urgency for quicker attention.")
    ]
    for q, a in faqs:
        with st.expander(q): st.write(a)

if st.button("🗑️ Clear History"):
    st.session_state.conversation_history = []
    st.session_state.analytics = {'total_queries': 0, 'categories': {}, 'urgencies': {}, 'sentiments': {}}
    st.success("✓ Cleared!")
    st.rerun()
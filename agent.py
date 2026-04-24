from chains import run_classification,run_ner,generate_response,analyze_sentiment,suggest_follow_up_actions,get_quick_responses
def telecom_agent_pipeline(i):
 c=run_classification(i);cat=c.get("category");u=c.get("urgency");e=run_ner(i);s=analyze_sentiment(i);r=generate_response(i,cat,u);a=suggest_follow_up_actions(cat,u,e);q=get_quick_responses(cat)
 return {"category":cat,"urgency":u,"entities":e,"sentiment":s,"response":r,"follow_up_actions":a,"quick_responses":q}
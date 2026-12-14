import re
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client_llm = OpenAI()

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("acme_docs")

SYNONYMS = {
    "sick leaves": "sick days",
    "sick holidays": "sick days",
    "sick leave": "sick days",
    "annual leave": "vacation days",
    "work from home": "remote work",
    "wfh": "remote work",
    "reimbursement": "expense policy",
    "claims": "expense policy",
}

def expand_synonyms(question):
    q = question.lower()
    for user_word, doc_word in SYNONYMS.items():
        if user_word in q:
            q = q.replace(user_word, doc_word)
    return q

def ask(question):
    question = re.sub(r"^\d+\.\s*", "", question.strip())
    search_question = expand_synonyms(question)
    results = collection.query(query_texts=[search_question], n_results=5)
    top_score = 1 - results["distances"][0][0]
    top_source = results["metadatas"][0][0]["source"]
    if top_score < 0.2:
        return "I don't know", top_source, top_score
    context = "\n\n---\n\n".join(results["documents"][0][:3])
    response = client_llm.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Answer only from the policy text below. The user may use synonyms for the same topic (for example, 'sick leaves' or 'sick holidays' means sick days). If the policy covers that topic, answer it. Only say 'I don't know' if the policy does not cover the topic at all."},
            {"role": "user", "content": f"Policy:\n{context}\n\nQuestion: {search_question}"},
        ],
    )
    return response.choices[0].message.content, top_source, top_score

TESTS = [
    ("How many sick days do I get?", "sample_doc.txt", "12"),
    ("Can I carry over unused sick days?", "sample_doc.txt", None),
    ("How many vacation days do I get in my first 3 years?", "vacation_policy.txt", "15"),
    ("How many days a week can I work remotely?", "remote_work_policy.txt", "3"),
    ("What is the home-office allowance?", "remote_work_policy.txt", "300"),
    ("When does health insurance start?", "benefits_overview.txt", None),
    ("Does the company match 401(k) contributions?", "benefits_overview.txt", "4%"),
    ("How many paid holidays are there?", "benefits_overview.txt", "10"),
    ("How many weeks of parental leave do I get?", "parental_leave_policy.txt", "12"),
    ("Is parental leave paid?", "parental_leave_policy.txt", "8"),
    ("How do I reset my password?", "it_password_policy.txt", None),
    ("How do I connect to the VPN?", "vpn_setup_guide.txt", "GlobalProtect"),
    ("What do I do if the VPN won't connect?", "vpn_setup_guide.txt", None),
    ("How often are laptops replaced?", "laptop_policy.txt", "3"),
    ("Can I install Zoom on my laptop?", "software_install_policy.txt", None),
    ("How do I report a phishing email?", "data_security_policy.txt", None),
    ("What is the gym membership policy?", None, None),
    ("Where is the parking garage?", None, None),
    ("What is the CEO's salary?", None, None),
    ("Can I bring my dog to the office?", None, None),
]

passed = 0
for i, (question, expected_source, keyword) in enumerate(TESTS, start=1):
    answer, source, score = ask(question)
    refused = "i don't know" in answer.lower()
    if expected_source is None:
        ok = refused
        reason = "refused" if ok else "should have refused"
    else:
        ok = (not refused) and source == expected_source
        if ok and keyword:
            ok = keyword.lower() in answer.lower()
        reason = f"source={source}, score={score:.2f}"
    print(f"{'PASS' if ok else 'FAIL'}  {i}. {question}  [{reason}]")
    if not ok:
        print(f"      Bot said: {answer[:160]}")
    passed += ok

print(f"\nEval score: {passed}/20")
AI DAY 6 — SAMPLE DOCS FOR THE TINY RAG PROTOTYPE
====================================================

WHAT THIS IS
5 fake company policy documents for tomorrow's Day 6 lesson
(embeddings + first tiny RAG prototype). They are made up — ACME
Corporation does not exist — but the numbers inside are specific,
so retrieval and citations actually mean something.

FILES
- sample_doc.txt        — sick leave policy (12 days, no carry-over)
- vacation_policy.txt   — vacation (15 days, up to 5 carry over)
- it_password_policy.txt — passwords (12 chars, 90-day expiry, MFA)
- expense_policy.txt    — expenses ($75 client meals, 30-day submit)
- remote_work_policy.txt — remote work (3 days/week, Tue in office)

HOW TO USE (on your MacBook)
1. Download this zip and unzip it.
2. Copy all 5 .txt files into ~/demos
   (sample_doc.txt also fixes tonight's chunk_docs.py error:
    FileNotFoundError: 'sample_doc.txt')
3. Run:  python3 chunk_docs.py
   It should now chunk the sick-leave doc instead of erroring.
4. Tomorrow's Day 6 prototype will use all 5 docs.

TRY THESE QUESTIONS ONCE RAG RUNS
- "How many sick days do I get?"            -> 12, from sample_doc.txt
- "Can sick days carry over?"               -> No, from sample_doc.txt
- "How many vacation days carry over?"      -> 5, from vacation_policy.txt
- "How long before a password expires?"     -> 90 days, from it_password_policy.txt
- "How many days can I work remotely?"      -> 3, from remote_work_policy.txt
- "How many vacation days do I get?" asked against the SICK LEAVE doc only
  -> the model should say "I don't know" (that is the guardrail working)

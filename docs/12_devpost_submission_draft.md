# Devpost draft (edit every [bracket]; keep only true statements)
**EcoShield: check the message before you send money**
Who has the problem: EcoCash users targeted by scam messages, especially older people.
How they cope today: [what your user interviews found]
What EcoShield does: paste a message, get a red, yellow or green verdict with reasons and Shona and English advice; report scams for human review.
How built: Flask, scikit-learn Logistic Regression, safety rules, SQLite. [CAIMEx use, only if working]
Honest results: on synthetic unseen wording the model alone had 74% recall. No real-world accuracy yet.
Challenges: no real labelled local data; a random split gave a misleading 100%.
Next: consented real data, fluent-speaker review, easier sharing from the SMS app.
Credits: see 10_AI_use_and_credits.md.

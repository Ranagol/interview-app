# Evaluation Criteria

Each criterion is scored 1–5 for the **whole set of 5 questions**.

## 1. Language match

*Are the questions about the requested language?*

A question counts if answering it needs knowledge of the language or its ecosystem
(frameworks, standard library, tools). Generic web questions don't count.

- **5**: All 5 questions are clearly about the requested language.
- **4**: 1 question is generic or about another language.
- **3**: 2 questions are generic or about another language.
- **2**: 3 questions are generic or about another language.
- **1**: 4 or more questions are not about the requested language.

## 2. Difficulty match

*Do the questions fit the requested difficulty level?*

Difficulty levels:
- Easy: core syntax, basic concepts, and everyday web development tasks.
- Medium: practical problem solving, common frameworks and tools, debugging, and best practices.
- Hard: architecture, performance, security, scalability, and tricky edge cases.

- **5**: All 5 fit the level as defined above.
- **4**: 1 question is clearly too easy or too hard.
- **3**: 2 questions are clearly too easy or too hard.
- **2**: 3 questions are clearly too easy or too hard.
- **1**: 4 or more questions don't fit the level.

## 3. No duplicates

*Is every question a different question?*

Two questions are duplicates if an answer to one would also fully answer the other.
Questions on the same topic are fine as long as they ask different things.

- **5**: All 5 are different questions.
- **4**: One pair of duplicates.
- **3**: Two pairs of duplicates.
- **2**: Three pairs of duplicates.
- **1**: Four or more pairs of duplicates.

## 4. Interview usefulness

*Could a real interviewer use these questions as written?*

- **5**: Every question is clear and can be asked as written, without extra explanation.
- **4**: 1 question is too vague, too broad, confusing or unusable, so the interviewer
  would need to add explanation or examples before asking it, or could not ask it at all.
- **3**: 2 questions are too vague, too broad, confusing or unusable.
- **2**: 3 questions are too vague, too broad, confusing or unusable.
- **1**: 4 or more questions are too vague, too broad, confusing or unusable.

## Code check (no LLM judge needed)

- **Request succeeded?** Yes or no. The app already rejects answers without exactly
  5 different questions, so a failed request means the format was wrong.


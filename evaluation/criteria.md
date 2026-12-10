# Evaluation Criteria

Each criterion is scored 1–5 for the **whole set of 5 questions**.

## 1. Language match

*Are the questions about the requested language?*

A question counts if answering it needs knowledge of the language or its ecosystem
(frameworks, standard library, tools). Generic web questions don't count.

- **5**: All 5 questions are clearly about the requested language.
- **3**: 1–2 questions are generic or about another language.
- **1**: 3 or more questions are not about the requested language.

## 2. Difficulty match

*Do the questions fit the requested difficulty level?*

Difficulty levels:
- Easy: core syntax, basic concepts, and everyday web development tasks.
- Medium: practical problem solving, common frameworks and tools, debugging, and best practices.
- Hard: architecture, performance, security, scalability, and tricky edge cases.

- **5**: All 5 fit the level as defined above.
- **3**: Most fit, but 1–2 are clearly too easy or too hard.
- **1**: 3 or more questions don't fit the level.

## 3. No duplicates

*Is every question a different question?*

Two questions are duplicates if an answer to one would also fully answer the other.
Questions on the same topic are fine as long as they ask different things.

- **5**: All 5 are different questions.
- **3**: One pair of duplicates.
- **1**: Two or more pairs of duplicates.

## 4. Interview usefulness

*Could a real interviewer use these questions as written?*

- **5**: Every question is clear and can be asked as written, without extra explanation.
- **3**: 1–2 questions are too vague or too broad, so the interviewer would need to add
  explanation or examples before asking them.
- **1**: 3 or more questions are confusing, off-topic or unusable in a real interview.

## Code check (no LLM judge needed)

- **Request succeeded?** Yes or no. The app already rejects answers without exactly
  5 different questions, so a failed request means the format was wrong.


# FTEC5660 Homework 5: A Self-Improving Analyst

An equity research desk answers questions about company annual reports in its
own **house style**. For example, it may always answer "the change in revenue"
as a percentage, or "growth over three years" as an average per year. The
house style is **not written down anywhere**. New analysts learn it by being
corrected.

In this homework your LLM analyst learns the house style the same way. You
build a **self-improving loop** (Pattern 16, Learning and Adaptation; Tutorial
11, Part 3):

```
   instructions ──► answer last quarter's questions ──► compare with the desk
        ▲                                                       │
        │ keep the new version only if it scores better         ▼
   new instructions ◄────────── an optimizer LLM reads the mistakes
```

**We grade your loop, not your instructions.** Task 1 runs your `improve()`
on a different desk (also a research desk, with the same kinds of questions)
whose house style is different. Rules you copy by hand from this desk's
answers will not help there: only a loop that really learns will.

## The data

`public_desk/` is the Harbour Equity Research desk:

| File | Questions | What it is for |
| --- | --- | --- |
| `learn.json` | 80 | last quarter's questions **with the desk's answers**: find the mistakes here |
| `check.json` | 100 | more answered questions: test a new version here before you keep it |
| `test.json` | 100 | new questions, used only at the end to print your score |

Each question is about a **real** table and its notes from a company's annual
report (from the TAT-QA dataset, see below). One item looks like this (shortened):

```json
{
  "id": "L000",
  "report": "TABLE\n | 2019 | 2018\nPackaging | 110 | 102\n...\n\nTEXT\n[1] ...",
  "question": "What was the average Packaging over 2018 and 2019?",
  "answer": 106.0
}
```

`answer` is always a number: an amount in the units of the table, or a
percentage written as a number (12.5 means 12.5%). An answer is **correct** if
it is within 0.5% of the desk's number (or within 0.01). So **do not round**:
3.0 for 3.0221 is wrong. Watch for optimizer rules like "round to one decimal".

## Setup

You need **Python 3.10 or newer** (on a Mac, the built-in `python3` may be 3.9:
install a newer Python, e.g. from python.org, and use `python3.12 -m venv .venv`).

```bash
git clone <your fork's url>
cd FTEC5660-HW5
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "DEEPSEEK_API_KEY=your_key_here" > .env
python3 hw5.py --desk public_desk
```

The starter runs as it is, without learning anything. It prints the score of
`INITIAL_INSTRUCTIONS` on `test.json` and writes:

- `best_instructions.txt`: the instructions your loop kept,
- `history.csv`: one row per round of your loop,
- `results.csv`: every test question with your answer and the desk's answer.

A full run with a working loop takes about 5-15 minutes and about US$0.30-0.50
of DeepSeek credit.

## What you write

In `hw5.py`:

| Part | Must you change it? | What it is |
| --- | --- | --- |
| `improve(llm, llm_creative, learn, check, max_rounds)` | **yes** (`### YOUR CODE HERE`) | your self-improving loop; returns `(best_instructions, history)` |
| `INITIAL_INSTRUCTIONS` | optional | where the loop starts (do **not** write this desk's house style here) |
| `answer(llm, instructions, item)` | optional | how the analyst answers one question; e.g. ask for a formula and compute it with `calc()` |

`llm` (temperature 0) answers the questions. `llm_creative` (temperature 0.8)
is for your optimizer, which writes new instructions. Useful helpers, all
provided:

| Helper | What it does |
| --- | --- |
| `score(llm, instructions, items)` | answers every item, returns `(accuracy %, rows)`; each row has `id`, `question`, `report`, `model_answer`, `correct_answer`, `correct` |
| `mistake_text(row)` | one wrong row as text, ready for your optimizer prompt |
| `ask(llm, system, user)` | one model call, returns the reply text |
| `parse_json(text)`, `to_float(x)` | read the model's JSON reply / a number |
| `calc(formula)` | a safe calculator: `calc("(169.8 - 157.5) / 157.5 * 100")` |

Limits (set in `hw5.py`, the same when we grade): at most **5 rounds** and
**1,500 model calls** in `improve()`. After 1,500 calls the model returns empty
replies, so stop before that. One `score()` on `check.json` is 100 calls.

## Data source

The tables and their notes come from TAT-QA (Zhu et al., "TAT-QA: A Question
Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance",
ACL 2021, <https://github.com/NExTplusplus/TAT-QA>), licence CC BY 4.0. The
questions and the desks' answers were written for this course.

## Homework 5 solution


## Homework 5 solution

### 1. Self-Improving Analyst Design

```mermaid
flowchart TD
    A[Initial Instructions] --> B[Initial Check Score]
    B --> C[Evaluate Learning Set]
    C --> D{Any Mistakes?}
    D -->|Yes| E[Select Diverse Mistakes]
    E --> F[Optimizer LLM]
    F --> G[Generate New Instructions]
    G --> H[Evaluate Check Set]
    H --> I{Accuracy Improved?}
    I -->|Yes| J[Keep New Instructions]
    I -->|No| K[Keep Previous Instructions]
    J --> L{Five Rounds Completed?}
    K --> L
    L -->|No| C
    L -->|Yes| M[Final Test Evaluation]
    D -->|No| M
```

My self-improving analyst is based on the
keep-if-better method introduced in Tutorial 11.

The analyst first answers questions from the learning
set using the initial instructions. The incorrect
answers are grouped according to question type, and
up to three mistakes are randomly selected from each
group.

The optimizer LLM receives the current instructions
and the selected mistakes. Its prompt asks it to
identify general calculation rules from the financial
reports and correct answers, while preserving useful
existing rules.

The revised instructions are evaluated on the check
set. They are kept only when the check accuracy is
higher than the previous best accuracy. Otherwise,
the previous instructions are retained.

The process runs for a maximum of five rounds and
stops earlier if there are no learning mistakes.
The analyst uses the provided answer() function to
return a numerical answer in JSON format.

### 2. Experimental Results

![Accuracy Across Optimization Rounds](accuracy_chart.png)

| Round | Check Accuracy | Best Accuracy | Decision |
| --- | ---: | ---: | --- |
| Initial | 56% | 56% | Initial |
| 1 | 88% | 88% | Kept |
| 2 | 76% | 88% | Rejected |
| 3 | 75% | 88% | Rejected |
| 4 | 67% | 88% | Rejected |
| 5 | 100% | 100% | Kept |

| Metric | Result |
| --- | --- |
| Initial test accuracy | 54% |
| Final test accuracy | 100% |
| Test accuracy improvement | 46 percentage points |
| Optimization rounds | 5 |
| Model calls in improve() | 1,005 |
| Total running time | 3.5 minutes |

The initial check accuracy was 56%. After the first
optimization round, the accuracy increased to 88%.

The candidate instructions in rounds 2, 3 and 4
performed worse than the best instructions. Therefore,
they were rejected, and the best accuracy remained
at 88%.

In round 5, the optimizer generated better
instructions and achieved 100% check accuracy.
The final test accuracy was also 100%, compared
with the initial test accuracy of 54%.

These results show the importance of the
keep-if-better strategy. An instruction rewrite
does not always produce an improvement, so each
candidate must be evaluated before it is accepted.

### 3. Analysis of Learned Instructions

The final learned instructions are available in
[best_instructions.txt](best_instructions.txt).

The optimizer identified several calculation
conventions used by Harbour Equity Research.

| Question Type | Learned Convention |
| --- | --- |
| Change | Percentage change relative to the absolute beginning value |
| Growth | Compound annual growth rate for suitable multi-year periods |
| Share | Percentage-point difference between two ratios |
| By how much | Absolute amount in the original table units, with a positive magnitude for a stated decrease |

The optimizer also learned to preserve the original
units, use the correct financial statement values,
and avoid rounding during intermediate calculations.

One important improvement was the distinction
between percentage change and absolute change.
The final instructions clearly distinguish a
general "change" question from a "by how much"
question.

Average and ordinary ratio questions were answered
correctly without additional explicit rules.

Although the final instructions achieved 100%
accuracy on the public test set, the instruction to
round only the final answer could be more precise
about retaining sufficient decimal places.

The CAGR rule also does not fully specify how to
handle zero or negative beginning values. These
remain possible limitations on unseen questions.

### 4. Remaining Error Analysis

The final analyst answered all 100 test questions
correctly. Therefore, there are no incorrect
predictions in the final results.csv file.

However, some candidate instructions produced
during optimization performed poorly.

For example, the instructions generated in round 4
achieved only 67% check accuracy, compared with
the previous best accuracy of 88%.

The rejected instructions did not clearly state
that a general "change" question should use
percentage change. They also described decreases
using signed differences rather than the positive
decrease magnitude specified in the final instructions.

These differences may have contributed to the
lower accuracy, although the individual check-set
errors were not saved.

An example of a small numerical difference in the
final test results is question T011.

- Question: What was the growth in United States
  from 2017 to 2019?
- Model answer: 21.5692
- Correct answer: 21.5661
- Absolute difference: 0.0031

This answer was still marked as correct because
the difference was within the allowed tolerance.

This example shows that numerical precision remains
important even when the overall accuracy is 100%.

The current results show that the analyst learned
the public desk's conventions successfully, but
further evaluation on an unseen desk is needed to
assess its generalization ability.

# TicketSort

Sorts customer support messages in English, Hindi and Hinglish: category, urgency, a one-line summary and a draft reply.

![A sorted message](docs/screenshot.png)

**Stack:** Python, FastAPI, Claude API, Pydantic, pytest, Docker, GitHub Actions

## Run it

```
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000. Without an API key it uses keyword rules. To use the AI, set `ANTHROPIC_API_KEY` first.
`MODEL` changes the Claude model. Choose one that accepts forced tool use (Opus and Sonnet 5.5 and later do not); otherwise the rules answer.

## How it works

1. The message goes to Claude, which must answer by filling in a fixed form (a tool with a JSON schema).
2. The answer is checked against that schema. A made-up category is rejected.
3. If the service is slow, down or gives a bad answer, the keyword rules answer instead, and the page says so.

The customer's text is marked as data and the model is told not to follow instructions inside it. The reply is only a draft for a person to check.

## Measuring it

`eval/tickets.csv` has 36 invented messages with the right answers.

```
python -m eval.run rules
python -m eval.run ai      # needs an API key, and costs a little
```

| Sorter | Category | Urgency |
|---|---|---|
| Keyword rules | 86% | 64% |
| Claude | not measured yet | not measured yet |

The rules were written with this kind of message in mind, so expect a lower score on real tickets.

## Not done yet

Login and rate limits, saving tickets, and a larger test set of real messages.

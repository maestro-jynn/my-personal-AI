# Intent Clarify

`intent_clarify` converts free-form project descriptions into validated,
deterministically ordered presentation outlines.

Install its dependency and run the example from the `drwf` directory:

```powershell
python -m pip install -r intent_clarify/requirements.txt
python -m intent_clarify.demo
```

An LLM should return `PresentationAnalysis` as structured output. The component
then validates unconfirmed inferences and unsupported results, groups units by
section, and applies a stable section order.

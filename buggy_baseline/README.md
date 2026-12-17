# Intentionally faulty baseline

These isolated snippets preserve the three original bug patterns. They are not imported by the fixed app.

- `state_overwrite.py`: last-write-wins reducer drops parallel results.
- `routing.py`: strict `< 30` misroutes the exact approval boundary.
- `prompt_key.py`: reads `applicant_profile` although the state key is `applicant`.

Compare these files with `app/graph/state.py` and `app/graph/nodes.py`. The regression tests exercise the corrected implementation.

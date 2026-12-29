# TS-GLDC technical paper

TS-GLDC is a proposed ₹50 tape meant to show an LPG leak by changing colour, with no electricity.
It is at the research stage. No prototype has been built or tested.

- `index.html`, `TS-GLDC-paper.pdf`: the paper
- `model.py`: every calculation, standard library only
- `figures.py`: the SVG figures
- `content.html`, `template.html`: text and page layout
- `tests/test_model.py`: checks the maths against published values, and that the page matches the code

Rebuild with `python3 build.py`, then run `python3 tests/test_model.py`.

The active material is not disclosed here. **Do not test flammable gas at home.** If you smell gas in India, call 1906.

Text and figures © 2026 Akshat Sarkar. Fonts are under the SIL Open Font License (see `fonts/`).

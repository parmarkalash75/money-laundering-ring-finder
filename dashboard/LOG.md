# Milestone 6 log, 30 December 2026: reasons, case view and dashboard

- `1_reasons.py` retrains one pick of the frozen method and first proves it gives the stored final-test scores (largest gap: 0). SHAP then shows what pushed each score up, for the daily top 100 of final test 1.
- `words.py` turns each account's own numbers into plain sentences.
- `app.py` is the Streamlit dashboard: daily list, case view, team size, results and limits. `test_app.py` opened 67 views without an error, and every case uses only payments up to its day.
- `2_neo4j_export.py` writes the cases and a script to load them into Neo4j. **The Neo4j script has not been run against a real Neo4j database yet.**
- Fixed after looking at a screenshot: long chains were too small to read.
- Costs on the team-size page are assumptions and are labelled so.
- The public demo is on Streamlit Community Cloud. All four pages opened without an error.
- Not done: trying it on a Mac.
- Run it: `pip install -r requirements.txt`, then `streamlit run app.py`.
- Case check: Kalash reviewed six cases, five drawn at random and the one false alarm. The investigate or not choice matched the answer on all six. The answers were at the end of the same document, so this checks that cases can be read, not how accurate a reader is.

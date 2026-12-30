# Milestone 6 log, 30 December 2026: reasons, case view and dashboard

- `1_reasons.py` retrains one pick of the frozen method and first proves it gives the stored final-test scores (largest gap: 0). SHAP then shows what pushed each score up, for the daily top 100 of final test 1.
- `words.py` turns each account's own numbers into plain sentences.
- `app.py` is the Streamlit dashboard: daily list, case view, team size, results and limits. `test_app.py` opened 67 views without an error, and every case uses only payments up to its day.
- `2_neo4j_export.py` writes the cases and a script to load them into Neo4j. **The Neo4j script has not been run against a real Neo4j database yet.**
- Fixed after looking at a screenshot: long chains were too small to read.
- Costs on the team-size page are assumptions and are labelled so.
- Not done: Kalash's own check of a sample of cases, a public demo, and trying it on a Mac.
- Run it: `pip install -r requirements.txt`, then `streamlit run app.py`.

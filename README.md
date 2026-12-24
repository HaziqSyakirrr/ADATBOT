# ADATBOT

A bilingual (English and Malay) chatbot about Malaysian customs and etiquette.
TP2633 Natural Language Computing, Final Group Project.

It finds the closest question in a notebook of 100 answers with TF-IDF and cosine
similarity, then shows the answer and its sources. It asks "Did you mean A or B?"
when two answers are close, and says it is not sure when nothing matches well.

## Run it

You need Python 3.10 or newer. The first run needs internet to install libraries.
After that the bot works offline.

- Windows: double-click `run_windows.bat`
- Mac or Linux: `sh run_mac_linux.sh`

Or type:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Then open http://localhost:8501. For a text-only version, run `python cli.py`.

## Who is responsible for what

| Member | Part | Files |
| --- | --- | --- |
| Wan Imran Asyraf bin Wan Abdul Manan | Search engine, reply rules, chat screen | `adatbot/`, `app.py`, `cli.py`, `config.json`, `tests/` |
| Muhammad Aiman bin Aswadi | Notebook part 1, sources | `data/kb_part1_aiman.csv`, `data/sources.csv` |
| Haziq Syakir bin Saipul Zahri | Notebook part 2, evaluation | `data/kb_part2_haziq.csv`, `eval/` |

## Change the notebook

Open a `data/kb_*.csv` file in Excel, edit it and save it as CSV UTF-8. Separate
extra phrasings with ` | `. Source ids must exist in `data/sources.csv`. Restart the app.

## Evaluate

    python eval/evaluate.py                    # final test set
    python eval/evaluate.py my_questions.csv   # your own questions
    python eval/sample_chats.py                # the 10 documented chats
    python eval/tune.py                        # settings search, practice questions only
    python -m pip install pytest
    python -m pytest tests                     # automatic checks

Question files need two columns, `question` and `expected_id`. Use `OOS` for off-topic.
Files that start with `round1_v1` in `eval/results` are the first version's scores.

Final test: Top-1 68.2%, Recall@3 87.1%, MRR 0.786 on 85 in-domain questions.
9 of 16 off-topic questions were declined.

## Limits

General information only, not religious rulings or legal advice. The bot matches words,
not meaning, and sometimes answers off-topic questions.

## Acknowledgements

Libraries: Streamlit, scikit-learn, NumPy. Answer sources: `data/sources.csv`.
Claude (Anthropic) wrote the first version of the code, notebook, test questions and
documentation from the group's project plan.

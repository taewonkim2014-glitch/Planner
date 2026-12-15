# Humanly

Humanly is a Streamlit writing companion powered by open-source models. The
home page humanizes text, and the **AI Planner** page uses its independently
configurable model to turn a to-do list into a scheduled day plan. Inference
runs in the app's Python environment; neither feature calls OpenAI or requires
an OpenAI/Gemini key or an Ollama server.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload `app.py`, `model_utils.py`, the
   `pages/` directory, `requirements.txt`, and this `README.md` from this folder.
   Streamlit adds the AI Planner to its page navigation automatically.
2. Sign in at [share.streamlit.io](https://share.streamlit.io/) with GitHub.
3. Choose **Create app**, select the repository and branch, and set the main
   file path to `app.py`.
4. Choose **Deploy**. The first use of either AI feature downloads and caches
   the model, so its first run may take a little longer.

No Streamlit secrets or API keys are needed. The text is sent to the Streamlit
app server for inference, but is not sent to an external AI API. Review
Streamlit Community Cloud's current hosting and resource limits before
publishing.

To select another Hugging Face text-to-text model, set `HUMANIZER_MODEL` for the
home page or `PLANNER_MODEL` for the AI Planner in the app environment. Both
default to `google/flan-t5-small`; choose a compatible model ID for each.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

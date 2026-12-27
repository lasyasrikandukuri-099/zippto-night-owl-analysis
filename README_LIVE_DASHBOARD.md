# Zippto Night Owl — Public dashboard deployment

This package includes a Streamlit dashboard built from the supplied aggregate analysis outputs. It includes six views: Executive overview, City performance, Night demand, Unit economics, Experiment analysis, and Data quality.

## Run locally

From the repository root:

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Deploy with GitHub + Streamlit Community Cloud

1. Create a **public** GitHub repository (or use your existing project repository).
2. Upload the repository contents, including `dashboard/app.py`, `dashboard_data/`, and `requirements.txt`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Choose **Create app** and select your repository and `main` branch.
5. Set the main file path to `dashboard/app.py`.
6. Click **Deploy**. Streamlit will provide the public `*.streamlit.app` URL.

## Data safety

Only aggregate, case-study outputs are bundled. Do not add raw customer/order-level data, personal information, passwords, tokens, or API keys to a public GitHub repository. This is a historical dashboard; it does not update automatically from a live production database.

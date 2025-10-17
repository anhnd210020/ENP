# README

## Abstract

This project delivers a lightweight and reliable Email NLP service for summarizing and classifying customer support emails. It exposes a single FastAPI endpoint at `POST /summarize_email` that accepts text and optional images, cleans the input, filters valid images, invokes a Gemini LLM adapter, and normalizes predicted intents into business friendly labels such as `analytics_reporting`, `complaint`, `marketing_loyalty`, `pricing_inquiry`, `product_help`, `subscription_billing`, `website_ops` and `other`. The response includes a concise summary, intents, images_received and content_image.

The service supports environment-variable configuration for Gemini model selection and logs results to a CSV file in artifacts/Output_Synthesis.csv for easy review. A batch processing script in batch_process.py enables offline handling of input JSON files in data/Input_batch_process.json to generate similar CSV output in artifacts/Output_batch_process.csv. The modular design allows easy LLM backend swaps and emphasizes reliability through robust error handling and intent normalization delegated to Gemini.

## Results

After running the inference, you can test the API directly from **Swagger UI** or through **cURL**.
Figure 1 below shows an example result when executing the request on **Uvicorn**.

![Sample Inference Result](./assets/inference_result.png)

**Figure 1:** A sample output displayed in Swagger UI when sending a request to `POST /summarize_email` on `http://127.0.0.1:8000`. The example demonstrates the input email, detected intent (`subscription_billing`), and summarized content returned by the API.

---

Additionally, after each execution on Uvicorn, both the input and output data are automatically stored in `artifacts/Output_Synthesis.csv`.
This file records all processed requests and their corresponding summaries for later analysis.

![CSV Output Example](./assets/output_synthesis.png)
**Figure 2:** After each run on Uvicorn, both input and output are saved to `artifacts/Output_Synthesis.csv` for tracking and analysis.

## Installation

For this project, **python=3.10** are used.

1. **Clone the repository.**

   ```bash
   git clone https://github.com/anhnd210020/email_nlp_project.git
   cd email_nlp_project
   ```

2. **Create a virtual environment for SurgicalSAM and and activate the environment.**

   ```bash
   conda create -y -p ./.conda python=3.10
   conda activate ./.conda
   ```

3. **Install other dependencies.**

   ```bash
   pip install -r requirements.txt
   ```

## Code
* `app/main.py` — initializes the FastAPI app, sets up CORS, mounts routers, and exposes a health check.
* `app/routers/summarize_email.py` — `POST /summarize_email` API: accepts input, cleans text, converts images to dictionaries, calls the LLM for summarization and classification, extracts summary, intents, images_received, and content_image from the LLM response, returns the result, and saves the output to a CSV file in artifacts/Output_Synthesis.csv.
* `app/nlp/summarizer_gemini.py` — adapter that calls the LLM (Gemini) with text/images.
* `app/utils/preprocessor.py` — `clean_text()` removes HTML/entities/zero-width/control whitespace.
* `app/tools/batch_process.py` — Batch processing script: reads input JSON files (e.g., `data/Input_batch_process.json`) containing email text and optional images, cleans the text, processes the data using the Gemini LLM to generate summaries, intents, images_received, and content_image, and writes the results to a CSV file in `artifacts/Output_batch_process.csv` for offline analysis.

## File Organization
```text
├── api.log
├── app
│   ├── __init__.py
│   ├── main.py
│   ├── nlp
│   │   ├── __init__.py
│   │   └── summarizer_gemini.py
│   ├── routers
│   │   ├── __init__.py
│   │   └── summarize_email.py
│   ├── tools
│   │   └── batch_process.py
│   └── utils
│       ├── __init__.py
│       ├── preprocessor.py
├── artifacts
│   ├── Output_batch_process.csv
│   └── Output_Synthesis.csv
├── data
│   ├── Input_batch_process.json
│   └── samples
│       ├── analytics_reporting.json
│       ├── complaint.json
│       ├── marketing_loyalty.json
│       ├── other.json
│       ├── pricing_inquiry.json
│       ├── product_help.json
│       ├── subscription_billing.json
│       └── website_ops.json
├── README.md
```

## Inference

To run inference on our Project:
```bash
cd email_nlp_project
uvicorn app.main:app --reload --port 8000
```
After the server starts, open **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**, click **“Try it out”** on the `POST /summarize_email` endpoint, and experiment with your queries; if you need examples, check the project’s `data/` folder.


If you want to run the system in batch mode (process many inputs at once), follow the steps below.
```bash
cd email_nlp_project
python app/tools/batch_process.py
```
After it finishes, you will get a CSV at artifacts/Output_batch_process.csv. To add more inputs, edit data/Input_batch_process.json.
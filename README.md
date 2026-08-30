# AI Menu to Restolabs CSV/Excel Converter

A local Python application that accepts a restaurant menu URL, extracts the menu using Google's Gemini API, converts it into a custom Restolabs schema, and generates exactly formatted CSV and Excel outputs.

## Features
- **Smart Extraction:** Leverages Gemini (via `google-genai`) to map unstructured menu text into strict hierarchical relationships.
- **Advanced Menus:** Supports Restolabs specific features like nested add-ons, split modifiers, and free-addon rules.
- **Token Optimization:** Uses BeautifulSoup to strip irrelevant DOM elements before sending to Gemini, falling back to Playwright only when JavaScript rendering is required.
- **Data Integrity:** Generates deterministic IDs and maps structural relationships without inventing unavailable data.
- **Exact Output Schema:** Outputs 4 CSVs (`category_item.csv`, `item_variant.csv`, `item_attributes.csv`, `attribute_options.csv`) and one Excel workbook (`menu_output.xlsx`) ready for Restolabs import.

## Prerequisites

- **Windows 11** with **Python 3.12+** installed
- A valid **Google Gemini API Key**

## Installation

1. **Set up the virtual environment and install dependencies:**
   Open a terminal (e.g. PowerShell) in this directory and run:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Install Playwright browsers:**
   Playwright is used for JavaScript-rendered sites.
   ```powershell
   .\venv\Scripts\playwright install
   ```

3. **Configure Environment Variables:**
   Rename `.env.example` to `.env` (if not already done) and insert your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_actual_key_here
   GEMINI_MODEL=gemini-1.5-flash
   ```

## Running the Application

1. **Start the server:**
   Make sure your virtual environment is active, then run:
   ```powershell
   uvicorn app.main:app --reload
   ```
2. **Access the Web UI:**
   Open your browser and navigate to `http://localhost:8000/`.
3. **Extract a Menu:**
   Paste a restaurant menu URL into the interface and click "Extract Menu". Wait for the processing to finish. You can download the generated `.csv` and `.xlsx` files directly from the UI.

## Testing

Run unit tests to verify data parsing and normalizer logic:
```powershell
$env:PYTHONPATH="."
.\venv\Scripts\pytest tests/ -v
```

# Email Spam Categorizer

A Python-based web application that detects and categorizes emails as spam or not spam. The app uses machine learning and deep learning models to analyze email text, classify it as **Spam** or **Ham**, and predict a category for the message. It includes a Flask web UI with prediction, history, and statistics pages.

## Key Features

- Spam vs. Ham email classification
- Email category prediction
- Confidence score for each prediction
- Persistent SQLite storage for predictions and feedback
- Web interface with live prediction, history, and statistics
- Automatic dataset download and synthetic data fallback
- Training pipeline using TensorFlow/Keras and scikit-learn

## Tech Stack

- Python
- Flask
- TensorFlow / Keras
- scikit-learn
- SQLAlchemy
- NLTK
- Pandas
- NumPy

## Folder Structure

- `app.py` - Flask application entrypoint
- `requirements.txt` - Python dependencies
- `setup.sh` - setup script for environment, data, and model training
- `data/`
  - `download_data.py` - downloads or prepares the dataset
  - `generate_synthetic_data.py` - generates synthetic email training data
  - `emails.csv` - optional local dataset fallback
  - `final_emails.csv` - merged dataset used for training
  - `synthetic_emails.csv` - synthetic training examples
- `database/`
  - `db.py` - database model and initialization
- `model/`
  - `train_model.py` - model training pipeline
  - `predict.py` - model loading and prediction logic
  - `spam_model.h5` - trained spam detection model
  - `category_model.pkl` - trained category prediction pipeline
  - `fallback_model.pkl` - fallback model artifact (if present)
  - `spam_fallback_model.pkl` - fallback spam model artifact (if present)
  - `label_encoder.pkl` - label encoder artifact
  - `tokenizer.pkl` - tokenizer artifact
- `static/`
  - `style.css` - frontend styling
  - `script.js` - frontend behavior
- `templates/`
  - `index.html` - main prediction page
  - `history.html` - prediction history page
  - `stats.html` - statistics dashboard page

## Installation

### Clone the repository

```bash
git clone https://github.com/Muzammilxi/Email-Spam-Categorizer.git
cd Email-Spam-Categorizer
```

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Linux / macOS (optional)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the App

```bash
python app.py
```

Then open your browser at `http://localhost:5000`.

## Training the Model

```bash
python model/train_model.py
```

This script loads `data/final_emails.csv`, trains the spam detection and category models, and saves the required artifacts to the `model/` folder.

## Dataset Preparation

### Download or prepare data

```bash
python data/download_data.py
```

This script downloads the UCI SMS Spam Collection dataset, merges it with synthetic data, and writes the training dataset to `data/final_emails.csv`.

### Generate synthetic data

```bash
python data/generate_synthetic_data.py
```

Use this when synthetic email examples are needed for training or fallback data generation.

### Full setup

```bash
bash setup.sh
```

This creates the virtual environment, installs dependencies, downloads data, trains the model, initializes the database, and starts the app.

## Usage

1. Open `http://localhost:5000` in your browser.
2. Enter an email message into the input form.
3. Submit to receive a prediction.
4. View the classification result, predicted category, and confidence score.

## History and Statistics

- **History page** stores recent predictions in SQLite and shows the email text, predicted label, category, confidence, and feedback status.
- **Statistics page** displays aggregate metrics such as total predictions, spam vs. ham counts, spam percentage, and feedback-based accuracy estimates.

## Troubleshooting

### Missing packages

If dependencies fail to install, run:

```bash
pip install -r requirements.txt
```

If TensorFlow installation fails, install core dependencies manually:

```bash
pip install flask flask-sqlalchemy scikit-learn nltk numpy pandas requests
```

### Virtual environment issues

If activation fails, recreate the environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Model file issues

If the app reports missing model files, run:

```bash
python model/train_model.py
```

Verify these files exist in `model/`:

- `spam_model.h5`
- `category_model.pkl`
- `tokenizer.pkl`

### Dataset issues

If `data/final_emails.csv` is missing, run:

```bash
python data/download_data.py
```

If the dataset still cannot be prepared, check that `data/emails.csv` or downloaded data is available and correctly formatted.

## Notes

- Large binary files such as `.h5` and `.pkl` are model artifacts and may be large in size.
- Consider using Git LFS or excluding these files from repository history if the repo must remain small.
- The project includes a TensorFlow/Keras spam model and a scikit-learn category model.

## Author

- Name: Muzammil Akhtar
- GitHub: [Muzammilxi](https://github.com/Muzammilxi)

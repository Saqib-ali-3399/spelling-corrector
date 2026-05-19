# NLP Lab 4: Spelling Corrector

## AI-23 Batch

A beautiful web-based spelling corrector application built with Flask, implementing Peter Norvig's famous spelling correction algorithm.

## Features

- **Single Word Correction**: Enter a misspelled word and see the correction with detailed edit operations
- **Sentence Correction**: Correct entire sentences with word-by-word analysis
- **Learn Section**: Understand how spelling correction works with visual explanations
- **Statistics**: View corpus statistics and most frequent words
- **Beautiful Dark UI**: Modern, responsive design with smooth animations

## How It Works

The spelling corrector uses:

1. **Word Frequency Model**: Built from a large corpus of text
2. **Edit Distance**: Generates candidate corrections using:
   - Deletion (removing a character)
   - Insertion (adding a character)
   - Replacement (substituting a character)
   - Transposition (swapping adjacent characters)
3. **Probability**: Selects the most likely correction based on word frequency

## Setup Instructions

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. Navigate to the project directory:
```bash
cd spelling-corrector
```

2. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

## Project Structure

```
spelling-corrector/
├── app.py                 # Flask application and spelling corrector logic
├── corpus.txt             # Training corpus (large text dataset)
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML template
└── static/
    ├── css/
    │   └── style.css     # Stylesheet
    └── js/
        └── main.js       # JavaScript for interactivity
```

## Usage Examples

### Single Word Correction
Try these common misspellings:
- `speling` → `spelling`
- `recieve` → `receive`
- `occured` → `occurred`
- `seperate` → `separate`
- `definately` → `definitely`

### Sentence Correction
Enter sentences like:
- `I hav a speling mistak in this sentense`
- `The quik brown fox jumps ovr the lazy dog`

## Algorithm Details

Based on Peter Norvig's spelling corrector:

1. Check if the word exists in the corpus
2. Generate all words at edit distance 1
3. Filter to only known words from corpus
4. If none found, generate words at edit distance 2
5. Select the word with highest probability

## Technologies Used

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with CSS Grid and Flexbox
- **Fonts**: Inter, JetBrains Mono (Google Fonts)

## Learning Objectives

After completing this lab, students will be able to:
- Understand automatic spelling correction in NLP
- Learn how probability and word frequency help in correcting misspelled words
- Implement a simple spelling corrector using Python
- Understand edit distance operations (insertion, deletion, replacement, transposition)
- Learn how corpus data is used to train a language model

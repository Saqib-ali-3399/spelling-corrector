from flask import Flask, render_template, request, jsonify
import re
import json
from collections import Counter

app = Flask(__name__)

class SpellingCorrector:
    def __init__(self):
        self.word_counts = Counter()
        self.total_words = 0
        self.alphabet = 'abcdefghijklmnopqrstuvwxyz'
        self.load_corpus()

    def load_corpus(self):
        """Load and process the corpus to build word frequency model."""
        try:
            with open('corpus.txt', 'r') as f:
                text = f.read().lower()
        except FileNotFoundError:
            text = self.get_default_corpus()
        
        words = re.findall(r'\b[a-z]+\b', text)
        self.word_counts = Counter(words)
        self.total_words = sum(self.word_counts.values())

    def get_default_corpus(self):
        """Return a default corpus if no file is found."""
        return """the be to of and a in that have i it for not on with he as you do at this but his by from they we say her she or an will my one all would there their what so up out if about who get which go me when make can like time no just him know take people into year your good some could them see other than then now look only come its over think also back after use two how our way even because any these give day most us
        python programming language computer science data artificial intelligence machine learning natural language processing algorithm software development web application database network security cloud computing
        education university student teacher school college course learning research knowledge study book library information technology engineering mathematics statistics probability
        business company market economy finance money investment trade industry production service customer product quality management team leader project plan goal objective strategy
        health medical hospital doctor patient treatment disease medicine research science biology chemistry physics environment nature world country city people society culture history"""

    def word_probability(self, word):
        """Calculate probability of a word based on corpus frequency."""
        if self.total_words == 0:
            return 0
        return self.word_counts[word] / self.total_words

    def edits1(self, word):
        """Generate all possible edits at distance 1 from the word."""
        splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
        
        # Deletions
        deletes = [L + R[1:] for L, R in splits if R]
        
        # Transpositions
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
        
        # Replacements
        replaces = [L + c + R[1:] for L, R in splits if R for c in self.alphabet]
        
        # Insertions
        inserts = [L + c + R for L, R in splits for c in self.alphabet]
        
        return set(deletes + transposes + replaces + inserts)

    def edits2(self, word):
        """Generate all possible edits at distance 2 from the word."""
        return (e2 for e1 in self.edits1(word) for e2 in self.edits1(e1))

    def known(self, words):
        """Return the subset of words that appear in the corpus."""
        return set(w for w in words if w in self.word_counts)

    def candidates(self, word):
        """Generate possible spelling corrections for a word."""
        return (self.known([word]) or 
                self.known(self.edits1(word)) or 
                self.known(self.edits2(word)) or 
                [word])

    def correct(self, word):
        """Return the most probable spelling correction for a word."""
        word = word.lower()
        if word in self.word_counts:
            return word, True, None
        
        possible_corrections = self.candidates(word)
        best_word = max(possible_corrections, key=self.word_probability)
        
        if best_word == word:
            return word, False, None
        
        return best_word, False, self.word_probability(best_word)

    def correct_sentence(self, sentence):
        """Correct all words in a sentence."""
        words = re.findall(r'\b[a-z]+\b', sentence.lower())
        corrections = []
        corrected_words = []
        
        for word in words:
            corrected, is_correct, prob = self.correct(word)
            corrections.append({
                'original': word,
                'corrected': corrected,
                'is_correct': is_correct,
                'probability': prob if prob else self.word_probability(corrected)
            })
            corrected_words.append(corrected)
        
        return {
            'original': sentence,
            'corrected': ' '.join(corrected_words),
            'corrections': corrections
        }

    def get_edit_operations(self, wrong_word, correct_word):
        """Find the edit operations needed to transform wrong_word to correct_word."""
        operations = []
        i, j = 0, 0
        
        while i < len(wrong_word) or j < len(correct_word):
            if i < len(wrong_word) and j < len(correct_word) and wrong_word[i] == correct_word[j]:
                i += 1
                j += 1
            elif j + 1 < len(correct_word) and i + 1 < len(wrong_word) and wrong_word[i] == correct_word[j+1] and wrong_word[i+1] == correct_word[j]:
                operations.append({'type': 'transposition', 'chars': wrong_word[i:i+2], 'position': i})
                i += 2
                j += 2
            elif i < len(wrong_word) and j < len(correct_word):
                operations.append({'type': 'replacement', 'from': wrong_word[i], 'to': correct_word[j], 'position': i})
                i += 1
                j += 1
            elif i < len(wrong_word):
                operations.append({'type': 'deletion', 'char': wrong_word[i], 'position': i})
                i += 1
            else:
                operations.append({'type': 'insertion', 'char': correct_word[j], 'position': j})
                j += 1
        
        return operations

    def get_top_words(self, n=20):
        """Get the most frequent words in the corpus."""
        return self.word_counts.most_common(n)

    def get_corpus_stats(self):
        """Get statistics about the corpus."""
        return {
            'total_words': self.total_words,
            'unique_words': len(self.word_counts),
            'top_words': self.get_top_words(10)
        }

corrector = SpellingCorrector()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/correct', methods=['POST'])
def correct_word():
    data = request.json
    word = data.get('word', '')
    
    if not word:
        return jsonify({'error': 'No word provided'})
    
    corrected, is_correct, prob = corrector.correct(word)
    edit_ops = [] if is_correct else corrector.get_edit_operations(word, corrected)
    
    return jsonify({
        'original': word,
        'corrected': corrected,
        'is_correct': is_correct,
        'probability': prob if prob else corrector.word_probability(corrected),
        'edit_operations': edit_ops
    })

@app.route('/correct-sentence', methods=['POST'])
def correct_sentence():
    data = request.json
    sentence = data.get('sentence', '')
    
    if not sentence:
        return jsonify({'error': 'No sentence provided'})
    
    result = corrector.correct_sentence(sentence)
    return jsonify(result)

@app.route('/stats')
def stats():
    return jsonify(corrector.get_corpus_stats())

@app.route('/top-words')
def top_words():
    n = request.args.get('n', 20, type=int)
    return jsonify(corrector.get_top_words(n))

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5002))
    app.run(debug=True, port=port)

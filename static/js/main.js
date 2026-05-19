document.addEventListener('DOMContentLoaded', () => {
    const tabs = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.dataset.tab;
            
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${targetTab}-tab`) {
                    content.classList.add('active');
                }
            });

            if (targetTab === 'stats') {
                loadStats();
            }
        });
    });

    const wordInput = document.getElementById('word-input');
    const correctBtn = document.getElementById('correct-btn');
    const wordResult = document.getElementById('word-result');

    correctBtn.addEventListener('click', () => correctWord());
    wordInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') correctWord();
    });

    document.querySelectorAll('.example-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            wordInput.value = btn.dataset.word;
            correctWord();
        });
    });

    const sentenceInput = document.getElementById('sentence-input');
    const correctSentenceBtn = document.getElementById('correct-sentence-btn');
    const sentenceResult = document.getElementById('sentence-result');

    correctSentenceBtn.addEventListener('click', () => correctSentence());

    async function correctWord() {
        const word = wordInput.value.trim();
        if (!word) return;

        try {
            const response = await fetch('/correct', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ word })
            });

            const data = await response.json();
            displayWordResult(data);
        } catch (error) {
            console.error('Error:', error);
        }
    }

    function displayWordResult(data) {
        const statusBadge = document.getElementById('word-status');
        const originalWord = document.getElementById('original-word');
        const correctedWord = document.getElementById('corrected-word');
        const probFill = document.getElementById('prob-fill');
        const probValue = document.getElementById('prob-value');
        const editOperations = document.getElementById('edit-operations');
        const operationsList = document.getElementById('operations-list');

        statusBadge.textContent = data.is_correct ? 'Correct Spelling' : 'Corrected';
        statusBadge.className = `status-badge ${data.is_correct ? 'correct' : 'incorrect'}`;

        originalWord.textContent = data.original;
        correctedWord.textContent = data.corrected;

        const probPercent = Math.min(data.probability * 1000, 100);
        probFill.style.width = `${probPercent}%`;
        probValue.textContent = data.probability.toFixed(6);

        if (data.edit_operations && data.edit_operations.length > 0) {
            editOperations.classList.remove('hidden');
            operationsList.innerHTML = data.edit_operations.map(op => {
                let content = '';
                if (op.type === 'deletion') {
                    content = `Delete '${op.char}'`;
                } else if (op.type === 'insertion') {
                    content = `Insert '${op.char}'`;
                } else if (op.type === 'replacement') {
                    content = `'${op.from}' → '${op.to}'`;
                } else if (op.type === 'transposition') {
                    content = `Swap '${op.chars}'`;
                }
                return `
                    <div class="operation-tag">
                        <span class="type ${op.type}">${op.type}</span>
                        <span>${content}</span>
                    </div>
                `;
            }).join('');
        } else {
            editOperations.classList.add('hidden');
        }

        wordResult.classList.remove('hidden');
    }

    async function correctSentence() {
        const sentence = sentenceInput.value.trim();
        if (!sentence) return;

        try {
            const response = await fetch('/correct-sentence', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sentence })
            });

            const data = await response.json();
            displaySentenceResult(data);
        } catch (error) {
            console.error('Error:', error);
        }
    }

    function displaySentenceResult(data) {
        document.getElementById('original-sentence').textContent = data.original;
        document.getElementById('corrected-sentence').textContent = data.corrected;

        const wordCorrections = document.getElementById('word-corrections');
        wordCorrections.innerHTML = data.corrections.map(c => {
            if (c.is_correct) {
                return `
                    <div class="word-correction-item is-correct">
                        <span class="original">${c.original}</span>
                        <span class="prob">p=${c.probability.toFixed(6)}</span>
                    </div>
                `;
            }
            return `
                <div class="word-correction-item">
                    <span class="original">${c.original}</span>
                    <span class="arrow">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M5 12h14"></path>
                            <path d="m12 5 7 7-7 7"></path>
                        </svg>
                    </span>
                    <span class="corrected">${c.corrected}</span>
                    <span class="prob">p=${c.probability.toFixed(6)}</span>
                </div>
            `;
        }).join('');

        sentenceResult.classList.remove('hidden');
    }

    async function loadStats() {
        try {
            const response = await fetch('/stats');
            const data = await response.json();

            document.getElementById('total-words').textContent = data.total_words.toLocaleString();
            document.getElementById('unique-words').textContent = data.unique_words.toLocaleString();

            const topWordsList = document.getElementById('top-words-list');
            topWordsList.innerHTML = data.top_words.map((item, index) => `
                <div class="top-word-item">
                    <span class="rank">${index + 1}</span>
                    <span class="word">${item[0]}</span>
                    <span class="count">${item[1].toLocaleString()}</span>
                </div>
            `).join('');
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }
});

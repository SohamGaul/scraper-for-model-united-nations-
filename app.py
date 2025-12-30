from flask import Flask, request, jsonify
import scraper
import os

app = Flask(__name__)

@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mock UN Web Scraper</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .form-section {
            padding: 40px;
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
        }
        
        input[type="text"], textarea {
            width: 100%;
            padding: 15px;
            border: 2px solid #e1e8ed;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        input[type="text"]:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        
        textarea {
            resize: vertical;
            min-height: 100px;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .loading {
            text-align: center;
            padding: 20px;
            color: #667eea;
            font-weight: 600;
        }
        
        .results {
            margin-top: 30px;
        }
        
        .result-item {
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 0 8px 8px 0;
        }
        
        .result-url {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
            margin-bottom: 15px;
            display: block;
        }
        
        .quotes-section {
            margin-bottom: 15px;
        }
        
        .quotes-title {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        
        .quote {
            background: white;
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 3px solid #27ae60;
        }
        
        .factual-quote {
            border-left-color: #3498db;
        }
        
        .error {
            background: #e74c3c;
            color: white;
            padding: 15px;
            border-radius: 8px;
            margin-top: 20px;
        }
        
        .no-results {
            text-align: center;
            padding: 40px;
            color: #7f8c8d;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌍 Mock UN Web Scraper</h1>
            <p>Search trusted sources for UN-related information and extract relevant quotes</p>
        </div>
        
        <div class="form-section">
            <form id="searchForm">
                <div class="form-group">
                    <label for="query">Search Query:</label>
                    <input type="text" id="query" name="query" placeholder="e.g., climate change, human rights, peacekeeping" required>
                </div>
                
                <div class="form-group">
                    <label for="keywords">Keywords (one per line):</label>
                    <textarea id="keywords" name="keywords" placeholder="climate&#10;environment&#10;sustainability&#10;carbon" required></textarea>
                </div>
                
                <button type="submit" class="btn" id="searchBtn">🔍 Search Sources</button>
            </form>
            
            <div id="loading" class="loading" style="display: none;">
                Searching trusted sources and extracting information...
            </div>
            
            <div id="results" class="results"></div>
        </div>
    </div>

    <script>
        document.getElementById('searchForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const query = document.getElementById('query').value;
            const keywordsText = document.getElementById('keywords').value;
            const keywords = keywordsText.split('\n').filter(k => k.trim() !== '');
            
            if (!query || keywords.length === 0) {
                alert('Please enter both a query and at least one keyword');
                return;
            }
            
            const searchBtn = document.getElementById('searchBtn');
            const loading = document.getElementById('loading');
            const results = document.getElementById('results');
            
            searchBtn.disabled = true;
            loading.style.display = 'block';
            results.innerHTML = '';
            
            try {
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ query, keywords })
                });
                
                const data = await response.json();
                
                if (data.error) {
                    results.innerHTML = `<div class="error">Error: ${data.error}</div>`;
                } else if (data.results && data.results.length > 0) {
                    let html = '';
                    data.results.forEach(result => {
                        html += `
                            <div class="result-item">
                                <a href="${result.url}" target="_blank" class="result-url">${result.url}</a>
                                
                                ${result.keyword_quotes.length > 0 ? `
                                    <div class="quotes-section">
                                        <div class="quotes-title">📝 Quotes with Keywords:</div>
                                        ${result.keyword_quotes.map(quote => `<div class="quote">${quote}</div>`).join('')}
                                    </div>
                                ` : ''}
                                
                                ${result.factual_quotes.length > 0 ? `
                                    <div class="quotes-section">
                                        <div class="quotes-title">📊 Additional Factual Information:</div>
                                        ${result.factual_quotes.map(quote => `<div class="quote factual-quote">${quote}</div>`).join('')}
                                    </div>
                                ` : ''}
                            </div>
                        `;
                    });
                    results.innerHTML = html;
                } else {
                    results.innerHTML = '<div class="no-results">No relevant information found. Try different keywords or search terms.</div>';
                }
            } catch (error) {
                results.innerHTML = `<div class="error">Error: ${error.message}</div>`;
            } finally {
                searchBtn.disabled = false;
                loading.style.display = 'none';
            }
        });
    </script>
</body>
</html>
    '''

@app.route('/search', methods=['POST'])
def search():
    try:
        data = request.get_json()
        query = data.get('query', '')
        keywords = data.get('keywords', [])
        
        if not query or not keywords:
            return jsonify({'error': 'Query and keywords are required'}), 400
        
        # Use the existing scraper functions
        urls = scraper.search_google(query)
        results = []
        
        for url in urls:
            keyword_quotes, factual_quotes = scraper.scrape_and_extract(url, keywords)
            results.append({
                'url': url,
                'keyword_quotes': keyword_quotes,
                'factual_quotes': factual_quotes
            })
        
        return jsonify({'results': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)

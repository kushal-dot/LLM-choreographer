"""
Flask app for LLM Choreographer UI
"""
from flask import Flask, render_template, request, jsonify
from dsl_engine import execute_dsl

app = Flask(__name__)

# Sample DSL template
SAMPLE_DSL = """AGENT Researcher MODEL "gpt-4o" PROMPT "Research and find interesting facts about {input}. Be concise."
AGENT Writer MODEL "claude-3" PROMPT "Write a creative blog post using these facts: {input}"

PIPELINE:
    RUN Researcher USING topic -> SAVETO research
    RUN Writer USING research -> OUTPUT blog
"""

@app.route('/')
def index():
    return render_template('index.html', sample_dsl=SAMPLE_DSL)

@app.route('/api/execute', methods=['POST'])
def execute():
    data = request.get_json()
    dsl_code = data.get('code', '')
    
    result = execute_dsl(dsl_code)
    return jsonify(result)

if __name__ == '__main__':
    print("🚀 LLM Choreographer running at http://localhost:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)



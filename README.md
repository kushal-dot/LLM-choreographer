<<<<<<< HEAD
# LLM-choreographer
=======
# LLM Choreographer - Simple Edition

A lightweight web UI for building and running multi-agent LLM workflows using a simple DSL (Domain-Specific Language).

## Features

- 🎭 **Simple DSL** for defining agents and pipelines
- 🌐 **Web UI** for writing and executing workflows
- 🎯 **Mock LLM Backend** (no API keys needed!)
- ⚡ **Lightweight** - minimal dependencies
- 📊 **Live Results** - see all outputs directly in the UI

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Server
```bash
python app.py
```

### 3. Open in Browser
Visit: **http://localhost:5000**

## DSL Syntax

### Define Agents
```
AGENT <name> MODEL "<model-name>" PROMPT "<prompt-text>"
```

Examples:
```
AGENT Researcher MODEL "gpt-4o" PROMPT "Find facts about {input}"
AGENT Writer MODEL "claude-3" PROMPT "Write a blog post using: {input}"
```

### Create Pipeline
```
PIPELINE:
    RUN <agent-name> [USING <input>] -> [SAVETO <name> | OUTPUT <name>]
```

Examples:
```
PIPELINE:
    RUN Researcher USING topic -> SAVETO research
    RUN Writer USING research -> OUTPUT blog
```

- Use `SAVETO` to pass data to the next agent (stored in memory)
- Use `OUTPUT` for final results
- Use `{input}` in prompts as a placeholder for piped data

## Full Example

```
AGENT Researcher MODEL "gpt-4o" PROMPT "Research {input} and list key points"
AGENT Summarizer MODEL "claude-3" PROMPT "Summarize: {input}"

PIPELINE:
    RUN Researcher USING python -> SAVETO facts
    RUN Summarizer USING facts -> OUTPUT summary
```

## How It Works

1. **Lexer** - Tokenizes DSL code
2. **Parser** - Builds an Abstract Syntax Tree (AST)
3. **Interpreter** - Executes the pipeline in memory
4. **Mock Backend** - Simulates LLM responses (no API keys needed!)
5. **UI Display** - Shows all outputs directly in the browser

## File Structure

```
llm-choreographer-simple/
├── app.py              # Flask application
├── dsl_engine.py       # DSL lexer, parser, and interpreter
├── requirements.txt    # Dependencies
├── templates/
│   └── index.html      # Web UI
└── README.md           # This file
```

## Tips

- Use `{input}` in prompts to reference piped data
- Use `SAVETO` to chain agents together
- Use `OUTPUT` for final results you want to see
- All data stays in memory - nothing is saved to disk
- Refresh the page to clear previous results

Enjoy building! 🚀

>>>>>>> 5c44b53 (Initial commit of llm-choreographer-simple)

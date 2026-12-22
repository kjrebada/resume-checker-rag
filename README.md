# This is from Tech with Tim tutorial - How to Build RAG From Scratch in 50 lines of Python (https://www.youtube.com/watch?v=f9uAG3AQGWM)

Ollama is a tool for downloading and running open-source AI models locally on your own machine (no cloud API keys, usage fees, or data leaving your computer).

**Steps**
**Step 0** - Models - Get an embedding model and a chat model running locally
Embedding Model = nomic-embed-text
Chat Model/LLM = qwen3:4b-instruct

**Step 1** - Chunk - Split the documents into small pieces

**Step 2** - Embed - Turn every chunk into a vector

**Step 3** - Search - Find the chunks closest to the question

**Step 4** - Prompt - Give those chunks to the LLM and get an answer

**How to Run in Mac**
1. download uv (brew install uv)
2. uv init .
3. uv add requests numpy
4. uv run python rag.py
5. example question - how many days for annual leave?

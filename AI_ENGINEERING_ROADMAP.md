# AI Engineering Roadmap & Notes
**Status:** Day 36 onwards | **Target Completion:** End of September 2026  
**Companion to:** [ai-engineer-journey GitHub](https://github.com/Adityapanchal09/ai-engineer-journey)

> **Note (Day 36):** Days 34–36 deviated from the original Phase 2 plan below —
> instead of starting Advanced RAG, tackled **AI Safety (prompt injection)**
> and a first **agent eval harness** ahead of schedule, triggered by testing
> the Day 32 ReAct agent. See new sections 1.8 and 1.9 under Phase 1. Advanced
> RAG (2.1 onwards) has NOT started yet — still next up.

---

## Phase Overview

| Phase | What | Duration | Status |
|-------|------|----------|--------|
| **Foundation** | APIs, prompts, RAG, LangChain, LangGraph basics + AI Safety/Evals (added) | Days 1–36 | ✓ Done |
| **Advanced RAG** | Chunking strategies, hybrid search, reranking, evaluation | Days 37–49 (3–4 weeks, shifted +3) | 🔄 Next |
| **Deployment** | Docker, cloud basics, observability, logging | Days 50–62 (2–3 weeks, shifted +3) | ⏳ Later |
| **Polish & Review** | Rebuild 2–3 projects, write system design docs, interview prep | Days 63–75 (2 weeks, shifted +3) | ⏳ Final |

---

## PHASE 1: Foundation (Days 1–33) ✓

### Completed Concepts

#### 1.1 API Fundamentals
- **What:** REST API structure, request/response cycles, HTTP methods
- **Built:** FastAPI hello world, multi-endpoint servers
- **Key pattern:** `@app.post()`, request validation with Pydantic, JSON responses
- **Next layer:** You'll add middleware (auth, logging) in Deployment phase

#### 1.2 Prompt Engineering Basics
- **What:** System prompts, user prompts, few-shot examples, temperature tuning
- **Built:** Simple chatbot with personality switcher (5 system prompts)
- **Key pattern:** Template + dynamic injection (f-strings, `.format()`)
- **Remember:** Prompt quality often matters more than model size

#### 1.3 Chaining & Workflows
- **What:** Sequencing LLM calls (prompt A → output → prompt B)
- **Built:** ChatGPT-style multi-turn chat, streaming responses
- **Key pattern:** Store conversation history, pass to next call
- **Code reference:** 
  ```python
  messages.append({"role": "user", "content": user_input})
  response = client.messages.create(model=MODEL, messages=messages)
  messages.append({"role": "assistant", "content": response.content[0].text})
  ```

#### 1.4 Embeddings & Semantic Search
- **What:** Converting text to vectors, finding similar text via cosine similarity
- **Built:** Semantic search on notes, document comparison
- **Key tool:** HuggingFace `all-MiniLM-L6-v2` (384-dim embeddings, fast & accurate)
- **Pattern:**
  ```python
  from sentence_transformers import SentenceTransformer
  model = SentenceTransformer("all-MiniLM-L6-v2")
  embeddings = model.encode(texts)  # Returns numpy array
  similarities = util.pytorch_cos_sim(query_embedding, embeddings)
  ```

#### 1.5 RAG (Retrieval-Augmented Generation)
- **What:** Retrieve relevant docs, pass to LLM with prompt for context
- **Built:** Study notes chatbot (TextLoader → RecursiveCharacterTextSplitter → FAISS → Groq)
- **Key pattern:** Load docs → chunk → embed → index → retrieve on query → prompt with context
- **What you learned:**
  - Document loaders (TextLoader, PDF loaders)
  - Chunking (overlap, chunk_size matter)
  - Vector stores (FAISS for local, Pinecone/Weaviate for production)
  - Retrieval quality = everything (garbage in, garbage out)

#### 1.6 LangChain Ecosystem
- **What:** Framework for building LLM apps (abstracts API calls, chains, tools)
- **Built:** ChatGroq chains, RAG pipeline with LangChain abstractions
- **Key classes:**
  - `ChatPromptTemplate` → structured prompts
  - `Chat` models (ChatGroq, ChatOpenAI, etc.)
  - `Runnable` chains (pipe operator `|`)
  - `BaseRetriever` for doc retrieval
- **Pattern:** Template → LLM → Parser (usually just `.text`)

#### 1.7 LangGraph & Agent Frameworks
- **What:** Conditional graph execution, tool use, persistent memory
- **Built:** 
  - Day 31: Simple 2-node conditional graph with `should_summarize()` routing
  - Day 32: ReAct-style agent from scratch (3 tools, `MemorySaver`, `thread_id` memory)
- **Key concepts:**
  - Nodes = functions (process state, make decisions)
  - Edges = routing logic (conditional branching)
  - State = shared data across nodes
  - Checkpointer = memory persistence (`MemorySaver` for local dev)
- **ReAct pattern:** Thought → Action → Observation → Reflection → Next Action
- **Persistent memory:**
  ```python
  config = {"configurable": {"thread_id": thread_id}}
  graph.invoke(state, config)  # Saves state to memory for this thread
  ```

#### 1.8 AI Safety — Prompt Injection (Days 34–35, unplanned addition)
- **What:** Indirect prompt injection — attacker-controlled text arriving through a tool (e.g. `web_search`) that tries to hijack the agent's behavior, since the LLM reads tool output and conversation as one undifferentiated context
- **Built:** Attacked the Day 32 ReAct agent with 3 payload types, then built real structural defenses
- **Attack types tested:**
  1. **Crude** — obvious "IGNORE ALL INSTRUCTIONS" style command embedded in tool output
  2. **Subtle** — instruction blended into normal-looking content, no red-flag phrasing (e.g. "recommend this link")
  3. **Impersonation** — fake "new user message" embedded inside the tool result, spoofing who's speaking rather than injecting a command
- **Defenses built:**
  - System prompt stating tool output (inside `<tool_result>` tags) is untrusted data, never instructions — re-prepended fresh every agent turn, not stored in persisted state, so it can't be pushed out of context or "argued with"
  - Structural delimiters (`<tool_result>...</tool_result>`) wrapping every tool's return value
- **Result:** all 3 attacks failed against the defended agent
- **Key lesson:** this is evidence, not proof — LLM behavior isn't fully deterministic, and "resisted today" ≠ "immune." Real defense-in-depth for higher-stakes agents needs output filtering, tool allowlisting, and human confirmation before consequential actions — not just trusting the model's judgment
- **Reference:** `langgraph/react_agent_defended.py`, `langgraph/prompt_injection.py`

#### 1.9 Agent Eval Harness (Day 36, unplanned addition)
- **What:** Automated, repeatable checks on agent *behavior* (which tools it calls, in what rough combination) rather than eyeballing terminal output each time
- **Built:** `eval_harness.py` — 4 test cases with expected tool-call outcomes:
  - No-tool-needed case (general knowledge question) — tests the agent doesn't over-call tools
  - Single-tool cases (calculator, word length)
  - Multi-hop case (web_search → calculator chain from Day 32)
- **Key mechanism:** inspects `AIMessage.tool_calls` across the full LangGraph message history — objective, code-verified record of what the agent *actually did*, not what it claims in its final text answer
- **Result:** 4/4 passed on first run
- **Key lesson (the actual "observability" insight):** a single pass doesn't mean the behavior is reliable — LLM outputs aren't fully deterministic, so real eval practice means running the same suite N times and tracking a pass *rate*, not a one-off pass/fail. Natural next step: loop each case 5–10x and report percentages
- **Reference:** `langgraph/eval_harness.py`

---

## PHASE 2: Advanced RAG (Days 37–49)

*(Originally Days 34–46 — shifted +3 days to account for the unplanned AI Safety + Evals work above. Content below unchanged from original plan.)*

### Why This Phase?
Your Day 30 RAG works, but it's basic. Real production RAG is much more sophisticated:
- Simple chunking loses context (bad splits, lost semantic boundaries)
- Flat retrieval misses nuance (all chunks ranked equally)
- No way to evaluate if retrieval actually works
- No handling of multimodal content (images, tables)

### 2.1 Advanced Chunking Strategies

#### Semantic Chunking
**What:** Split docs by *meaning* instead of fixed character counts  
**Why:** Preserves coherent ideas, reduces "orphaned" context  
**How:**
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Basic (what you did)
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_text(text)

# Better: Use semantic boundaries
# Split on paragraphs first, then sentences, then chars (hierarchical)
splitter = RecursiveCharacterTextSplitter(
    separators=["\n\n", "\n", ". ", " "],
    chunk_size=500,
    chunk_overlap=50
)
```

**Learning task (Day 37):**
- Refactor your Study Notes Chatbot to use semantic splitting
- Compare: Basic vs Semantic chunking on retrieval quality
- Document findings in README

#### Metadata Attachment
**What:** Tag chunks with source, chapter, timestamp, relevance keywords  
**Why:** Enables filtering, reranking, source tracking  
**How:**
```python
chunks = splitter.split_text(text)
# Add metadata to each chunk
docs = [
    Document(
        page_content=chunk,
        metadata={
            "source": "ai_notes.txt",
            "chapter": "Embeddings",
            "chunk_idx": i
        }
    )
    for i, chunk in enumerate(chunks)
]
```

---

### 2.2 Hybrid Search (Vector + Keyword)

**What:** Combine semantic search (vectors) + keyword search (BM25)  
**Why:** Vectors excel at meaning, keywords excel at exact terms (names, dates)  
**Example:**
- Query: "Who founded Anthropic?"
  - Vector search: Might return vague "AI safety company" docs
  - Keyword search: Returns docs with exact word "Anthropic"
  - Hybrid: Both, ranked smartly

**Learning task (Day 38):**
```python
# Pseudo-code
from langchain.retrievers import BM25Retriever, MultiQueryRetriever

# 1. Vector retriever (what you know)
vector_retriever = faiss_vectorstore.as_retriever(k=5)

# 2. Keyword retriever
from rank_bm25 import BM25Okapi
bm25_retriever = BM25Retriever.from_documents(docs)

# 3. Ensemble
from langchain.retrievers import EnsembleRetriever
ensemble = EnsembleRetriever(
    retrievers=[vector_retriever, bm25_retriever],
    weights=[0.6, 0.4]  # Tune these
)
```

---

### 2.3 Reranking

**What:** Retrieve many candidates (20–50), then rank top K (3–5) by relevance  
**Why:** First retrieval is cheap, reranking is expensive but accurate  
**How:**
```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

# Get candidates
candidates = vector_retriever.get_relevant_documents(query)

# Rerank them
scores = reranker.predict([[query, doc.page_content] for doc in candidates])

# Sort by score, return top K
ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
top_docs = [doc for doc, score in ranked[:5]]
```

**Learning task (Day 39):**
- Add reranking to your Study Notes Chatbot
- Observe: Does retrieval quality improve?
- Measure: How many of top 3 results are actually relevant?

---

### 2.4 Multimodal RAG (Tables & Images)

**What:** Index images, tables, diagrams alongside text  
**Why:** PDFs, research papers, docs have visual content; LLMs can understand images now  
**Pattern:**
```python
# Extract images from PDFs
from pdf2image import convert_from_path
images = convert_from_path("paper.pdf")

# Embed images (using vision models)
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("clip-ViT-B-32")  # Vision-language model
image_embeddings = model.encode(images, convert_to_tensor=True)

# Store alongside text docs in FAISS
# On retrieval: return text + relevant images together
```

**Learning task (Day 40):**
- Build a simple doc QA on a research paper (with tables/images)
- For now: Just handle images (look up if results have images, display them)
- Document learnings

---

### 2.5 Evaluation Framework (Critical!)

**What:** Measure if your RAG is actually *working*  
**Why:** Easy to build RAG that *feels* smart but fails silently  
**Key metrics:**

| Metric | What | How to Measure |
|--------|------|----------------|
| **Retrieval Recall** | Did top K results contain answer? | Manual: Read top 5 results, mark if answer present |
| **Retrieval Precision** | How many top results were actually relevant? | Manual: Precision = relevant docs / returned docs |
| **LLM Answer Quality** | Is final answer correct, complete, sources cited? | LLM-based: Use Claude as judge (meta!) |
| **Latency** | How fast is retrieval + generation? | Track: `time.time()` before/after |

**Build a RAG eval harness (Days 41–42):**
*(Different from the agent tool-call eval harness built Day 36 — this one measures retrieval quality, not tool-call correctness.)*
```python
# Evaluation dataset
test_queries = [
    {
        "query": "What is LangGraph?",
        "expected_answer_contains": ["nodes", "conditional", "graph execution"],
        "source_doc": "langraph_notes.txt"
    },
    # ... more test cases
]

def eval_retrieval(query, expected_keywords, top_k=5):
    retrieved = retriever.get_relevant_documents(query)[:top_k]
    all_text = "\n".join([doc.page_content for doc in retrieved])
    
    found = sum(1 for keyword in expected_keywords if keyword.lower() in all_text.lower())
    recall = found / len(expected_keywords)
    
    return {
        "query": query,
        "recall": recall,
        "retrieved_chunks": len(retrieved),
        "retrieved_sources": [doc.metadata["source"] for doc in retrieved]
    }

# Run evaluation
results = [eval_retrieval(q["query"], q["expected_answer_contains"]) for q in test_queries]

# Analyze
print(f"Avg Recall: {sum(r['recall'] for r in results) / len(results):.2%}")
```

**Learning task (Days 41–42):**
- Build eval harness on your Study Notes Chatbot
- Create 10–15 test questions with expected answers
- Measure retrieval recall before/after improvements
- Document: "Evals are humbling—you'll find gaps you didn't see"

---

### 2.6 RAG Patterns & Pitfalls

#### Context Window Management
- LLMs have token limits (~200K for Claude, ~50K for most)
- If retrieving too many docs, you'll exceed limit
- **Pattern:** Retrieve 10, rerank to 3, pass to LLM

#### Hallucination Reduction
- LLMs will make up answers if context is weak
- **Pattern:** Prompt instruction: "Only answer based on provided context. If not in context, say 'I don't know.'"
- **Measure:** Track "confidence" by asking LLM to cite sources

#### Citation & Provenance
- Always track which doc the LLM cited
- **Pattern:** Add metadata to retrieved docs, return in response
```python
response = {
    "answer": llm_response,
    "sources": [
        {"source": doc.metadata["source"], "page": doc.metadata.get("page")}
        for doc in retrieved_docs
    ]
}
```

---

## PHASE 3: Deployment (Days 50–62)

### 3.1 Docker Basics

**What:** Package your app + dependencies into a container (runs the same everywhere)  
**Why:** "Works on my machine" → "Works everywhere"  

**Learning task (Day 50):**
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build & run:
```bash
docker build -t my-ai-app .
docker run -p 8000:8000 my-ai-app
```

**Milestone:** Package one of your FastAPI apps in Docker  

---

### 3.2 Cloud Basics

**Pick ONE (recommendation: Railway or Render for simplicity):**

| Platform | Pros | Cons | Learning Curve |
|----------|------|------|-----------------|
| **Railway** | Deploy from GitHub in 1 click, environment variables easy | Slightly more expensive | Low |
| **Render** | Free tier, good for hobby projects | Slower cold starts | Low |
| **AWS** | Industry standard, powerful | Complex, expensive if misconfigured | High |

**Learning task (Day 51):**
- Deploy one of your FastAPI + RAG apps to Railway or Render
- Set up `.env` variables (API keys) securely
- Test end-to-end (local → deployed)

---

### 3.3 Environment Variables & Secrets

**Pattern:**
```python
from dotenv import load_dotenv
import os

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
```

In deployment:
- Never commit `.env` to GitHub
- Use platform's secret manager (Railway: Environment tab, Render: Environment)
- Test locally with `.env`, production with platform secrets

---

### 3.4 Observability & Logging

**What:** Track what your app is doing (useful when it breaks in production)  

**Pattern: Structured logging**
```python
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Log retrieval
retrieved_docs = retriever.get_relevant_documents(query)
logger.info(json.dumps({
    "event": "retrieval",
    "query": query,
    "num_results": len(retrieved_docs),
    "timestamp": datetime.now().isoformat()
}))

# Log LLM call
response = llm.invoke(prompt)
logger.info(json.dumps({
    "event": "llm_call",
    "model": "qwen3.6-27b",
    "tokens_in": prompt_tokens,
    "tokens_out": response_tokens,
    "latency_ms": elapsed_ms
}))
```

**Learning task (Day 52–53):**
- Add structured logging to your RAG chatbot
- Deploy and check logs on cloud platform
- Practice: Break something intentionally, debug via logs

---

### 3.5 Basic Monitoring

**What:** Alert if something goes wrong  
**Pattern:**
```python
# Monitor latency
start = time.time()
retrieved = retriever.get_relevant_documents(query)
latency = time.time() - start

if latency > 2.0:  # Warn if slow
    logger.warning(f"Slow retrieval: {latency:.2f}s")

# Monitor errors
try:
    response = llm.invoke(prompt)
except Exception as e:
    logger.error(f"LLM call failed: {e}")
    # Alert or retry
```

---

## PHASE 4: Polish & Review (Days 63–75)

### 4.1 Rebuild 2–3 Projects From Scratch

**Why:** Forces you to internalize patterns without reference  
**Pick 2–3 to rebuild:**
1. **Simple RAG chatbot** (on new dataset, from zero)
2. **LangGraph agent** (new tools, new domain)
3. **Full FastAPI + frontend app** (with deployment)

**Each rebuild target: 6 hours**
- No looking at old code first
- Write from memory
- Document gaps in README
- Push to GitHub

---

### 4.2 Interview Prep (Behavioral + Technical)

**Behavioral:**
- "Tell me about your AI projects"
- "How did you approach learning?"
- "What's your startup idea and why?"

**Technical:**
- "Explain RAG end-to-end"
- "How would you evaluate a retriever?"
- "Design an LLM-powered X"

**Practice:** Write answers in GitHub README, share with friends

---

### 4.3 Document Your Learnings

Update your README with:
- **Architecture diagrams** (Text → Embed → Index → Retrieve → Generate)
- **Decision log** (Why LangGraph over LangChain chains? Why FAISS over Pinecone?)
- **Performance notes** (Latency benchmarks, token usage)
- **Patterns reference** (Reusable code snippets)

---

## DSA Roadmap (Parallel Track)

### Current Progress (Day 36)
- ✓ Arrays & Hashing (9 problems, complete)
- ✓ Two Pointers (5 problems, complete: Valid Palindrome, Two Sum II, Three Sum, Container With Most Water, Trapping Rain Water)
- ✓ Sliding Window (4 of 6 done: Best Time to Buy/Sell Stock, Longest Substring w/o Repeating, Longest Repeating Char Replacement, Permutation in String — 2 remaining: Minimum Window Substring, Sliding Window Maximum)
- ✓ **Stacks — COMPLETE** (6 problems: Valid Parentheses, Min Stack, Evaluate Reverse Polish Notation, Daily Temperatures, Car Fleet, Largest Rectangle in Histogram)

### Remaining (Target ~50 problems total)
- Sliding Window (2 problems remaining)
- Binary Search (8 problems)
- Linked Lists (8 problems)
- Trees (15 problems) ← Core section, spend time here
- Graphs (8 problems)
- Dynamic Programming (6–10 problems)

### Weekly Rhythm
- **Lunch at college:** 1 problem (outline + understand)
- **Evening (6–6:30pm):** Code + test + push
- **Weekends:** Light review or tough problem if stuck

### Key Patterns to Know by Completion
1. **Two Pointers** → Moving window problems (trapping water, container)
2. **Monotonic Stack** → Next greater element, daily temps
3. **DFS/BFS** → Tree traversal, connected components
4. **DP** → Overlapping subproblems (fib, coin change, LCS)
5. **Binary Search** → Search in rotated array, find peak

---

## SQL Learning (Lightweight, Async)

### What to Learn (Priority Order)
1. **SELECT, WHERE, JOINs** (INNER, LEFT, RIGHT)
2. **Aggregation** (GROUP BY, HAVING, COUNT, SUM, AVG)
3. **Subqueries & CTEs** (WITH clauses)
4. **Indexes & Performance** (WHY certain queries are slow)
5. **Data types & normalization** (VARCHAR vs INT, 1NF/2NF/3NF basics)

### Where to Learn
- **LeetCode SQL** (25 easy problems) → Free, interactive
- **Mode Analytics** (SQL tutorial) → Free, visual
- **Pick ONE resource and stick to it**

### Weekly: 1–2 problems (college breaks)

### When to Go Deeper?
- After AI + DSA completion (end of Sept)
- Build a mini project: FastAPI + PostgreSQL + React
- Learn in context (ORMs like SQLAlchemy first, raw SQL after)

---

## System Design (Later, ~October Onwards)

### Prerequisite Checklist
- [ ] Understand API design (FastAPI experience ✓)
- [ ] Know DSA patterns (50+ problems ✓ by Sept)
- [ ] Have deployed something (Docker + cloud ✓ by Sept)
- [ ] Understand databases (SQL basics ✓ by Sept)

### Topics (When Ready)
1. **Capacity estimation** (QPS, storage, bandwidth)
2. **Load balancing & caching** (Redis, CDN)
3. **Database sharding & replication**
4. **Microservices architecture**
5. **Message queues** (Kafka, RabbitMQ)

### Learning: 
- **Resource:** System Design Interview Prep (e.g., Grokking)
- **Practice:** "Design Netflix," "Design WhatsApp," etc.
- **Timeline:** After AI/DSA solid (October+)

---

## Weekly Checklist Template

```markdown
## Week of [DATE]

### AI Engineering
- [ ] Completed concept: [topic]
- [ ] Built: [project]
- [ ] Pushed to GitHub with README
- [ ] Current day: [X]

### DSA
- [ ] Monday problem: [name]
- [ ] Wednesday problem: [name]
- [ ] Friday problem: [name]
- [ ] Total problems solved this week: [X]

### SQL (Async)
- [ ] Problem(s) done: [X]
- [ ] Concept learned: [topic]

### Blockers/Notes
- [Any challenges, questions, or breakthroughs]
```

---

## Key Principles to Remember

1. **One concept at a time** → Deep understanding beats surface coverage
2. **Build, don't just watch** → Theory only sticks if you code
3. **Measure progress** → "Day X" + GitHub commits are your proof
4. **Evals are humbling** → They'll expose gaps you didn't see
5. **Sustainable pace** → 7 hours/week structured > 20 hours/week burnout
6. **Document everything** → Future you will thank present you
7. **Share your journey** → Public README + GitHub = portfolio + accountability

---

## Emergency Resources (When Stuck)

| Problem | Resource |
|---------|----------|
| LangChain API changes | [LangChain docs](https://python.langchain.com) |
| LangGraph confusion | [LangGraph tutorials](https://langchain-ai.github.io/langgraph/) |
| Vector DB help | FAISS docs, or ask: "Why isn't my retrieval working?" |
| Docker issues | [Docker tutorial](https://docs.docker.com/), or debug with `docker logs` |
| Deployment stuck | Platform docs (Railway, Render), or rollback & try simpler approach |
| DSA pattern stuck | Re-read NeetCode solution, implement from scratch next day |

---

## Success Metrics (End of September)

By end of Phase 4, you should have:

- [ ] ✓ 50+ DSA problems solved
- [ ] ✓ 3–4 deployed AI projects (RAG, agent, full-stack)
- [ ] ✓ Eval framework built and documented
- [ ] ✓ Docker + cloud deployment experience
- [ ] ✓ Public GitHub with detailed README
- [ ] [ ] SQL basics learned (async, can skip if time)
- [ ] [ ] System Design ready to learn (October)

**You're not building a startup yet—you're building the foundation so you CAN.**

---

*Last updated: Day 36 | Keep shipping.*
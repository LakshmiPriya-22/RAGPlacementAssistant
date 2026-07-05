<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AI Placement Assistant — Architecture</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Segoe UI', sans-serif;
    background: #0f1117;
    color: #fff;
    padding: 40px 20px;
    min-height: 100vh;
  }

  h1 {
    text-align: center;
    font-size: 1.8rem;
    margin-bottom: 6px;
    color: #fff;
  }

  .subtitle {
    text-align: center;
    color: #888;
    font-size: 0.95rem;
    margin-bottom: 40px;
  }

  /* ── Layout ── */
  .diagram {
    max-width: 1100px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .row {
    display: flex;
    justify-content: center;
    align-items: stretch;
    gap: 12px;
  }

  /* ── Boxes ── */
  .box {
    border-radius: 12px;
    padding: 16px 20px;
    font-size: 0.85rem;
    line-height: 1.6;
    flex: 1;
    min-width: 140px;
    max-width: 220px;
    border: 1px solid rgba(255,255,255,0.1);
  }

  .box.wide  { max-width: 460px; }
  .box.full  { max-width: 100%;  flex: none; width: 100%; }

  .box h3 {
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
  }

  .box ul {
    padding-left: 14px;
    color: rgba(255,255,255,0.75);
  }

  .box ul li { margin-bottom: 3px; }

  /* ── Color themes ── */
  .blue   { background: #1a2744; border-color: #3b82f6; }
  .blue   h3 { color: #60a5fa; }

  .green  { background: #142a1e; border-color: #22c55e; }
  .green  h3 { color: #4ade80; }

  .purple { background: #1e1433; border-color: #a855f7; }
  .purple h3 { color: #c084fc; }

  .orange { background: #2a1a0e; border-color: #f97316; }
  .orange h3 { color: #fb923c; }

  .teal   { background: #0f2430; border-color: #14b8a6; }
  .teal   h3 { color: #2dd4bf; }

  .red    { background: #2a0f0f; border-color: #ef4444; }
  .red    h3 { color: #f87171; }

  .gray   { background: #1a1a2e; border-color: #6b7280; }
  .gray   h3 { color: #9ca3af; }

  .yellow { background: #1f1a00; border-color: #eab308; }
  .yellow h3 { color: #facc15; }

  /* ── Arrow ── */
  .arrow {
    display: flex;
    justify-content: center;
    align-items: center;
    color: #4b5563;
    font-size: 1.4rem;
    height: 24px;
  }

  .arrow-label {
    font-size: 0.7rem;
    color: #6b7280;
    text-align: center;
    margin-top: -8px;
    margin-bottom: 4px;
  }

  /* ── Section label ── */
  .section-label {
    text-align: center;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #4b5563;
    padding: 4px 0;
  }

  /* ── Phase badge ── */
  .phase {
    display: inline-block;
    font-size: 0.6rem;
    padding: 2px 7px;
    border-radius: 999px;
    font-weight: 700;
    text-transform: uppercase;
    margin-bottom: 6px;
  }
  .p1 { background: #1d4ed8; color: #bfdbfe; }
  .p2 { background: #15803d; color: #bbf7d0; }
  .p3 { background: #7e22ce; color: #e9d5ff; }
  .p4 { background: #c2410c; color: #fed7aa; }
  .p5 { background: #0f766e; color: #99f6e4; }

  /* ── Legend ── */
  .legend {
    display: flex;
    justify-content: center;
    gap: 20px;
    flex-wrap: wrap;
    margin-top: 30px;
    padding-top: 20px;
    border-top: 1px solid #1f2937;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.75rem;
    color: #9ca3af;
  }

  .legend-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }
</style>
</head>
<body>

<h1>🎓 AI Placement Assistant</h1>
<p class="subtitle">Advanced RAG System Architecture · 6-Phase Implementation</p>

<div class="diagram">

  <!-- ── USER INPUT ── -->
  <div class="section-label">User Interface</div>
  <div class="row">
    <div class="box blue wide">
      <span class="phase p4">Phase 4</span>
      <h3>🖥️ Streamlit UI (app/ui.py)</h3>
      <ul>
        <li>Text input + Mic recorder</li>
        <li>Chat history display</li>
        <li>Voice Output toggle (TTS)</li>
        <li>Resume Analyzer tab</li>
        <li>Sources expander</li>
      </ul>
    </div>
    <div class="box orange">
      <span class="phase p4">Phase 4</span>
      <h3>🎤 Voice Input</h3>
      <ul>
        <li>streamlit_mic_recorder</li>
        <li>SpeechRecognition</li>
        <li>Google STT API</li>
      </ul>
    </div>
    <div class="box orange">
      <span class="phase p4">Phase 4</span>
      <h3>🔊 Voice Output</h3>
      <ul>
        <li>gTTS (text-to-speech)</li>
        <li>MP3 generation</li>
        <li>Streamlit audio player</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>

  <!-- ── AGENT LAYER ── -->
  <div class="section-label">Agent Layer</div>
  <div class="row">
    <div class="box purple">
      <span class="phase p3">Phase 3</span>
      <h3>🧠 Agent (agent/agent.py)</h3>
      <ul>
        <li>Orchestrates full pipeline</li>
        <li>Calls transformer → router</li>
        <li>Dispatches to handlers</li>
        <li>Updates memory</li>
      </ul>
    </div>
    <div class="box purple">
      <span class="phase p3">Phase 3</span>
      <h3>✏️ Query Transformer</h3>
      <ul>
        <li>Rewrites follow-up queries</li>
        <li>Uses conversation history</li>
        <li>Query expansion (2 alts)</li>
      </ul>
    </div>
    <div class="box purple">
      <span class="phase p3">Phase 3</span>
      <h3>🗺️ Router</h3>
      <ul>
        <li>LLM-based classification</li>
        <li>db / compare / web / chitchat</li>
        <li>Keyword fallback</li>
      </ul>
    </div>
    <div class="box purple">
      <span class="phase p3">Phase 3</span>
      <h3>💾 Memory</h3>
      <ul>
        <li>Last 5 turns stored</li>
        <li>ConversationMemory class</li>
        <li>Session-level persistence</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>
  <div class="arrow-label">Routes to one of four handlers</div>

  <!-- ── HANDLERS ── -->
  <div class="row">
    <div class="box green">
      <h3>📚 DB Handler</h3>
      <ul>
        <li>Single RAG retrieval</li>
        <li>Hybrid search pipeline</li>
        <li>Groq LLM answer</li>
      </ul>
    </div>
    <div class="box green">
      <h3>⚖️ Compare Handler</h3>
      <ul>
        <li>3× hybrid retrievals</li>
        <li>Merged context</li>
        <li>Structured comparison</li>
      </ul>
    </div>
    <div class="box teal">
      <h3>🌐 Web Handler</h3>
      <ul>
        <li>DuckDuckGo search</li>
        <li>LLM summarizes results</li>
        <li>Current info fallback</li>
      </ul>
    </div>
    <div class="box gray">
      <h3>💬 Chitchat Handler</h3>
      <ul>
        <li>Direct LLM response</li>
        <li>No retrieval needed</li>
        <li>Guides to placement topics</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>

  <!-- ── RAG PIPELINE ── -->
  <div class="section-label">Phase 2 · Advanced Retrieval Pipeline</div>
  <div class="row">
    <div class="box green">
      <span class="phase p2">Phase 2</span>
      <h3>🔍 Dense Retrieval</h3>
      <ul>
        <li>all-MiniLM-L6-v2</li>
        <li>ChromaDB vector search</li>
        <li>Top 10 candidates</li>
      </ul>
    </div>
    <div class="box green">
      <span class="phase p2">Phase 2</span>
      <h3>🔑 BM25 Retrieval</h3>
      <ul>
        <li>rank-bm25 library</li>
        <li>Keyword exact match</li>
        <li>Top 10 candidates</li>
      </ul>
    </div>
    <div class="box green">
      <span class="phase p2">Phase 2</span>
      <h3>🔀 RRF Fusion</h3>
      <ul>
        <li>Reciprocal Rank Fusion</li>
        <li>Merges both ranked lists</li>
        <li>13-16 unique chunks</li>
      </ul>
    </div>
    <div class="box green">
      <span class="phase p2">Phase 2</span>
      <h3>🏆 Reranker</h3>
      <ul>
        <li>ms-marco-MiniLM-L-6-v2</li>
        <li>Cross-encoder scoring</li>
        <li>Final top 5 chunks</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>

  <!-- ── LLM + STORAGE ── -->
  <div class="row">
    <div class="box yellow wide">
      <h3>⚡ Groq LLM (llama-3.3-70b-versatile)</h3>
      <ul>
        <li>RAG answer generation with strict prompt</li>
        <li>Query rewriting · Routing classification</li>
        <li>Web search summarization · Chitchat</li>
        <li>Resume parsing · Eligibility analysis</li>
        <li>Evaluation scoring (Phase 5)</li>
      </ul>
    </div>
    <div class="box blue">
      <h3>🗄️ ChromaDB</h3>
      <ul>
        <li>Persistent vector store</li>
        <li>Metadata filtering</li>
        <li>source + page + chunk_id</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>

  <!-- ── INGESTION ── -->
  <div class="section-label">Phase 1 · Ingestion Pipeline</div>
  <div class="row">
    <div class="box blue">
      <span class="phase p1">Phase 1</span>
      <h3>📄 PDF Extractor</h3>
      <ul>
        <li>pdfplumber</li>
        <li>Per-page JSON output</li>
        <li>Multi-PDF support</li>
      </ul>
    </div>
    <div class="box blue">
      <span class="phase p1">Phase 1</span>
      <h3>🧹 Text Cleaner</h3>
      <ul>
        <li>Remove page markers</li>
        <li>Collapse whitespace</li>
        <li>Strip PDF noise</li>
      </ul>
    </div>
    <div class="box blue">
      <span class="phase p1">Phase 1</span>
      <h3>🔄 Deduplicator</h3>
      <ul>
        <li>MD5 hash comparison</li>
        <li>Chunk-level dedup</li>
        <li>Cross-PDF dedup</li>
      </ul>
    </div>
    <div class="box blue">
      <span class="phase p1">Phase 1</span>
      <h3>✂️ Chunker</h3>
      <ul>
        <li>600 char chunks</li>
        <li>100 char overlap</li>
        <li>Metadata attached</li>
      </ul>
    </div>
    <div class="box blue">
      <span class="phase p1">Phase 1</span>
      <h3>🧮 Embeddings</h3>
      <ul>
        <li>all-MiniLM-L6-v2</li>
        <li>Batch processing</li>
        <li>Stored in ChromaDB</li>
      </ul>
    </div>
  </div>

  <div class="arrow">↓</div>

  <!-- ── EVALUATION ── -->
  <div class="section-label">Phase 5 · Evaluation</div>
  <div class="row">
    <div class="box teal wide">
      <span class="phase p5">Phase 5</span>
      <h3>📊 Custom RAG Evaluator</h3>
      <ul>
        <li>20 Q&amp;A pairs with ground truth</li>
        <li>4 metrics: Faithfulness · Answer Relevancy · Correctness · Context Relevance</li>
        <li>Category breakdown: eligibility · package · technical · bond · multi-hop</li>
        <li>Per-question scoring table + best/worst analysis</li>
      </ul>
    </div>
    <div class="box red">
      <span class="phase p4">Phase 4</span>
      <h3>📄 Resume Analyzer</h3>
      <ul>
        <li>PyMuPDF extraction</li>
        <li>LLM profile parsing</li>
        <li>Eligibility checker</li>
        <li>Skill gap analysis</li>
      </ul>
    </div>
  </div>

  <!-- ── LEGEND ── -->
  <div class="legend">
    <div class="legend-item">
      <div class="legend-dot" style="background:#3b82f6"></div>
      Phase 1 · Ingestion
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#22c55e"></div>
      Phase 2 · Hybrid Retrieval
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#a855f7"></div>
      Phase 3 · Agentic
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#f97316"></div>
      Phase 4 · Voice + Resume
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#14b8a6"></div>
      Phase 5 · Evaluation
    </div>
  </div>

</div>
</body>
</html>
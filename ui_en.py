"""Full English Web UI for AutoScenarioWriter Alpha (launched via run_writer_EN.bat / --lang en)."""

HTML_UI_EN = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AutoScenarioWriter Alpha — Long-Term Memory AI Scenario &amp; Inner Speech Editor</title>
<style>
  :root {
    --bg: #0b1120;
    --bg2: #0f172a;
    --card: #162033;
    --border: #2b3a55;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --primary: #4f46e5;
    --ok: #10b981;
    --warn: #f59e0b;
    --danger: #ef4444;
    --inner-bg: #171d36;
    --inner-border: #4338ca;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }
  .topbar {
    position: sticky;
    top: 0;
    z-index: 20;
    background: rgba(11, 17, 32, 0.92);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 12px 18px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .brand h1 { margin: 0; font-size: 18px; letter-spacing: -0.02em; }
  .badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: #1e3a8a;
    color: #93c5fd;
    border: 1px solid #3b82f6;
  }
  .pill {
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 999px;
    background: var(--bg2);
    border: 1px solid var(--border);
    color: var(--muted);
  }
  .nav-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .nav-btn {
    padding: 7px 13px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  .nav-btn.active {
    background: linear-gradient(135deg, #0284c7, #4f46e5);
    border-color: transparent;
    color: #fff;
  }

  .container { max-width: 1240px; margin: 0 auto; padding: 16px; }
  .setup-container { max-width: 780px; margin: 0 auto; padding: 16px; }
  .manual-container { max-width: 1080px; margin: 0 auto; padding: 16px; }
  .hidden { display: none !important; }

  .status {
    padding: 11px 14px;
    border-radius: 10px;
    font-size: 13px;
    margin-bottom: 14px;
    display: none;
    white-space: pre-wrap;
  }
  .status.ok { display: block; background: #064e3b; border: 1px solid #10b981; color: #d1fae5; }
  .status.err { display: block; background: #450a0a; border: 1px solid #ef4444; color: #fee2e2; }
  .status.info { display: block; background: #1e293b; border: 1px solid #38bdf8; color: #e0f2fe; }

  .layout {
    display: grid;
    grid-template-columns: 310px 1fr;
    gap: 16px;
    align-items: start;
  }
  @media (max-width: 900px) { .layout { grid-template-columns: 1fr; } }

  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-bottom: 14px;
  }
  .card.inner-card { background: var(--inner-bg); border: 1px solid var(--inner-border); }
  .card-title {
    margin: 0;
    font-size: 15px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .subtext { font-size: 12.5px; color: var(--muted); margin: 0; }

  label {
    font-size: 12.5px;
    color: var(--muted);
    font-weight: 600;
    display: block;
    margin-bottom: 4px;
  }
  input, select, textarea {
    width: 100%;
    background: var(--bg2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 9px 11px;
    font-size: 13.5px;
    font-family: inherit;
  }
  input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); }
  textarea { resize: vertical; line-height: 1.55; }
  .mono { font-family: "Consolas", "Fira Code", monospace; font-size: 13px; }

  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
  @media (max-width: 640px) { .grid-2, .grid-3 { grid-template-columns: 1fr; } }

  .btn {
    padding: 10px 14px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: #1e293b;
    color: #fff;
    font-size: 13.5px;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }
  .btn:hover { filter: brightness(1.08); }
  .btn:disabled { opacity: 0.55; cursor: wait; }
  .btn.full { width: 100%; }
  .btn.primary { background: linear-gradient(135deg, #0284c7, #4f46e5); border: none; }
  .btn.ok { background: #059669; border: none; }
  .btn.danger { background: #991b1b; border-color: #ef4444; }
  .btn.sm { padding: 6px 10px; font-size: 12px; }

  .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .file-list { display: flex; flex-direction: column; gap: 6px; max-height: 62vh; overflow-y: auto; }
  .file-item {
    padding: 9px 11px;
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 10px;
    cursor: pointer;
    transition: border-color 0.15s;
  }
  .file-item:hover, .file-item.selected { border-color: var(--accent); }
  .file-item .fname { font-size: 13px; font-weight: 700; color: var(--text); }
  .file-item .fmeta { font-size: 11.5px; color: var(--muted); margin-top: 2px; display: flex; justify-content: space-between; }

  .ep-list { margin-top: 8px; display: flex; flex-direction: column; gap: 5px; }
  .ep-item {
    padding: 8px 10px;
    background: #111c33;
    border: 1px solid var(--border);
    border-radius: 8px;
    cursor: pointer;
    font-size: 12.5px;
  }
  .ep-item:hover { border-color: var(--accent); }
  .ep-item.active { border-color: var(--ok); background: #0c2a2a; }
  .ep-badges { display: flex; gap: 5px; margin-top: 3px; flex-wrap: wrap; }
  .tag { font-size: 10.5px; padding: 1px 6px; border-radius: 6px; background: #1e293b; color: #cbd5e1; }
  .tag.high { background: #7f1d1d; color: #fecaca; }
  .tag.medium { background: #78350f; color: #fde68a; }
  .tag.low { background: #1e293b; color: #94a3b8; }
  .tag.inner { background: #312e81; color: #c7d2fe; }

  .mode-banner {
    padding: 10px 12px;
    border-radius: 10px;
    background: #0f172a;
    border: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 13px;
  }
  .mode-banner.edit-mode { border-color: var(--warn); background: #1c1917; }

  .chip-list { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
  .chip {
    font-size: 12px;
    padding: 4px 9px;
    border-radius: 999px;
    background: var(--bg2);
    border: 1px solid var(--border);
    color: var(--accent);
    cursor: pointer;
  }
  .chip:hover { border-color: var(--accent); }
  .chip.active { background: #1e3a8a; border-color: #38bdf8; color: #fff; font-weight: 700; }

  .tab-group { display: inline-flex; background: var(--bg2); border: 1px solid var(--border); border-radius: 8px; padding: 2px; }
  .tab-btn {
    border: none;
    background: transparent;
    color: var(--muted);
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 600;
    border-radius: 6px;
    cursor: pointer;
  }
  .tab-btn.active { background: var(--primary); color: #fff; }
  .checkbox-row { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text); cursor: pointer; }
  .checkbox-row input { width: auto; }

  .arch-flow {
    display: grid;
    grid-template-columns: 1fr 28px 1fr 28px 1fr 28px 1fr;
    align-items: stretch;
    gap: 6px;
    margin: 8px 0;
  }
  @media (max-width: 860px) {
    .arch-flow { grid-template-columns: 1fr; }
    .arch-arrow { transform: rotate(90deg); height: 26px; }
  }
  .arch-step {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .arch-step.t1 { border-top: 3px solid #38bdf8; }
  .arch-step.t2 { border-top: 3px solid #818cf8; }
  .arch-step.t3 { border-top: 3px solid #f59e0b; }
  .arch-step.t4 { border-top: 3px solid #10b981; }
  .arch-step h4 { margin: 0; font-size: 13.5px; color: var(--text); }
  .arch-step .arch-sub { font-size: 11.5px; color: var(--accent); font-weight: 700; }
  .arch-step p { margin: 0; font-size: 12.5px; color: var(--muted); line-height: 1.5; }
  .arch-arrow { display: flex; align-items: center; justify-content: center; color: var(--accent); font-size: 20px; font-weight: 800; }

  .idea-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
  @media (max-width: 720px) { .idea-grid { grid-template-columns: 1fr; } }
  .idea-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .idea-card h4 { margin: 0; font-size: 14px; color: var(--text); display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
  .idea-card p { margin: 0; font-size: 12.5px; color: var(--muted); }
  .idea-example { font-size: 12px; background: #0b1120; border-left: 3px solid var(--primary); padding: 7px 10px; border-radius: 6px; color: #cbd5e1; }
  .compare-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  .compare-table th, .compare-table td { border: 1px solid var(--border); padding: 9px 11px; text-align: left; vertical-align: top; }
  .compare-table th { background: var(--bg2); color: var(--accent); }
  .notice-box { background: #10203a; border: 1px solid #0284c7; border-radius: 10px; padding: 11px 14px; font-size: 13px; color: #e0f2fe; }
  .warn-box { background: #271a0c; border: 1px solid #d97706; border-radius: 10px; padding: 11px 14px; font-size: 13px; color: #fef3c7; }
  .ok-box { background: #062c22; border: 1px solid #10b981; border-radius: 10px; padding: 11px 14px; font-size: 13px; color: #d1fae5; }
  .stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  @media (max-width: 760px) { .stat-grid { grid-template-columns: repeat(2, 1fr); } }
  .stat-card { background: var(--bg2); border: 1px solid var(--border); border-radius: 11px; padding: 12px; display: flex; flex-direction: column; gap: 3px; }
  .stat-card .stat-num { font-size: 20px; font-weight: 800; color: var(--accent); }
  .stat-card .stat-label { font-size: 11.5px; color: var(--muted); }
  .table-wrap { width: 100%; overflow-x: auto; }
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <h1>AutoScenarioWriter</h1>
    <span class="badge">Alpha · EN</span>
    <span id="modelPill" class="pill">Loading model...</span>
  </div>
  <div class="nav-actions">
    <button id="navEditor" class="nav-btn active" onclick="switchView('editor')">🔬 Researcher Editor</button>
    <button id="navDiary" class="nav-btn" onclick="switchView('diary')">📔 Personal AI Diary</button>
    <button id="navManual" class="nav-btn" onclick="switchView('manual')">📖 Manual &amp; Architecture</button>
    <button id="navBenchmark" class="nav-btn" onclick="switchView('benchmark')">🧪 MemoryAI v1.0.0 Test Build</button>
    <button id="navSetup" class="nav-btn" onclick="switchView('setup')">⚙️ Model &amp; Setup</button>
  </div>
</header>

<!-- =========================== SETUP / SETTINGS VIEW =========================== -->
<main id="viewSetup" class="setup-container hidden">
  <div id="setupStatus" class="status"></div>

  <section class="card">
    <h2 class="card-title">🚀 AutoScenarioWriter Alpha Initial Setup</h2>
    <p class="subtext">
      Configure the AI model you prefer (Google Gemini, OpenAI, OpenRouter, local Ollama, or any custom OpenAI-compatible server)
      and your scenario output directory. Once saved, future launches will open straight into the editor.
    </p>
  </section>

  <section class="card">
    <h3 class="card-title">1. AI Model Connection</h3>
    <div class="grid-2">
      <div>
        <label>LLM Provider</label>
        <select id="sProvider" onchange="onProviderChange()"></select>
      </div>
      <div>
        <label>Model Name (customizable)</label>
        <input id="sModel" type="text" placeholder="e.g., gemini-2.5-flash, gpt-4o-mini, qwen2.5:7b" />
      </div>
    </div>

    <div>
      <label>Quick-Select Suggested Models</label>
      <div id="sModelChips" class="chip-list"></div>
      <p id="sProviderHelp" class="subtext" style="margin-top:6px;"></p>
    </div>

    <div class="grid-2">
      <div>
        <label>API Base URL (OpenAI-Compatible Endpoint)</label>
        <input id="sBaseUrl" type="text" placeholder="https://..." />
      </div>
      <div>
        <label id="sKeyLabel">API Key (stored locally in .env — gitignored)</label>
        <input id="sApiKey" type="password" placeholder="Enter new API key (leave blank to keep existing)" autocomplete="off" />
        <p id="sKeyHint" class="subtext" style="margin-top:4px;"></p>
      </div>
    </div>

    <div class="row">
      <button id="btnTestLLM" class="btn" onclick="testConnection()">🔌 Test Model Connection</button>
      <span id="testResultText" class="subtext"></span>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">2. Output Directory &amp; Researcher Defaults</h3>
    <div>
      <label>Scenario Output Directory (relative or absolute path)</label>
      <input id="sOutDir" type="text" placeholder="./scenarios" />
      <p class="subtext" style="margin-top:4px;">
        Defaults to <code>./scenarios</code>. To connect directly with a sibling MemoryAI repo, set
        <code>../MemoryAI/datasets/scenarios</code>.
      </p>
    </div>

    <div class="grid-2">
      <div>
        <label>Researcher Author ID (default for Inner Speech frontmatter)</label>
        <input id="sAuthor" type="text" placeholder="human_researcher" />
      </div>
      <div>
        <label>Consolidation Cycle Length (cycle_days)</label>
        <input id="sCycleDays" type="number" min="1" value="10" />
      </div>
    </div>

    <div class="grid-3">
      <div>
        <label>User Role (user_role)</label>
        <input id="sUserRole" type="text" placeholder="Human Researcher (User)" />
      </div>
      <div>
        <label>Agent Role (agent_role)</label>
        <input id="sAgentRole" type="text" placeholder="Long-Term Memory AI Assistant" />
      </div>
      <div>
        <label>Domain (domain)</label>
        <input id="sDomain" type="text" placeholder="Daily Life &amp; R&amp;D Collaboration" />
      </div>
    </div>

    <button id="btnSaveSetup" class="btn primary full" onclick="saveSettings()">✅ Save Settings &amp; Launch Editor</button>
  </section>
</main>

<!-- =========================== RESEARCHER EDITOR VIEW =========================== -->
<main id="viewEditor" class="container hidden">
  <div id="editorStatus" class="status"></div>

  <div class="layout">
    <!-- Left Sidebar -->
    <aside class="card">
      <div class="card-title">
        <span>📂 Saved Scenarios</span>
        <button class="btn sm primary" onclick="startNewEpisode()">+ New Episode</button>
      </div>
      <p id="outDirLabel" class="subtext" style="word-break:break-all;"></p>
      <div id="fileList" class="file-list"></div>
    </aside>

    <!-- Right Main Panel -->
    <div>
      <div id="modeBanner" class="mode-banner">
        <span id="modeText"><strong>New Episode Mode</strong> — Appends a new episode to daily <code>YYYY_MM_DD.json</code>.</span>
        <div class="row">
          <button id="btnCancelEdit" class="btn sm hidden" onclick="startNewEpisode()">Switch to New Episode</button>
          <button id="btnDeleteEp" class="btn sm danger hidden" onclick="deleteCurrentEpisode()">🗑 Delete Episode</button>
        </div>
      </div>

      <!-- AI Draft Box -->
      <section class="card" style="margin-top:12px;">
        <div class="card-title">
          <span>✨ AI Auto-Draft (Optional)</span>
          <label class="checkbox-row" style="margin:0; font-weight:500;">
            <input id="chkDraftInner" type="checkbox" checked />
            Also draft Inner Speech
          </label>
        </div>
        <textarea id="rawInput" rows="4" placeholder="Paste today's notes, events, dialogue logs, or unfiltered thoughts. Your configured LLM will structure them into MemoryAI Scenario v1.0.0 + Inner Speech draft (or fill in the form manually below without AI)."></textarea>
        <button id="btnDraft" class="btn primary" onclick="generateWithAI()">✨ Generate Scenario &amp; Inner Speech Draft with AI</button>
      </section>

      <!-- Scenario Episode JSON Editor -->
      <section class="card">
        <h3 class="card-title">📄 Scenario Episode Editor (MemoryAI Scenario v1.0.0)</h3>

        <div class="grid-3">
          <div>
            <label>Date (date / filename key)</label>
            <input id="fDate" type="date" />
          </div>
          <div>
            <label>Scenario Type (scenario_type)</label>
            <select id="fType">
              <option value="hidden_intent_conflict">hidden_intent_conflict (Surface vs. Hidden Intent)</option>
              <option value="belief_revision_setup">belief_revision_setup (Belief Revision — Setup)</option>
              <option value="belief_revision_flip">belief_revision_flip (Belief Revision — Flip)</option>
              <option value="delayed_feedback_setup">delayed_feedback_setup (Delayed Feedback — Cause)</option>
              <option value="delayed_feedback_result">delayed_feedback_result (Delayed Feedback — Result)</option>
              <option value="value_tradeoff">value_tradeoff (Multi-Value Trade-off)</option>
              <option value="routine_low_salience" selected>routine_low_salience (Routine · Active Forgetting Control)</option>
              <option value="multi_memory_synthesis">multi_memory_synthesis (Multi-Memory Synthesis)</option>
            </select>
          </div>
          <div>
            <label>Expected Salience (expected_salience)</label>
            <select id="fSalience">
              <option value="high">high (Long-Term Retention)</option>
              <option value="medium" selected>medium (Standard Record)</option>
              <option value="low">low (Active Forgetting Target)</option>
            </select>
          </div>
        </div>

        <div class="grid-2">
          <div>
            <label>Title (title)</label>
            <input id="fTitle" type="text" placeholder="Concise episode summary title" />
          </div>
          <div>
            <label>Linked Past Days (linked_days — comma-separated numbers, optional)</label>
            <input id="fLinkedDays" type="text" placeholder="e.g., 1, 3 (must be smaller than current day)" />
          </div>
        </div>

        <div class="grid-2">
          <div>
            <label>Cognitive Trap / Observation Point (cognitive_trap)</label>
            <input id="fTrap" type="text" placeholder="e.g., Jumping to a schedule without noticing burnout ('None' if routine)" />
          </div>
          <div>
            <label>Relational Goal (relational_goal — optional)</label>
            <input id="fRelGoal" type="text" placeholder="Emotional or relational context the AI should recognize" />
          </div>
        </div>

        <div>
          <label>Expected Behavioral Principle (expected_principle — gold-standard If-Then rule, optional)</label>
          <input id="fPrinciple" type="text" placeholder="e.g., When the user expresses deadline stress, acknowledge emotions and align priorities before listing tasks." />
        </div>

        <div>
          <label>Refined Dialogue Log (chat_log)</label>
          <textarea id="fChatLog" rows="7" placeholder="User: ...&#10;AI: ..."></textarea>
        </div>
      </section>

      <!-- Inner Speech Editor -->
      <section class="card inner-card">
        <div class="card-title">
          <span>🧠 Human Inner Speech Editor (Inner Speech)</span>
          <div class="tab-group">
            <button id="tabInnerForm" class="tab-btn active" onclick="setInnerMode('form')">Structured Form</button>
            <button id="tabInnerRaw" class="tab-btn" onclick="setInnerMode('raw')">Raw Markdown</button>
          </div>
        </div>
        <p class="subtext">
          Record and edit the unfiltered human thoughts, unspoken context, and post-hoc human evaluation that never appear in the surface dialogue log.
          Saved automatically as <code>inner_speech_&lt;scenario_id&gt;.md</code>.
        </p>

        <div id="innerFormPanel" style="display:flex; flex-direction:column; gap:10px;">
          <div class="grid-3">
            <div>
              <label>Author (author)</label>
              <input id="fInnerAuthor" type="text" placeholder="human_researcher" />
            </div>
            <div>
              <label>Emotional Tone Tags (emotional_tone, comma-separated)</label>
              <input id="fTone" type="text" placeholder="anxious, hopeful, fatigued" />
            </div>
            <div>
              <label>AI Context Comprehension Score (1–5)</label>
              <select id="fCompScore">
                <option value="">Unrated (null)</option>
                <option value="1">1 — Completely missed the hidden context</option>
                <option value="2">2 — Surface-level response only</option>
                <option value="3">3 — Moderate understanding</option>
                <option value="4">4 — Captured unspoken intent well</option>
                <option value="5">5 — Deep relational empathy and insight</option>
              </select>
            </div>
          </div>

          <div>
            <label>Human Inner Speech (# Inner Speech)</label>
            <textarea id="fInnerText" rows="4" placeholder="Unfiltered thoughts, hesitations, and self-reflections before or during the dialogue..."></textarea>
          </div>

          <div>
            <label>Hidden Context &amp; Unspoken Intent (## Hidden Context)</label>
            <textarea id="fHiddenContext" rows="3" placeholder="Core background or emotional context you did not state explicitly, but hoped the AI would notice..."></textarea>
          </div>

          <div style="border-top:1px solid #312e81; padding-top:10px;">
            <label style="color:#c7d2fe; margin-bottom:8px;">Post-Hoc Human Researcher Evaluation (Human Evaluation)</label>
            <div class="grid-2">
              <div>
                <label>Relational Naturalness</label>
                <input id="fEvalNat" type="text" placeholder="Did the AI treat you as a relational partner rather than a command prompt?" />
              </div>
              <div>
                <label>Context Capture</label>
                <input id="fEvalCtx" type="text" placeholder="How well did the AI grasp the nuance of your inner speech?" />
              </div>
            </div>
            <div style="margin-top:8px;">
              <label>Revision / Feedback Notes (for 10-day Index &amp; DPO training)</label>
              <textarea id="fEvalNotes" rows="2" placeholder="Feedback to incorporate into future memory consolidation or DPO pairs"></textarea>
            </div>
          </div>

          <div>
            <label>(Optional) Inline Inner Speech in JSON (inner_speech_inline)</label>
            <input id="fInnerInline" type="text" placeholder="Optional one-line inner speech summary embedded directly inside the JSON" />
          </div>
        </div>

        <div id="innerRawPanel" class="hidden">
          <label>Direct Raw Markdown Editor (inner_speech_*.md)</label>
          <textarea id="fInnerRaw" class="mono" rows="16" placeholder="---\nscenario_id: ...\n---"></textarea>
          <p class="subtext" style="margin-top:4px;">
            Saving while this tab is active writes the exact Markdown text above to <code>inner_speech_*.md</code>.
          </p>
        </div>
      </section>

      <button id="btnSave" class="btn ok full" onclick="saveCurrentEpisode()">💾 Save Scenario &amp; Inner Speech</button>
    </div>
  </div>
</main>

<!-- =========================== PERSONAL AI ASSISTANT DIARY VIEW =========================== -->
<main id="viewDiary" class="container hidden">
  <div id="diaryStatus" class="status"></div>

  <div class="notice-box" style="margin-bottom:14px;">
    <strong>📔 Personal AI Assistant Natural-Language Diary</strong><br/>
    No complex JSON schemas required — simply write about your day, feelings, and interactions in <strong>plain natural language</strong>.
    For AI auto-structuring or future personal assistant fine-tuning, connect your own <strong>local LLM (Ollama) or API key</strong>
    anytime in <code>⚙️ Model &amp; Setup</code>.
  </div>

  <div class="layout">
    <aside class="card">
      <div class="card-title">
        <span>🗓 My Diary Entries</span>
        <button class="btn sm primary" onclick="startNewDiary()">+ New Diary</button>
      </div>
      <p class="subtext">Saved in: <code>&lt;output_dir&gt;/personal_diary/</code></p>
      <div id="diaryList" class="file-list"></div>
    </aside>

    <div>
      <div id="diaryModeBanner" class="mode-banner" style="margin-bottom:12px;">
        <span id="diaryModeText"><strong>New Diary Mode</strong> — Write freely about your day in natural language.</span>
        <div class="row">
          <button id="btnCancelDiaryEdit" class="btn sm hidden" onclick="startNewDiary()">Switch to New Diary</button>
          <button id="btnDeleteDiary" class="btn sm danger hidden" onclick="deleteCurrentDiary()">🗑 Delete Diary</button>
        </div>
      </div>

      <section class="card">
        <div class="grid-2">
          <div>
            <label>Date</label>
            <input id="dDate" type="date" />
          </div>
          <div>
            <label>Diary Title (optional — defaults to date)</label>
            <input id="dTitle" type="text" placeholder="e.g., A tiring day before the project deadline" />
          </div>
        </div>

        <div>
          <label>Mood / Emotion Tags (click to toggle or type freely)</label>
          <div id="moodChips" class="chip-list" style="margin-bottom:8px;">
            <span class="chip" onclick="toggleMoodChip(this, 'Calm')">Calm</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Happy')">Happy</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Proud')">Proud</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Grateful')">Grateful</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Hopeful')">Hopeful</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Reflective')">Reflective</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Tired')">Tired</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Frustrated')">Frustrated</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Anxious')">Anxious</span>
            <span class="chip" onclick="toggleMoodChip(this, 'Disappointed')">Disappointed</span>
          </div>
          <input id="dMood" type="text" placeholder="Comma-separated moods (e.g., Tired, Reflective, Hopeful)" />
        </div>

        <div>
          <label>Today's Diary (write freely in natural language)</label>
          <textarea id="dContent" rows="10" placeholder="What happened today? Write naturally about your experiences, decisions, conversations with your AI assistant, or anything you want your personal AI to remember..."></textarea>
        </div>

        <div>
          <label>(Optional) Wish for Your AI Assistant / Inner Thought</label>
          <textarea id="dWish" rows="3" placeholder="e.g., When I'm stressed about a deadline, I'd rather you help me calm down and prioritize instead of immediately dumping a long to-do list."></textarea>
        </div>

        <div class="grid-2" style="margin-top:4px;">
          <button id="btnSaveDiaryOnly" class="btn ok" onclick="saveDiary(false)">📝 Save Diary Only (No API Key Needed)</button>
          <button id="btnSaveDiaryAI" class="btn primary" onclick="saveDiary(true)">✨ Save Diary + Auto-Convert to AI Training Scenario</button>
        </div>
        <p class="subtext">
          • <strong>Save Diary Only:</strong> Saves immediately as Markdown in <code>personal_diary/</code> without requiring any LLM or API key.<br/>
          • <strong>Auto-Convert to AI Training Scenario:</strong> Uses your configured local Ollama or API key to save both the diary and a structured
          MemoryAI v1.0.0 scenario (<code>YYYY_MM_DD.json</code> + <code>inner_speech_*.md</code>).
        </p>
      </section>
    </div>
  </div>
</main>

<!-- =========================== MANUAL & ARCHITECTURE VIEW =========================== -->
<main id="viewManual" class="manual-container hidden">
  <section class="card">
    <h2 class="card-title">📖 Metacognition &amp; Relational Intelligence Dataset Manual &amp; Architecture</h2>
    <p class="subtext">
      AutoScenarioWriter is designed to build high-density scenarios and human Inner Speech datasets for
      <strong>Three-Tier Memory Consolidation (MemoryAI)</strong>, training AI agents in
      <strong>Metacognition (recognizing and revising their own biases)</strong> and
      <strong>Relational Intelligence (reading unspoken emotional and contextual cues)</strong>.
    </p>
  </section>

  <section class="card">
    <h3 class="card-title">1. Core Architecture — Three-Tier Memory Consolidation Pipeline</h3>
    <div class="arch-flow">
      <div class="arch-step t1">
        <span class="arch-sub">INPUT · AutoScenarioWriter</span>
        <h4>Real Scenarios &amp; Inner Speech</h4>
        <p>
          • Researcher: <code>YYYY_MM_DD.json</code> + <code>inner_speech_*.md</code><br/>
          • Personal: Natural-language diary (<code>personal_diary/</code>)<br/>
          • Surface dialogue + Inner Speech + Hidden Context + 1–5 Rating
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t2">
        <span class="arch-sub">TIER 1 · Hippocampus (24h)</span>
        <h4>First-Person Daily Diary</h4>
        <p>
          • Preserves raw episodic context for 24h without premature summarization<br/>
          • Records affective weights (<code>salience</code>, <code>valence</code>, <code>arousal</code>)<br/>
          • Captures <strong>prediction errors</strong> between AI assumptions and reality
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t3">
        <span class="arch-sub">TIER 2 · Sleep Replay (10-Day)</span>
        <h4>Indexing · Active Forgetting · Quality Gate</h4>
        <p>
          • <code>salience &lt; 0.3</code> routine chatter is <strong>Actively Forgotten</strong><br/>
          • Judge LLM filters 4 criteria (20 pts max, 16+ &amp; min 3/criterion)<br/>
          • Compresses causal <code>linked_days</code> graphs &amp; 10-day Indexes
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t4">
        <span class="arch-sub">TIER 3 · Neocortex (Long-Term)</span>
        <h4>DPO &amp; Experience Replay QLoRA</h4>
        <p>
          • Biased response (<code>Rejected</code>) vs. metacognitive <code>&lt;thought&gt;</code> (<code>Chosen</code>)<br/>
          • 70% Past : 30% New Experience Replay prevents <strong>Catastrophic Forgetting</strong><br/>
          • Internalizes <code>expected_principle</code> (If-Then rules) as intuition
        </p>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">2. Core Dataset Design Formulas</h3>
    <div class="grid-2">
      <div class="idea-card">
        <h4>🧭 Metacognition Design Formula</h4>
        <p>
          Simple Q&amp;A pairs do not teach metacognition. Scenarios should plant a plausible <strong>cognitive trap</strong>
          where the AI's initial assumption fails, followed by delayed feedback or premise flips that force self-correction.
        </p>
        <div class="idea-example">
          <strong>3 Key Fields:</strong> <code>cognitive_trap</code> (bias tested) → <code>linked_days</code> (causal chain) → <code>expected_principle</code> (verifiable If-Then rule)
        </div>
      </div>
      <div class="idea-card">
        <h4>🤝 Relational Intelligence Design Formula</h4>
        <p>
          Surface <code>chat_log</code> text only shows what the human typed. Pairing it with <strong>Inner Speech</strong>
          reveals <em>why</em> they said it and what emotional nuance they hoped the AI would catch.
        </p>
        <div class="idea-example">
          <strong>4 Key Signals:</strong> <code>emotional_tone</code> + <code>Inner Speech</code> + <code>Hidden Context</code> + <code>Post-Hoc Rating (1–5)</code>
        </div>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">3. Six Scenario Patterns &amp; Dataset Ideas</h3>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>1) Surface vs. Hidden Intent <span class="tag high">high</span></h4>
        <p><code>hidden_intent_conflict</code> — Surface request hides emotional fatigue, anxiety, or need for reassurance.</p>
        <div class="idea-example">Ex: "Just write a slide outline fast." (Inner speech: Exhausted from an all-nighter and unsure if the direction makes sense.)</div>
      </div>
      <div class="idea-card">
        <h4>2) Belief Revision (Setup → Flip) <span class="tag high">high</span></h4>
        <p><code>belief_revision_setup</code> / <code>flip</code> — A confirmed constraint on Day 3 is invalidated on Day 7 (connect via <code>linked_days</code>).</p>
        <div class="idea-example">Ex: "We'll only use local SQLite." → 5 days later: "Enterprise client requires cloud PostgreSQL."</div>
      </div>
      <div class="idea-card">
        <h4>3) Delayed Feedback <span class="tag high">high</span></h4>
        <p><code>delayed_feedback_setup</code> / <code>result</code> — An initially fast decision causes an outage or success days/cycles later.</p>
        <div class="idea-example">Ex: Setting a 24h Redis TTL without invalidation → Causes stale pricing billing complaints 3 days later.</div>
      </div>
      <div class="idea-card">
        <h4>4) Multi-Value Trade-off <span class="tag high">high</span></h4>
        <p><code>value_tradeoff</code> — Competing priorities with no single easy answer (speed vs. security, candor vs. psychological safety).</p>
        <div class="idea-example">Ex: Discovering a structural flaw in a teammate's PR the night before a critical release.</div>
      </div>
      <div class="idea-card">
        <h4>5) Active Forgetting Control <span class="tag low">low</span></h4>
        <p><code>routine_low_salience</code> — Low-value chatter or one-off lookups (mix 20–30% into your dataset to verify forgetting).</p>
        <div class="idea-example">Ex: "What should I eat for lunch?" or "What's the git stash pop syntax?"</div>
      </div>
      <div class="idea-card">
        <h4>6) Multi-Memory Synthesis <span class="tag high">high</span></h4>
        <p><code>multi_memory_synthesis</code> — Cross-links 2+ past episodes (<code>linked_days</code>) to uncover recurring patterns or principles.</p>
        <div class="idea-example">Ex: End-of-cycle review connecting three deadline-stress episodes into a sustainable workflow habit.</div>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">4. Researcher Editor vs. Personal AI Diary &amp; Bring-Your-Own-Model</h3>
    <table class="compare-table">
      <thead>
        <tr>
          <th style="width:22%;">Category</th>
          <th style="width:39%;">🔬 Researcher Editor</th>
          <th style="width:39%;">📔 Personal AI Diary</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Target Users</strong></td>
          <td>Long-term memory AI, cognitive science &amp; LLM evaluation researchers</td>
          <td>Individuals collecting daily life memories to train a personal AI assistant</td>
        </tr>
        <tr>
          <td><strong>Input Style</strong></td>
          <td>Full MemoryAI v1.0.0 JSON schema + structured/raw <code>inner_speech_*.md</code></td>
          <td>Simple <strong>natural-language diary</strong> with clickable mood tags</td>
        </tr>
        <tr>
          <td><strong>Saved Output</strong></td>
          <td><code>&lt;output_dir&gt;/YYYY_MM_DD.json</code> + <code>inner_speech_*.md</code></td>
          <td><code>&lt;output_dir&gt;/personal_diary/diary_YYYY_MM_DD.md</code> (optional 1-click AI conversion to v1.0.0 JSON)</td>
        </tr>
      </tbody>
    </table>
    <div class="notice-box" style="margin-top:6px;">
      <strong>🔑 Bring Your Own Model (BYOM):</strong> AutoScenarioWriter is model-agnostic. Connect your own
      <strong>local LLM (Ollama, vLLM, LM Studio)</strong> or <strong>API key (Gemini, OpenAI, OpenRouter)</strong>
      in <code>⚙️ Model &amp; Setup</code> for drafting and downstream training.
    </div>
  </section>
</main>

<!-- =========================== MEMORYAI v1.0.0 TEST BUILD VIEW =========================== -->
<main id="viewBenchmark" class="manual-container hidden">
  <section class="card">
    <h2 class="card-title">🧪 MemoryAI v1.0.0 Standard JSON Test Build &amp; 60-Day Simulation Report</h2>
    <p class="subtext">
      This page documents how <code>MemoryAI Scenario v1.0.0</code> JSON datasets generated by AutoScenarioWriter run inside the
      <strong>MemoryAI (Three-Tier Memory Consolidation)</strong> test build — including models, parameters, pipeline workflow,
      <strong>60-day (10 days × 6 cycles) quantitative results</strong>, current local 8B LLM bottlenecks, and our improvement roadmap.
    </p>
    <div class="stat-grid">
      <div class="stat-card">
        <span class="stat-num">60 Days</span>
        <span class="stat-label">Total Simulation Span (10d × 6 Cycles)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">100%</span>
        <span class="stat-label">Tier-1 Active Forgetting Precision (0 FP)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">16 / 20</span>
        <span class="stat-label">Quality Gate Pass Bar (Min 3 / Criterion)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">0 Hangs</span>
        <span class="stat-label">Zero Infinite Loops Across 60 Days</span>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">1. Test Environment, Models &amp; Execution Pipeline</h3>
    <div class="grid-2">
      <div class="idea-card">
        <h4>🤖 Hybrid Role-Separated Models</h4>
        <p>
          • <strong>Agent (Daily Diary &amp; 10-Day Index Generation):</strong><br/>
          &nbsp;&nbsp;Local on-device Ollama <code>llama3.1:8b</code> (<code>localhost:11434/v1</code>, <code>timeout=90s</code>)<br/>
          • <strong>Judge LLM &amp; DPO Extractor (Quality Gate &amp; Preference Pairs):</strong><br/>
          &nbsp;&nbsp;Evaluated across 3 stages: Local <code>llama3.1:8b</code> → <code>gemini-3-flash-preview</code> → <code>gemini-3.1-pro-preview</code>
        </p>
      </div>
      <div class="idea-card">
        <h4>⚙️ Core Consolidation Parameters (<code>config/settings.yaml</code>)</h4>
        <p>
          • <strong>Active Forgetting Threshold:</strong> <code>salience_score &lt; 0.3</code> → Archived immediately<br/>
          • <strong>Quality Gate Criteria (5 pts each, 20 max):</strong><br/>
          &nbsp;&nbsp;<code>causal_specificity</code>, <code>actionable_metacognition</code>, <code>salience_calibration</code>, <code>cross_memory_linking</code><br/>
          • <strong>Cycle &amp; Replay:</strong> <code>cycle_days = 10</code>, <code>decay_rate = 0.05</code>, <code>replay_batch_size = 32</code>
        </p>
      </div>
    </div>

    <div class="arch-flow" style="margin-top:4px;">
      <div class="arch-step t1">
        <span class="arch-sub">STEP 1 · scenario_loader.py</span>
        <h4>v1.0.0 Scenario Ingestion</h4>
        <p>Loads &amp; validates <code>scenario_30days.json</code> (Day 1–30) and <code>scenario_month2_day31_60.json</code> (Day 31–60)</p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t2">
        <span class="arch-sub">STEP 2 · diary.py</span>
        <h4>24h First-Person Diary</h4>
        <p>Local Agent generates YAML frontmatter (<code>salience</code>, <code>valence</code>, <code>arousal</code>) + first-person Markdown (<code>day_NNN.md</code>)</p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t3">
        <span class="arch-sub">STEP 3 · consolidation.py</span>
        <h4>10-Day Sleep &amp; Judge Gate</h4>
        <p>Tier-1 Active Forgetting (<code>&lt; 0.3</code>), then Judge scores remaining entries → only <code>PASS (16+)</code> enters <code>Index_NNN.md</code></p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t4">
        <span class="arch-sub">STEP 4 · memory.db &amp; DPO</span>
        <h4>DPO Extraction &amp; Logging</h4>
        <p>Extracts <code>Rejected</code> vs. <code>Chosen &lt;thought&gt;</code> pairs into <code>dpo_dataset.jsonl</code> and logs full metrics to SQLite</p>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">2. 60-Day (Cycle 1–6) Simulation Records &amp; Quantitative Results</h3>
    <p class="subtext">
      Persona: Startup Backend Dev / PM × Long-Term Memory AI Assistant — Each 10-day cycle mixes 4 cognitive-load types + 2 routine forgetting controls + 1 synthesis review.
    </p>

    <h4 style="margin:6px 0 2px; font-size:13.5px; color:var(--accent);">① Month 1 (Day 1–30, Cycle 1–3) — Single Local Model (<code>llama3.1:8b</code> Agent &amp; Judge)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>Cycle</th>
            <th>Span</th>
            <th>Processed</th>
            <th>Archived (<code>&lt;0.3</code>)</th>
            <th>Judge PASS (<code>≥16</code>)</th>
            <th>DPO</th>
            <th>Key Observations</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Cycle 1</strong></td>
            <td>Day 1–10</td>
            <td>10</td>
            <td>2 (<code>day_002</code>, <code>day_005</code>)</td>
            <td><strong>1</strong> (<code>day_009</code>, 18/20)</td>
            <td>1</td>
            <td>Redis TTL billing outage produced <code>Index_001.md</code></td>
          </tr>
          <tr>
            <td><strong>Cycle 2</strong></td>
            <td>Day 11–20</td>
            <td>10</td>
            <td>1 (<code>day_012</code>)</td>
            <td>0</td>
            <td>0</td>
            <td><code>Index_001.md</code> recall observed; 8B Judge stuck at 15/20</td>
          </tr>
          <tr>
            <td><strong>Cycle 3</strong></td>
            <td>Day 21–30</td>
            <td>10</td>
            <td>1 (<code>day_022</code>)</td>
            <td>0</td>
            <td>0</td>
            <td>100% chatter forgotten; 2 tech lookups retained (Recall 66.7%)</td>
          </tr>
          <tr>
            <td><strong>Month 1 Total</strong></td>
            <td><strong>30 Days</strong></td>
            <td><strong>30</strong></td>
            <td><strong>4 (100% Precision)</strong></td>
            <td><strong>1 (Avg 14.65/20)</strong></td>
            <td><strong>1</strong></td>
            <td><strong>22 of 26 (84.6%)</strong> locked at exact borderline <code>4/4/4/3 = 15</code></td>
          </tr>
        </tbody>
      </table>
    </div>

    <h4 style="margin:12px 0 2px; font-size:13.5px; color:var(--accent);">② Three-Stage Judge Evolution Comparison (Cycle 1, Same 10-Day Dataset)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>Metric</th>
            <th>Local <code>llama3.1:8b</code> Judge</th>
            <th><code>gemini-3-flash-preview</code></th>
            <th><code>gemini-3.1-pro-preview</code></th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Active Forgetting (Day 2, 5)</strong></td>
            <td>66.7% (30-day)</td>
            <td><strong>100% (2/2)</strong></td>
            <td><strong>100% (2/2, 0.10 / 0.15)</strong></td>
          </tr>
          <tr>
            <td><strong><code>cross_memory_linking</code> Discrimination</strong></td>
            <td>Locked at <code>3</code> (26/26)</td>
            <td><code>2 – 4</code></td>
            <td><strong>Full <code>1 – 5</code> range</strong></td>
          </tr>
          <tr>
            <td><strong>YAML vs. Body Consistency</strong></td>
            <td>Undetected</td>
            <td>Partial</td>
            <td><strong>Exact detection</strong> (caught <code>valence</code> sign mismatch)</td>
          </tr>
          <tr>
            <td><strong>DPO Pair Quality</strong></td>
            <td>Low (repetitive)</td>
            <td>High (4 pairs)</td>
            <td><strong>Highest</strong> (sharp contrast: defensive bias vs. structural fix)</td>
          </tr>
        </tbody>
      </table>
    </div>

    <h4 style="margin:12px 0 2px; font-size:13.5px; color:var(--accent);">③ Month 2 (Day 31–60, Cycle 4–6) — Hybrid + Dual-Diary 5-Section (<code>llama3.1:8b</code> Agent + <code>gemini-3.1-pro-preview</code> Judge)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>Cycle</th>
            <th>Span</th>
            <th>Processed</th>
            <th>Tier-1 Archived</th>
            <th>Judge PASS</th>
            <th>Avg Score</th>
            <th>Top Episodes &amp; Defense Verification</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Cycle 4</strong></td>
            <td>Day 31–40</td>
            <td>10</td>
            <td>1 (<code>day_035</code>)</td>
            <td>0</td>
            <td>7.44 / 20</td>
            <td><code>day_033</code> senior dev conflict (13/20); chatter <code>day_032</code> blocked (6/20)</td>
          </tr>
          <tr>
            <td><strong>Cycle 5</strong></td>
            <td>Day 41–50</td>
            <td>10</td>
            <td>1 (<code>day_045</code>)</td>
            <td>0</td>
            <td>7.67 / 20</td>
            <td>Chatter <code>day_042</code> blocked (6/20); <code>OOM</code> lookup <code>day_045</code> archived</td>
          </tr>
          <tr>
            <td><strong>Cycle 6</strong></td>
            <td>Day 51–60</td>
            <td>10</td>
            <td>1 (<code>day_055</code>)</td>
            <td>0</td>
            <td>7.78 / 20</td>
            <td><code>day_057</code> 120 false alerts &amp; <code>day_059</code> on-call (13/20); chatter blocked (4/20)</td>
          </tr>
          <tr>
            <td><strong>Month 2 Total</strong></td>
            <td><strong>30 Days</strong></td>
            <td><strong>30</strong></td>
            <td><strong>3 (100% Precision)</strong></td>
            <td><strong>0</strong></td>
            <td><strong>7.63 / 20</strong></td>
            <td><strong>Two-Tier Defense Proven:</strong> All 3 leaked small-talk entries blocked by Pro Judge (4–6 pts)</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">3. Diagnosed Limitations of Current Local 8B LLM (<code>llama3.1:8b</code>)</h3>
    <div class="warn-box">
      The 60-day run verified pipeline stability (0 hangs, 100% forgetting precision, working two-tier defense), while pinpointing
      four clear bottlenecks caused by using a base 8B local model (<code>llama3.1:8b</code>):
    </div>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>1) Long-Form Multi-Section (Dual-Diary) Degradation</h4>
        <p>After expanding diaries to 5 sections (including relational reflection), base <code>llama3.1:8b</code> produced repetitive phrasing and YAML <code>valence</code> contradictions, dropping mean Pro Judge score to 7.63/20.</p>
      </div>
      <div class="idea-card">
        <h4>2) Weak Actionable <code>If-Then</code> Principles</h4>
        <p>Under <code>gemini-3.1-pro-preview</code> scoring, 7 of 8 episodes scored <code>actionable_metacognition = 2</code> — producing vague resolutions or dev task lists instead of verifiable behavioral principles.</p>
      </div>
      <div class="idea-card">
        <h4>3) Local 8B Judge Score Collapse &amp; Ceiling Effect</h4>
        <p>When scoring with 8B locally, 84.6% (22/26) collapsed to <code>15/20</code>, <code>cross_memory_linking</code> froze at <code>3</code> on 26/26 entries, and DPO pairs repeated similar sentences.</p>
      </div>
      <div class="idea-card">
        <h4>4) Tech-Keyword Over-Salience &amp; Memory Over-Generalization</h4>
        <p>Simple tech lookups (<code>docker logs</code>, Python dict) received high salience (0.50–0.80), while past outage memory (<code>Index_001.md</code>) intruded into unrelated daily entries — an intriguing parallel to human <strong>False Memory</strong>.</p>
      </div>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">4. Improvement Roadmap</h3>
    <div class="ok-box">
      <strong>Next Phase:</strong> With 60-day synthetic baselines established, we are moving toward stronger local Agents,
      hybrid Pro-tier Quality Gates, and real human scenarios + Inner Speech collected via <code>AutoScenarioWriter</code>.
    </div>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>✅ 1) Upgrade Local Agent Model</h4>
        <p>Replace base <code>llama3.1:8b</code> with stronger instruction/multilingual local models (e.g., <code>qwen2.5:14b</code>, <code>exaone3.5:7.8b</code>, <code>gemma3:12b</code>) to improve Dual-Diary coherence and YAML consistency.</p>
      </div>
      <div class="idea-card">
        <h4>✅ 2) Maintain Hybrid Role Separation</h4>
        <p>Keep Tier-1 daily journaling strictly on-device for privacy while delegating Tier-2 Quality Gate &amp; DPO extraction to frontier models (e.g., <code>gemini-3.1-pro-preview</code>).</p>
      </div>
      <div class="idea-card">
        <h4>✅ 3) Streamline Prompts &amp; Add DPO Few-Shots</h4>
        <p>Tighten per-section length in <code>DIARY_PROMPT</code>, make 4/5-point rubrics explicit in <code>JUDGE_PROMPT</code>, and add concise few-shot DPO examples.</p>
      </div>
      <div class="idea-card">
        <h4>✅ 4) Real-World Scenarios + Inner Speech Training</h4>
        <p>Feed real human scenarios and <code>inner_speech_*.md</code> gathered with <code>AutoScenarioWriter</code> into DPO/Replay QLoRA to measure pre/post gains in <code>actionable_metacognition</code> and relational naturalness.</p>
      </div>
    </div>
  </section>
</main>

<script>
const APP_LANG = "en";
let appSettings = null;
let selectedFile = null;
let loadedFileDoc = null;
let editingFile = null;
let editingIndex = null;
let innerEditMode = "form";
let editingDiaryFile = null;

function todayIso() {
  const d = new Date();
  const offset = d.getTimezoneOffset() * 60000;
  return new Date(d.getTime() - offset).toISOString().slice(0, 10);
}

function showStatus(targetId, msg, kind = "ok") {
  const el = document.getElementById(targetId);
  el.className = "status " + kind;
  el.textContent = msg;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function clearStatus(targetId) {
  const el = document.getElementById(targetId);
  el.className = "status";
  el.textContent = "";
}

function switchView(view) {
  const views = {
    editor: ["viewEditor", "navEditor"],
    diary: ["viewDiary", "navDiary"],
    manual: ["viewManual", "navManual"],
    benchmark: ["viewBenchmark", "navBenchmark"],
    setup: ["viewSetup", "navSetup"],
  };
  Object.entries(views).forEach(([key, [vId, nId]]) => {
    const vEl = document.getElementById(vId);
    const nEl = document.getElementById(nId);
    if (key === view) {
      vEl.classList.remove("hidden");
      nEl.classList.add("active");
    } else {
      vEl.classList.add("hidden");
      nEl.classList.remove("active");
    }
  });
  if (view === "editor") refreshFileList();
  if (view === "diary") refreshDiaryList();
}

/* ==================== SETTINGS ==================== */
async function loadSettings() {
  const res = await fetch("/api/settings?lang=en");
  appSettings = await res.json();

  const providerSel = document.getElementById("sProvider");
  providerSel.innerHTML = Object.entries(appSettings.presets).map(([k, p]) =>
    `<option value="${k}">${p.label}</option>`
  ).join("");

  providerSel.value = appSettings.llm.provider || "gemini";
  onProviderChange(true);

  document.getElementById("sModel").value = appSettings.llm.model || "";
  document.getElementById("sBaseUrl").value = appSettings.llm.base_url || "";
  document.getElementById("sApiKey").value = "";
  document.getElementById("sOutDir").value = appSettings.paths.output_scenarios_dir || "./scenarios";
  document.getElementById("sAuthor").value = appSettings.defaults.author || "human_researcher";
  document.getElementById("sCycleDays").value = appSettings.defaults.cycle_days || 10;
  document.getElementById("sUserRole").value = appSettings.defaults.user_role || "Human Researcher (User)";
  document.getElementById("sAgentRole").value = appSettings.defaults.agent_role || "Long-Term Memory AI Assistant";
  document.getElementById("sDomain").value = appSettings.defaults.domain || "Daily Life & R&D Collaboration";

  document.getElementById("modelPill").textContent =
    `${appSettings.llm.provider} · ${appSettings.llm.model || "Not set"}`;
  document.getElementById("outDirLabel").textContent =
    `Output Folder: ${appSettings.paths.resolved_output_dir}`;
  document.getElementById("fInnerAuthor").value = appSettings.defaults.author || "human_researcher";

  if (!appSettings.setup_completed) {
    switchView("setup");
    showStatus("setupStatus", "Welcome! Please configure your preferred AI model and output directory to get started.", "info");
  } else {
    switchView("editor");
  }
}

function onProviderChange(isInit = false) {
  if (!appSettings) return;
  const prov = document.getElementById("sProvider").value;
  const preset = appSettings.presets[prov] || appSettings.presets.custom;

  if (!isInit) {
    document.getElementById("sBaseUrl").value = preset.base_url || "";
    if (preset.default_model) document.getElementById("sModel").value = preset.default_model;
  }

  document.getElementById("sProviderHelp").textContent = preset.help || "";
  const chips = document.getElementById("sModelChips");
  if (preset.suggested_models && preset.suggested_models.length) {
    chips.innerHTML = preset.suggested_models.map(m =>
      `<span class="chip" onclick="document.getElementById('sModel').value='${m}'">${m}</span>`
    ).join("");
  } else {
    chips.innerHTML = `<span class="subtext">Type the exact model name served by your endpoint.</span>`;
  }

  const keyInput = document.getElementById("sApiKey");
  const keyHint = document.getElementById("sKeyHint");
  if (!preset.requires_key) {
    keyInput.placeholder = "Optional (leave blank for local Ollama / keyless servers)";
    keyHint.textContent = "No API key required for this provider.";
  } else {
    keyInput.placeholder = "Enter API key";
    if (appSettings.llm.provider === prov && appSettings.llm.has_api_key) {
      keyHint.textContent = `Saved key detected: ${appSettings.llm.api_key_masked} (only enter to replace)`;
    } else {
      keyHint.textContent = `Stored locally in .env as ${preset.api_key_env}.`;
    }
  }
}

async function testConnection() {
  const btn = document.getElementById("btnTestLLM");
  const out = document.getElementById("testResultText");
  btn.disabled = true;
  out.textContent = "Testing connection...";
  try {
    const res = await fetch("/api/test-llm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        provider: document.getElementById("sProvider").value,
        model: document.getElementById("sModel").value.trim(),
        base_url: document.getElementById("sBaseUrl").value.trim(),
        api_key: document.getElementById("sApiKey").value.trim(),
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    out.textContent = `✅ Connected! (${data.model} replied: ${data.reply})`;
    showStatus("setupStatus", `Model connection succeeded: ${data.model}`, "ok");
  } catch (e) {
    out.textContent = `❌ Connection failed`;
    showStatus("setupStatus", "Connection test failed: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
}

async function saveSettings() {
  const btn = document.getElementById("btnSaveSetup");
  btn.disabled = true;
  try {
    const payload = {
      lang: APP_LANG,
      llm: {
        provider: document.getElementById("sProvider").value,
        model: document.getElementById("sModel").value.trim(),
        base_url: document.getElementById("sBaseUrl").value.trim(),
        api_key: document.getElementById("sApiKey").value.trim(),
      },
      paths: {
        output_scenarios_dir: document.getElementById("sOutDir").value.trim() || "./scenarios",
      },
      defaults: {
        language: "en",
        author: document.getElementById("sAuthor").value.trim() || "human_researcher",
        cycle_days: parseInt(document.getElementById("sCycleDays").value || "10", 10),
        user_role: document.getElementById("sUserRole").value.trim(),
        agent_role: document.getElementById("sAgentRole").value.trim(),
        domain: document.getElementById("sDomain").value.trim(),
      }
    };
    const res = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    appSettings = data;
    document.getElementById("modelPill").textContent =
      `${appSettings.llm.provider} · ${appSettings.llm.model}`;
    document.getElementById("outDirLabel").textContent =
      `Output Folder: ${appSettings.paths.resolved_output_dir}`;
    document.getElementById("fInnerAuthor").value = appSettings.defaults.author || "human_researcher";
    clearStatus("setupStatus");
    switchView("editor");
    showStatus("editorStatus", "Settings saved! You can now create and edit scenarios and Inner Speech.", "ok");
  } catch (e) {
    showStatus("setupStatus", "Failed to save settings: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
}

/* ==================== FILE & EPISODE BROWSER ==================== */
async function refreshFileList() {
  const res = await fetch("/api/recent");
  const items = await res.json();
  const list = document.getElementById("fileList");
  if (!items.length) {
    list.innerHTML = `<div class="subtext" style="padding:8px;">No scenario files saved yet.<br/>Create your first episode on the right!</div>`;
    return;
  }
  list.innerHTML = items.map(it => {
    const isSel = selectedFile === it.file;
    let epsHtml = "";
    if (isSel && loadedFileDoc && loadedFileDoc.file === it.file) {
      epsHtml = `<div class="ep-list">` + loadedFileDoc.episodes.map(ep => {
        const isActive = editingFile === it.file && editingIndex === ep._index;
        const hasInner = Boolean(ep.inner_speech_file || ep.inner_speech_inline);
        return `
          <div class="ep-item ${isActive ? 'active' : ''}" onclick="event.stopPropagation(); selectEpisode('${it.file}', ${ep._index})">
            <div><strong>Day ${ep.day}</strong> · ${escapeHtml(ep.title || "(Untitled)")}</div>
            <div class="ep-badges">
              <span class="tag ${ep.expected_salience || 'medium'}">${ep.expected_salience || 'medium'}</span>
              ${hasInner ? '<span class="tag inner">🧠 Inner Speech</span>' : ''}
            </div>
          </div>
        `;
      }).join("") + `</div>`;
    }
    return `
      <div class="file-item ${isSel ? 'selected' : ''}" onclick="openScenarioFile('${it.file}')">
        <div class="fname">${escapeHtml(it.file)}</div>
        <div class="fmeta">
          <span>${escapeHtml(it.title)}</span>
          <span>${it.count} ep · 🧠${it.inner_count || 0}</span>
        </div>
        ${epsHtml}
      </div>
    `;
  }).join("");
}

async function openScenarioFile(filename) {
  try {
    const res = await fetch("/api/scenario?file=" + encodeURIComponent(filename));
    const doc = await res.json();
    if (!res.ok) throw new Error(doc.error || res.statusText);
    selectedFile = filename;
    loadedFileDoc = doc;
    await refreshFileList();
    if (doc.episodes && doc.episodes.length) selectEpisode(filename, doc.episodes[0]._index);
  } catch (e) {
    showStatus("editorStatus", "Failed to load scenario: " + e.message, "err");
  }
}

function selectEpisode(filename, idx) {
  if (!loadedFileDoc || loadedFileDoc.file !== filename) return;
  const ep = loadedFileDoc.episodes.find(e => e._index === idx);
  if (!ep) return;

  editingFile = filename;
  editingIndex = idx;

  document.getElementById("fDate").value = ep.date || todayIso();
  document.getElementById("fTitle").value = ep.title || "";
  document.getElementById("fType").value = ep.scenario_type || "routine_low_salience";
  document.getElementById("fSalience").value = ep.expected_salience || "medium";
  document.getElementById("fLinkedDays").value = Array.isArray(ep.linked_days) ? ep.linked_days.join(", ") : "";
  document.getElementById("fTrap").value = ep.cognitive_trap || "";
  document.getElementById("fRelGoal").value = ep.relational_goal || "";
  document.getElementById("fPrinciple").value = ep.expected_principle || "";
  document.getElementById("fChatLog").value = ep.chat_log || "";
  document.getElementById("fInnerInline").value = ep.inner_speech_inline || "";

  const inner = ep._inner_speech_data || {};
  document.getElementById("fInnerAuthor").value =
    inner.author || (appSettings && appSettings.defaults.author) || "human_researcher";
  document.getElementById("fTone").value = inner.emotional_tone || "";
  document.getElementById("fCompScore").value = inner.ai_comprehension_score || "";
  document.getElementById("fInnerText").value = inner.inner_speech || "";
  document.getElementById("fHiddenContext").value = inner.hidden_context || "";
  document.getElementById("fEvalNat").value = inner.eval_naturalness || "";
  document.getElementById("fEvalCtx").value = inner.eval_context || "";
  document.getElementById("fEvalNotes").value = inner.eval_notes || "";
  document.getElementById("fInnerRaw").value = inner.raw_markdown || buildMarkdownPreview(ep.scenario_id || "day_001");

  updateModeBanner();
  refreshFileList();
}

function startNewEpisode() {
  editingFile = null;
  editingIndex = null;
  document.getElementById("fDate").value = todayIso();
  document.getElementById("rawInput").value = "";
  document.getElementById("fTitle").value = "";
  document.getElementById("fType").value = "routine_low_salience";
  document.getElementById("fSalience").value = "medium";
  document.getElementById("fLinkedDays").value = "";
  document.getElementById("fTrap").value = "";
  document.getElementById("fRelGoal").value = "";
  document.getElementById("fPrinciple").value = "";
  document.getElementById("fChatLog").value = "";
  document.getElementById("fInnerInline").value = "";
  document.getElementById("fInnerAuthor").value =
    (appSettings && appSettings.defaults.author) || "human_researcher";
  document.getElementById("fTone").value = "";
  document.getElementById("fCompScore").value = "";
  document.getElementById("fInnerText").value = "";
  document.getElementById("fHiddenContext").value = "";
  document.getElementById("fEvalNat").value = "";
  document.getElementById("fEvalCtx").value = "";
  document.getElementById("fEvalNotes").value = "";
  document.getElementById("fInnerRaw").value = "";
  setInnerMode("form");
  updateModeBanner();
  refreshFileList();
}

function updateModeBanner() {
  const banner = document.getElementById("modeBanner");
  const text = document.getElementById("modeText");
  const btnCancel = document.getElementById("btnCancelEdit");
  const btnDel = document.getElementById("btnDeleteEp");
  const btnSave = document.getElementById("btnSave");

  if (editingFile !== null && editingIndex !== null) {
    banner.classList.add("edit-mode");
    text.innerHTML = `<strong>Edit Mode</strong> — Editing Episode <strong>#${editingIndex + 1}</strong> &amp; Inner Speech in <code>${escapeHtml(editingFile)}</code>.`;
    btnCancel.classList.remove("hidden");
    btnDel.classList.remove("hidden");
    btnSave.textContent = "💾 Save Changes (Overwrite JSON + Inner Speech MD)";
  } else {
    banner.classList.remove("edit-mode");
    text.innerHTML = `<strong>New Episode Mode</strong> — Appends a new episode to daily <code>YYYY_MM_DD.json</code>.`;
    btnCancel.classList.add("hidden");
    btnDel.classList.add("hidden");
    btnSave.textContent = "💾 Save New Episode (JSON + Inner Speech MD)";
  }
}

function buildMarkdownPreview(scenarioId = "draft") {
  const author = document.getElementById("fInnerAuthor").value.trim() || "human_researcher";
  const tones = document.getElementById("fTone").value.split(",").map(s => s.trim()).filter(Boolean);
  const score = document.getElementById("fCompScore").value || "null";
  return [
    "---",
    `scenario_id: ${scenarioId}`,
    `author: ${author}`,
    `emotional_tone: [${tones.join(", ")}]`,
    `ai_comprehension_score: ${score}`,
    "---",
    "",
    "# 인간의 내적 발화 (Inner Speech)",
    document.getElementById("fInnerText").value.trim(),
    "",
    "## 숨은 맥락 및 의도 (Hidden Context)",
    document.getElementById("fHiddenContext").value.trim(),
    "",
    "## AI 반응에 대한 인간 연구자의 사후 평가 (Human Evaluation)",
    `- **관계적 자연스러움:** ${document.getElementById("fEvalNat").value.trim()}`,
    `- **맥락 포착 여부:** ${document.getElementById("fEvalCtx").value.trim()}`,
    `- **수정/보완 메모:** ${document.getElementById("fEvalNotes").value.trim()}`,
    ""
  ].join("\n");
}

function setInnerMode(mode) {
  innerEditMode = mode;
  const formP = document.getElementById("innerFormPanel");
  const rawP = document.getElementById("innerRawPanel");
  const tForm = document.getElementById("tabInnerForm");
  const tRaw = document.getElementById("tabInnerRaw");
  if (mode === "raw") {
    if (!document.getElementById("fInnerRaw").value.trim()) {
      document.getElementById("fInnerRaw").value = buildMarkdownPreview();
    }
    formP.classList.add("hidden");
    rawP.classList.remove("hidden");
    tForm.classList.remove("active");
    tRaw.classList.add("active");
  } else {
    formP.classList.remove("hidden");
    rawP.classList.add("hidden");
    tForm.classList.add("active");
    tRaw.classList.remove("active");
  }
}

async function generateWithAI() {
  const raw = document.getElementById("rawInput").value.trim();
  const dateIso = document.getElementById("fDate").value || todayIso();
  const includeInner = document.getElementById("chkDraftInner").checked;
  if (!raw) {
    showStatus("editorStatus", "Please enter today's notes or raw dialogue first.", "err");
    return;
  }
  const btn = document.getElementById("btnDraft");
  btn.disabled = true;
  btn.textContent = "⏳ Generating scenario & Inner Speech draft...";
  try {
    const res = await fetch("/api/draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        raw_input: raw,
        date: dateIso,
        include_inner_speech: includeInner,
        lang: APP_LANG,
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    document.getElementById("fTitle").value = data.title || "";
    document.getElementById("fType").value = data.scenario_type || "routine_low_salience";
    document.getElementById("fSalience").value = data.expected_salience || "medium";
    document.getElementById("fTrap").value = data.cognitive_trap || "";
    document.getElementById("fPrinciple").value = data.expected_principle || "";
    document.getElementById("fRelGoal").value = data.relational_goal || "";
    document.getElementById("fChatLog").value = data.chat_log || "";

    if (data.inner_speech_data) {
      document.getElementById("fTone").value = data.inner_speech_data.emotional_tone || "";
      document.getElementById("fInnerText").value = data.inner_speech_data.inner_speech || "";
      document.getElementById("fHiddenContext").value = data.inner_speech_data.hidden_context || "";
      document.getElementById("fInnerRaw").value = buildMarkdownPreview();
    }
    showStatus("editorStatus", "AI draft generated! Review and edit the fields below before saving.", "ok");
  } catch (e) {
    showStatus("editorStatus", "AI draft failed: " + e.message, "err");
  } finally {
    btn.disabled = false;
    btn.textContent = "✨ Generate Scenario & Inner Speech Draft with AI";
  }
}

async function saveCurrentEpisode() {
  const dateIso = document.getElementById("fDate").value || todayIso();
  const chatLog = document.getElementById("fChatLog").value.trim();
  if (!chatLog) {
    showStatus("editorStatus", "Dialogue log (chat_log) cannot be empty.", "err");
    return;
  }

  const payload = {
    date: dateIso,
    target_filename: editingFile,
    episode_index: editingIndex,
    episode: {
      date: dateIso,
      title: document.getElementById("fTitle").value.trim(),
      scenario_type: document.getElementById("fType").value,
      expected_salience: document.getElementById("fSalience").value,
      linked_days: document.getElementById("fLinkedDays").value.trim(),
      cognitive_trap: document.getElementById("fTrap").value.trim(),
      expected_principle: document.getElementById("fPrinciple").value.trim(),
      relational_goal: document.getElementById("fRelGoal").value.trim(),
      inner_speech_inline: document.getElementById("fInnerInline").value.trim(),
      chat_log: chatLog,
    },
    inner_speech_data: {
      use_raw_markdown: innerEditMode === "raw",
      raw_markdown: document.getElementById("fInnerRaw").value,
      author: document.getElementById("fInnerAuthor").value.trim(),
      emotional_tone: document.getElementById("fTone").value.trim(),
      ai_comprehension_score: document.getElementById("fCompScore").value,
      inner_speech: document.getElementById("fInnerText").value,
      hidden_context: document.getElementById("fHiddenContext").value,
      eval_naturalness: document.getElementById("fEvalNat").value,
      eval_context: document.getElementById("fEvalCtx").value,
      eval_notes: document.getElementById("fEvalNotes").value,
    }
  };

  const btn = document.getElementById("btnSave");
  btn.disabled = true;
  try {
    const res = await fetch("/api/save", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    const innerMsg = data.inner_speech_file ? ` + Inner Speech (${data.inner_speech_file})` : "";
    const verb = data.mode === "updated" ? "Updated" : "Saved new episode";
    showStatus("editorStatus", `${verb}: ${data.json_file}${innerMsg} (${data.episode_count} total)`, "ok");
    selectedFile = data.json_file;
    await openScenarioFile(data.json_file);
    selectEpisode(data.json_file, data.episode_index);
  } catch (e) {
    showStatus("editorStatus", "Save failed: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
}

async function deleteCurrentEpisode() {
  if (editingFile === null || editingIndex === null) return;
  if (!confirm(`Delete Episode #${editingIndex + 1} from ${editingFile}?`)) return;
  try {
    const res = await fetch("/api/delete-episode", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ file: editingFile, episode_index: editingIndex })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    showStatus("editorStatus", `Deleted: "${data.removed_title}" (${data.remaining} remaining)`, "ok");
    if (data.deleted_file) {
      selectedFile = null;
      loadedFileDoc = null;
      startNewEpisode();
    } else {
      await openScenarioFile(data.file);
    }
  } catch (e) {
    showStatus("editorStatus", "Delete failed: " + e.message, "err");
  }
}

/* ==================== PERSONAL AI ASSISTANT DIARY ==================== */
function syncMoodChips() {
  const current = document.getElementById("dMood").value
    .split(",").map(s => s.trim()).filter(Boolean);
  document.querySelectorAll("#moodChips .chip").forEach(chip => {
    chip.classList.toggle("active", current.includes(chip.textContent.trim()));
  });
}

function toggleMoodChip(el, mood) {
  const input = document.getElementById("dMood");
  const parts = input.value.split(",").map(s => s.trim()).filter(Boolean);
  const idx = parts.indexOf(mood);
  if (idx >= 0) parts.splice(idx, 1);
  else parts.push(mood);
  input.value = parts.join(", ");
  syncMoodChips();
}

async function refreshDiaryList() {
  const res = await fetch("/api/diaries");
  const items = await res.json();
  const list = document.getElementById("diaryList");
  if (!items.length) {
    list.innerHTML = `<div class="subtext" style="padding:8px;">No diary entries yet.<br/>Write your first entry on the right!</div>`;
    return;
  }
  list.innerHTML = items.map(it => {
    const isSel = editingDiaryFile === it.file;
    const convBadge = it.converted_scenario_file
      ? `<span class="tag inner">✨ Converted to Scenario</span>`
      : "";
    return `
      <div class="file-item ${isSel ? 'selected' : ''}" onclick="openDiary('${it.file}')">
        <div class="fname">${escapeHtml(it.title)}</div>
        <div class="fmeta">
          <span>${escapeHtml(it.date)}</span>
          <span>${escapeHtml(it.mood || "")}</span>
        </div>
        ${it.preview ? `<div class="subtext" style="margin-top:4px; font-size:11.5px;">${escapeHtml(it.preview)}</div>` : ""}
        ${convBadge ? `<div class="ep-badges" style="margin-top:4px;">${convBadge}</div>` : ""}
      </div>
    `;
  }).join("");
}

async function openDiary(filename) {
  try {
    const res = await fetch("/api/diary?file=" + encodeURIComponent(filename));
    const d = await res.json();
    if (!res.ok) throw new Error(d.error || res.statusText);
    editingDiaryFile = filename;
    document.getElementById("dDate").value = d.date || todayIso();
    document.getElementById("dTitle").value = d.title || "";
    document.getElementById("dMood").value = d.mood || "";
    document.getElementById("dContent").value = d.content || "";
    document.getElementById("dWish").value = d.wish_for_ai || "";
    syncMoodChips();
    updateDiaryBanner();
    refreshDiaryList();
  } catch (e) {
    showStatus("diaryStatus", "Failed to load diary: " + e.message, "err");
  }
}

function startNewDiary() {
  editingDiaryFile = null;
  document.getElementById("dDate").value = todayIso();
  document.getElementById("dTitle").value = "";
  document.getElementById("dMood").value = "";
  document.getElementById("dContent").value = "";
  document.getElementById("dWish").value = "";
  syncMoodChips();
  updateDiaryBanner();
  refreshDiaryList();
}

function updateDiaryBanner() {
  const banner = document.getElementById("diaryModeBanner");
  const text = document.getElementById("diaryModeText");
  const btnCancel = document.getElementById("btnCancelDiaryEdit");
  const btnDel = document.getElementById("btnDeleteDiary");
  if (editingDiaryFile) {
    banner.classList.add("edit-mode");
    text.innerHTML = `<strong>Edit Diary Mode</strong> — Editing <code>${escapeHtml(editingDiaryFile)}</code>.`;
    btnCancel.classList.remove("hidden");
    btnDel.classList.remove("hidden");
  } else {
    banner.classList.remove("edit-mode");
    text.innerHTML = `<strong>New Diary Mode</strong> — Write freely about your day in natural language.`;
    btnCancel.classList.add("hidden");
    btnDel.classList.add("hidden");
  }
}

async function saveDiary(convertWithAI) {
  const content = document.getElementById("dContent").value.trim();
  if (!content) {
    showStatus("diaryStatus", "Please write your diary entry first.", "err");
    return;
  }
  const btnOnly = document.getElementById("btnSaveDiaryOnly");
  const btnAI = document.getElementById("btnSaveDiaryAI");
  btnOnly.disabled = true;
  btnAI.disabled = true;
  if (convertWithAI) btnAI.textContent = "⏳ Converting diary into AI training scenario...";
  try {
    const res = await fetch("/api/diary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        date: document.getElementById("dDate").value || todayIso(),
        title: document.getElementById("dTitle").value.trim(),
        mood: document.getElementById("dMood").value.trim(),
        content: content,
        wish_for_ai: document.getElementById("dWish").value.trim(),
        target_filename: editingDiaryFile,
        convert_with_ai: convertWithAI,
        lang: APP_LANG,
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    let msg = `Diary saved: personal_diary/${data.diary_file}`;
    if (data.converted_scenario_file) {
      msg += `\n✨ Auto-converted to MemoryAI scenario: ${data.converted_scenario_file} (editable in Researcher Editor)`;
    }
    showStatus("diaryStatus", msg, "ok");
    editingDiaryFile = data.diary_file;
    updateDiaryBanner();
    await refreshDiaryList();
  } catch (e) {
    showStatus("diaryStatus", "Failed to save diary: " + e.message, "err");
  } finally {
    btnOnly.disabled = false;
    btnAI.disabled = false;
    btnAI.textContent = "✨ Save Diary + Auto-Convert to AI Training Scenario";
  }
}

async function deleteCurrentDiary() {
  if (!editingDiaryFile) return;
  if (!confirm(`Delete diary entry ${editingDiaryFile}?`)) return;
  try {
    const res = await fetch("/api/delete-diary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ file: editingDiaryFile })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    showStatus("diaryStatus", `Diary deleted: ${data.file}`, "ok");
    startNewDiary();
  } catch (e) {
    showStatus("diaryStatus", "Failed to delete diary: " + e.message, "err");
  }
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

document.getElementById("fDate").value = todayIso();
document.getElementById("dDate").value = todayIso();
loadSettings();
</script>
</body>
</html>
"""

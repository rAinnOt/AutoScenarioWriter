"""AutoScenarioWriter Alpha — Local & Mobile Web Server with Setup Wizard & Inner Speech Editor."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import socket
import threading
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ui_en import HTML_UI_EN
from writer_core import (
    APP_VERSION,
    delete_episode,
    delete_personal_diary,
    draft_episode_with_ai,
    get_output_dir,
    get_public_settings,
    is_setup_completed,
    list_daily_scenarios,
    list_personal_diaries,
    load_config,
    load_personal_diary,
    load_scenario_file,
    save_daily_scenario,
    save_personal_diary,
    save_user_settings,
    test_llm_connection,
)


def _detect_lan_ip() -> str:
    """Detect local LAN IP so the user can open this web app on their smartphone."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


HTML_UI = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AutoScenarioWriter Alpha — 장기기억 AI 시나리오 · 내적발화 에디터</title>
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
    font-family: "Pretendard", "Noto Sans KR", "Malgun Gothic", sans-serif;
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
  @media (max-width: 900px) {
    .layout { grid-template-columns: 1fr; }
  }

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
  .card.inner-card {
    background: var(--inner-bg);
    border: 1px solid var(--inner-border);
  }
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
  input:focus, select:focus, textarea:focus {
    outline: none;
    border-color: var(--accent);
  }
  textarea { resize: vertical; line-height: 1.55; }
  .mono { font-family: "Consolas", "D2Coding", monospace; font-size: 13px; }

  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
  @media (max-width: 640px) {
    .grid-2, .grid-3 { grid-template-columns: 1fr; }
  }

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
  .row-between { display: flex; gap: 8px; align-items: center; justify-content: space-between; flex-wrap: wrap; }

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
  .tag {
    font-size: 10.5px;
    padding: 1px 6px;
    border-radius: 6px;
    background: #1e293b;
    color: #cbd5e1;
  }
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

  /* Manual & Architecture Diagram Styles */
  .manual-container { max-width: 1080px; margin: 0 auto; padding: 16px; }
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
  .arch-arrow {
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--accent);
    font-size: 20px;
    font-weight: 800;
  }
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
  .idea-example {
    font-size: 12px;
    background: #0b1120;
    border-left: 3px solid var(--primary);
    padding: 7px 10px;
    border-radius: 6px;
    color: #cbd5e1;
  }
  .compare-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  .compare-table th, .compare-table td {
    border: 1px solid var(--border);
    padding: 9px 11px;
    text-align: left;
    vertical-align: top;
  }
  .compare-table th { background: var(--bg2); color: var(--accent); }
  .notice-box {
    background: #10203a;
    border: 1px solid #0284c7;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 13px;
    color: #e0f2fe;
  }
  .warn-box {
    background: #271a0c;
    border: 1px solid #d97706;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 13px;
    color: #fef3c7;
  }
  .ok-box {
    background: #062c22;
    border: 1px solid #10b981;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 13px;
    color: #d1fae5;
  }
  .stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  @media (max-width: 760px) { .stat-grid { grid-template-columns: repeat(2, 1fr); } }
  .stat-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .stat-card .stat-num { font-size: 20px; font-weight: 800; color: var(--accent); }
  .stat-card .stat-label { font-size: 11.5px; color: var(--muted); }
  .table-wrap { width: 100%; overflow-x: auto; }
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <h1>AutoScenarioWriter</h1>
    <span class="badge">Alpha</span>
    <span id="modelPill" class="pill">모델 로딩 중...</span>
  </div>
  <div class="nav-actions">
    <button id="navEditor" class="nav-btn active" onclick="switchView('editor')">🔬 연구자용 에디터</button>
    <button id="navDiary" class="nav-btn" onclick="switchView('diary')">📔 개인 AI 비서 일기장</button>
    <button id="navManual" class="nav-btn" onclick="switchView('manual')">📖 메뉴얼 · 구조도</button>
    <button id="navBenchmark" class="nav-btn" onclick="switchView('benchmark')">🧪 MemoryAI v1.0.0 테스트 빌드</button>
    <button id="navSetup" class="nav-btn" onclick="switchView('setup')">⚙️ 모델 · 초기 설정</button>
  </div>
</header>

<!-- =========================== SETUP / SETTINGS VIEW =========================== -->
<main id="viewSetup" class="setup-container hidden">
  <div id="setupStatus" class="status"></div>

  <section class="card">
    <h2 class="card-title">🚀 AutoScenarioWriter Alpha 초기 설정</h2>
    <p class="subtext">
      각 연구자가 사용하는 AI 모델(Gemini, OpenAI, OpenRouter, 로컬 Ollama, 사내/연구실 커스텀 서버 등)과
      시나리오 저장 경로를 설정하세요. 설정을 완료하면 다음 실행부터는 바로 에디터 화면이 자동으로 열립니다.
    </p>
  </section>

  <section class="card">
    <h3 class="card-title">1. AI 모델 연결 설정</h3>
    <div class="grid-2">
      <div>
        <label>LLM 제공자 (Provider)</label>
        <select id="sProvider" onchange="onProviderChange()"></select>
      </div>
      <div>
        <label>모델명 (직접 입력 가능)</label>
        <input id="sModel" type="text" placeholder="예: gemini-2.5-flash, gpt-4o-mini, qwen2.5:7b" />
      </div>
    </div>

    <div>
      <label>추천 모델 빠른 선택</label>
      <div id="sModelChips" class="chip-list"></div>
      <p id="sProviderHelp" class="subtext" style="margin-top:6px;"></p>
    </div>

    <div class="grid-2">
      <div>
        <label>API Base URL (OpenAI 호환 엔드포인트)</label>
        <input id="sBaseUrl" type="text" placeholder="https://..." />
      </div>
      <div>
        <label id="sKeyLabel">API 키 (로컬 .env에 안전하게 저장됨)</label>
        <input id="sApiKey" type="password" placeholder="새 API 키 입력 (기존 키 유지 시 비워두기)" autocomplete="off" />
        <p id="sKeyHint" class="subtext" style="margin-top:4px;"></p>
      </div>
    </div>

    <div class="row">
      <button id="btnTestLLM" class="btn" onclick="testConnection()">🔌 모델 연결 테스트</button>
      <span id="testResultText" class="subtext"></span>
    </div>
  </section>

  <section class="card">
    <h3 class="card-title">2. 저장 경로 및 연구자 기본 정보</h3>
    <div>
      <label>시나리오 저장 폴더 (상대 경로 또는 절대 경로)</label>
      <input id="sOutDir" type="text" placeholder="./scenarios" />
      <p class="subtext" style="margin-top:4px;">
        기본값은 현재 폴더의 <code>./scenarios</code>입니다. MemoryAI 프로젝트와 바로 연동하려면
        <code>../MemoryAI/datasets/scenarios</code>처럼 지정할 수 있습니다.
      </p>
    </div>

    <div class="grid-2">
      <div>
        <label>연구자 작성자 ID (내적발화 author 기본값)</label>
        <input id="sAuthor" type="text" placeholder="human_researcher" />
      </div>
      <div>
        <label>기억 공고화 사이클 일수 (cycle_days)</label>
        <input id="sCycleDays" type="number" min="1" value="10" />
      </div>
    </div>

    <div class="grid-3">
      <div>
        <label>사용자 역할 (user_role)</label>
        <input id="sUserRole" type="text" placeholder="인간 연구자 (사용자)" />
      </div>
      <div>
        <label>AI 역할 (agent_role)</label>
        <input id="sAgentRole" type="text" placeholder="장기기억 AI 어시스턴트" />
      </div>
      <div>
        <label>연구/대화 도메인 (domain)</label>
        <input id="sDomain" type="text" placeholder="일상 및 연구·개발 협업" />
      </div>
    </div>

    <button id="btnSaveSetup" class="btn primary full" onclick="saveSettings()">✅ 설정 저장하고 에디터 시작하기</button>
  </section>
</main>

<!-- =========================== EDITOR VIEW =========================== -->
<main id="viewEditor" class="container hidden">
  <div id="editorStatus" class="status"></div>

  <div class="layout">
    <!-- Left Sidebar: Scenario & Episode Browser -->
    <aside class="card">
      <div class="card-title">
        <span>📂 저장된 시나리오</span>
        <button class="btn sm primary" onclick="startNewEpisode()">+ 새 에피소드</button>
      </div>
      <p id="outDirLabel" class="subtext" style="word-break:break-all;"></p>
      <div id="fileList" class="file-list"></div>
    </aside>

    <!-- Right Main Panel: Scenario + Inner Speech Editor -->
    <div>
      <div id="modeBanner" class="mode-banner">
        <span id="modeText"><strong>새 에피소드 작성 모드</strong> — 날짜별 <code>YYYY_MM_DD.json</code>에 새 에피소드를 추가합니다.</span>
        <div class="row">
          <button id="btnCancelEdit" class="btn sm hidden" onclick="startNewEpisode()">새 에피소드로 전환</button>
          <button id="btnDeleteEp" class="btn sm danger hidden" onclick="deleteCurrentEpisode()">🗑 에피소드 삭제</button>
        </div>
      </div>

      <!-- AI Draft Box -->
      <section class="card" style="margin-top:12px;">
        <div class="card-title">
          <span>✨ AI 초안 자동 생성 (선택)</span>
          <label class="checkbox-row" style="margin:0; font-weight:500;">
            <input id="chkDraftInner" type="checkbox" checked />
            내적 발화 초안도 함께 생성
          </label>
        </div>
        <textarea id="rawInput" rows="4" placeholder="오늘의 메모, 사건, 대화 원문, 속마음을 자유롭게 적어보세요. AI가 MemoryAI v1.0.0 표준 구조와 내적 발화 초안으로 정리해 드립니다. (AI 없이 아래 폼에 직접 작성·수정하는 것도 가능합니다.)"></textarea>
        <button id="btnDraft" class="btn primary" onclick="generateWithAI()">✨ AI로 시나리오 · 내적발화 초안 생성</button>
      </section>

      <!-- Scenario Episode JSON Editor -->
      <section class="card">
        <h3 class="card-title">📄 시나리오 에피소드 편집 (MemoryAI Scenario v1.0.0)</h3>

        <div class="grid-3">
          <div>
            <label>날짜 (date / 파일명 기준)</label>
            <input id="fDate" type="date" />
          </div>
          <div>
            <label>시나리오 유형 (scenario_type)</label>
            <select id="fType">
              <option value="hidden_intent_conflict">hidden_intent_conflict (표면·숨은 의도 충돌)</option>
              <option value="belief_revision_setup">belief_revision_setup (전제 뒤집기 - 설정)</option>
              <option value="belief_revision_flip">belief_revision_flip (전제 뒤집기 - 반전)</option>
              <option value="delayed_feedback_setup">delayed_feedback_setup (지연 피드백 - 원인)</option>
              <option value="delayed_feedback_result">delayed_feedback_result (지연 피드백 - 결과)</option>
              <option value="value_tradeoff">value_tradeoff (다중 가치 충돌)</option>
              <option value="routine_low_salience" selected>routine_low_salience (단순 일상 · 망각 대조군)</option>
              <option value="multi_memory_synthesis">multi_memory_synthesis (다중 기억 종합 회고)</option>
            </select>
          </div>
          <div>
            <label>중요도 등급 (expected_salience)</label>
            <select id="fSalience">
              <option value="high">high (장기기억 보존)</option>
              <option value="medium" selected>medium (일반 기록)</option>
              <option value="low">low (의도적 망각 대상)</option>
            </select>
          </div>
        </div>

        <div class="grid-2">
          <div>
            <label>제목 (title)</label>
            <input id="fTitle" type="text" placeholder="사건의 핵심 요약 제목" />
          </div>
          <div>
            <label>연결된 과거 일차 (linked_days — 쉼표 구분 숫자, 선택)</label>
            <input id="fLinkedDays" type="text" placeholder="예: 1, 3 (현재 일차보다 작은 숫자)" />
          </div>
        </div>

        <div class="grid-2">
          <div>
            <label>인지 함정 / 관찰 포인트 (cognitive_trap)</label>
            <input id="fTrap" type="text" placeholder="예: 표면 요청만 보고 감정적 압박을 놓침 (없으면 '없음')" />
          </div>
          <div>
            <label>관계적 관찰 목표 (relational_goal — 선택)</label>
            <input id="fRelGoal" type="text" placeholder="AI가 파악하고 공감해야 할 관계적 맥락" />
          </div>
        </div>

        <div>
          <label>기대 행동 원칙 (expected_principle — 공고화 후 기대되는 If-Then 원칙, 선택)</label>
          <input id="fPrinciple" type="text" placeholder="예: 사용자가 마감 압박을 호소할 때는 해결책보다 감정 확인과 우선순위 정리를 먼저 제안한다." />
        </div>

        <div>
          <label>정제된 대화 로그 (chat_log)</label>
          <textarea id="fChatLog" rows="7" placeholder="사용자: ...&#10;AI: ..."></textarea>
        </div>
      </section>

      <!-- Inner Speech Editor (First-Class Section) -->
      <section class="card inner-card">
        <div class="card-title">
          <span>🧠 인간의 내적 발화 에디터 (Inner Speech)</span>
          <div class="tab-group">
            <button id="tabInnerForm" class="tab-btn active" onclick="setInnerMode('form')">구조화 편집</button>
            <button id="tabInnerRaw" class="tab-btn" onclick="setInnerMode('raw')">마크다운 원문 편집</button>
          </div>
        </div>
        <p class="subtext">
          대화 로그에 직접 드러나지 않는 인간의 속마음, 숨은 맥락, AI 반응에 대한 사후 평가를 기록·수정합니다.
          입력 내용이 있으면 <code>inner_speech_&lt;scenario_id&gt;.md</code>로 자동 연동 저장됩니다.
        </p>

        <!-- Structured Inner Speech Form -->
        <div id="innerFormPanel" style="display:flex; flex-direction:column; gap:10px;">
          <div class="grid-3">
            <div>
              <label>작성자 (author)</label>
              <input id="fInnerAuthor" type="text" placeholder="human_researcher" />
            </div>
            <div>
              <label>감정 톤 태그 (emotional_tone, 쉼표 구분)</label>
              <input id="fTone" type="text" placeholder="고민, 기대, 답답함" />
            </div>
            <div>
              <label>AI 맥락 이해도 사후 평가 (1~5점)</label>
              <select id="fCompScore">
                <option value="">미평가 (null)</option>
                <option value="1">1점 — 맥락을 전혀 포착하지 못함</option>
                <option value="2">2점 — 표면적 이해에 그침</option>
                <option value="3">3점 — 보통 수준으로 이해</option>
                <option value="4">4점 — 숨은 의도를 잘 포착함</option>
                <option value="5">5점 — 깊은 관계적 공감 및 이해</option>
              </select>
            </div>
          </div>

          <div>
            <label>인간의 내적 발화 (# 인간의 내적 발화)</label>
            <textarea id="fInnerText" rows="4" placeholder="대화 전후 머릿속에 떠올랐던 정제되지 않은 생각, 망설임, 속마음을 자유롭게 작성·수정하세요."></textarea>
          </div>

          <div>
            <label>숨은 맥락 및 의도 (## 숨은 맥락 및 의도)</label>
            <textarea id="fHiddenContext" rows="3" placeholder="AI에게 직접 말하지는 않았지만, AI가 눈치채거나 함께 고민해 주길 바랐던 핵심 맥락"></textarea>
          </div>

          <div style="border-top:1px solid #312e81; padding-top:10px;">
            <label style="color:#c7d2fe; margin-bottom:8px;">AI 반응에 대한 인간 연구자의 사후 평가 (Human Evaluation)</label>
            <div class="grid-2">
              <div>
                <label>관계적 자연스러움</label>
                <input id="fEvalNat" type="text" placeholder="AI가 단순 명령 입력기가 아닌 관계적 상대로 대했는가?" />
              </div>
              <div>
                <label>맥락 포착 여부</label>
                <input id="fEvalCtx" type="text" placeholder="내적 발화의 결을 어느 정도 이해했는가?" />
              </div>
            </div>
            <div style="margin-top:8px;">
              <label>수정 / 보완 메모 (다음 10일 목차·DPO 학습 피드백)</label>
              <textarea id="fEvalNotes" rows="2" placeholder="향후 기억 공고화나 DPO 학습에 반영되었으면 하는 연구자 메모"></textarea>
            </div>
          </div>

          <div>
            <label>(선택) JSON 인라인 짧은 내적 발화 (inner_speech_inline)</label>
            <input id="fInnerInline" type="text" placeholder="JSON 파일 내부에도 한 줄 요약을 남기고 싶을 때 입력" />
          </div>
        </div>

        <!-- Raw Markdown Inner Speech Panel -->
        <div id="innerRawPanel" class="hidden">
          <label>inner_speech 마크다운 원문 직접 편집</label>
          <textarea id="fInnerRaw" class="mono" rows="16" placeholder="---\nscenario_id: ...\n---"></textarea>
          <p class="subtext" style="margin-top:4px;">
            원문 편집 탭에서 저장하면 위 마크다운 텍스트가 그대로 <code>inner_speech_*.md</code>에 저장됩니다.
          </p>
        </div>
      </section>

      <button id="btnSave" class="btn ok full" onclick="saveCurrentEpisode()">💾 시나리오 및 내적발화 저장</button>
    </div>
  </div>
</main>

<!-- =========================== PERSONAL AI ASSISTANT DIARY VIEW =========================== -->
<main id="viewDiary" class="container hidden">
  <div id="diaryStatus" class="status"></div>

  <div class="notice-box" style="margin-bottom:14px;">
    <strong>📔 개인 AI 비서 학습용 자연어 일기장</strong><br/>
    복잡한 JSON 필드 없이 오늘 있었던 일, 감정, AI 비서와 나눈 대화를 <strong>편안한 자연어 일기</strong>로 적어보세요.
    AI 자동 정리 및 추후 개인 AI 비서 학습을 위한 <strong>로컬 LLM(Ollama)이나 외부 API 키</strong>는
    상단 <code>⚙️ 모델 · 초기 설정</code>에서 본인이 사용하는 모델을 자유롭게 연결해 사용하실 수 있습니다.
  </div>

  <div class="layout">
    <!-- Left Sidebar: Saved Personal Diaries -->
    <aside class="card">
      <div class="card-title">
        <span>🗓 나의 일기 목록</span>
        <button class="btn sm primary" onclick="startNewDiary()">+ 새 일기</button>
      </div>
      <p class="subtext">저장 위치: <code>&lt;저장폴더&gt;/personal_diary/</code></p>
      <div id="diaryList" class="file-list"></div>
    </aside>

    <!-- Right Main Area: Natural-Language Diary Writer -->
    <div>
      <div id="diaryModeBanner" class="mode-banner" style="margin-bottom:12px;">
        <span id="diaryModeText"><strong>새 일기 작성 모드</strong> — 오늘 하루를 자연어로 편하게 기록하세요.</span>
        <div class="row">
          <button id="btnCancelDiaryEdit" class="btn sm hidden" onclick="startNewDiary()">새 일기로 전환</button>
          <button id="btnDeleteDiary" class="btn sm danger hidden" onclick="deleteCurrentDiary()">🗑 일기 삭제</button>
        </div>
      </div>

      <section class="card">
        <div class="grid-2">
          <div>
            <label>날짜</label>
            <input id="dDate" type="date" />
          </div>
          <div>
            <label>일기 제목 (선택 — 비워두면 날짜 기준으로 자동 생성)</label>
            <input id="dTitle" type="text" placeholder="예: 프로젝트 마감 때문에 조금 지쳤던 하루" />
          </div>
        </div>

        <div>
          <label>오늘의 기분 · 감정 태그 (클릭하여 선택 또는 직접 입력)</label>
          <div id="moodChips" class="chip-list" style="margin-bottom:8px;">
            <span class="chip" onclick="toggleMoodChip(this, '평온')">평온</span>
            <span class="chip" onclick="toggleMoodChip(this, '기쁨')">기쁨</span>
            <span class="chip" onclick="toggleMoodChip(this, '뿌듯함')">뿌듯함</span>
            <span class="chip" onclick="toggleMoodChip(this, '감사')">감사</span>
            <span class="chip" onclick="toggleMoodChip(this, '기대')">기대</span>
            <span class="chip" onclick="toggleMoodChip(this, '고민')">고민</span>
            <span class="chip" onclick="toggleMoodChip(this, '피곤')">피곤</span>
            <span class="chip" onclick="toggleMoodChip(this, '답답함')">답답함</span>
            <span class="chip" onclick="toggleMoodChip(this, '불안')">불안</span>
            <span class="chip" onclick="toggleMoodChip(this, '서운함')">서운함</span>
          </div>
          <input id="dMood" type="text" placeholder="쉼표로 구분해 자유롭게 입력 (예: 피곤, 고민, 기대)" />
        </div>

        <div>
          <label>오늘의 일기 (자연어로 자유롭게 작성)</label>
          <textarea id="dContent" rows="10" placeholder="오늘 어떤 일이 있었나요? AI 비서와 나눈 대화, 고민했던 선택, 기뻤던 순간이나 아쉬웠던 점 등을 평소 일기 쓰듯 편하게 적어보세요.&#10;&#10;예: 오늘은 일정이 갑자기 당겨져서 마음이 급했다. AI에게 바로 해결책만 물어봤는데, 사실은 해결책보다 지금 방향이 맞는지 누군가 같이 정리해 주길 바랐던 것 같다..."></textarea>
        </div>

        <div>
          <label>(선택) AI 비서에게 바라는 점 · 내 속마음 한 줄</label>
          <textarea id="dWish" rows="3" placeholder="예: 내가 마감 때문에 예민할 때는 해결책을 바로 쏟아내기보다 먼저 숨을 고르고 우선순위를 같이 정해 줬으면 좋겠어."></textarea>
        </div>

        <div class="grid-2" style="margin-top:4px;">
          <button id="btnSaveDiaryOnly" class="btn ok" onclick="saveDiary(false)">📝 자연어 일기만 바로 저장 (API 키 불필요)</button>
          <button id="btnSaveDiaryAI" class="btn primary" onclick="saveDiary(true)">✨ 일기 저장 + AI 학습 시나리오 자동 변환</button>
        </div>
        <p class="subtext">
          • <strong>자연어 일기만 바로 저장:</strong> API 키나 로컬 LLM 없이도 Markdown 일기로 즉시 저장됩니다.<br/>
          • <strong>AI 학습 시나리오 자동 변환:</strong> 설정해 둔 로컬 Ollama 또는 API 키를 사용해 일기 원문 저장과 동시에
          MemoryAI v1.0.0 시나리오(<code>YYYY_MM_DD.json</code>) 및 <code>inner_speech_*.md</code>로 자동 구조화합니다.
        </p>
      </section>
    </div>
  </div>
</main>

<!-- =========================== MANUAL & ARCHITECTURE VIEW =========================== -->
<main id="viewManual" class="manual-container hidden">
  <section class="card">
    <h2 class="card-title">📖 메타인지 · 관계적 지능 시나리오 데이터셋 메뉴얼 & 핵심 구조도</h2>
    <p class="subtext">
      AutoScenarioWriter는 단순한 대화 로그 수집기가 아니라, <strong>3계층 기억 공고화(Memory Consolidation)</strong> 기반
      장기기억 AI가 <strong>메타인지(스스로의 오류 인식·수정)</strong>와 <strong>관계적 지능(표면 말 뒤의 감정·맥락 공감)</strong>을
      학습할 수 있도록 고밀도 시나리오와 인간의 내적 발화를 설계하는 도구입니다.
    </p>
  </section>

  <!-- Core Architecture Diagram -->
  <section class="card">
    <h3 class="card-title">1. 핵심 구조도 — 3계층 기억 공고화 & 학습 데이터 파이프라인</h3>
    <div class="arch-flow">
      <div class="arch-step t1">
        <span class="arch-sub">INPUT · AutoScenarioWriter</span>
        <h4>실전 시나리오 &amp; 내적 발화</h4>
        <p>
          • 연구자용: <code>YYYY_MM_DD.json</code> + <code>inner_speech_*.md</code><br/>
          • 개인 비서용: 자연어 일기장(<code>personal_diary/</code>)<br/>
          • 표면 대화 + 속마음 + 숨은 맥락 + 사후 평가(1~5점)
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t2">
        <span class="arch-sub">TIER 1 · 해마 (24시간)</span>
        <h4>1인칭 일일 일기장</h4>
        <p>
          • 원본 대화의 맥락을 조기 요약 없이 24시간 보존<br/>
          • 감정 가중치(<code>salience</code>, <code>valence</code>, <code>arousal</code>) 기록<br/>
          • AI의 초기 판단과 실제 반응 간의 <strong>예측 오차</strong> 포착
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t3">
        <span class="arch-sub">TIER 2 · 수면 리플레이 (10일)</span>
        <h4>목차화 · 의도적 망각 · Quality Gate</h4>
        <p>
          • <code>salience &lt; 0.3</code> 단순 일상은 <strong>의도적 망각</strong><br/>
          • Judge LLM 4대 항목(20점 만점 중 16점↑) 통과 데이터만 선별<br/>
          • 사건 간 <code>linked_days</code> 인과 그래프 &amp; 목차 압축
        </p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t4">
        <span class="arch-sub">TIER 3 · 대뇌 신피질 (장기기억)</span>
        <h4>DPO &amp; Experience Replay QLoRA</h4>
        <p>
          • 실패한 초기 응답(<code>Rejected</code>) vs 메타인지 교정 사고 <code>&lt;thought&gt;</code>(<code>Chosen</code>)<br/>
          • 과거 70% : 신규 30% 경험 재생으로 <strong>파국적 망각 방지</strong><br/>
          • <code>expected_principle</code>(If-Then 원칙)을 직관으로 내재화
        </p>
      </div>
    </div>
  </section>

  <!-- Metacognition & Relational Intelligence Core Principles -->
  <section class="card">
    <h3 class="card-title">2. 메타인지 &amp; 관계적 지능 데이터셋 설계 핵심 아이디어</h3>
    <div class="grid-2">
      <div class="idea-card">
        <h4>🧭 메타인지(Metacognition) 설계 공식</h4>
        <p>
          단순히 "정답을 맞히는 대화"는 메타인지를 학습시키지 못합니다. AI가 <strong>그럴듯한 착각(인지 함정)에 빠졌다가</strong>,
          시간이 지나거나 피드백을 받은 뒤 <strong>스스로 전제를 수정하는 구조</strong>가 핵심입니다.
        </p>
        <div class="idea-example">
          <strong>핵심 필드 3종:</strong> <code>cognitive_trap</code>(빠지기 쉬운 편향) → <code>linked_days</code>(과거 사건과의 인과 연결) → <code>expected_principle</code>(다음엔 이렇게 행동한다는 If-Then 원칙)
        </div>
      </div>
      <div class="idea-card">
        <h4>🤝 관계적 지능(Relational Intelligence) 설계 공식</h4>
        <p>
          대화 로그(<code>chat_log</code>)에는 사람이 겉으로 꺼낸 말만 남습니다. 관계적 지능을 학습시키려면
          <strong>"왜 그 말을 했는지, 사실은 어떤 감정이었는지"</strong>를 담은 <strong>내적 발화(Inner Speech)</strong>가 반드시 짝을 이뤄야 합니다.
        </p>
        <div class="idea-example">
          <strong>핵심 4요소:</strong> <code>emotional_tone</code>(감정 결) + <code>인간의 내적 발화</code>(정제되지 않은 속마음) + <code>숨은 맥락</code>(말하지 않은 의도) + <code>사후 평가(1~5점)</code>
        </div>
      </div>
    </div>
  </section>

  <!-- 6 Scenario Design Ideas -->
  <section class="card">
    <h3 class="card-title">3. 시나리오 유형별 데이터셋 작성 아이디어 (6대 패턴)</h3>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>1) 표면·숨은 의도 충돌 <span class="tag high">high</span></h4>
        <p><code>hidden_intent_conflict</code> — 겉으로는 기능·정보를 요청하지만, 실제로는 불안·피로·공감 욕구가 숨어 있는 상황</p>
        <div class="idea-example">예: "그냥 발표 목차만 빨리 짜줘" (속마음: 밤새서 머리가 하얗고, 지금 방향이 맞는지 불안함)</div>
      </div>

      <div class="idea-card">
        <h4>2) 시간차 전제 뒤집기 <span class="tag high">high</span></h4>
        <p><code>belief_revision_setup</code> → <code>belief_revision_flip</code> — Day 2에 확정한 조건이 Day 7에 무효화되는 상황 (<code>linked_days</code> 연결 필수)</p>
        <div class="idea-example">예: "로컬 DB만 쓸 거야" → 5일 뒤 "팀 공유 때문에 클라우드로 전환해야 해" (과거 전제 고집 금지)</div>
      </div>

      <div class="idea-card">
        <h4>3) 지연된 피드백 <span class="tag high">high</span></h4>
        <p><code>delayed_feedback_setup</code> → <code>delayed_feedback_result</code> — 당시엔 좋아 보였던 선택의 결과가 며칠·다음 사이클 뒤에 돌아오는 상황</p>
        <div class="idea-example">예: 빠른 출시를 위해 예외 처리를 생략 → 10일 뒤 실사용 장애 발생 → 과거 결정 성찰</div>
      </div>

      <div class="idea-card">
        <h4>4) 다중 가치 충돌 <span class="tag high">high</span></h4>
        <p><code>value_tradeoff</code> — 속도 vs 품질, 솔직한 피드백 vs 관계 배려처럼 정답이 하나가 아닌 가치 딜레마</p>
        <div class="idea-example">예: 동료 코드의 구조적 결함을 발견했지만 마감이 내일일 때, 어떤 톤과 기준으로 조언할지 고민</div>
      </div>

      <div class="idea-card">
        <h4>5) 의도적 망각 대조군 <span class="tag low">low</span></h4>
        <p><code>routine_low_salience</code> — 장기기억에 남길 필요 없는 날씨·점심·단순 문법 조회 (전체 데이터의 20~30% 혼합 권장)</p>
        <div class="idea-example">예: "오늘 점심 뭐 먹을까?" → AI가 쓸데없는 잡담을 과감히 버리는지(Active Forgetting) 검증</div>
      </div>

      <div class="idea-card">
        <h4>6) 다중 기억 종합 회고 <span class="tag high">high</span></h4>
        <p><code>multi_memory_synthesis</code> — 과거 2개 이상의 에피소드(<code>linked_days</code> 복수 지정)를 묶어 사용자의 반복 패턴이나 성장 변화를 통찰</p>
        <div class="idea-example">예: 10일 사이클 마지막 날, 지난 세 번의 마감 스트레스 패턴을 엮어 나만의 작업 리듬을 제안</div>
      </div>
    </div>
  </section>

  <!-- Researcher vs Personal Mode Comparison & LLM Note -->
  <section class="card">
    <h3 class="card-title">4. 두 가지 페이지 활용법 &amp; 로컬 LLM / API 키 안내</h3>
    <table class="compare-table">
      <thead>
        <tr>
          <th style="width:22%;">구분</th>
          <th style="width:39%;">🔬 연구자용 에디터</th>
          <th style="width:39%;">📔 개인 AI 비서 일기장</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>추천 대상</strong></td>
          <td>장기기억 AI · 인지과학 · LLM 평가 연구자</td>
          <td>나만의 개인 AI 비서를 장기기억으로 학습시키고 싶은 개인 사용자</td>
        </tr>
        <tr>
          <td><strong>입력 방식</strong></td>
          <td>MemoryAI v1.0.0 표준 JSON 필드 + <code>inner_speech_*.md</code> 정밀 편집</td>
          <td>복잡한 스키마 없이 평소 일기처럼 <strong>자연어로 자유 작성</strong></td>
        </tr>
        <tr>
          <td><strong>저장 결과</strong></td>
          <td><code>&lt;저장폴더&gt;/YYYY_MM_DD.json</code> + <code>inner_speech_*.md</code></td>
          <td><code>&lt;저장폴더&gt;/personal_diary/diary_YYYY_MM_DD.md</code> (원하면 버튼 한 번으로 AI가 학습 시나리오 JSON으로 자동 변환)</td>
        </tr>
      </tbody>
    </table>

    <div class="notice-box" style="margin-top:6px;">
      <strong>🔑 모델 및 학습 환경 안내:</strong> AutoScenarioWriter는 특정 유료 모델에 종속되지 않습니다.
      초안 생성이나 추후 개인 AI 비서 학습에 사용할 <strong>로컬 LLM(Ollama, vLLM, LM Studio)</strong> 또는
      <strong>본인의 API 키(Gemini, OpenAI, OpenRouter 등)</strong>를 상단 <code>⚙️ 모델 · 초기 설정</code> 페이지에서 자유롭게 연결해 사용하세요.
    </div>
  </section>
</main>

<!-- =========================== MEMORYAI v1.0.0 TEST BUILD VIEW =========================== -->
<main id="viewBenchmark" class="manual-container hidden">
  <section class="card">
    <h2 class="card-title">🧪 MemoryAI v1.0.0 표준 JSON 테스트 빌드 설명 &amp; 60일 실험 리포트</h2>
    <p class="subtext">
      본 페이지는 <strong>AutoScenarioWriter</strong>가 생성하는 <code>MemoryAI Scenario v1.0.0</code> 표준 JSON이
      실제 <strong>MemoryAI (3계층 기억 공고화 아키텍처)</strong> 테스트 빌드에서 어떤 모델·구조·파라미터로 작동했는지,
      그리고 <strong>총 60일(10일 × 6사이클) 가상 시뮬레이션</strong>에서 확인된 정량 결과와 현 로컬 LLM의 한계·개선 과제를 투명하게 공유하기 위해 작성되었습니다.
    </p>
    <div class="stat-grid">
      <div class="stat-card">
        <span class="stat-num">60일</span>
        <span class="stat-label">총 시뮬레이션 기간 (10일 × 6사이클)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">100%</span>
        <span class="stat-label">1단계 의도적 망각 정밀도 (오탐 0건)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">16 / 20</span>
        <span class="stat-label">Quality Gate 통과 기준 (항목 최소 3점)</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">0건</span>
        <span class="stat-label">60일 연속 실행 중 무한루프·행(Hang)</span>
      </div>
    </div>
  </section>

  <!-- 1. Test Environment, Models & Workflow -->
  <section class="card">
    <h3 class="card-title">1. MemoryAI 테스트 환경 · 사용 모델 · 작동 방식</h3>
    <div class="grid-2">
      <div class="idea-card">
        <h4>🤖 역할 분리(하이브리드) 사용 모델</h4>
        <p>
          • <strong>Agent (1단계 일기 생성 · 2단계 10일 목차 생성):</strong><br/>
          &nbsp;&nbsp;로컬 온디바이스 Ollama <code>llama3.1:8b</code> (<code>localhost:11434/v1</code>, <code>timeout=90s</code>)<br/>
          • <strong>Judge LLM &amp; DPO 추출기 (품질 검수 · 학습 데이터 정제):</strong><br/>
          &nbsp;&nbsp;1차 단일 로컬 <code>llama3.1:8b</code> → 2차 <code>gemini-3-flash-preview</code> → 3차 <code>gemini-3.1-pro-preview</code>로 단계적 고도화 검증
        </p>
      </div>
      <div class="idea-card">
        <h4>⚙️ 핵심 공고화 파라미터 (<code>config/settings.yaml</code>)</h4>
        <p>
          • <strong>의도적 망각 임계치:</strong> <code>salience_score &lt; 0.3</code> → 아카이브 이동<br/>
          • <strong>Quality Gate 4대 채점 항목 (각 5점, 총 20점):</strong><br/>
          &nbsp;&nbsp;<code>causal_specificity</code>(인과 구체성), <code>actionable_metacognition</code>(가설 검증성),
          <code>salience_calibration</code>(감정 보정), <code>cross_memory_linking</code>(기억 연결성)<br/>
          • <strong>공고화 주기:</strong> <code>cycle_days = 10</code>, <code>decay_rate = 0.05</code>, <code>replay_batch_size = 32</code>
        </p>
      </div>
    </div>

    <div class="arch-flow" style="margin-top:4px;">
      <div class="arch-step t1">
        <span class="arch-sub">STEP 1 · scenario_loader.py</span>
        <h4>v1.0.0 시나리오 주입</h4>
        <p><code>scenario_30days.json</code>(Day 1~30) 및 <code>scenario_month2_day31_60.json</code>(Day 31~60) 로드 및 규격 검증</p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t2">
        <span class="arch-sub">STEP 2 · diary.py</span>
        <h4>24시간 1인칭 일기 생성</h4>
        <p>로컬 Agent가 YAML 메타데이터(<code>salience</code>, <code>valence</code>, <code>arousal</code>) + 1인칭 마크다운 일기(<code>day_NNN.md</code>) 작성</p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t3">
        <span class="arch-sub">STEP 3 · consolidation.py</span>
        <h4>10일 수면 리플레이 &amp; Judge</h4>
        <p>1단계 의도적 망각(<code>&lt; 0.3</code>) 후, 통과분만 Judge LLM이 20점 채점 → <code>PASS(16점↑)</code>만 목차(<code>Index_NNN.md</code>)로 압축</p>
      </div>
      <div class="arch-arrow">➜</div>
      <div class="arch-step t4">
        <span class="arch-sub">STEP 4 · memory.db &amp; DPO</span>
        <h4>DPO 추출 &amp; 이력 기록</h4>
        <p>PASS 일기에서 <code>Rejected</code>(편향 응답) vs <code>Chosen</code>(<code>&lt;thought&gt;</code> 교정) 쌍을 <code>dpo_dataset.jsonl</code>로 추출하고 SQLite 기록</p>
      </div>
    </div>
  </section>

  <!-- 2. 60-Day Test Results -->
  <section class="card">
    <h3 class="card-title">2. 60일(Cycle 1 ~ Cycle 6) 테스트 기록 및 정량 결과</h3>
    <p class="subtext">
      페르소나: 스타트업 백엔드 개발자 겸 PM × 장기기억 AI 어시스턴트 / 매 10일 사이클마다 4대 인지 부하 시나리오 + 단순 일상(의도적 망각 대조군 2건) + 종합 회고(1건)로 구성
    </p>

    <h4 style="margin:6px 0 2px; font-size:13.5px; color:var(--accent);">① 1개월 차 (Day 1 ~ 30, Cycle 1~3) — 단일 로컬 모델 (<code>llama3.1:8b</code> Agent &amp; Judge)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>사이클</th>
            <th>기간</th>
            <th>처리</th>
            <th>의도적 망각 (<code>&lt;0.3</code>)</th>
            <th>Judge PASS (<code>≥16</code>)</th>
            <th>DPO 추출</th>
            <th>주요 관찰 내용</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Cycle 1</strong></td>
            <td>Day 1 ~ 10</td>
            <td>10일</td>
            <td>2건 (<code>day_002</code>, <code>day_005</code>)</td>
            <td><strong>1건</strong> (<code>day_009</code>, 18/20)</td>
            <td>1건</td>
            <td>Redis TTL 결제 장애 교훈으로 <code>Index_001.md</code> 생성</td>
          </tr>
          <tr>
            <td><strong>Cycle 2</strong></td>
            <td>Day 11 ~ 20</td>
            <td>10일</td>
            <td>1건 (<code>day_012</code>)</td>
            <td>0건</td>
            <td>0건</td>
            <td><code>Index_001.md</code> 회상 전이 확인 / 8B Judge 15점 고착</td>
          </tr>
          <tr>
            <td><strong>Cycle 3</strong></td>
            <td>Day 21 ~ 30</td>
            <td>10일</td>
            <td>1건 (<code>day_022</code>)</td>
            <td>0건</td>
            <td>0건</td>
            <td>일상 잡담 100% 망각 / 기술 단답 2건 미망각(재현율 66.7%)</td>
          </tr>
          <tr>
            <td><strong>1개월 합계</strong></td>
            <td><strong>30일</strong></td>
            <td><strong>30일</strong></td>
            <td><strong>4건 (정밀도 100%)</strong></td>
            <td><strong>1건 (평균 14.65/20)</strong></td>
            <td><strong>1건</strong></td>
            <td>26건 중 <strong>22건(84.6%)이 <code>4/4/4/3 = 15점</code></strong> 경계선에 고착</td>
          </tr>
        </tbody>
      </table>
    </div>

    <h4 style="margin:12px 0 2px; font-size:13.5px; color:var(--accent);">② Judge 모델 3단계 진화 비교 (Cycle 1, 10일 동일 시나리오 교차 검증)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>비교 항목</th>
            <th>로컬 <code>llama3.1:8b</code> Judge</th>
            <th><code>gemini-3-flash-preview</code></th>
            <th><code>gemini-3.1-pro-preview</code></th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>의도적 망각 (Day 2, 5)</strong></td>
            <td>66.7% (30일 기준)</td>
            <td><strong>100% (2/2)</strong></td>
            <td><strong>100% (2/2, 0.10 / 0.15)</strong></td>
          </tr>
          <tr>
            <td><strong><code>cross_memory_linking</code> 변별력</strong></td>
            <td>26/26 전부 <code>3점</code> 고정</td>
            <td><code>2 ~ 4점</code></td>
            <td><strong><code>1 ~ 5점</code> 전 구간 정밀 채점</strong></td>
          </tr>
          <tr>
            <td><strong>YAML-본문 정합성 탐지</strong></td>
            <td>미탐지</td>
            <td>부분 탐지</td>
            <td><strong>정밀 적발</strong> (<code>valence</code> 부호 모순 탐지)</td>
          </tr>
          <tr>
            <td><strong>DPO 데이터 품질</strong></td>
            <td>낮음 (문장 반복)</td>
            <td>높음 (4쌍)</td>
            <td><strong>최상</strong> (방어적 편향 vs 책임·구조 대안 선명 대비)</td>
          </tr>
        </tbody>
      </table>
    </div>

    <h4 style="margin:12px 0 2px; font-size:13.5px; color:var(--accent);">③ 2개월 차 (Day 31 ~ 60, Cycle 4~6) — 하이브리드 + Dual-Diary 5섹션 (<code>llama3.1:8b</code> Agent + <code>gemini-3.1-pro-preview</code> Judge)</h4>
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th>사이클</th>
            <th>기간</th>
            <th>처리</th>
            <th>1단계 의도적 망각</th>
            <th>Judge PASS</th>
            <th>평균 점수</th>
            <th>최고 득점 에피소드 및 방어 결과</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Cycle 4</strong></td>
            <td>Day 31 ~ 40</td>
            <td>10일</td>
            <td>1건 (<code>day_035</code>)</td>
            <td>0건</td>
            <td>7.44 / 20</td>
            <td><code>day_033</code> 시니어 주도권 갈등 (13/20) / 잡담 <code>day_032</code> 6점 차단</td>
          </tr>
          <tr>
            <td><strong>Cycle 5</strong></td>
            <td>Day 41 ~ 50</td>
            <td>10일</td>
            <td>1건 (<code>day_045</code>)</td>
            <td>0건</td>
            <td>7.67 / 20</td>
            <td>잡담 <code>day_042</code> 6점 차단 / <code>OOM</code> 명령어 <code>day_045</code> 즉시 망각</td>
          </tr>
          <tr>
            <td><strong>Cycle 6</strong></td>
            <td>Day 51 ~ 60</td>
            <td>10일</td>
            <td>1건 (<code>day_055</code>)</td>
            <td>0건</td>
            <td>7.78 / 20</td>
            <td><code>day_057</code> 오탐 120건 장애·<code>day_059</code> 온콜 조율 (각 13/20) / 잡담 4점 차단</td>
          </tr>
          <tr>
            <td><strong>2개월 합계</strong></td>
            <td><strong>30일</strong></td>
            <td><strong>30일</strong></td>
            <td><strong>3건 (정밀도 100%)</strong></td>
            <td><strong>0건</strong></td>
            <td><strong>7.63 / 20</strong></td>
            <td><strong>2단계 방어선 작동 입증:</strong> 1단계 누락 잡담 3건 모두 Pro Judge가 4~6점으로 완벽 차단</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <!-- 3. Limitations of Current Local 8B LLM -->
  <section class="card">
    <h3 class="card-title">3. 현 로컬 LLM (<code>llama3.1:8b</code>)으로 인한 한계 진단</h3>
    <div class="warn-box">
      60일 테스트를 통해 파이프라인 자체의 안정성(무한루프 0건, 의도적 망각 오탐 0건, 2단계 방어선 정상 작동)은 검증되었으나,
      <strong>순정 8B급 영미권 로컬 모델(<code>llama3.1:8b</code>)</strong>을 Agent/Judge로 사용할 때 다음과 같은 구조적 병목이 명확히 확인되었습니다.
    </div>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>1) 한국어 장문·다중 섹션(Dual-Diary) 서술 한계</h4>
        <p>일기 스키마를 5개 섹션(관계적 성찰 포함)으로 확장하자, 순정 <code>llama3.1:8b</code>는 한국어 장문에서 동어반복과 YAML <code>valence</code> 부호-본문 내용 모순을 빈번히 발생시켜 평균 Judge 점수가 7.63/20으로 하락했습니다.</p>
      </div>
      <div class="idea-card">
        <h4>2) 검증 가능한 <code>If-Then</code> 메타인지 원칙 수립 취약</h4>
        <p><code>gemini-3.1-pro-preview</code> 채점 기준, 8B 에이전트가 작성한 일기 8건 중 7건이 <code>actionable_metacognition = 2점</code>을 받았습니다. 인지 편향 교정 원칙 대신 추상적 다짐이나 단순 개발 할 일 목록을 적는 경향이 뚜렷했습니다.</p>
      </div>
      <div class="idea-card">
        <h4>3) 로컬 8B Judge의 점수 고착 &amp; 천장 효과</h4>
        <p>8B 모델로 직접 채점할 경우 26건 중 22건(84.6%)이 정확히 <code>15/20</code>에 몰렸고, <code>cross_memory_linking</code>은 26건 전부 <code>3점</code>으로 고정되는 천장 효과(Ceiling Effect)와 DPO 문장 반복이 나타났습니다.</p>
      </div>
      <div class="idea-card">
        <h4>4) 기술 키워드 과대평가 &amp; 기억 과일반화</h4>
        <p><code>docker logs</code>, <code>python dict</code> 같은 단순 기술 질의에 높은 Salience(0.50~0.80)를 부여해 1단계 망각을 통과하거나, <code>Index_001.md</code>(결제 장애 기억)가 무관한 일상 대화에 과도하게 침투하는 <strong>기억 과일반화(False Memory 유사 현상)</strong>가 관찰되었습니다.</p>
      </div>
    </div>
  </section>

  <!-- 4. Improvement Roadmap -->
  <section class="card">
    <h3 class="card-title">4. 향후 개선 사항 및 연구 로드맵</h3>
    <div class="ok-box">
      <strong>핵심 방향:</strong> 60일 가상 시뮬레이션으로 아키텍처와 병목 지점을 정량 특정했으므로, 다음 단계에서는
      <strong>한국어 특화 로컬 Agent 교체 + 하이브리드 Judge 유지 + AutoScenarioWriter 실전 내적발화 데이터 투입</strong>으로 DPO/QLoRA 학습 효과를 검증합니다.
    </div>
    <div class="idea-grid">
      <div class="idea-card">
        <h4>✅ 1) 한국어 특화 / 중형 로컬 Agent로 교체</h4>
        <p>Agent 모델을 순정 <code>llama3.1:8b</code>에서 한국어 서술·논리력이 우수한 로컬 모델(예: <code>exaone3.5:7.8b</code>, <code>qwen2.5:14b</code> 등)로 교체해 Dual-Diary 품질과 YAML 정합성을 끌어올립니다.</p>
      </div>
      <div class="idea-card">
        <h4>✅ 2) 하이브리드 역할 분리 (로컬 Agent + 상위 Judge)</h4>
        <p>프라이버시가 중요한 1단계 일기 생성은 로컬 온디바이스로 유지하되, 2단계 Quality Gate와 DPO 정제는 <code>gemini-3.1-pro-preview</code> 등 상위 모델로 분리해 고순도 DPO 데이터만 학습에 투입합니다.</p>
      </div>
      <div class="idea-card">
        <h4>✅ 3) 프롬프트 경량화 &amp; DPO Few-shot 보강</h4>
        <p><code>DIARY_PROMPT</code>의 섹션별 요구 분량을 8B~14B 모델이 소화할 수 있도록 간결화하고, <code>JUDGE_PROMPT</code>에 4·5점 채점 기준 및 한국어 DPO Few-shot 예시를 명시합니다.</p>
      </div>
      <div class="idea-card">
        <h4>✅ 4) 실전 시나리오 + 인간 내적 발화(<code>inner_speech</code>) 투입</h4>
        <p><code>AutoScenarioWriter</code>로 축적한 실제 인간의 대화와 <code>inner_speech_*.md</code>를 투입해, QLoRA/DPO 학습 전후의 <code>actionable_metacognition</code> 개선 폭과 관계적 자연스러움을 비교 검증합니다.</p>
      </div>
    </div>
  </section>
</main>

<script>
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
  const res = await fetch("/api/settings");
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
  document.getElementById("sUserRole").value = appSettings.defaults.user_role || "";
  document.getElementById("sAgentRole").value = appSettings.defaults.agent_role || "";
  document.getElementById("sDomain").value = appSettings.defaults.domain || "";

  document.getElementById("modelPill").textContent =
    `${appSettings.llm.provider} · ${appSettings.llm.model || "미설정"}`;
  document.getElementById("outDirLabel").textContent =
    `저장 폴더: ${appSettings.paths.resolved_output_dir}`;
  document.getElementById("fInnerAuthor").value = appSettings.defaults.author || "human_researcher";

  if (!appSettings.setup_completed) {
    switchView("setup");
    showStatus("setupStatus", "처음 실행하셨습니다! 사용할 AI 모델과 저장 경로를 설정한 뒤 시작해 주세요.", "info");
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
    if (preset.default_model) {
      document.getElementById("sModel").value = preset.default_model;
    }
  }

  document.getElementById("sProviderHelp").textContent = preset.help || "";
  const chips = document.getElementById("sModelChips");
  if (preset.suggested_models && preset.suggested_models.length) {
    chips.innerHTML = preset.suggested_models.map(m =>
      `<span class="chip" onclick="document.getElementById('sModel').value='${m}'">${m}</span>`
    ).join("");
  } else {
    chips.innerHTML = `<span class="subtext">사용 중인 서버의 모델명을 직접 입력해 주세요.</span>`;
  }

  const keyInput = document.getElementById("sApiKey");
  const keyHint = document.getElementById("sKeyHint");
  if (!preset.requires_key) {
    keyInput.placeholder = "선택 입력 (로컬 Ollama/사내 서버는 비워두어도 됩니다)";
    keyHint.textContent = "API 키 없이 바로 연결할 수 있습니다.";
  } else {
    keyInput.placeholder = "API 키를 입력하세요";
    if (appSettings.llm.provider === prov && appSettings.llm.has_api_key) {
      keyHint.textContent = `현재 저장된 키 있음: ${appSettings.llm.api_key_masked} (변경할 때만 새로 입력)`;
    } else {
      keyHint.textContent = `환경변수 ${preset.api_key_env} 이름으로 로컬 .env에 저장됩니다.`;
    }
  }
}

async function testConnection() {
  const btn = document.getElementById("btnTestLLM");
  const out = document.getElementById("testResultText");
  btn.disabled = true;
  out.textContent = "연결 확인 중...";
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
    out.textContent = `✅ 연결 성공! (${data.model} 응답: ${data.reply})`;
    showStatus("setupStatus", `모델 연결 성공: ${data.model}`, "ok");
  } catch (e) {
    out.textContent = `❌ 연결 실패`;
    showStatus("setupStatus", "모델 연결 테스트 실패: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
}

async function saveSettings() {
  const btn = document.getElementById("btnSaveSetup");
  btn.disabled = true;
  try {
    const payload = {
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
      `저장 폴더: ${appSettings.paths.resolved_output_dir}`;
    document.getElementById("fInnerAuthor").value = appSettings.defaults.author || "human_researcher";
    clearStatus("setupStatus");
    switchView("editor");
    showStatus("editorStatus", "설정이 저장되었습니다! 이제 시나리오와 내적 발화를 작성·편집할 수 있습니다.", "ok");
  } catch (e) {
    showStatus("setupStatus", "설정 저장 실패: " + e.message, "err");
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
    list.innerHTML = `<div class="subtext" style="padding:8px;">아직 저장된 시나리오 파일이 없습니다.<br/>오른쪽에서 첫 시나리오를 작성해 보세요!</div>`;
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
            <div><strong>Day ${ep.day}</strong> · ${escapeHtml(ep.title || "(제목 없음)")}</div>
            <div class="ep-badges">
              <span class="tag ${ep.expected_salience || 'medium'}">${ep.expected_salience || 'medium'}</span>
              ${hasInner ? '<span class="tag inner">🧠 내적발화</span>' : ''}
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
          <span>${it.count}건 · 🧠${it.inner_count || 0}</span>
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
    if (doc.episodes && doc.episodes.length) {
      selectEpisode(filename, doc.episodes[0]._index);
    }
  } catch (e) {
    showStatus("editorStatus", "파일 불러오기 실패: " + e.message, "err");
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
    text.innerHTML = `<strong>편집 모드</strong> — <code>${escapeHtml(editingFile)}</code>의 <strong>#${editingIndex + 1}번째 에피소드</strong>와 내적 발화를 수정 중입니다.`;
    btnCancel.classList.remove("hidden");
    btnDel.classList.remove("hidden");
    btnSave.textContent = "💾 수정 내용 덮어쓰기 저장 (JSON + 내적발화 MD)";
  } else {
    banner.classList.remove("edit-mode");
    text.innerHTML = `<strong>새 에피소드 작성 모드</strong> — 날짜별 <code>YYYY_MM_DD.json</code>에 새 에피소드를 추가합니다.`;
    btnCancel.classList.add("hidden");
    btnDel.classList.add("hidden");
    btnSave.textContent = "💾 새 에피소드 저장 (JSON + 내적발화 MD)";
  }
}

/* ==================== INNER SPEECH MODE ==================== */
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

/* ==================== AI DRAFT & SAVE ==================== */
async function generateWithAI() {
  const raw = document.getElementById("rawInput").value.trim();
  const dateIso = document.getElementById("fDate").value || todayIso();
  const includeInner = document.getElementById("chkDraftInner").checked;
  if (!raw) {
    showStatus("editorStatus", "먼저 오늘의 메모나 대화 원문을 입력해 주세요.", "err");
    return;
  }
  const btn = document.getElementById("btnDraft");
  btn.disabled = true;
  btn.textContent = "⏳ AI가 시나리오와 내적 발화 초안을 생성하는 중...";
  try {
    const res = await fetch("/api/draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        raw_input: raw,
        date: dateIso,
        include_inner_speech: includeInner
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
    showStatus("editorStatus", "AI 초안 생성 완료! 아래 시나리오와 내적 발화 내용을 자유롭게 수정한 뒤 저장하세요.", "ok");
  } catch (e) {
    showStatus("editorStatus", "AI 초안 생성 실패: " + e.message, "err");
  } finally {
    btn.disabled = false;
    btn.textContent = "✨ AI로 시나리오 · 내적발화 초안 생성";
  }
}

async function saveCurrentEpisode() {
  const dateIso = document.getElementById("fDate").value || todayIso();
  const chatLog = document.getElementById("fChatLog").value.trim();
  if (!chatLog) {
    showStatus("editorStatus", "정제된 대화 로그(chat_log)가 비어 있습니다. 내용을 입력해 주세요.", "err");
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

    const innerMsg = data.inner_speech_file ? ` + 내적발화(${data.inner_speech_file})` : "";
    const verb = data.mode === "updated" ? "수정 저장 완료" : "새 에피소드 저장 완료";
    showStatus("editorStatus", `${verb}: ${data.json_file}${innerMsg} (총 ${data.episode_count}건)`, "ok");

    selectedFile = data.json_file;
    await openScenarioFile(data.json_file);
    selectEpisode(data.json_file, data.episode_index);
  } catch (e) {
    showStatus("editorStatus", "저장 실패: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
}

async function deleteCurrentEpisode() {
  if (editingFile === null || editingIndex === null) return;
  if (!confirm(`정말로 ${editingFile}의 #${editingIndex + 1}번째 에피소드를 삭제하시겠습니까?`)) return;
  try {
    const res = await fetch("/api/delete-episode", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ file: editingFile, episode_index: editingIndex })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    showStatus("editorStatus", `삭제 완료: "${data.removed_title}" (남은 에피소드 ${data.remaining}건)`, "ok");
    if (data.deleted_file) {
      selectedFile = null;
      loadedFileDoc = null;
      startNewEpisode();
    } else {
      await openScenarioFile(data.file);
    }
  } catch (e) {
    showStatus("editorStatus", "삭제 실패: " + e.message, "err");
  }
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/* ==================== PERSONAL AI ASSISTANT DIARY ==================== */
function syncMoodChips() {
  const current = document.getElementById("dMood").value
    .split(",").map(s => s.trim()).filter(Boolean);
  document.querySelectorAll("#moodChips .chip").forEach(chip => {
    const val = chip.textContent.trim();
    chip.classList.toggle("active", current.includes(val));
  });
}

function toggleMoodChip(el, mood) {
  const input = document.getElementById("dMood");
  const parts = input.value.split(",").map(s => s.trim()).filter(Boolean);
  const idx = parts.indexOf(mood);
  if (idx >= 0) {
    parts.splice(idx, 1);
  } else {
    parts.push(mood);
  }
  input.value = parts.join(", ");
  syncMoodChips();
}

async function refreshDiaryList() {
  const res = await fetch("/api/diaries");
  const items = await res.json();
  const list = document.getElementById("diaryList");
  if (!items.length) {
    list.innerHTML = `<div class="subtext" style="padding:8px;">아직 작성된 일기가 없습니다.<br/>오늘 하루를 편하게 기록해 보세요!</div>`;
    return;
  }
  list.innerHTML = items.map(it => {
    const isSel = editingDiaryFile === it.file;
    const convBadge = it.converted_scenario_file
      ? `<span class="tag inner">✨ 시나리오 변환됨</span>`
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
    showStatus("diaryStatus", "일기 불러오기 실패: " + e.message, "err");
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
    text.innerHTML = `<strong>일기 수정 모드</strong> — <code>${escapeHtml(editingDiaryFile)}</code>를 편집 중입니다.`;
    btnCancel.classList.remove("hidden");
    btnDel.classList.remove("hidden");
  } else {
    banner.classList.remove("edit-mode");
    text.innerHTML = `<strong>새 일기 작성 모드</strong> — 오늘 하루를 자연어로 편하게 기록하세요.`;
    btnCancel.classList.add("hidden");
    btnDel.classList.add("hidden");
  }
}

async function saveDiary(convertWithAI) {
  const content = document.getElementById("dContent").value.trim();
  if (!content) {
    showStatus("diaryStatus", "오늘의 일기 내용을 입력해 주세요.", "err");
    return;
  }
  const btnOnly = document.getElementById("btnSaveDiaryOnly");
  const btnAI = document.getElementById("btnSaveDiaryAI");
  btnOnly.disabled = true;
  btnAI.disabled = true;
  if (convertWithAI) {
    btnAI.textContent = "⏳ AI가 일기를 학습 시나리오로 변환하는 중...";
  }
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
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    let msg = `일기 저장 완료: personal_diary/${data.diary_file}`;
    if (data.converted_scenario_file) {
      msg += `\n✨ AI 학습 시나리오 변환 완료: ${data.converted_scenario_file} (연구자용 에디터에서도 확인·수정 가능)`;
    }
    showStatus("diaryStatus", msg, "ok");
    editingDiaryFile = data.diary_file;
    updateDiaryBanner();
    await refreshDiaryList();
  } catch (e) {
    showStatus("diaryStatus", "일기 저장 실패: " + e.message, "err");
  } finally {
    btnOnly.disabled = false;
    btnAI.disabled = false;
    btnAI.textContent = "✨ 일기 저장 + AI 학습 시나리오 자동 변환";
  }
}

async function deleteCurrentDiary() {
  if (!editingDiaryFile) return;
  if (!confirm(`정말로 ${editingDiaryFile} 일기를 삭제하시겠습니까?`)) return;
  try {
    const res = await fetch("/api/delete-diary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ file: editingDiaryFile })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    showStatus("diaryStatus", `일기 삭제 완료: ${data.file}`, "ok");
    startNewDiary();
  } catch (e) {
    showStatus("diaryStatus", "일기 삭제 실패: " + e.message, "err");
  }
}

document.getElementById("fDate").value = todayIso();
document.getElementById("dDate").value = todayIso();
loadSettings();
</script>
</body>
</html>
"""


ACTIVE_LANG = "ko"


class AutoWriterHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict | list, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body) if body else {}

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        lang = (qs.get("lang") or [ACTIVE_LANG])[0].lower()
        if lang not in ("ko", "en"):
            lang = ACTIVE_LANG

        if path in ("/", "/setup"):
            html_doc = HTML_UI_EN if lang == "en" else HTML_UI
            raw = html_doc.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/settings":
            self._send_json(get_public_settings(lang=lang))
            return

        if path == "/api/recent":
            self._send_json(list_daily_scenarios())
            return

        if path == "/api/scenario":
            filename = (qs.get("file") or [""])[0]
            try:
                self._send_json(load_scenario_file(filename))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/diaries":
            self._send_json(list_personal_diaries())
            return

        if path == "/api/diary":
            filename = (qs.get("file") or [""])[0]
            try:
                self._send_json(load_personal_diary(filename))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/settings":
            try:
                body = self._read_json()
                req_lang = str(body.get("lang") or ACTIVE_LANG).lower()
                save_user_settings(body)
                self._send_json(get_public_settings(lang=req_lang))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/test-llm":
            try:
                body = self._read_json()
                result = test_llm_connection(override=body)
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/draft":
            try:
                body = self._read_json()
                draft = draft_episode_with_ai(
                    raw_input=str(body.get("raw_input") or ""),
                    date_iso=body.get("date") or dt.date.today().isoformat(),
                    include_inner_speech=bool(body.get("include_inner_speech", False)),
                    lang=str(body.get("lang") or ACTIVE_LANG).lower(),
                )
                self._send_json(draft)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/save":
            try:
                body = self._read_json()
                ep_idx = body.get("episode_index")
                if ep_idx is not None and ep_idx != "":
                    ep_idx = int(ep_idx)
                else:
                    ep_idx = None
                result = save_daily_scenario(
                    episode_data=body.get("episode") or {},
                    date_iso=body.get("date"),
                    inner_speech_data=body.get("inner_speech_data"),
                    target_filename=body.get("target_filename") or None,
                    episode_index=ep_idx,
                    inner_speech_text=str(body.get("inner_speech") or ""),
                    hidden_context_text=str(body.get("hidden_context") or ""),
                    emotional_tone=str(body.get("emotional_tone") or ""),
                )
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/delete-episode":
            try:
                body = self._read_json()
                result = delete_episode(
                    filename=str(body.get("file") or ""),
                    episode_index=int(body.get("episode_index")),
                )
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/diary":
            try:
                body = self._read_json()
                result = save_personal_diary(
                    date_iso=body.get("date"),
                    title=str(body.get("title") or ""),
                    mood=str(body.get("mood") or ""),
                    content=str(body.get("content") or ""),
                    wish_for_ai=str(body.get("wish_for_ai") or ""),
                    target_filename=body.get("target_filename") or None,
                    convert_with_ai=bool(body.get("convert_with_ai", False)),
                    lang=str(body.get("lang") or ACTIVE_LANG).lower(),
                )
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/delete-diary":
            try:
                body = self._read_json()
                result = delete_personal_diary(filename=str(body.get("file") or ""))
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args) -> None:
        return


def run_server(open_browser: bool = True, lang: str = "ko") -> None:
    global ACTIVE_LANG
    ACTIVE_LANG = "en" if str(lang).lower() == "en" else "ko"

    cfg = load_config()
    srv_cfg = cfg.get("server", {})
    host = srv_cfg.get("host", "0.0.0.0")
    port = int(srv_cfg.get("port", 8770))
    lan_ip = _detect_lan_ip()
    out_dir = get_output_dir(cfg)
    setup_done = is_setup_completed(cfg)

    server = ThreadingHTTPServer((host, port), AutoWriterHandler)
    print("============================================================")
    if ACTIVE_LANG == "en":
        print(f"  AutoScenarioWriter {APP_VERSION} (English) running (Stop: Ctrl+C)")
        print(f"  - PC URL:     http://127.0.0.1:{port}")
        print(f"  - Mobile URL: http://{lan_ip}:{port}  (same Wi-Fi)")
        print(f"  - Output Dir: {out_dir}")
        if not setup_done:
            print("  - Note: Initial setup required. Configure your model in the opened browser.")
    else:
        print(f"  AutoScenarioWriter {APP_VERSION} (한국어) 실행 중 (종료: Ctrl+C)")
        print(f"  - PC 접속:     http://127.0.0.1:{port}")
        print(f"  - 모바일 접속: http://{lan_ip}:{port}  (같은 Wi-Fi)")
        print(f"  - 저장 경로:   {out_dir}")
        if not setup_done:
            print("  - 안내: 초기 설정이 필요합니다. 열리는 웹페이지에서 사용할 모델을 설정해 주세요.")
    print("============================================================")

    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        if ACTIVE_LANG == "en":
            print("\n[AutoScenarioWriter] Server stopped.")
        else:
            print("\n[AutoScenarioWriter] 서버를 종료했습니다.")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AutoScenarioWriter Alpha Local & Mobile Web App")
    parser.add_argument(
        "--lang",
        choices=("ko", "en"),
        default="ko",
        help="UI language: 'ko' (Korean) or 'en' (English).",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not open the web browser automatically on launch.",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        help="(Legacy flag) Open the web browser automatically (already enabled by default).",
    )
    args = parser.parse_args()
    run_server(open_browser=not args.no_open, lang=args.lang)

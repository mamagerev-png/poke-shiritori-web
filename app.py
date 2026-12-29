<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>ポケモンしりとり 最大連鎖チェッカー</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --card: #ffffff;
      --text: #16202a;
      --muted: #5c6b7a;
      --border: #dce4ee;
      --accent: #2563eb;
      --accent-soft: #eff6ff;
      --danger-bg: #fff1f2;
      --danger-border: #e11d48;
      --danger-text: #9f1239;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 20px 14px 88px;
    }
    .wrap {
      max-width: 560px;
      margin: 0 auto;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px;
      margin-bottom: 14px;
      box-shadow: 0 4px 16px rgba(22, 32, 42, 0.04);
    }
    h1 {
      margin: 0 0 6px;
      font-size: 20px;
    }
    .sub {
      margin: 0 0 14px;
      font-size: 13px;
      color: var(--muted);
    }
    .search-row {
      display: flex;
      gap: 8px;
    }
    input[type="text"] {
      flex: 1 1 auto;
      min-width: 0;
      min-height: 48px;
      padding: 10px 14px;
      border: 1.5px solid var(--border);
      border-radius: 12px;
      font-size: 17px;
      background: #fff;
      color: var(--text);
    }
    input[type="text"]:focus {
      outline: none;
      border-color: var(--accent);
    }
    button {
      min-height: 48px;
      padding: 10px 16px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: #fff;
      color: var(--text);
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
      touch-action: manipulation;
    }
    button.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
      white-space: nowrap;
    }
    button:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }
    .quick-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;
    }
    .chip {
      min-height: 34px;
      padding: 4px 10px;
      font-size: 13px;
      font-weight: 600;
      border-radius: 999px;
      background: var(--accent-soft);
      border-color: #bfdbfe;
      color: var(--accent);
    }
    .status {
      margin-top: 12px;
      font-size: 13px;
      color: var(--muted);
      min-height: 20px;
    }
    .hero-result {
      text-align: center;
      padding: 18px 12px;
      border-radius: 14px;
      background: var(--accent-soft);
      border: 1.5px solid #bfdbfe;
    }
    .hero-result.n-end {
      background: var(--danger-bg);
      border-color: var(--danger-border);
    }
    .hero-label {
      font-size: 13px;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .hero-num {
      font-size: 44px;
      font-weight: 800;
      line-height: 1.1;
      color: var(--accent);
    }
    .hero-result.n-end .hero-num {
      color: var(--danger-text);
    }
    .hero-sub {
      margin-top: 6px;
      font-size: 14px;
      font-weight: 600;
    }
    .chain {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .chain-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 11px 14px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: #fff;
      font-size: 15px;
    }
    .chain-item.active {
      border-color: var(--accent);
      background: var(--accent-soft);
      font-weight: 700;
    }
    .chain-item.n-end {
      border-color: var(--danger-border);
      background: var(--danger-bg);
      color: var(--danger-text);
    }
    .edge {
      font-size: 12px;
      color: var(--muted);
    }
    .controls {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-bottom: 10px;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>ポケモンしりとり 最大チェッカー</h1>
      <p class="sub">スタートしたいポケモン名を入れると、最大で何匹つなげるかを表示します。</p>
      <form id="searchForm" class="search-row">
        <input id="pokemonInput" type="text" placeholder="例: フシギダネ" required />
        <button id="runBtn" type="submit" class="primary">調べる</button>
      </form>
      <div class="quick-row">
        <button type="button" class="chip" data-poke="フシギダネ">フシギダネ</button>
        <button type="button" class="chip" data-poke="ピカチュウ">ピカチュウ</button>
        <button type="button" class="chip" data-poke="リザードン">リザードン</button>
        <button type="button" class="chip" data-poke="サンプル">サンプル表示</button>
      </div>
      <div id="status" class="status">ポケモン名を入力して「調べる」を押してください。</div>
    </div>

    <div class="card">
      <div id="heroBox" class="hero-result">
        <div class="hero-label">最大連鎖数</div>
        <div id="maxCount" class="hero-num">-</div>
        <div id="heroSub" class="hero-sub">まだ結果がありません</div>
      </div>
    </div>

    <div class="card">
      <div class="controls">
        <button id="prevBtn" type="button" disabled>前へ</button>
        <button id="playBtn" type="button" class="primary" disabled>再生</button>
        <button id="nextBtn" type="button" disabled>次へ</button>
      </div>
      <div id="chainBox" class="chain"></div>
    </div>
  </div>

  <script>
    const els = {
      form: document.getElementById("searchForm"),
      input: document.getElementById("pokemonInput"),
      runBtn: document.getElementById("runBtn"),
      status: document.getElementById("status"),
      heroBox: document.getElementById("heroBox"),
      maxCount: document.getElementById("maxCount"),
      heroSub: document.getElementById("heroSub"),
      chainBox: document.getElementById("chainBox"),
      prevBtn: document.getElementById("prevBtn"),
      playBtn: document.getElementById("playBtn"),
      nextBtn: document.getElementById("nextBtn"),
    };

    let trail = [];
    let currentIdx = -1;
    let playTimer = null;
    let pollTimer = null;

    function stopPlay() {
      if (playTimer) {
        clearInterval(playTimer);
        playTimer = null;
      }
      els.playBtn.textContent = "再生";
    }

    function stopPoll() {
      if (pollTimer) {
        clearTimeout(pollTimer);
        pollTimer = null;
      }
    }

    function renderChain(activeIdx = 0) {
      els.chainBox.innerHTML = "";
      if (!trail.length) {
        els.prevBtn.disabled = els.playBtn.disabled = els.nextBtn.disabled = true;
        return;
      }
      currentIdx = Math.max(0, Math.min(activeIdx, trail.length - 1));
      trail.forEach((item, idx) => {
        const isNEnd = Boolean(item.is_n_end || item.v === "END");
        const row = document.createElement("div");
        row.className = "chain-item" + (idx === currentIdx ? " active" : "") + (isNEnd ? " n-end" : "");
        row.innerHTML = `
          <span>${idx + 1}. ${item.name}</span>
          <span class="edge">${item.u ?? ""} → ${item.v ?? ""}${isNEnd ? " [ン終]" : ""}</span>
        `;
        row.addEventListener("click", () => {
          stopPlay();
          renderChain(idx);
        });
        els.chainBox.appendChild(row);
      });
      const activeEl = els.chainBox.children[currentIdx];
      if (activeEl) activeEl.scrollIntoView({ block: "nearest" });

      els.prevBtn.disabled = currentIdx === 0;
      els.nextBtn.disabled = currentIdx === trail.length - 1;
      els.playBtn.disabled = false;
    }

    function applyResult(data, startName) {
      stopPlay();
      trail = Array.isArray(data.trail) ? data.trail : [];
      const count = data.count ?? trail.length;
      const last = trail[trail.length - 1];
      const endedByN = Boolean(last && (last.is_n_end || last.v === "END"));

      els.maxCount.textContent = trail.length ? `${count}匹` : "0匹";
      els.heroBox.classList.toggle("n-end", endedByN);
      els.heroSub.textContent = trail.length
        ? `${startName} からスタート（${endedByN ? "「ン」で終了" : "途中で終了"}）`
        : "つながる経路が見つかりませんでした";
      renderChain(0);
    }

    function showSample() {
      stopPoll();
      els.status.textContent = "サンプル結果を表示中";
      applyResult({
        count: 4,
        trail: [
          { name: "フシギダネ", u: "フ", v: "ネ", is_n_end: false },
          { name: "ネイティ", u: "ネ", v: "イ", is_n_end: false },
          { name: "メガリザードンX", u: "メ", v: "ス", is_n_end: false },
          { name: "ヒスイヌメルゴン", u: "ス", v: "END", is_n_end: true }
        ]
      }, "フシギダネ");
    }

    async function pollJob(jobId, startName) {
      try {
        const res = await fetch(`/jobs/${encodeURIComponent(jobId)}`);
        const job = await res.json();
        if (!res.ok) throw new Error(job.detail || "状態取得エラー");

        if (job.status === "completed") {
          const rRes = await fetch(`/jobs/${encodeURIComponent(jobId)}/result`);
          const data = await rRes.json();
          els.runBtn.disabled = false;
          els.status.textContent = "計算完了";
          applyResult(data, startName);
          return;
        }
        if (job.status === "failed") {
          els.runBtn.disabled = false;
          els.status.textContent = `失敗: ${job.error || "不明なエラー"}`;
          return;
        }
        els.status.textContent = `計算中... (${job.status})`;
        pollTimer = setTimeout(() => pollJob(jobId, startName), 1500);
      } catch (err) {
        els.runBtn.disabled = false;
        els.status.textContent = String(err);
      }
    }

    els.form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const startName = els.input.value.trim();
      if (!startName) return;

      stopPoll();
      stopPlay();
      els.runBtn.disabled = true;
      els.status.textContent = `${startName} で探索を開始中...`;

      try {
        const res = await fetch("/jobs", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            input_file: "pokemons.jsonl",
            overrides_file: "reading_overrides.json",
            start_pokemon: startName,
          }),
        });
        const body = await res.json();
        if (!res.ok) throw new Error(body.detail || `HTTP ${res.status}`);
        pollTimer = setTimeout(() => pollJob(body.job_id, startName), 800);
      } catch (err) {
        els.runBtn.disabled = false;
        els.status.textContent = `送信失敗: ${err}`;
      }
    });

    document.querySelectorAll(".chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const poke = btn.dataset.poke;
        if (poke === "サンプル") {
          showSample();
          return;
        }
        els.input.value = poke;
        els.form.requestSubmit();
      });
    });

    els.prevBtn.addEventListener("click", () => { stopPlay(); renderChain(currentIdx - 1); });
    els.nextBtn.addEventListener("click", () => { stopPlay(); renderChain(currentIdx + 1); });
    els.playBtn.addEventListener("click", () => {
      if (!trail.length) return;
      if (playTimer) {
        stopPlay();
        return;
      }
      if (currentIdx >= trail.length - 1) currentIdx = -1;
      els.playBtn.textContent = "停止";
      playTimer = setInterval(() => {
        if (currentIdx + 1 >= trail.length) {
          stopPlay();
          return;
        }
        renderChain(currentIdx + 1);
      }, 650);
    });
  </script>
</body>
</html>

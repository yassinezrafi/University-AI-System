/* University-AI Local Dashboard — zero backend, zero fabricated data. */
(() => {
  const STORAGE_KEY = "university_ai_dashboard_v1";
  const TIMER_STORAGE_KEY = "university_ai_active_timer_v1";
  const BASE_TITLE = "University-AI Study Dashboard";

  let state = null;
  let dirty = false;
  let activeCourseId = null;
  let tickInterval = null;

  let timer = {
    phase: "idle", // "idle" | "study" | "rest"
    paused: false,
    mode: "countdown", // "countdown" | "stopwatch"
    courseId: "",
    chapterId: "__general__",
    activity: "Lecture / Notes",
    studyMinutes: 25,
    restMinutes: 5,
    autoRest: true,
    soundAlert: true,
    phaseElapsedSeconds: 0,
    phaseTargetSeconds: 25 * 60,
    lastTickMs: null,
  };

  const $ = (id) => document.getElementById(id);

  function todayKey() {
    const d = new Date();
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${y}-${m}-${day}`;
  }

  function formatDuration(totalSecs, withSeconds = false) {
    const s = Math.max(0, Math.floor(Number(totalSecs) || 0));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = s % 60;
    if (withSeconds) {
      if (h > 0) return `${h}h ${String(m).padStart(2, "0")}m ${String(sec).padStart(2, "0")}s`;
      return `${m}m ${String(sec).padStart(2, "0")}s`;
    }
    if (h > 0) return `${h}h ${m}m`;
    return `${m}m`;
  }

  function formatClock(totalSecs) {
    const s = Math.max(0, Math.floor(Number(totalSecs) || 0));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = s % 60;
    if (h > 0) {
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}`;
    }
    return `${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}`;
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function setStatus(text, mode = "synced") {
    const pill = $("syncStatus");
    pill.textContent = text;
    pill.className = `status-pill ${mode}`;
  }

  function normalizeCourses(courses) {
    return courses.map((c) => {
      const chapters = (c.chapters || []).map((ch) => ({
        ...ch,
        study_seconds: Math.max(0, Math.floor(Number(ch.study_seconds) || 0)),
      }));
      const generalSecs = Math.max(0, Math.floor(Number(c.general_study_seconds) || 0));
      const totalCourseSecs = generalSecs + chapters.reduce((s, ch) => s + ch.study_seconds, 0);
      return {
        ...c,
        chapters,
        general_study_seconds: generalSecs,
        study_seconds: Math.max(totalCourseSecs, Math.floor(Number(c.study_seconds) || 0)),
      };
    });
  }

  function validateDashboard(data) {
    if (!data || typeof data !== "object" || !Array.isArray(data.courses)) {
      throw new Error("Invalid Dashboard.json schema: missing 'courses' array.");
    }
    const courses = normalizeCourses(data.courses);
    const courseStudySum = courses.reduce((s, c) => s + (c.study_seconds || 0), 0);
    const rawStats = data.study_timer_stats || {};
    return {
      schema_version: data.schema_version || "1.0",
      generated_at: data.generated_at || new Date().toISOString(),
      courses,
      weak_topics: Array.isArray(data.weak_topics) ? data.weak_topics : [],
      upcoming_exams: Array.isArray(data.upcoming_exams) ? data.upcoming_exams : [],
      study_sessions: Array.isArray(data.study_sessions) ? data.study_sessions : [],
      quiz_results: Array.isArray(data.quiz_results) ? data.quiz_results : [],
      study_timer_stats: {
        total_study_seconds: Math.max(courseStudySum, Math.floor(Number(rawStats.total_study_seconds) || 0)),
        total_rest_seconds: Math.max(0, Math.floor(Number(rawStats.total_rest_seconds) || 0)),
        daily_goal_minutes: Math.max(10, Math.floor(Number(rawStats.daily_goal_minutes) || 120)),
        daily_study: rawStats.daily_study && typeof rawStats.daily_study === "object" ? { ...rawStats.daily_study } : {},
        daily_blocks: rawStats.daily_blocks && typeof rawStats.daily_blocks === "object" ? { ...rawStats.daily_blocks } : {},
      },
    };
  }

  async function loadInitialData() {
    const cached = localStorage.getItem(STORAGE_KEY);
    if (cached) {
      try {
        state = validateDashboard(JSON.parse(cached));
        dirty = true;
        setStatus("Browser draft loaded (click Save to JSON)", "dirty");
        return;
      } catch (_) {
        localStorage.removeItem(STORAGE_KEY);
      }
    }

    try {
      const resp = await fetch("../Progress/Dashboard.json", { cache: "no-store" });
      if (resp.ok) {
        state = validateDashboard(await resp.json());
        setStatus("Synced from Progress/Dashboard.json", "synced");
        return;
      }
    } catch (_) {
      // Expected on file:// origin in strict browsers; fall back to generated seed script.
    }

    if (window.__DASHBOARD_SEED__) {
      state = validateDashboard(window.__DASHBOARD_SEED__);
      setStatus("Loaded local workspace snapshot", "synced");
      return;
    }

    state = validateDashboard({ courses: [] });
    setStatus("No data loaded — open Progress/Dashboard.json", "dirty");
  }

  function persistDraft() {
    state.generated_at = new Date().toISOString();
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    dirty = true;
    setStatus("Unsaved changes (click Save to JSON)", "dirty");
  }

  function saveTimerSnapshot() {
    localStorage.setItem(TIMER_STORAGE_KEY, JSON.stringify(timer));
  }

  function restoreTimerSnapshot() {
    const raw = localStorage.getItem(TIMER_STORAGE_KEY);
    if (!raw) return;
    try {
      const saved = JSON.parse(raw);
      if (!saved || typeof saved !== "object") return;
      timer = { ...timer, ...saved };
      if (timer.phase !== "idle" && !timer.paused && timer.lastTickMs) {
        // Recover cleanly as paused if the page was closed mid-session (never fabricate background time)
        timer.paused = true;
        timer.lastTickMs = null;
      }
    } catch (_) {
      localStorage.removeItem(TIMER_STORAGE_KEY);
    }
  }

  function recalculateCourse(course) {
    const total = (course.chapters || []).length;
    const completed = (course.chapters || []).filter((ch) => ch.status === "Completed").length;
    course.total_chapters = total;
    course.completed_chapters = completed;
    course.progress_pct = total > 0 ? Math.round((completed / total) * 100) : 0;
    const chSum = (course.chapters || []).reduce((s, ch) => s + (ch.study_seconds || 0), 0);
    course.study_seconds = (course.general_study_seconds || 0) + chSum;
  }

  function playChime(kind = "study") {
    if (!timer.soundAlert) return;
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const notes = kind === "study" ? [523.25, 659.25, 783.99] : [659.25, 523.25];
      notes.forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        const start = ctx.currentTime + i * 0.14;
        gain.gain.setValueAtTime(0.001, start);
        gain.gain.exponentialRampToValueAtTime(0.12, start + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.001, start + 0.25);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(start);
        osc.stop(start + 0.26);
      });
    } catch (_) {
      // Audio playback may be blocked if no user gesture occurred yet.
    }
  }

  function getSelectedCourse() {
    return state.courses.find((c) => c.id === timer.courseId) || state.courses[0] || null;
  }

  function getSelectedChapter(course) {
    if (!course || !timer.chapterId || timer.chapterId === "__general__") return null;
    return (course.chapters || []).find((ch) => ch.id === timer.chapterId) || null;
  }

  function syncTimerSelectors() {
    const courseSel = $("timerCourse");
    const chapterSel = $("timerChapter");
    if (!courseSel || !chapterSel) return;

    if (!state.courses.length) {
      courseSel.innerHTML = '<option value="">No courses indexed</option>';
      chapterSel.innerHTML = '<option value="__general__">General Study</option>';
      return;
    }

    if (!state.courses.some((c) => c.id === timer.courseId)) {
      timer.courseId = state.courses[0].id;
    }

    courseSel.innerHTML = state.courses
      .map((c) => `<option value="${escapeHtml(c.id)}" ${c.id === timer.courseId ? "selected" : ""}>${escapeHtml(c.title)} (${formatDuration(c.study_seconds)})</option>`)
      .join("");

    const course = getSelectedCourse();
    const chapters = course?.chapters || [];
    if (timer.chapterId !== "__general__" && !chapters.some((ch) => ch.id === timer.chapterId)) {
      timer.chapterId = chapters[0]?.id || "__general__";
    }

    const chOpts = chapters.map(
      (ch) => `<option value="${escapeHtml(ch.id)}" ${ch.id === timer.chapterId ? "selected" : ""}>${escapeHtml(ch.file_name)} (${formatDuration(ch.study_seconds)})</option>`
    );
    chOpts.push(`<option value="__general__" ${timer.chapterId === "__general__" ? "selected" : ""}>General / Exercises / Exam Prep (${formatDuration(course?.general_study_seconds || 0)})</option>`);
    chapterSel.innerHTML = chOpts.join("");

    $("studyMinutes").value = String(timer.studyMinutes);
    $("restMinutes").value = String(timer.restMinutes);
    $("autoRestCheck").checked = Boolean(timer.autoRest);
    $("soundAlertCheck").checked = Boolean(timer.soundAlert);
    $("timerActivity").value = timer.activity;
    $("dailyGoalInput").value = String(state.study_timer_stats.daily_goal_minutes || 120);
  }

  function renderTimerTotalsOnly() {
    const course = getSelectedCourse();
    const chapter = getSelectedChapter(course);
    const chSecs = chapter ? chapter.study_seconds : (course?.general_study_seconds || 0);
    const courseSecs = course ? course.study_seconds : 0;
    const totalSecs = state.study_timer_stats.total_study_seconds || 0;
    const restSecs = state.study_timer_stats.total_rest_seconds || 0;
    const todaySecs = (state.study_timer_stats.daily_study || {})[todayKey()] || 0;
    const todayBlocks = (state.study_timer_stats.daily_blocks || {})[todayKey()] || 0;
    const goalMins = state.study_timer_stats.daily_goal_minutes || 120;

    $("liveChapterTime").textContent = formatDuration(chSecs, true);
    $("liveCourseTime").textContent = formatDuration(courseSecs, true);
    $("liveTotalTime").textContent = formatDuration(totalSecs, true);

    $("kpiTotalStudy").textContent = formatDuration(totalSecs);
    $("kpiStudyDetail").textContent = `Today: ${formatDuration(todaySecs)} • Rest: ${formatDuration(restSecs)}`;

    const goalPct = Math.min(100, Math.round((todaySecs / (goalMins * 60)) * 100));
    $("dailyGoalText").textContent = `Today: ${formatDuration(todaySecs)} / ${goalMins}m goal (${goalPct}%)`;
    $("dailyGoalBar").style.width = `${goalPct}%`;
    $("todayRoundsBadge").textContent = `${todayBlocks} focus block${todayBlocks === 1 ? "" : "s"} today`;

    let shownSecs = timer.studyMinutes * 60;
    let pct = 0;
    if (timer.phase === "idle") {
      shownSecs = timer.mode === "countdown" ? timer.studyMinutes * 60 : 0;
    } else if (timer.phase === "study") {
      if (timer.mode === "countdown") {
        shownSecs = Math.max(0, timer.phaseTargetSeconds - timer.phaseElapsedSeconds);
        pct = timer.phaseTargetSeconds > 0 ? Math.min(100, Math.round((timer.phaseElapsedSeconds / timer.phaseTargetSeconds) * 100)) : 0;
      } else {
        shownSecs = timer.phaseElapsedSeconds;
        pct = 100;
      }
    } else if (timer.phase === "rest") {
      shownSecs = Math.max(0, timer.phaseTargetSeconds - timer.phaseElapsedSeconds);
      pct = timer.phaseTargetSeconds > 0 ? Math.min(100, Math.round((timer.phaseElapsedSeconds / timer.phaseTargetSeconds) * 100)) : 0;
    }

    $("timerClockDisplay").textContent = formatClock(shownSecs);
    $("timerProgressBar").style.width = `${pct}%`;

    const badge = $("timerPhaseBadge");
    if (timer.phase === "idle") {
      badge.textContent = "Ready";
      badge.className = "status-pill";
      document.title = BASE_TITLE;
    } else if (timer.phase === "study") {
      badge.textContent = timer.paused ? "Study Paused" : "Studying";
      badge.className = `status-pill ${timer.paused ? "dirty" : "studying"}`;
      document.title = `[${formatClock(shownSecs)}] Study: ${course?.title || ""} — ${BASE_TITLE}`;
    } else {
      badge.textContent = timer.paused ? "Rest Paused" : "Resting";
      badge.className = `status-pill ${timer.paused ? "dirty" : "resting"}`;
      document.title = `[${formatClock(shownSecs)}] Rest — ${BASE_TITLE}`;
    }

    const chLabel = chapter ? chapter.file_name : "General / Exercises";
    $("timerTargetLabel").textContent = course
      ? `${timer.phase === "rest" ? "Resting after:" : "Target:"} ${course.title} → ${chLabel}`
      : "Select a class & chapter to begin";

    $("modeCountdownBtn").className = `btn btn-sm ${timer.mode === "countdown" ? "btn-primary" : "btn-ghost"}`;
    $("modeStopwatchBtn").className = `btn btn-sm ${timer.mode === "stopwatch" ? "btn-primary" : "btn-ghost"}`;

    const isRunning = timer.phase !== "idle" && !timer.paused;
    $("timerStartBtn").textContent = timer.phase === "study" && timer.paused ? "Resume Study" : "Start Study";
    $("timerStartBtn").disabled = timer.phase === "study" && !timer.paused;
    $("timerPauseBtn").disabled = !isRunning;
    $("timerFinishBtn").disabled = timer.phase === "idle";
  }

  function recordCompletedStudySession(elapsedSeconds, reason) {
    if (elapsedSeconds < 5) return;
    const course = getSelectedCourse();
    if (!course) return;
    const chapter = getSelectedChapter(course);
    const chLabel = chapter ? chapter.file_name : "General / Exercises";
    const mins = Math.max(1, Math.round(elapsedSeconds / 60));
    const note = $("sessionRecallNote").value.trim();
    const outcome = note
      ? `${mins}m (${reason}) — ${note}`
      : `Studied ${mins}m (${reason})`;

    state.study_sessions.push({
      date: todayKey(),
      course: course.title,
      mode: timer.activity,
      topic: chLabel,
      duration_seconds: elapsedSeconds,
      outcome,
    });

    const tk = todayKey();
    state.study_timer_stats.daily_blocks[tk] = (state.study_timer_stats.daily_blocks[tk] || 0) + 1;
    $("sessionRecallNote").value = "";
  }

  function startStudyPhase() {
    if (!state.courses.length) return;
    if (timer.phase === "study" && timer.paused) {
      timer.paused = false;
      timer.lastTickMs = Date.now();
      ensureTicker();
      saveTimerSnapshot();
      renderTimerTotalsOnly();
      return;
    }

    timer.studyMinutes = Math.max(1, Math.min(240, Number($("studyMinutes").value) || 25));
    timer.phase = "study";
    timer.paused = false;
    timer.phaseElapsedSeconds = 0;
    timer.phaseTargetSeconds = timer.studyMinutes * 60;
    timer.lastTickMs = Date.now();
    ensureTicker();
    saveTimerSnapshot();
    renderAll();
  }

  function startRestPhase(fromAutoTransition = false) {
    timer.restMinutes = Math.max(1, Math.min(60, Number($("restMinutes").value) || 5));
    if (!fromAutoTransition && timer.phase === "study" && timer.phaseElapsedSeconds > 0) {
      recordCompletedStudySession(timer.phaseElapsedSeconds, "before rest");
    }
    timer.phase = "rest";
    timer.paused = false;
    timer.phaseElapsedSeconds = 0;
    timer.phaseTargetSeconds = timer.restMinutes * 60;
    timer.lastTickMs = Date.now();
    ensureTicker();
    saveTimerSnapshot();
    renderAll();
  }

  function pauseTimer() {
    if (timer.phase === "idle" || timer.paused) return;
    applyElapsedTicks();
    timer.paused = true;
    timer.lastTickMs = null;
    stopTicker();
    saveTimerSnapshot();
    renderAll();
  }

  function finishAndLogTimer() {
    if (timer.phase === "idle") return;
    applyElapsedTicks();
    if (timer.phase === "study") {
      recordCompletedStudySession(timer.phaseElapsedSeconds, "logged");
      persistDraft();
    }
    timer.phase = "idle";
    timer.paused = false;
    timer.phaseElapsedSeconds = 0;
    timer.lastTickMs = null;
    stopTicker();
    saveTimerSnapshot();
    renderAll();
  }

  function resetTimer() {
    timer.phase = "idle";
    timer.paused = false;
    timer.phaseElapsedSeconds = 0;
    timer.phaseTargetSeconds = timer.studyMinutes * 60;
    timer.lastTickMs = null;
    stopTicker();
    saveTimerSnapshot();
    renderTimerTotalsOnly();
  }

  function applyElapsedTicks() {
    if (timer.phase === "idle" || timer.paused || !timer.lastTickMs) return;
    const now = Date.now();
    const delta = Math.floor((now - timer.lastTickMs) / 1000);
    if (delta <= 0) return;
    timer.lastTickMs += delta * 1000;

    let step = delta;
    if (timer.phase === "study" && timer.mode === "countdown") {
      step = Math.min(delta, Math.max(0, timer.phaseTargetSeconds - timer.phaseElapsedSeconds));
    } else if (timer.phase === "rest") {
      step = Math.min(delta, Math.max(0, timer.phaseTargetSeconds - timer.phaseElapsedSeconds));
    }

    if (step > 0) {
      timer.phaseElapsedSeconds += step;
      if (timer.phase === "study") {
        const course = getSelectedCourse();
        if (course) {
          const chapter = getSelectedChapter(course);
          if (chapter) {
            chapter.study_seconds += step;
          } else {
            course.general_study_seconds += step;
          }
          recalculateCourse(course);
        }
        state.study_timer_stats.total_study_seconds += step;
        const tk = todayKey();
        state.study_timer_stats.daily_study[tk] = (state.study_timer_stats.daily_study[tk] || 0) + step;
        persistDraft();
      } else if (timer.phase === "rest") {
        state.study_timer_stats.total_rest_seconds += step;
        persistDraft();
      }
    }

    if (timer.phase === "study" && timer.mode === "countdown" && timer.phaseElapsedSeconds >= timer.phaseTargetSeconds) {
      playChime("study");
      recordCompletedStudySession(timer.phaseElapsedSeconds, `${timer.studyMinutes}m block`);
      persistDraft();
      if (timer.autoRest) {
        startRestPhase(true);
      } else {
        timer.phase = "idle";
        timer.phaseElapsedSeconds = 0;
        timer.lastTickMs = null;
        stopTicker();
        renderAll();
      }
      saveTimerSnapshot();
      return;
    }

    if (timer.phase === "rest" && timer.phaseElapsedSeconds >= timer.phaseTargetSeconds) {
      playChime("rest");
      timer.phase = "idle";
      timer.phaseElapsedSeconds = 0;
      timer.lastTickMs = null;
      stopTicker();
      saveTimerSnapshot();
      renderAll();
      return;
    }

    saveTimerSnapshot();
    renderTimerTotalsOnly();
  }

  function ensureTicker() {
    if (tickInterval) return;
    tickInterval = setInterval(applyElapsedTicks, 1000);
  }

  function stopTicker() {
    if (tickInterval) {
      clearInterval(tickInterval);
      tickInterval = null;
    }
  }

  function launchTimerForTarget(courseId, chapterId = "__general__", autoStart = true) {
    if (timer.phase !== "idle") {
      finishAndLogTimer();
    }
    timer.courseId = courseId;
    const course = getSelectedCourse();
    if (chapterId === "__first_pending__" && course) {
      const pending = (course.chapters || []).find((ch) => ch.status !== "Completed") || course.chapters?.[0];
      timer.chapterId = pending ? pending.id : "__general__";
    } else {
      timer.chapterId = chapterId;
    }
    syncTimerSelectors();
    saveTimerSnapshot();
    renderTimerTotalsOnly();
    $("timerStudio")?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (autoStart) startStudyPhase();
  }

  function renderKpis() {
    const courses = state.courses;
    const totalFiles = courses.reduce((sum, c) => sum + (c.total_files || 0), 0);
    const totalChapters = courses.reduce((sum, c) => sum + (c.total_chapters || 0), 0);
    const doneChapters = courses.reduce((sum, c) => sum + (c.completed_chapters || 0), 0);
    const pct = totalChapters > 0 ? Math.round((doneChapters / totalChapters) * 100) : 0;

    $("kpiCourses").textContent = String(courses.length);
    $("kpiFiles").textContent = `${totalFiles} course files`;
    $("kpiChapters").textContent = `${pct}%`;
    $("kpiChaptersDetail").textContent = `${doneChapters} / ${totalChapters} completed`;

    const activeWeak = state.weak_topics.filter((w) => (w.status || "Active") === "Active");
    $("kpiWeak").textContent = String(activeWeak.length);

    const quizzes = state.quiz_results;
    if (quizzes.length > 0) {
      const avg = quizzes.reduce((s, q) => s + Number(q.percentage || 0), 0) / quizzes.length;
      $("kpiQuizAvg").textContent = `${avg.toFixed(1)}%`;
      $("kpiQuizCount").textContent = `${quizzes.length} graded attempt(s)`;
    } else {
      $("kpiQuizAvg").textContent = "—";
      $("kpiQuizCount").textContent = "0 graded attempts";
    }

    const upcoming = [...state.upcoming_exams].sort((a, b) => String(a.date).localeCompare(String(b.date)));
    $("kpiExams").textContent = String(upcoming.length);
    if (upcoming.length) {
      const daysLeft = Math.ceil((new Date(`${upcoming[0].date}T00:00:00`) - new Date(todayKey() + "T00:00:00")) / 86400000);
      const when = daysLeft === 0 ? "today" : daysLeft > 0 ? `in ${daysLeft}d` : `${Math.abs(daysLeft)}d ago`;
      $("kpiNextExam").textContent = `Next: ${upcoming[0].course} (${upcoming[0].date}, ${when})`;
    } else {
      $("kpiNextExam").textContent = "None scheduled";
    }
  }

  function renderCourses() {
    const query = $("courseSearch").value.trim().toLowerCase();
    const grid = $("coursesGrid");
    const filtered = state.courses.filter((c) => {
      if (!query) return true;
      if (c.title.toLowerCase().includes(query) || (c.category || "").toLowerCase().includes(query)) {
        return true;
      }
      return (c.chapters || []).some((ch) => ch.title.toLowerCase().includes(query));
    });

    if (!filtered.length) {
      grid.innerHTML = '<div class="empty-state">No courses match this filter.</div>';
      return;
    }

    grid.innerHTML = filtered.map((c) => `
      <article class="course-card">
        <div class="course-top">
          <div>
            <div class="course-title">${escapeHtml(c.title)}</div>
            <div class="list-meta">${escapeHtml(c.category || "University Course")}</div>
          </div>
          <span class="badge">${escapeHtml(c.recommended_skill || "deep-tutor")}</span>
        </div>
        <div class="progress-track" aria-label="Progress ${c.progress_pct}%">
          <div class="progress-fill" style="width: ${Number(c.progress_pct || 0)}%"></div>
        </div>
        <div class="course-stats">
          <span>${c.completed_chapters || 0} / ${c.total_chapters || 0} chapters (${c.progress_pct || 0}%)</span>
          <span>Studied: <strong>${formatDuration(c.study_seconds)}</strong></span>
        </div>
        <div class="course-actions">
          <button class="btn btn-sm btn-primary" type="button" data-study-course="${escapeHtml(c.id)}">Study</button>
          <button class="btn btn-sm btn-secondary" type="button" data-open-course="${escapeHtml(c.id)}">Chapters (${c.total_chapters || 0})</button>
          <a class="btn btn-sm btn-ghost" href="../${encodeURI(c.index_path || `cours/${c.folder}/INDEX.md`)}">INDEX.md</a>
          <a class="btn btn-sm btn-ghost" href="../cours/${encodeURI(c.folder)}/">Folder</a>
        </div>
      </article>
    `).join("");

    grid.querySelectorAll("[data-open-course]").forEach((btn) => {
      btn.addEventListener("click", () => openCourseModal(btn.getAttribute("data-open-course")));
    });
    grid.querySelectorAll("[data-study-course]").forEach((btn) => {
      btn.addEventListener("click", () => launchTimerForTarget(btn.getAttribute("data-study-course"), "__first_pending__", true));
    });
  }

  function renderModalChapters(course) {
    const list = $("modalChapters");
    if (!course.chapters || !course.chapters.length) {
      list.innerHTML = '<div class="empty-state">No PDF/PPTX/DOCX chapters indexed yet.</div>';
      return;
    }

    list.innerHTML = course.chapters.map((ch, idx) => `
      <div class="chapter-row">
        <div>
          <a href="../${encodeURI(ch.path)}">${escapeHtml(ch.file_name)}</a>
          <div class="list-meta">${ch.units ? `${ch.units} pages/slides` : escapeHtml(ch.ext || "file")}</div>
        </div>
        <div class="chapter-controls">
          <span class="time-chip" title="Accumulated study time">${formatDuration(ch.study_seconds, true)}</span>
          <button class="btn btn-sm btn-primary" type="button" data-study-chapter="${escapeHtml(ch.id)}">Study</button>
          <select data-chapter-idx="${idx}" aria-label="Status for ${escapeHtml(ch.file_name)}">
            ${["Not Started", "In Progress", "Completed"].map((st) => `
              <option value="${st}" ${ch.status === st ? "selected" : ""}>${st}</option>
            `).join("")}
          </select>
        </div>
      </div>
    `).join("");

    list.querySelectorAll("select[data-chapter-idx]").forEach((sel) => {
      sel.addEventListener("change", (e) => {
        const idx = Number(e.target.getAttribute("data-chapter-idx"));
        course.chapters[idx].status = e.target.value;
        recalculateCourse(course);
        persistDraft();
        renderAll();
      });
    });

    list.querySelectorAll("[data-study-chapter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const chId = btn.getAttribute("data-study-chapter");
        $("courseModal").close();
        launchTimerForTarget(course.id, chId, true);
      });
    });
  }

  function openCourseModal(courseId) {
    activeCourseId = courseId;
    const course = state.courses.find((c) => c.id === courseId);
    if (!course) return;

    $("modalCourseTitle").textContent = course.title;
    $("modalCourseMeta").textContent = `${course.category} • Studied: ${formatDuration(course.study_seconds, true)} • Skill: ${course.recommended_skill}`;
    $("modalQuickLinks").innerHTML = `
      <a href="../${encodeURI(course.index_path)}">Open INDEX.md</a>
      <a href="../cours/${encodeURI(course.folder)}/">Open Course Folder</a>
    `;

    renderModalChapters(course);
    $("courseModal").showModal();
  }

  function renderWeakTopics() {
    const el = $("weakList");
    if (!state.weak_topics.length) {
      el.innerHTML = '<div class="empty-state">No weak topics logged yet. Grade a mock exam or log one manually.</div>';
      return;
    }
    el.innerHTML = state.weak_topics.map((w, idx) => `
      <div class="list-item">
        <div class="list-item-main">
          <strong>${escapeHtml(w.topic)}</strong>
          <span class="list-meta">${escapeHtml(w.course)} &bull; ${escapeHtml(w.category || "")} &bull; ${escapeHtml(w.date || "")}</span>
          <span>${escapeHtml(w.prevention_rule || "")}</span>
        </div>
        <button class="btn btn-sm btn-ghost" type="button" data-toggle-weak="${idx}">
          ${escapeHtml(w.status || "Active")}
        </button>
      </div>
    `).join("");

    el.querySelectorAll("[data-toggle-weak]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-toggle-weak"));
        const cur = state.weak_topics[idx].status || "Active";
        state.weak_topics[idx].status = cur === "Active" ? "Resolved" : "Active";
        persistDraft();
        renderAll();
      });
    });
  }

  function renderExams() {
    const el = $("examList");
    if (!state.upcoming_exams.length) {
      el.innerHTML = '<div class="empty-state">No upcoming exams scheduled yet.</div>';
      return;
    }
    const sorted = state.upcoming_exams
      .map((ex, i) => ({ ...ex, _idx: i }))
      .sort((a, b) => String(a.date).localeCompare(String(b.date)));

    el.innerHTML = sorted.map((ex) => {
      const daysLeft = Math.ceil((new Date(`${ex.date}T00:00:00`) - new Date(todayKey() + "T00:00:00")) / 86400000);
      const badge = daysLeft === 0 ? "Today" : daysLeft > 0 ? `in ${daysLeft}d` : "Past";
      return `
      <div class="list-item">
        <div class="list-item-main">
          <strong>${escapeHtml(ex.course)} &mdash; ${escapeHtml(ex.type)}</strong>
          <span class="list-meta">${escapeHtml(ex.date)} (${badge}) &bull; ${escapeHtml(ex.duration || "")}</span>
          <span>${escapeHtml(ex.scope || "")}</span>
        </div>
        <button class="btn btn-sm btn-ghost" type="button" data-del-exam="${ex._idx}" title="Remove">Remove</button>
      </div>
    `;
    }).join("");

    el.querySelectorAll("[data-del-exam]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.upcoming_exams.splice(Number(btn.getAttribute("data-del-exam")), 1);
        persistDraft();
        renderAll();
      });
    });
  }

  function renderSessions() {
    const el = $("sessionList");
    if (!state.study_sessions.length) {
      el.innerHTML = '<div class="empty-state">No study sessions logged yet. Start the timer above or log manually.</div>';
      return;
    }
    el.innerHTML = [...state.study_sessions].reverse().slice(0, 12).map((s) => `
      <div class="list-item">
        <div class="list-item-main">
          <strong>${escapeHtml(s.course)} &mdash; ${escapeHtml(s.topic)}</strong>
          <span class="list-meta">${escapeHtml(s.date)} &bull; ${escapeHtml(s.mode)}</span>
          <span>${escapeHtml(s.outcome)}</span>
        </div>
      </div>
    `).join("");
  }

  function renderQuizzes() {
    const el = $("quizList");
    if (!state.quiz_results.length) {
      el.innerHTML = '<div class="empty-state">No graded quizzes or mock exams recorded yet.</div>';
      return;
    }
    el.innerHTML = [...state.quiz_results].reverse().map((q) => `
      <div class="list-item">
        <div class="list-item-main">
          <strong>${escapeHtml(q.course)} (${escapeHtml(q.exam_id)})</strong>
          <span class="list-meta">${escapeHtml(q.date)} &bull; Difficulty: ${escapeHtml(q.difficulty || "Standard")}</span>
          <span>Score: <strong>${q.score} / ${q.max_score}</strong> (${q.percentage}%)</span>
        </div>
        ${q.paper_path ? `<a class="btn btn-sm btn-secondary" href="../${encodeURI(q.paper_path)}">Paper</a>` : ""}
      </div>
    `).join("");
  }

  function renderTimeBreakdown() {
    const el = $("timeBreakdownList");
    const total = state.study_timer_stats.total_study_seconds || 0;
    const withTime = [...state.courses].filter((c) => (c.study_seconds || 0) > 0).sort((a, b) => b.study_seconds - a.study_seconds);
    if (!withTime.length || total <= 0) {
      el.innerHTML = '<div class="empty-state">No timed study minutes recorded yet. Pick a class &amp; chapter above and press Start Study.</div>';
      return;
    }
    el.innerHTML = withTime.map((c) => {
      const pct = Math.max(2, Math.round((c.study_seconds / total) * 100));
      return `
        <div class="breakdown-row">
          <div class="breakdown-top">
            <span><strong>${escapeHtml(c.title)}</strong></span>
            <span>${formatDuration(c.study_seconds, true)} (${pct}%)</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" style="width: ${pct}%"></div>
          </div>
        </div>
      `;
    }).join("");
  }

  function populateCourseSelects() {
    const options = state.courses.map((c) => `<option value="${escapeHtml(c.title)}">${escapeHtml(c.title)}</option>`).join("");
    ["weakCourse", "examCourse", "sessionCourse"].forEach((id) => {
      const sel = $(id);
      if (sel) sel.innerHTML = options || '<option value="General">General</option>';
    });
  }

  function renderAll() {
    renderKpis();
    syncTimerSelectors();
    renderTimerTotalsOnly();
    renderCourses();
    renderWeakTopics();
    renderExams();
    renderSessions();
    renderQuizzes();
    renderTimeBreakdown();
    populateCourseSelects();
    if ($("courseModal").open && activeCourseId) {
      const c = state.courses.find((x) => x.id === activeCourseId);
      if (c) renderModalChapters(c);
    }
  }

  async function saveJsonToFile() {
    const payload = JSON.stringify(state, null, 2) + "\n";
    if (window.showSaveFilePicker) {
      try {
        const handle = await window.showSaveFilePicker({
          suggestedName: "Dashboard.json",
          types: [{ description: "JSON", accept: { "application/json": [".json"] } }],
        });
        const writable = await handle.createWritable();
        await writable.write(payload);
        await writable.close();
        localStorage.removeItem(STORAGE_KEY);
        dirty = false;
        setStatus("Saved to Dashboard.json", "synced");
        return;
      } catch (err) {
        if (err && err.name === "AbortError") return;
      }
    }
    const blob = new Blob([payload], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "Dashboard.json";
    a.click();
    URL.revokeObjectURL(url);
    localStorage.removeItem(STORAGE_KEY);
    dirty = false;
    setStatus("Downloaded Dashboard.json (replace Progress/Dashboard.json)", "synced");
  }

  function wireEvents() {
    $("courseSearch").addEventListener("input", renderCourses);
    $("closeModalBtn").addEventListener("click", () => $("courseModal").close());
    $("saveFileBtn").addEventListener("click", saveJsonToFile);

    $("importJsonInput").addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        state = validateDashboard(JSON.parse(text));
        localStorage.removeItem(STORAGE_KEY);
        dirty = false;
        setStatus(`Loaded ${file.name}`, "synced");
        renderAll();
      } catch (err) {
        alert(`Failed to load JSON: ${err.message}`);
      }
    });

    $("resetLocalBtn").addEventListener("click", async () => {
      localStorage.removeItem(STORAGE_KEY);
      dirty = false;
      await loadInitialData();
      renderAll();
    });

    // Timer controls
    function flushStudyBeforeSwitch() {
      if (timer.phase === "study") {
        applyElapsedTicks();
        if (timer.phaseElapsedSeconds > 0) {
          recordCompletedStudySession(timer.phaseElapsedSeconds, "switched topic");
          timer.phaseElapsedSeconds = 0;
          timer.lastTickMs = timer.paused ? null : Date.now();
          persistDraft();
        }
      }
    }

    $("timerCourse").addEventListener("change", (e) => {
      flushStudyBeforeSwitch();
      timer.courseId = e.target.value;
      const course = getSelectedCourse();
      timer.chapterId = course?.chapters?.[0]?.id || "__general__";
      syncTimerSelectors();
      saveTimerSnapshot();
      renderAll();
    });

    $("timerChapter").addEventListener("change", (e) => {
      flushStudyBeforeSwitch();
      timer.chapterId = e.target.value;
      saveTimerSnapshot();
      renderAll();
    });

    $("timerActivity").addEventListener("change", (e) => {
      timer.activity = e.target.value;
      saveTimerSnapshot();
    });

    $("studyMinutes").addEventListener("change", (e) => {
      timer.studyMinutes = Math.max(1, Math.min(240, Number(e.target.value) || 25));
      if (timer.phase === "idle") {
        timer.phaseTargetSeconds = timer.studyMinutes * 60;
      }
      saveTimerSnapshot();
      renderTimerTotalsOnly();
    });

    $("restMinutes").addEventListener("change", (e) => {
      timer.restMinutes = Math.max(1, Math.min(60, Number(e.target.value) || 5));
      saveTimerSnapshot();
    });

    document.querySelectorAll(".preset-study").forEach((btn) => {
      btn.addEventListener("click", () => {
        const m = Number(btn.getAttribute("data-mins"));
        timer.studyMinutes = m;
        $("studyMinutes").value = String(m);
        if (timer.phase === "idle") timer.phaseTargetSeconds = m * 60;
        saveTimerSnapshot();
        renderTimerTotalsOnly();
      });
    });

    document.querySelectorAll(".preset-rest").forEach((btn) => {
      btn.addEventListener("click", () => {
        const m = Number(btn.getAttribute("data-mins"));
        timer.restMinutes = m;
        $("restMinutes").value = String(m);
        saveTimerSnapshot();
      });
    });

    $("autoRestCheck").addEventListener("change", (e) => {
      timer.autoRest = e.target.checked;
      saveTimerSnapshot();
    });

    $("soundAlertCheck").addEventListener("change", (e) => {
      timer.soundAlert = e.target.checked;
      saveTimerSnapshot();
    });

    $("dailyGoalInput").addEventListener("change", (e) => {
      state.study_timer_stats.daily_goal_minutes = Math.max(10, Math.min(720, Number(e.target.value) || 120));
      persistDraft();
      renderTimerTotalsOnly();
    });

    $("modeCountdownBtn").addEventListener("click", () => {
      timer.mode = "countdown";
      saveTimerSnapshot();
      renderTimerTotalsOnly();
    });

    $("modeStopwatchBtn").addEventListener("click", () => {
      timer.mode = "stopwatch";
      saveTimerSnapshot();
      renderTimerTotalsOnly();
    });

    $("timerStartBtn").addEventListener("click", startStudyPhase);
    $("timerPauseBtn").addEventListener("click", pauseTimer);
    $("timerRestBtn").addEventListener("click", () => startRestPhase(false));
    $("timerFinishBtn").addEventListener("click", finishAndLogTimer);
    $("timerResetBtn").addEventListener("click", resetTimer);

    // Forms
    $("toggleWeakFormBtn").addEventListener("click", () => $("weakForm").classList.toggle("hidden"));
    $("toggleExamFormBtn").addEventListener("click", () => $("examForm").classList.toggle("hidden"));
    $("toggleSessionFormBtn").addEventListener("click", () => $("sessionForm").classList.toggle("hidden"));

    $("weakForm").addEventListener("submit", (e) => {
      e.preventDefault();
      state.weak_topics.push({
        date: todayKey(),
        course: $("weakCourse").value,
        topic: $("weakTopic").value.trim(),
        category: $("weakCategory").value,
        prevention_rule: $("weakRule").value.trim(),
        status: "Active",
      });
      e.target.reset();
      e.target.classList.add("hidden");
      persistDraft();
      renderAll();
    });

    $("examForm").addEventListener("submit", (e) => {
      e.preventDefault();
      state.upcoming_exams.push({
        course: $("examCourse").value,
        date: $("examDate").value,
        type: $("examType").value.trim(),
        scope: $("examScope").value.trim(),
        duration: $("examDuration").value.trim(),
        status: "Planned",
      });
      e.target.reset();
      e.target.classList.add("hidden");
      persistDraft();
      renderAll();
    });

    $("sessionForm").addEventListener("submit", (e) => {
      e.preventDefault();
      state.study_sessions.push({
        date: todayKey(),
        course: $("sessionCourse").value,
        mode: $("sessionMode").value.trim(),
        topic: $("sessionTopic").value.trim(),
        outcome: $("sessionOutcome").value.trim(),
      });
      e.target.reset();
      e.target.classList.add("hidden");
      persistDraft();
      renderAll();
    });
  }

  window.addEventListener("DOMContentLoaded", async () => {
    await loadInitialData();
    restoreTimerSnapshot();
    wireEvents();
    renderAll();
  });
})();

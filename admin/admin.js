(() => {
  const $ = (id) => document.getElementById(id);
  const names = {
    course: 'Course requests',
    exam: 'Exam submissions',
    req: 'Requirements',
  };

  let portalState = null;
  let approvalData = { course: [], exam: [], req: [] };
  let qrScanner = null;
  let scanningStopped = false;
  let timer = null;
  let parsedExcelRows = [];
  let activeTool = null;
  let activeTicketId = null;
  let lastApprovalSig = '';
  let excelTab = 'attendance';
  let excelPreviewState = null;
  let pendingDeleteStuId = '';
  let pendingDeleteTimer = null;
  const page = {};
  const query = {};

  function flashInvertBtn(btn) {
    if (!btn) return;
    btn.classList.remove('is-btn-flash');
    void btn.offsetWidth;
    btn.classList.add('is-btn-flash');
    setTimeout(() => btn.classList.remove('is-btn-flash'), 420);
  }

  function showStudentFeedback(msg, isError) {
    const el = $('stu-form-msg');
    if (!el) return;
    el.textContent = msg;
    el.className = `inline-feedback ${isError ? 'is-error' : 'is-success'}`;
    el.hidden = false;
  }

  function titleCaseName(raw) {
    const cleaned = String(raw || '').trim().replace(/\s+/g, ' ');
    if (!cleaned) return '';
    return cleaned.split(' ').map((part) => {
      if (!part) return '';
      if (part === part.toLowerCase() || part === part.toUpperCase()) {
        return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
      }
      return part.charAt(0).toUpperCase() + part.slice(1);
    }).join(' ');
  }

  function esc(v) {
    return String(v ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function toast(msg) {
    $('toast').textContent = msg;
    $('toast').className = 'show';
    clearTimeout(timer);
    timer = setTimeout(() => {
      $('toast').className = '';
    }, 2400);
  }

  function getSelectedSimId() {
    return (localStorage.getItem('aclc_admin_sim_student_id') || '').trim();
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: 'no-store' });
    return r.json();
  }

  async function apiPost(url, payload) {
    const simId = getSelectedSimId();
    const bodyObj = Object.assign({}, payload || {});
    if (simId && !bodyObj.student_id_no) {
      bodyObj.student_id_no = simId;
    }
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(bodyObj),
    });
    return r.json();
  }

  function hydrateFromState(st) {
    portalState = st || {};

    const mtBtn = $('midterm-toggle');
    if (mtBtn) {
      const on = !!portalState.isMidterm;
      mtBtn.classList.toggle('is-on', on);
      mtBtn.setAttribute('aria-checked', on ? 'true' : 'false');
    }

    // Update Help Desk & Attendance Today badges
    const tickets = Array.isArray(portalState.allHelpTickets) ? portalState.allHelpTickets : [];
    const unreadTickets = tickets.filter((t) => t.admin_unread).length;
    const hdBadge = $('helpdesk-badge');
    if (hdBadge) {
      hdBadge.hidden = unreadTickets === 0;
      hdBadge.textContent = String(unreadTickets);
    }

    const roster = Array.isArray(portalState.todayAttendanceRoster) ? portalState.todayAttendanceRoster : [];
    const attBadge = $('att-today-badge');
    if (attBadge) {
      attBadge.textContent = `${roster.length} today`;
    }

    const courses = (portalState.courseRequests || [])
      .filter((r) => r.status === 'pending')
      .map((r) => ({
        id: r.id,
        who: r.full_name || r.student_id_no || 'Student',
        detail: `${r.requested_course}, ${r.requested_year}`,
        date: r.created_at || Date.now(),
      }));

    const exams = (portalState.examSubmissions || []).map((e) => ({
      id: e.id,
      who: e.full_name || e.student_id_no || 'Student',
      detail: `${e.subject} · Score ${e.score}/${e.total} (${e.pct ?? Math.round((e.score / Math.max(1, e.total)) * 100)}%)`,
      date: e.submitted_at || Date.now(),
    }));

    const allReqs = Array.isArray(portalState.allRequirements) && portalState.allRequirements.length
      ? portalState.allRequirements
      : (portalState.requirements || []);
    const reqs = allReqs
      .filter((r) => r.status === 'submitted' || r.status === 'pending')
      .map((r) => ({
        id: r.id,
        who: r.full_name || (portalState.student && portalState.student.full_name) || 'Student',
        student_id_no: r.student_id_no || (portalState.student && portalState.student.student_id_no) || '',
        detail: r.name,
        image_data: r.image_data || '',
        date: r.updated_at || Date.now(),
      }));

    approvalData = { course: courses, exam: exams, req: reqs };
    renderSimStudentSelect();
    const nextApprovalSig = JSON.stringify(approvalData);
    if (nextApprovalSig !== lastApprovalSig) {
      const wasInitial = lastApprovalSig === '';
      lastApprovalSig = nextApprovalSig;
      render(!wasInitial);
    }

    // Live-refresh open Help Desk chat or Attendance roster if sheet is currently open
    if (document.body.classList.contains('open')) {
      if (activeTool === 'helpdesk') {
        if (activeTicketId !== null) {
          refreshAdminChatThread();
        } else if ($('helpdesk-inbox-list')) {
          $('helpdesk-inbox-list').innerHTML = renderHelpInboxRows();
        }
      } else if (activeTool === 'scan' && $('att-roster-list')) {
        $('att-roster-list').innerHTML = renderAttendanceRosterHtml();
        if ($('att-roster-count')) $('att-roster-count').textContent = String(roster.length);
      }
    }
  }

  function renderSimStudentSelect() {
    const sel = $('sim-student-select');
    if (!sel) return;
    const students = (portalState && portalState.students) || [];
    const current = getSelectedSimId() || ((portalState && portalState.student && portalState.student.student_id_no) || '');
    sel.innerHTML = students
      .map((s) => {
        const tag = s.enrollment_status && s.enrollment_status !== 'enrolled' ? ' [Guest]' : '';
        return `<option value="${esc(s.student_id_no)}">${esc(s.full_name)} (${esc(s.student_id_no)} · ${esc(s.email || '')})${tag}</option>`;
      })
      .join('') || '<option value="">No students yet</option>';
    if (students.some((s) => s.student_id_no === current)) {
      sel.value = current;
    } else if (students[0]) {
      sel.value = students[0].student_id_no;
      localStorage.setItem('aclc_admin_sim_student_id', students[0].student_id_no);
    }
  }

  async function loadState() {
    try {
      const simId = getSelectedSimId();
      const qs = simId ? `?student_id_no=${encodeURIComponent(simId)}` : '';
      const st = await apiGet(`/api/state${qs}`);
      hydrateFromState(st);
    } catch {
      toast('Could not load server state');
    }
  }

  function formatShortDate(raw) {
    const d = new Date(raw);
    if (Number.isNaN(d.getTime())) return 'Today';
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  }

  function rows(k) {
    const q = (query[k] || '').toLowerCase();
    const list = approvalData[k] || [];
    const found = list.filter((r) => `${r.who} ${r.detail} ${r.student_id_no || ''}`.toLowerCase().includes(q));
    const last = Math.max(0, Math.ceil(found.length / 5) - 1);
    const p = Math.min(page[k] || 0, last);
    page[k] = p;

    let approveAllHtml = '';
    if (k === 'req' && found.length > 0) {
      const uniqStudents = [...new Map(found.filter((r) => r.student_id_no).map((r) => [r.student_id_no, r.who])).entries()];
      approveAllHtml = uniqStudents
        .map(([sidNo, fullName]) => `<button type="button" class="btn btn-approve-all" data-approve-all-stu="${esc(sidNo)}">Approve all for ${esc(fullName)}</button>`)
        .join('');
    }

    const body =
      found
        .slice(p * 5, p * 5 + 5)
        .map((r) => {
          if (k === 'exam') {
            // Exam submissions: NO Approve / Reject buttons — read-only score + Allow retake button
            return `
              <div class="item">
                <b>${esc(r.who)}</b>
                <p>${esc(r.detail)} · ${esc(formatShortDate(r.date))}</p>
                <div class="actions">
                  <button class="btn alt" data-act="retake" data-id="${r.id}">Allow retake</button>
                </div>
              </div>`;
          }
          return `
            <div class="item">
              ${r.image_data ? `<img class="req-thumb-sm" src="${esc(r.image_data)}" alt="${esc(r.detail)}" />` : ''}
              <b>${esc(r.who)}</b>
              <p>${esc(r.detail)} · ${esc(formatShortDate(r.date))}</p>
              <div class="actions">
                <button class="btn" data-act="approved" data-id="${r.id}">Approve</button>
                <button class="btn alt" data-act="rejected" data-id="${r.id}">Reject</button>
              </div>
            </div>`;
        })
        .join('') || '<p class="note item">Nothing to review.</p>';

    const pager = last
      ? `<div class="pager">
          <button data-step="-1" aria-label="Previous page" ${p ? '' : 'disabled'}>‹</button>
          <span class="note">${p + 1} of ${last + 1}</span>
          <button data-step="1" aria-label="Next page" ${p < last ? '' : 'disabled'}>›</button>
        </div>`
      : '';
    return approveAllHtml + body + pager;
  }

  function render(skipAnim) {
    const listsEl = $('lists');
    if (!listsEl) return;
    if (skipAnim) listsEl.classList.add('is-settled');
    const openKeys = [...document.querySelectorAll('details[open]')].map((d) => d.dataset.k);
    listsEl.innerHTML = Object.keys(names)
      .map(
        (k) => `
        <details data-k="${k}" ${openKeys.includes(k) ? 'open' : ''}>
          <summary>${names[k]}<span>${(approvalData[k] || []).length}</span></summary>
          <input type="search" value="${esc(query[k] || '')}" placeholder="Search name or ${k === 'req' ? 'document' : 'subject'}" aria-label="Search ${names[k]}" />
          <div class="rows">${rows(k)}</div>
        </details>`
      )
      .join('');
    focusPanel(false);
  }

  function focusPanel(animate) {
    const open = document.querySelector('details[open]');
    document
      .querySelectorAll('main>h2:not(:first-of-type),main>.card,main>.sim-student-card,main>.toggle-card,main>.btn,#lists>details')
      .forEach((el) => {
        el.getAnimations().forEach((a) => a.cancel());
        const away = !!open && el !== open;
        const down = { transform: 'translateY(100vh)', opacity: 0 };
        const here = { transform: 'none', opacity: 1 };
        if (!animate) {
          el.hidden = away;
        } else if (away && !el.hidden) {
          el.animate([here, down], { duration: 300, easing: 'ease-in-out', fill: 'forwards' }).onfinish =
            function () {
              el.hidden = true;
              this.cancel();
            };
        } else if (!away && el.hidden) {
          el.hidden = false;
          el.animate([down, here], { duration: 300, easing: 'ease-in-out' });
        }
      });
  }

  document.addEventListener('toggle', () => focusPanel(true), true);

  function stopCamera() {
    scanningStopped = true;
    if (qrScanner) {
      const inst = qrScanner;
      qrScanner = null;
      inst.stop().catch(() => {}).finally(() => {
        try { inst.clear(); } catch (_) {}
      });
    }
  }

  function closeSheet() {
    stopCamera();
    activeTool = null;
    activeTicketId = null;
    document.body.classList.remove('open');
  }

  function renderAttendanceRosterHtml() {
    const roster = (portalState && portalState.todayAttendanceRoster) || [];
    if (!roster.length) {
      return '<p class="note" style="padding:10px 0;">No students scanned in today yet.</p>';
    }
    return roster
      .map(
        (r) => `
        <div class="att-roster-row">
          <div>
            <b>${esc(r.full_name)}</b>
            <span>${esc(r.student_id_no)} · ${esc(r.course_short || '')} ${esc(r.year_level || '')} · ${esc(r.address || '')}</span>
          </div>
          <span class="att-roster-time">${esc(r.scanned_at)}</span>
        </div>`
      )
      .join('');
  }

  function renderHelpInboxRows() {
    const tickets = (portalState && portalState.allHelpTickets) || [];
    if (!tickets.length) {
      return '<p class="note" style="padding:12px 0;">No Help Desk tickets yet. Ask a student to send a ticket from Profile → Help and support.</p>';
    }
    return tickets
      .map(
        (t) => `
        <button type="button" class="help-inbox-row ${t.admin_unread ? 'is-unread' : ''}" data-open-admin-ticket="${t.id}">
          <span class="help-inbox-dot" aria-hidden="true"></span>
          <div class="help-inbox-meta">
            <b>${esc(t.full_name || 'Student')} · ${esc(t.topic)}</b>
            <span>${esc(t.student_id_no || '')} — ${esc(t.last_message || 'No messages')}</span>
          </div>
          <span style="color:#0d5bd9;font-weight:800;font-size:12px;">Open ›</span>
        </button>`
      )
      .join('');
  }

  function renderAdminChatMessages(ticket) {
    const msgs = (ticket && ticket.messages) || [];
    return msgs
      .map((m) => {
        const isAdm = m.sender_role === 'admin';
        const timeStr = m.created_at ? String(m.created_at).slice(11, 16) : '';
        return `
          <div class="admin-msgr-msg ${isAdm ? 'admin-msgr-msg--admin' : 'admin-msgr-msg--student'}">
            <div>${esc(m.body)}</div>
            <small>${isAdm ? 'Admin (You)' : esc(ticket.full_name || 'Student')}${timeStr ? ' · ' + esc(timeStr) : ''}</small>
          </div>`;
      })
      .join('');
  }

  function refreshAdminChatThread() {
    if (activeTicketId === null) return;
    const thread = $('admin-msgr-thread');
    if (!thread) return;
    const ticket = ((portalState && portalState.allHelpTickets) || []).find((t) => Number(t.id) === Number(activeTicketId));
    if (!ticket) return;
    const prev = Number(thread.dataset.msgCount || '0');
    const next = (ticket.messages || []).length;
    if (prev !== next) {
      thread.dataset.msgCount = String(next);
      thread.innerHTML = renderAdminChatMessages(ticket);
      thread.scrollTop = thread.scrollHeight;
    }
  }

  function openAdminTicketChat(tid) {
    activeTicketId = Number(tid);
    const ticket = ((portalState && portalState.allHelpTickets) || []).find((t) => Number(t.id) === activeTicketId);
    if (!ticket) return;
    apiPost('/api/help/tickets/read', { ticket_id: activeTicketId, role: 'admin' }).then((resp) => {
      if (resp.state) hydrateFromState(resp.state);
    });
    $('title').textContent = `${ticket.full_name || 'Student'} · Chat`;
    $('body').innerHTML = `
      <button type="button" class="btn alt" id="adm-chat-back" style="margin-bottom:10px;">← All Tickets</button>
      <p class="note" style="margin-bottom:8px;">Ticket #${ticket.id} · <b>${esc(ticket.topic)}</b> (${esc(ticket.student_id_no)})</p>
      <div class="admin-msgr-thread" id="admin-msgr-thread" data-msg-count="${(ticket.messages || []).length}">
        ${renderAdminChatMessages(ticket)}
      </div>
      <form class="admin-msgr-composer" id="admin-msgr-form">
        <input id="admin-msgr-inp" placeholder="Reply to student…" autocomplete="off" required />
        <button type="submit">Send</button>
      </form>
      <div class="divider-label">Quick Billing Fix</div>
      <button type="button" class="btn alt" id="adm-fix-billing-btn" data-fix-stu="${esc(ticket.student_id_no)}">Fix Socials Night / Billing Error for ${esc(ticket.full_name)}</button>
    `;
    const th = $('admin-msgr-thread');
    if (th) th.scrollTop = th.scrollHeight;
  }

  function renderStudentSheet(editStudentObj, feedbackMsg, feedbackIsErr) {
    const students = (portalState && portalState.students) || [];
    const curSimId = getSelectedSimId();
    const st = editStudentObj
      || students.find((s) => s.student_id_no === curSimId)
      || (portalState && portalState.student)
      || {};
    const courses = [
      ['BS Information Technology', 'BSIT'],
      ['BS Computer Science', 'BSCS'],
      ['BS Hospitality Management', 'BSHM'],
      ['BS Tourism Management', 'BSTM'],
      ['BS Criminology', 'BSCrim'],
    ];
    const years = ['1st Year', '2nd Year', '3rd Year', '4th Year'];
    return `
      <div class="divider-label">Add or Edit Student Record</div>
      <input id="stu-orig-id" type="hidden" value="${esc(st.student_id_no || '')}" />
      <input id="stu-id" placeholder="Student ID (e.g. 2026-00456)" value="${esc(st.student_id_no || '')}" />
      <input id="stu-name" placeholder="Full Name" value="${esc(st.full_name || '')}" />
      <input id="stu-email" type="email" placeholder="Email (required, e.g. juan@aclc.edu.ph)" value="${esc(st.email || '')}" required />
      <div class="row-inline">
        <select id="stu-course">
          ${courses.map(([val, lbl]) => `<option value="${esc(val)}" ${st.course === val ? 'selected' : ''}>${esc(lbl)}</option>`).join('')}
        </select>
        <select id="stu-year">
          ${years.map((yr) => `<option value="${esc(yr)}" ${st.year_level === yr ? 'selected' : ''}>${esc(yr)}</option>`).join('')}
        </select>
      </div>
      <input id="stu-addr" placeholder="City / Address" value="${esc(st.address || 'Ormoc City')}" />
      <input id="stu-guardian" placeholder="Guardian Name" value="${esc(st.guardian || '')}" />
      <input id="stu-password" type="password" placeholder="Password (leave blank to keep current)" autocomplete="new-password" />
      <div class="actions">
        <button type="button" class="btn" id="stu-add-new">Add Student ID</button>
        <button type="button" class="btn alt" id="stu-update-cur">Update Active</button>
      </div>
      <div id="stu-form-msg" class="inline-feedback ${feedbackIsErr ? 'is-error' : 'is-success'}" ${feedbackMsg ? '' : 'hidden'}>${esc(feedbackMsg || '')}</div>
      <div class="divider-label">Registered Students (${students.length})</div>
      <div id="stu-list">
        ${students
          .map(
            (s) => {
              const isConfirming = pendingDeleteStuId === s.student_id_no;
              return `
          <div class="student-row">
            <div class="meta">
              <b>${esc(s.full_name)} · ${esc(s.enrollment_status || 'enrolled')}</b>
              <span>${esc(s.student_id_no)} · ${esc(s.email || '')} · ${esc(s.course_short || s.course)} (${esc(s.year_level)})</span>
            </div>
            <div class="student-row__btns">
              <button type="button" class="stu-mini-btn" data-edit-stu="${esc(s.student_id_no)}">Edit</button>
              <button type="button" class="stu-mini-btn stu-mini-btn--del ${isConfirming ? 'is-confirming' : ''}" data-del-stu="${esc(s.student_id_no)}">${isConfirming ? 'Confirm?' : 'Delete'}</button>
            </div>
          </div>`;
            }
          )
          .join('') || '<p class="note">No students registered yet.</p>'}
      </div>
    `;
  }

  function validateExcelRows(tab, rawRows) {
    const students = (portalState && portalState.students) || [];
    const byId = new Map(students.map((s) => [String(s.student_id_no || '').trim().toLowerCase(), s]));
    const compAliases = {
      written: 'Written', quiz: 'Written', quizzes: 'Written', seatwork: 'Written', assignment: 'Written',
      project: 'Projects', projects: 'Projects',
      practical: 'Practical', lab: 'Practical', laboratory: 'Practical', activity: 'Practical',
      exam: 'Exams', exams: 'Exams', midterm: 'Exams', final: 'Exams',
    };
    const valid = [];
    const failed = [];
    (rawRows || []).forEach((r, idx) => {
      const rowNum = idx + 2;
      const sidRaw = String(r['Student ID'] ?? r.student_id ?? r.student_id_no ?? r.ID ?? '').trim();
      if (!sidRaw) {
        failed.push({ row: rowNum, student_id: '—', reason: 'Missing Student ID' });
        return;
      }
      const stu = byId.get(sidRaw.toLowerCase());
      if (!stu) {
        failed.push({ row: rowNum, student_id: sidRaw, reason: `Student ID '${sidRaw}' not found` });
        return;
      }
      if (tab === 'attendance') {
        const dateVal = String(r.Date ?? r.date ?? r.date_ymd ?? '').trim();
        const statusVal = String(r.Status ?? r.status ?? 'present').trim().toLowerCase();
        if (!/^\d{4}-\d{2}-\d{2}$/.test(dateVal)) {
          failed.push({ row: rowNum, student_id: sidRaw, reason: `Invalid Date '${dateVal}' (use YYYY-MM-DD)` });
          return;
        }
        if (!['present', 'late', 'excused'].includes(statusVal)) {
          failed.push({ row: rowNum, student_id: sidRaw, reason: `Invalid Status '${statusVal}' (present/late/excused)` });
          return;
        }
        valid.push({
          row: rowNum,
          student_id: stu.student_id_no,
          student_name: stu.full_name,
          summary: `${dateVal} · ${statusVal} (${String(r.Time ?? r.time ?? 'Now').trim()})`,
          raw: r,
        });
      } else {
        const subj = String(r.Subject ?? r.subject ?? '').trim();
        const item = String(r.Project ?? r.Item ?? r.item ?? r.Title ?? '').trim();
        const rawComp = String(r.Component ?? r.component ?? (tab === 'projects' ? 'Projects' : 'Written')).trim().toLowerCase();
        const comp = compAliases[rawComp] || '';
        const score = Number(r.Score ?? r.score);
        const max = Number(r.Max ?? r.max ?? 100);
        if (!subj) { failed.push({ row: rowNum, student_id: sidRaw, reason: 'Missing Subject' }); return; }
        if (!comp) { failed.push({ row: rowNum, student_id: sidRaw, reason: `Unknown Component '${rawComp}'` }); return; }
        if (!item) { failed.push({ row: rowNum, student_id: sidRaw, reason: 'Missing Project / Item name' }); return; }
        if (Number.isNaN(score) || Number.isNaN(max) || max <= 0 || score < 0 || score > max) {
          failed.push({ row: rowNum, student_id: sidRaw, reason: `Invalid Score ${r.Score ?? ''}/${r.Max ?? 100}` });
          return;
        }
        valid.push({
          row: rowNum,
          student_id: stu.student_id_no,
          student_name: stu.full_name,
          summary: `${subj} · ${comp}: ${item} (${score}/${max})`,
          raw: r,
        });
      }
    });
    return { valid, failed };
  }

  function renderExcelImportSheet() {
    const meta = {
      attendance: {
        tpl: '/samples/attendance_template.xlsx',
        tplLabel: 'Download Attendance Template (.xlsx)',
        cols: 'Student ID, Date (YYYY-MM-DD), Time, Status (present/late/excused), Scanned By',
      },
      projects: {
        tpl: '/samples/projects_template.xlsx',
        tplLabel: 'Download Projects Template (.xlsx)',
        cols: 'Student ID, Subject, Project, Score, Max',
      },
      records: {
        tpl: '/samples/class_records_template.xlsx',
        tplLabel: 'Download Class Records Template (.xlsx)',
        cols: 'Student ID, Subject, Component (Written/Projects/Practical/Exams), Item, Score, Max',
      },
    }[excelTab];

    let previewHtml = '';
    if (excelPreviewState) {
      const { valid, failed, savedMsg } = excelPreviewState;
      previewHtml = `
        <div class="xl-preview-box">
          <div class="xl-preview-stats">
            <span class="xl-stat is-ok">${valid.length} valid</span>
            <span class="xl-stat is-err">${failed.length} failed</span>
          </div>
          ${savedMsg ? `<div class="inline-feedback is-success" style="margin-bottom:8px;">${esc(savedMsg)}</div>` : ''}
          ${valid.length ? `
            <div class="xl-preview-list">
              ${valid.slice(0, 12).map((v) => `
                <div class="xl-preview-row is-ok">
                  <b>Row ${v.row} · ${esc(v.student_name)} (${esc(v.student_id)})</b>
                  <span>${esc(v.summary)}</span>
                </div>`).join('')}
              ${valid.length > 12 ? `<p class="note">+ ${valid.length - 12} more valid rows</p>` : ''}
            </div>` : ''}
          ${failed.length ? `
            <div class="divider-label" style="margin-top:8px;">Failed Rows (${failed.length})</div>
            <div class="xl-preview-list">
              ${failed.map((f) => `
                <div class="xl-preview-row is-err">
                  <b>Row ${f.row} · ${esc(f.student_id || 'No ID')}</b>
                  <span>${esc(f.reason)}</span>
                </div>`).join('')}
            </div>` : ''}
          ${valid.length && !savedMsg ? `<button type="button" class="btn" id="xl-save-valid-btn">Save ${valid.length} valid row${valid.length === 1 ? '' : 's'}</button>` : ''}
        </div>`;
    }

    return `
      <div class="xl-tabs" role="tablist">
        <button type="button" class="xl-tab ${excelTab === 'attendance' ? 'is-active' : ''}" data-xl-tab="attendance">Attendance</button>
        <button type="button" class="xl-tab ${excelTab === 'projects' ? 'is-active' : ''}" data-xl-tab="projects">Projects</button>
        <button type="button" class="xl-tab ${excelTab === 'records' ? 'is-active' : ''}" data-xl-tab="records">Class Records</button>
      </div>
      <p class="note" style="margin:8px 0;">Columns: <b>${esc(meta.cols)}</b>. Matched by Student ID with preview before saving.</p>
      <a class="sample-link-btn" href="${meta.tpl}" download>${meta.tplLabel}</a>
      <input type="file" id="xl-multi-file" accept=".xlsx,.xls,.csv" aria-label="Import Excel file" style="margin-top:10px;" />
      ${previewHtml}
      <button type="button" class="btn alt" id="xl-grades-reset" style="margin-top:10px;">Reset to sample grades</button>
    `;
  }

  function renderContactsSheet() {
    const contacts = (portalState && portalState.campusContacts) || [];
    return `
      <p class="note" style="margin-bottom:10px;">Edit the names &amp; offices shown in the Login hamburger FAQ sidepanel.</p>
      <div id="contacts-editor-list">
        ${contacts
          .map(
            (c, idx) => `
          <div class="contact-edit-group" data-contact-idx="${idx}" style="margin-bottom:10px;padding-bottom:10px;border-bottom:1px solid #e5e7eb;">
            <input class="ce-role" placeholder="Role / Office" value="${esc(c.role || '')}" />
            <input class="ce-name" placeholder="Person Name" value="${esc(c.name || '')}" />
            <input class="ce-place" placeholder="Location / Hours" value="${esc(c.place || '')}" />
          </div>`
          )
          .join('')}
      </div>
      <button class="btn" id="contacts-save-btn">Save Contacts</button>
    `;
  }

  function renderBannerSheet() {
    const banners = (portalState && portalState.banners) || [];
    return `
      <p class="note" style="margin-bottom:10px;">Upload any banner image or paste an image URL. Saved to ${portalState && portalState.supabaseConnected ? 'Supabase' : 'SQLite'} and shown live on Dashboard.</p>
      <input id="bn-title" placeholder="Title (optional)" />
      <input id="bn-sub" placeholder="Details (optional)" />
      <input id="bn-url" placeholder="Image URL (or upload file below)" />
      <input type="file" id="bn-file" accept="image/*" aria-label="Banner image" />
      <button class="btn" id="bn-add-btn">Add banner</button>
      <div class="divider-label">Custom Banners (${banners.length})</div>
      ${banners
        .map(
          (b) => `
        <div class="banner-row">
          <img src="${esc(b.image_url)}" alt="" />
          <span class="meta">${esc(b.title || 'Custom Banner')}</span>
          <button type="button" data-del-banner="${b.id}">Delete</button>
        </div>`
        )
        .join('') || '<p class="note">No custom banners yet.</p>'}
    `;
  }

  function renderEventDuesSheet() {
    const students = (portalState && portalState.students) || [];
    return `
      <label class="note" for="ev-stu-sel"><b>Send to</b></label>
      <select id="ev-stu-sel">
        <option value="ALL">All Enrolled Students</option>
        ${students.map((s) => `<option value="${esc(s.student_id_no)}">${esc(s.full_name)} (${esc(s.student_id_no)})</option>`).join('')}
      </select>
      <button type="button" class="btn" id="ev-preset-midterm-socials">Post Midterm (₱250) + Socials Night (₱150 w/ error)</button>
      <p class="note" style="margin:8px 0 12px;">Triggers the swaying notification bell on the student's phone. Socials Night intentionally returns <i>"Your payment did not come through"</i> to demo Help Desk Chat.</p>
      <div class="divider-label">Or Post Custom Fee</div>
      <input id="ev-label" placeholder="Fee Title (e.g. Lab Fee)" />
      <div class="row-inline">
        <input id="ev-amt" type="number" value="150" placeholder="Amount" />
        <select id="ev-cat">
          <option value="event">Event</option>
          <option value="midterm">Midterm</option>
          <option value="council">Council</option>
        </select>
      </div>
      <input id="ev-err" placeholder="Optional error message (leave blank for normal)" />
      <button type="button" class="btn alt" id="ev-custom-btn">Post Custom Fee</button>
    `;
  }

  function openTool(key) {
    stopCamera();
    parsedExcelRows = [];
    activeTool = key;
    activeTicketId = null;
    const st = (portalState && portalState.student) || {};
    const roster = (portalState && portalState.todayAttendanceRoster) || [];
    const defaultCashAmt = st.enrollment_status === 'requirements_approved' ? 500 : 50;
    const defs = {
      helpdesk: [
        'Help Desk Chat',
        `<p class="note" style="margin-bottom:8px;">Reply live to student tickets. Your response turns into an animated <b>"Admin has responded"</b> card on their phone.</p>
         <div id="helpdesk-inbox-list">${renderHelpInboxRows()}</div>`,
      ],
      scan: [
        'Scan & Attendance',
        `<div class="admin-qr-stage">
           <div id="admin-qr-reader"></div>
           <div class="admin-qr-reticle" aria-hidden="true">
             <span class="qr-frame-corner qr-frame-corner--tl"></span>
             <span class="qr-frame-corner qr-frame-corner--tr"></span>
             <span class="qr-frame-corner qr-frame-corner--bl"></span>
             <span class="qr-frame-corner qr-frame-corner--br"></span>
           </div>
         </div>
         <p class="note" id="status" style="margin-bottom:8px;text-align:center;">Point the camera at a student's ID QR, upload a QR photo, or enter ID below.</p>
         <label class="sample-link-btn" style="cursor:pointer;margin-bottom:10px;">
           Scan Student QR from Photo
           <input type="file" id="admin-qr-file" accept="image/*" hidden />
         </label>
         <input id="gate-manual" placeholder="ACLC-GATE:2026-00123 or Student ID" value="ACLC-GATE:${esc(st.student_id_no || '')}" />
         <button class="btn" id="gate-submit">Verify &amp; Log Present</button>
         <div class="divider-label">Present Today (<span id="att-roster-count">${roster.length}</span>)</div>
         <div id="att-roster-list">${renderAttendanceRosterHtml()}</div>`,
      ],
      eventdues: ['Post Event / Midterm Dues', renderEventDuesSheet()],
      pay: [
        'Cash payment QR',
        `<input id="pay-id" placeholder="Student ID" value="${esc(st.student_id_no || '')}" />
         <input id="pay-amt" type="number" placeholder="Amount" value="${defaultCashAmt}" />
         <button class="btn" id="gen">Generate QR</button>
         <div id="qr"></div>
         <p class="note" id="qr-token" style="text-align:center;margin-top:8px;font-weight:700;"></p>`,
      ],
      student: ['Student record', renderStudentSheet()],
      cls: [
        'Add class',
        `<p class="note" style="margin-bottom:8px;">Add manually or import Excel/CSV (columns: day, subject, time, room, teacher).</p>
         <div class="row-inline">
           <select id="cls-day">
             <option value="1">Mon</option><option value="2">Tue</option><option value="3">Wed</option>
             <option value="4">Thu</option><option value="5">Fri</option><option value="6">Sat</option>
           </select>
           <input id="cls-room" placeholder="Room (C106)" />
         </div>
         <input id="cls-subj" placeholder="Subject" />
         <div class="row-inline">
           <input id="cls-time" placeholder="1:00–2:30 PM" />
           <input id="cls-teacher" placeholder="Teacher" />
         </div>
         <button class="btn" id="cls-add-btn">Add class</button>
         <div class="divider-label">Or import Excel / CSV</div>
         <a class="sample-link-btn" href="/samples/classes_template.xlsx" download>Download sample Classes Excel (.xlsx)</a>
         <input type="file" id="xl" data-xl-kind="cls" accept=".xlsx,.xls,.csv" aria-label="Excel file" style="margin-top:8px;" />
         <p class="note" id="found"></p>
         <button class="btn alt" id="xl-import-btn" data-xl-kind="cls" hidden>Import rows</button>`,
      ],
      module: [
        'Add module',
        `<p class="note" style="margin-bottom:8px;">Add manually or import Excel/CSV (columns: subject, title, url).</p>
         <input id="mod-subj" placeholder="Subject" />
         <input id="mod-title" placeholder="Module title" />
         <input id="mod-url" placeholder="https://..." />
         <button class="btn" id="mod-add-btn">Add module</button>
         <div class="divider-label">Or import Excel / CSV</div>
         <a class="sample-link-btn" href="/samples/modules_template.xlsx" download>Download sample Modules Excel (.xlsx)</a>
         <input type="file" id="xl" data-xl-kind="module" accept=".xlsx,.xls,.csv" aria-label="Excel file" style="margin-top:8px;" />
         <p class="note" id="found"></p>
         <button class="btn alt" id="xl-import-btn" data-xl-kind="module" hidden>Import rows</button>`,
      ],
      banner: ['Dashboard banner', renderBannerSheet()],
      contacts: ['Campus contacts & FAQ', renderContactsSheet()],
      grades: ['Excel Import', renderExcelImportSheet()],
    };

    const [heading, html] = defs[key];
    $('title').textContent = heading;
    $('body').innerHTML = html;
    document.body.classList.add('open');

    if (key === 'grades') {
      excelPreviewState = null;
      $('body').innerHTML = renderExcelImportSheet();
    }
    if (key === 'scan') startCameraScan();
  }

  async function processGateScan(qrVal) {
    const resp = await apiPost('/api/admin/gate/scan', { qr_value: qrVal });
    if (resp.state) hydrateFromState(resp.state);
    if (resp.ok) {
      toast(`Present: ${resp.student.full_name} (${resp.scanned_at})`);
      if ($('att-roster-list')) $('att-roster-list').innerHTML = renderAttendanceRosterHtml();
      if ($('att-roster-count')) $('att-roster-count').textContent = String((portalState.todayAttendanceRoster || []).length);
    } else {
      toast(resp.error || 'Student not found');
    }
  }

  async function startCameraScan() {
    scanningStopped = false;
    const statusEl = $('status');
    if (!window.Html5Qrcode) {
      if (statusEl) statusEl.textContent = 'Scanner library unavailable. Use photo upload or manual ID entry below.';
      return;
    }
    try {
      qrScanner = new window.Html5Qrcode('admin-qr-reader');
      await qrScanner.start(
        { facingMode: 'environment' },
        { fps: 10, qrbox: { width: 220, height: 220 } },
        async (decodedText) => {
          if (scanningStopped) return;
          scanningStopped = true;
          stopCamera();
          if (statusEl) statusEl.textContent = `Scanned: ${decodedText}`;
          await processGateScan(decodedText);
        },
        () => {}
      );
      if (statusEl) statusEl.textContent = 'Camera active — aim at student ID QR code.';
    } catch {
      if (statusEl) statusEl.textContent = 'Camera unavailable — upload a QR photo or enter ID manually below.';
    }
  }

  document.addEventListener('click', async (e) => {
    const t = e.target;
    const openBtn = t.closest('[data-open]');
    if (openBtn) {
      openTool(openBtn.dataset.open);
      return;
    }

    // Open admin Help Desk chat ticket
    const openTk = t.closest('[data-open-admin-ticket]');
    if (openTk) {
      openAdminTicketChat(openTk.getAttribute('data-open-admin-ticket'));
      return;
    }
    if (t.id === 'adm-chat-back') {
      openTool('helpdesk');
      return;
    }
    if (t.id === 'adm-fix-billing-btn') {
      const targetStu = t.getAttribute('data-fix-stu') || '';
      const resp = await apiPost('/api/admin/dues/fix-error', { target_student_id_no: targetStu });
      if (resp.state) hydrateFromState(resp.state);
      toast('Billing error cleared — student notified!');
      return;
    }

    // Approve ALL requirements for an applicant
    if (t.dataset.approveAllStu) {
      const resp = await apiPost('/api/admin/requirements/approve-all', { target_student_id_no: t.dataset.approveAllStu });
      if (resp.state) hydrateFromState(resp.state);
      toast('All requirements approved & Admission Fee unlocked!');
      return;
    }

    // Approve / Reject / Retake items in Needs approval
    if (t.dataset.act) {
      const k = t.closest('details').dataset.k;
      const id = Number(t.dataset.id);
      const act = t.dataset.act;
      if (k === 'course') {
        const resp = await apiPost('/api/admin/course-requests/decide', { id, decision: act });
        if (resp.state) hydrateFromState(resp.state);
        toast(act === 'approved' ? 'Course request approved' : 'Course request rejected');
      } else if (k === 'req') {
        const resp = await apiPost('/api/admin/requirements/decide', {
          id,
          status: act === 'approved' ? 'approved' : 'declined',
        });
        if (resp.state) hydrateFromState(resp.state);
        toast(act === 'approved' ? 'Requirement approved' : 'Requirement declined');
      } else if (k === 'exam' && act === 'retake') {
        const resp = await apiPost('/api/admin/exams/retake', { id });
        if (resp.state) hydrateFromState(resp.state);
        toast('Retake enabled — student notified');
      }
      return;
    }

    // Pagination inside details
    if (t.dataset.step) {
      const d = t.closest('details');
      const k = d.dataset.k;
      page[k] = (page[k] || 0) + Number(t.dataset.step);
      d.querySelector('.rows').innerHTML = rows(k);
      return;
    }

    // Gate manual verify
    if (t.id === 'gate-submit') {
      const val = ($('gate-manual').value || '').trim();
      await processGateScan(val);
      return;
    }

    // Event / Midterm Dues presets & custom
    if (t.id === 'ev-preset-midterm-socials') {
      const target = ($('ev-stu-sel') && $('ev-stu-sel').value) || 'ALL';
      const resp = await apiPost('/api/admin/dues/post-event', {
        preset: 'midterm_socials',
        target_student_id_no: target,
      });
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast('Posted Midterm + Socials Night dues!');
      return;
    }
    if (t.id === 'ev-custom-btn') {
      const target = ($('ev-stu-sel') && $('ev-stu-sel').value) || 'ALL';
      const label = ($('ev-label').value || '').trim();
      const amount = Number($('ev-amt').value || 0);
      const category = ($('ev-cat') && $('ev-cat').value) || 'event';
      const errMsg = ($('ev-err').value || '').trim();
      if (!label || !amount) return toast('Enter fee title and amount');
      const resp = await apiPost('/api/admin/dues/post-event', {
        label,
        amount,
        category,
        error_message: errMsg,
        target_student_id_no: target,
      });
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast(`Posted ${label}`);
      return;
    }

    // Cash payment QR
    if (t.id === 'gen') {
      const amt = Number($('pay-amt').value || 50);
      const payId = ($('pay-id').value || '').trim();
      if (!amt) return toast('Enter amount');
      const resp = await apiPost('/api/admin/cash-qr/generate', { amount: amt, target_student_id_no: payId });
      if (resp.state) hydrateFromState(resp.state);
      if (resp.ok && resp.token) {
        $('qr').innerHTML = '';
        if (window.QRCode) {
          new window.QRCode($('qr'), { text: resp.token, width: 210, height: 210, correctLevel: window.QRCode.CorrectLevel.M });
        }
        if ($('qr-token')) $('qr-token').textContent = resp.token;
        toast('Cash QR generated');
      }
      return;
    }

    // Quick Add Student inside Simulation section
    if (t.id === 'sim-add-btn') {
      const full_name = titleCaseName($('sim-add-name').value || '');
      const email = ($('sim-add-email').value || '').trim();
      if (!full_name || !email || !email.includes('@')) {
        return toast('Enter name and valid email');
      }
      const resp = await apiPost('/api/admin/student/add', { full_name, email, enrollment_status: 'enrolled' });
      if (!resp.ok) return toast(resp.error || 'Could not add student');
      $('sim-add-name').value = '';
      $('sim-add-email').value = '';
      localStorage.setItem('aclc_admin_sim_student_id', resp.student_id_no);
      if (resp.state) hydrateFromState(resp.state);
      toast(`Added & simulating ${full_name} (${resp.student_id_no})`);
      return;
    }

    // Excel Import tab switching & Save Valid Rows
    if (t.dataset.xlTab) {
      excelTab = t.dataset.xlTab;
      excelPreviewState = null;
      $('body').innerHTML = renderExcelImportSheet();
      return;
    }
    if (t.id === 'xl-save-valid-btn' && excelPreviewState && excelPreviewState.valid.length) {
      flashInvertBtn(t);
      const endpoint = excelTab === 'attendance' ? '/api/admin/attendance/import' : '/api/admin/records/import';
      const resp = await apiPost(endpoint, {
        rows: excelPreviewState.valid.map((v) => v.raw),
        default_component: excelTab === 'projects' ? 'Projects' : 'Written',
      });
      if (resp.state) hydrateFromState(resp.state);
      if (resp.ok) {
        const srvFailed = Array.isArray(resp.failed) ? resp.failed : [];
        excelPreviewState.failed = excelPreviewState.failed.concat(srvFailed);
        excelPreviewState.savedMsg = `Saved ${resp.imported} row${resp.imported === 1 ? '' : 's'}${excelPreviewState.failed.length ? ` · ${excelPreviewState.failed.length} failed` : ''}.`;
        $('body').innerHTML = renderExcelImportSheet();
        toast(`Imported ${resp.imported} rows`);
      } else {
        toast(resp.error || 'Import failed');
      }
      return;
    }

    // Student CRUD: Edit existing student (loads saved values into form)
    if (t.dataset.editStu) {
      const targetId = t.dataset.editStu;
      const foundStu = ((portalState && portalState.students) || []).find((s) => s.student_id_no === targetId);
      if (foundStu) {
        pendingDeleteStuId = '';
        localStorage.setItem('aclc_admin_sim_student_id', foundStu.student_id_no);
        renderSimStudentSelect();
        $('body').innerHTML = renderStudentSheet(foundStu, `Loaded ${foundStu.full_name} (${foundStu.year_level})`, false);
      }
      return;
    }

    // Student CRUD: Two-tap Delete confirmation
    if (t.dataset.delStu) {
      const targetId = t.dataset.delStu;
      if (pendingDeleteStuId !== targetId) {
        pendingDeleteStuId = targetId;
        clearTimeout(pendingDeleteTimer);
        pendingDeleteTimer = setTimeout(() => {
          pendingDeleteStuId = '';
          if (activeTool === 'student' && document.body.classList.contains('open')) {
            $('body').innerHTML = renderStudentSheet();
          }
        }, 4000);
        $('body').innerHTML = renderStudentSheet(null, `Tap "Confirm?" again to delete ${targetId}`, true);
        return;
      }
      pendingDeleteStuId = '';
      clearTimeout(pendingDeleteTimer);
      const resp = await apiPost('/api/admin/student/delete', { target_student_id_no: targetId });
      if (!resp.ok) {
        $('body').innerHTML = renderStudentSheet(null, resp.error || 'Could not delete student', true);
        toast(resp.error || 'Could not delete student');
        return;
      }
      if (resp.next_student_id_no) localStorage.setItem('aclc_admin_sim_student_id', resp.next_student_id_no);
      if (resp.state) hydrateFromState(resp.state);
      $('body').innerHTML = renderStudentSheet(null, `Deleted student ${targetId}`, false);
      toast(`Deleted ${targetId}`);
      return;
    }

    // Add new Student ID or Update Active Student (with button color invert + inline feedback)
    if (t.id === 'stu-add-new' || t.id === 'stu-update-cur') {
      flashInvertBtn(t);
      const origId = ($('stu-orig-id') && $('stu-orig-id').value) || getSelectedSimId();
      const payload = {
        student_id_no: ($('stu-id').value || '').trim(),
        full_name: titleCaseName($('stu-name').value || ''),
        email: ($('stu-email').value || '').trim(),
        course: $('stu-course').value,
        year_level: $('stu-year').value,
        address: ($('stu-addr').value || 'Ormoc City').trim(),
        guardian: ($('stu-guardian') ? $('stu-guardian').value : '').trim(),
        password: ($('stu-password') ? $('stu-password').value : '').trim(),
        target_student_id_no: origId,
      };
      if (!payload.student_id_no || !payload.full_name || !payload.email || !payload.email.includes('@')) {
        showStudentFeedback('Enter Student ID, Full Name, and valid Email.', true);
        return;
      }
      const endpoint = t.id === 'stu-add-new' ? '/api/admin/student/add' : '/api/admin/student/issue';
      const resp = await apiPost(endpoint, payload);
      if (!resp.ok) {
        showStudentFeedback(resp.error || 'Could not save student.', true);
        toast(resp.error || 'Could not save student');
        return;
      }
      const savedId = resp.student_id_no || payload.student_id_no;
      localStorage.setItem('aclc_admin_sim_student_id', savedId);
      if (resp.state) hydrateFromState(resp.state);
      const updatedStu = ((portalState && portalState.students) || []).find((s) => s.student_id_no === savedId) || null;
      const okMsg = t.id === 'stu-add-new'
        ? `Added ${payload.full_name} (${savedId})`
        : `Updated ${payload.full_name} (${payload.year_level})`;
      $('body').innerHTML = renderStudentSheet(updatedStu, okMsg, false);
      toast(okMsg);
      return;
    }

    // Save Campus Contacts
    if (t.id === 'contacts-save-btn') {
      const groups = Array.from(document.querySelectorAll('#contacts-editor-list .contact-edit-group'));
      const contacts = groups.map((g) => ({
        role: (g.querySelector('.ce-role')?.value || '').trim(),
        name: (g.querySelector('.ce-name')?.value || '').trim(),
        place: (g.querySelector('.ce-place')?.value || '').trim(),
      }));
      const resp = await apiPost('/api/admin/contacts/save', { contacts });
      if (!resp.ok) return toast(resp.error || 'Could not save contacts');
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast('Campus contacts saved');
      return;
    }

    // Add class manually
    if (t.id === 'cls-add-btn') {
      const subj = ($('cls-subj').value || '').trim();
      if (!subj) return toast('Enter subject');
      const resp = await apiPost('/api/admin/schedule/add', {
        day_of_week: Number($('cls-day').value),
        subject: subj,
        time_range: ($('cls-time').value || '1:00–2:30 PM').trim(),
        room: ($('cls-room').value || 'C106').trim(),
        teacher: ($('cls-teacher').value || 'Prof. TBA').trim(),
      });
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast('Class added');
      return;
    }

    // Add module manually
    if (t.id === 'mod-add-btn') {
      const title = ($('mod-title').value || '').trim();
      if (!title) return toast('Enter module title');
      const resp = await apiPost('/api/admin/modules/add', {
        subject: ($('mod-subj').value || 'General').trim(),
        title,
        url: ($('mod-url').value || 'https://aclc.edu.ph').trim(),
      });
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast('Module added');
      return;
    }

    // Excel/CSV bulk import for classes & modules
    if (t.id === 'xl-import-btn' && parsedExcelRows.length) {
      const kind = t.dataset.xlKind;
      for (const row of parsedExcelRows) {
        if (kind === 'cls') {
          await apiPost('/api/admin/schedule/add', {
            day_of_week: Number(row.day_of_week || row.day || 1),
            subject: String(row.subject || row.Subject || 'Class'),
            time_range: String(row.time_range || row.time || row.Time || '8:00–9:00 AM'),
            room: String(row.room || row.Room || 'C106'),
            teacher: String(row.teacher || row.Teacher || 'Prof. TBA'),
          });
        } else {
          await apiPost('/api/admin/modules/add', {
            subject: String(row.subject || row.Subject || 'General'),
            title: String(row.title || row.Title || 'Module'),
            url: String(row.url || row.URL || row.link || 'https://aclc.edu.ph'),
          });
        }
      }
      await loadState();
      closeSheet();
      toast(`Imported ${parsedExcelRows.length} rows`);
      return;
    }

    // Add banner
    if (t.id === 'bn-add-btn') {
      const title = ($('bn-title').value || '').trim();
      const subtitle = ($('bn-sub').value || '').trim();
      const urlVal = ($('bn-url').value || '').trim();
      const file = $('bn-file') && $('bn-file').files[0];

      const pushBanner = async (src) => {
        if (!src) return toast('Choose an image or paste URL');
        const resp = await apiPost('/api/admin/banners/add', {
          title,
          subtitle,
          image_data: src.startsWith('data:') ? src : '',
          image_url: src.startsWith('data:') ? '' : src,
        });
        if (resp.state) hydrateFromState(resp.state);
        if (resp.ok) {
          $('body').innerHTML = renderBannerSheet();
          toast(resp.supabase ? 'Banner saved to Supabase' : 'Banner added');
        } else {
          toast(resp.error || 'Could not add banner');
        }
      };

      if (file) {
        const reader = new FileReader();
        reader.onload = () => pushBanner(String(reader.result));
        reader.readAsDataURL(file);
      } else {
        await pushBanner(urlVal);
      }
      return;
    }

    // Delete banner
    if (t.dataset.delBanner) {
      const resp = await apiPost('/api/admin/banners/delete', { id: Number(t.dataset.delBanner) });
      if (resp.state) hydrateFromState(resp.state);
      $('body').innerHTML = renderBannerSheet();
      toast('Banner removed');
      return;
    }

    // Reset Grades to sample DB rows
    if (t.id === 'xl-grades-reset') {
      const resp = await apiPost('/api/admin/grades/reset', {});
      if (resp.state) hydrateFromState(resp.state);
      if ($('xl-grades-msg')) $('xl-grades-msg').textContent = 'Reset to sample grades in database.';
      toast('Grades reset to sample data');
    }
  });

  document.addEventListener('submit', async (e) => {
    if (e.target.id === 'admin-msgr-form') {
      e.preventDefault();
      const inp = $('admin-msgr-inp');
      const body = (inp.value || '').trim();
      if (!body || activeTicketId === null) return;
      inp.value = '';
      const resp = await apiPost('/api/help/messages/send', {
        ticket_id: activeTicketId,
        sender_role: 'admin',
        body,
      });
      if (resp.state) hydrateFromState(resp.state);
      refreshAdminChatThread();
      toast('Reply sent to student');
    }
  });

  document.addEventListener('input', (e) => {
    if (e.target.type === 'search') {
      const d = e.target.closest('details');
      const k = d.dataset.k;
      query[k] = e.target.value;
      page[k] = 0;
      d.querySelector('.rows').innerHTML = rows(k);
    }
  });

  document.addEventListener('change', async (e) => {
    if (e.target.id === 'sim-student-select') {
      localStorage.setItem('aclc_admin_sim_student_id', e.target.value);
      await loadState();
      toast(`Simulating ${e.target.value}`);
      return;
    }

    if (e.target.id === 'admin-qr-file' && e.target.files[0]) {
      if (!window.Html5Qrcode) return toast('Scanner library not ready');
      try {
        const fileQr = qrScanner || new window.Html5Qrcode('admin-qr-reader');
        const decoded = await fileQr.scanFile(e.target.files[0], true);
        if ($('status')) $('status').textContent = `Scanned: ${decoded}`;
        await processGateScan(decoded);
      } catch {
        if ($('status')) $('status').textContent = 'Could not detect a QR code in that photo.';
      }
      e.target.value = '';
      return;
    }

    if (e.target.id === 'xl-multi-file' && e.target.files[0]) {
      try {
        const wb = XLSX.read(await e.target.files[0].arrayBuffer());
        const imported = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]]);
        const checked = validateExcelRows(excelTab, imported);
        excelPreviewState = { valid: checked.valid, failed: checked.failed, savedMsg: '' };
        $('body').innerHTML = renderExcelImportSheet();
      } catch {
        toast('Could not read that Excel/CSV file.');
      }
      e.target.value = '';
      return;
    }

    if (e.target.id !== 'xl' || !e.target.files[0]) return;
    const out = $('found');
    const importBtn = $('xl-import-btn');
    try {
      const wb = XLSX.read(await e.target.files[0].arrayBuffer());
      parsedExcelRows = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]]);
      out.textContent = `${parsedExcelRows.length} rows found`;
      if (importBtn) importBtn.hidden = parsedExcelRows.length === 0;
    } catch {
      parsedExcelRows = [];
      out.textContent = 'Could not read this file.';
      if (importBtn) importBtn.hidden = true;
    }
  });

  if ($('midterm-toggle')) {
    $('midterm-toggle').onclick = async () => {
      const nextVal = !(portalState && portalState.isMidterm);
      const resp = await apiPost('/api/admin/midterm/toggle', { is_midterm: nextVal });
      if (resp.state) hydrateFromState(resp.state);
      toast(nextVal ? 'Midterm mode ON — notifications visible' : 'Midterm mode OFF');
    };
  }

  $('fill').onclick = async () => {
    const resp = await apiPost('/api/admin/simulation/load', {});
    if (resp.state) hydrateFromState(resp.state);
    toast('Sample data loaded for Admin & Dashboard');
  };

  $('blank').onclick = async () => {
    const resp = await apiPost('/api/admin/simulation/blank', {});
    if (resp.state) hydrateFromState(resp.state);
    toast('Blank slate active for Admin & Dashboard');
  };

  $('x').onclick = $('shade').onclick = closeSheet;

  const dashLink = $('admin-dashboard-link');
  if (dashLink) {
    dashLink.addEventListener('click', (e) => {
      const simId = getSelectedSimId() || ((portalState && portalState.student && portalState.student.student_id_no) || '');
      try { sessionStorage.removeItem('aclc_guest_draft'); } catch (_) {}
      if (simId) {
        localStorage.setItem('aclc_active_student_id', simId);
        localStorage.setItem('aclc_has_logged_in', '1');
        e.preventDefault();
        window.location.href = `/dashboard?student_id_no=${encodeURIComponent(simId)}`;
      }
    });
  }

  const now = new Date();
  const h = now.getHours();
  $('hi').textContent = `${h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'}, Admin`;
  $('day').textContent = `Ormoc City · ${now.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}`;

  loadState();
  setInterval(() => {
    if (document.hidden) return;
    const tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (!document.body.classList.contains('open') || activeTool === 'helpdesk' || activeTool === 'scan') {
      loadState();
    }
  }, 2500);
})();

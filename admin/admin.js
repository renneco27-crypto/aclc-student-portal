(() => {
  const $ = (id) => document.getElementById(id);
  const names = {
    course: 'Course requests',
    exam: 'Exam submissions',
    req: 'Requirements',
  };

  let portalState = null;
  let approvalData = { course: [], exam: [], req: [] };
  let stream = null;
  let timer = null;
  let parsedExcelRows = [];
  const page = {};
  const query = {};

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
    }, 2200);
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: 'no-store' });
    return r.json();
  }

  async function apiPost(url, payload) {
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload || {}),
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
      detail: `${e.subject} · Score ${e.score}/${e.total}`,
      date: e.submitted_at || Date.now(),
    }));

    const reqs = (portalState.requirements || [])
      .filter((r) => r.status === 'submitted' || r.status === 'pending')
      .map((r) => ({
        id: r.id,
        who: (portalState.student && portalState.student.full_name) || 'Student',
        detail: r.name,
        date: r.updated_at || Date.now(),
      }));

    approvalData = { course: courses, exam: exams, req: reqs };
    renderSimStudentSelect();
    render();
  }

  function renderSimStudentSelect() {
    const sel = $('sim-student-select');
    if (!sel) return;
    const regNames = ((portalState && portalState.students) || [])
      .map((s) => s.full_name)
      .filter(Boolean);
    const defaults = ['Lawrence Cortes', 'Maria Santos', 'Carlo Reyes'];
    const namesList = [...new Set([...regNames, ...defaults])];
    const current = localStorage.getItem('aclc_proto_sim_student') || namesList[0] || '';
    sel.innerHTML = namesList
      .map((n) => `<option value="${esc(n)}">${esc(n)}</option>`)
      .join('');
    if (namesList.includes(current)) sel.value = current;
  }

  async function loadState() {
    try {
      const st = await apiGet('/api/state');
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
    const found = list.filter((r) => `${r.who} ${r.detail}`.toLowerCase().includes(q));
    const last = Math.max(0, Math.ceil(found.length / 5) - 1);
    const p = Math.min(page[k] || 0, last);
    page[k] = p;

    const body =
      found
        .slice(p * 5, p * 5 + 5)
        .map(
          (r) => `
          <div class="item">
            <b>${esc(r.who)}</b>
            <p>${esc(r.detail)} · ${esc(formatShortDate(r.date))}</p>
            <div class="actions">
              <button class="btn" data-act="approved" data-id="${r.id}">Approve</button>
              <button class="btn alt" data-act="rejected" data-id="${r.id}">Reject</button>
            </div>
          </div>`
        )
        .join('') || '<p class="note item">Nothing to review.</p>';

    const pager = last
      ? `<div class="pager">
          <button data-step="-1" aria-label="Previous page" ${p ? '' : 'disabled'}>‹</button>
          <span class="note">${p + 1} of ${last + 1}</span>
          <button data-step="1" aria-label="Next page" ${p < last ? '' : 'disabled'}>›</button>
        </div>`
      : '';
    return body + pager;
  }

  function render() {
    const openKeys = [...document.querySelectorAll('details[open]')].map((d) => d.dataset.k);
    $('lists').innerHTML = Object.keys(names)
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
      .querySelectorAll('main>h2:not(:first-of-type),main>.card,main>.toggle-card,main>.btn,#lists>details')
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
    if (stream) {
      stream.getTracks().forEach((t) => t.stop());
      stream = null;
    }
  }

  function closeSheet() {
    stopCamera();
    document.body.classList.remove('open');
  }

  function renderStudentSheet() {
    const st = (portalState && portalState.student) || {};
    const students = (portalState && portalState.students) || (st.student_id_no ? [st] : []);
    return `
      <div class="divider-label">Add or Update Student ID</div>
      <input id="stu-id" placeholder="Student ID (e.g. 2026-00456)" value="${esc(st.student_id_no || '')}" />
      <input id="stu-name" placeholder="Full Name" value="${esc(st.full_name || '')}" />
      <input id="stu-email" type="email" placeholder="Email (required, e.g. juan@aclc.edu.ph)" value="${esc(st.email || '')}" required />
      <div class="row-inline">
        <select id="stu-course">
          <option value="BS Information Technology">BSIT</option>
          <option value="BS Computer Science">BSCS</option>
          <option value="BS Hospitality Management">BSHM</option>
          <option value="BS Tourism Management">BSTM</option>
          <option value="BS Criminology">BSCrim</option>
        </select>
        <select id="stu-year">
          <option value="1st Year">1st Year</option>
          <option value="2nd Year">2nd Year</option>
          <option value="3rd Year">3rd Year</option>
          <option value="4th Year">4th Year</option>
        </select>
      </div>
      <input id="stu-addr" placeholder="City / Address" value="${esc(st.address || 'Ormoc City')}" />
      <div class="actions">
        <button class="btn" id="stu-add-new">Add Student ID</button>
        <button class="btn alt" id="stu-update-cur">Update Active</button>
      </div>
      <div class="divider-label">Registered Students (${students.length})</div>
      <div id="stu-list">
        ${students
          .map(
            (s) => `
          <div class="student-row">
            <div class="meta">
              <b>${esc(s.full_name)}</b>
              <span>${esc(s.student_id_no)} · ${esc(s.email || '')} · ${esc(s.course_short || s.course)} (${esc(s.year_level)})</span>
            </div>
          </div>`
          )
          .join('') || '<p class="note">No students registered yet.</p>'}
      </div>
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

  function openTool(key) {
    parsedExcelRows = [];
    const st = (portalState && portalState.student) || {};
    const defs = {
      scan: [
        'Scan and enroll',
        `<video id="cam" autoplay muted playsinline></video>
         <p class="note" id="status" style="margin-bottom:12px;">Point the camera at a student QR, or enter ID below.</p>
         <input id="gate-manual" placeholder="ACLC-GATE:2026-00123 or Student ID" value="ACLC-GATE:${esc(st.student_id_no || '')}" />
         <button class="btn" id="gate-submit">Verify &amp; Enroll</button>`,
      ],
      pay: [
        'Cash payment QR',
        `<input id="pay-id" placeholder="Student ID" value="${esc(st.student_id_no || '')}" />
         <input id="pay-amt" type="number" placeholder="Amount" value="50" />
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
         <input type="file" id="xl" data-xl-kind="cls" accept=".xlsx,.xls,.csv" aria-label="Excel file" />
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
         <input type="file" id="xl" data-xl-kind="module" accept=".xlsx,.xls,.csv" aria-label="Excel file" />
         <p class="note" id="found"></p>
         <button class="btn alt" id="xl-import-btn" data-xl-kind="module" hidden>Import rows</button>`,
      ],
      banner: ['Dashboard banner', renderBannerSheet()],
      contacts: ['Campus contacts & FAQ', renderContactsSheet()],
      grades: [
        'Grades Excel import',
        `<p class="note" style="margin-bottom:10px;">Import Excel: Name, Section, Subject, Component, Item, Score, Max</p>
         <input type="file" id="xl-grades" accept=".xlsx,.xls,.csv" aria-label="Import Grades Excel" />
         <p class="note" id="xl-grades-msg" style="margin-bottom:10px;"></p>
         <button class="btn alt" id="xl-grades-reset">Reset to sample grades</button>`,
      ],
    };

    const [heading, html] = defs[key];
    $('title').textContent = heading;
    $('body').innerHTML = html;
    document.body.classList.add('open');

    if (key === 'student') {
      if ($('stu-course') && st.course) $('stu-course').value = st.course;
      if ($('stu-year') && st.year_level) $('stu-year').value = st.year_level;
    }
    if (key === 'scan') startCameraScan();
  }

  async function startCameraScan() {
    try {
      const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      if (!document.body.classList.contains('open') || !$('cam')) {
        s.getTracks().forEach((t) => t.stop());
        return;
      }
      stream = s;
      $('cam').srcObject = s;
      if (!('BarcodeDetector' in window)) {
        $('status').textContent = 'Camera on. Use manual Verify below if QR scanning is unsupported.';
        return;
      }
      const detector = new BarcodeDetector({ formats: ['qr_code'] });
      while (stream === s) {
        const codes = await detector.detect($('cam')).catch(() => []);
        if (codes.length && stream === s) {
          const val = codes[0].rawValue;
          const resp = await apiPost('/api/admin/gate/scan', { qr_value: val });
          if (resp.state) hydrateFromState(resp.state);
          closeSheet();
          toast(resp.ok ? `Enrolled ${resp.student.full_name}` : resp.error || 'Not found');
          break;
        }
        await new Promise((r) => setTimeout(r, 300));
      }
    } catch {
      if ($('status')) {
        $('status').textContent = 'Camera unavailable. Enter Student ID or QR value below.';
      }
    }
  }

  document.addEventListener('click', async (e) => {
    const t = e.target;
    const openBtn = t.closest('[data-open]');
    if (openBtn) {
      openTool(openBtn.dataset.open);
      return;
    }

    // Approve / Reject items in Needs approval
    if (t.dataset.act) {
      const k = t.closest('details').dataset.k;
      const id = Number(t.dataset.id);
      const act = t.dataset.act;
      if (k === 'course') {
        const resp = await apiPost('/api/admin/course-requests/decide', { id, decision: act });
        if (resp.state) hydrateFromState(resp.state);
      } else if (k === 'req') {
        const resp = await apiPost('/api/admin/requirements/decide', {
          id,
          status: act === 'approved' ? 'approved' : 'declined',
        });
        if (resp.state) hydrateFromState(resp.state);
      } else if (k === 'exam') {
        const resp = await apiPost('/api/admin/exams/decide', { id, decision: act });
        if (resp.state) hydrateFromState(resp.state);
      }
      toast(act === 'approved' ? 'Approved' : 'Rejected');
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
      const resp = await apiPost('/api/admin/gate/scan', { qr_value: val });
      if (resp.state) hydrateFromState(resp.state);
      closeSheet();
      toast(resp.ok ? `Enrolled ${resp.student.full_name}` : resp.error || 'Student not found');
      return;
    }

    // Cash payment QR
    if (t.id === 'gen') {
      const amt = Number($('pay-amt').value || 50);
      if (!amt) return toast('Enter amount');
      const resp = await apiPost('/api/admin/cash-qr/generate', { amount: amt });
      if (resp.state) hydrateFromState(resp.state);
      if (resp.ok && resp.token) {
        $('qr').innerHTML = '';
        if (window.QRCode) {
          new QRCode($('qr'), { text: resp.token, width: 210, height: 210 });
        }
        if ($('qr-token')) $('qr-token').textContent = resp.token;
        toast('Cash QR generated');
      }
      return;
    }

    // Add new Student ID or Update Active Student
    if (t.id === 'stu-add-new' || t.id === 'stu-update-cur') {
      const payload = {
        student_id_no: ($('stu-id').value || '').trim(),
        full_name: ($('stu-name').value || '').trim(),
        email: ($('stu-email').value || '').trim(),
        course: $('stu-course').value,
        year_level: $('stu-year').value,
        address: ($('stu-addr').value || 'Ormoc City').trim(),
      };
      if (!payload.student_id_no || !payload.full_name || !payload.email || !payload.email.includes('@')) {
        return toast('Enter Student ID, Name, and valid Email');
      }
      const endpoint = t.id === 'stu-add-new' ? '/api/admin/student/add' : '/api/admin/student/issue';
      const resp = await apiPost(endpoint, payload);
      if (!resp.ok) return toast(resp.error || 'Could not save student');
      if (resp.state) hydrateFromState(resp.state);
      $('body').innerHTML = renderStudentSheet();
      toast(t.id === 'stu-add-new' ? `Added ${payload.student_id_no}` : 'Student updated');
      return;
    }

    // Save Campus Contacts (shown in Login Hamburger FAQ Sidepanel)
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

    // Excel/CSV bulk import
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

    // Add banner (Supabase / SQLite)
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

    // Reset imported Grades Excel rows
    if (t.id === 'xl-grades-reset') {
      localStorage.removeItem('aclc_proto_grade_rows');
      if ($('xl-grades-msg')) $('xl-grades-msg').textContent = 'Reset to sample grades.';
      toast('Grades reset to sample data');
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
      localStorage.setItem('aclc_proto_sim_student', e.target.value);
      toast(`Simulating ${e.target.value}`);
      return;
    }

    if (e.target.id === 'xl-grades' && e.target.files[0]) {
      const msgEl = $('xl-grades-msg');
      try {
        const wb = XLSX.read(await e.target.files[0].arrayBuffer());
        const imported = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]]);
        if (!Array.isArray(imported) || !imported.length) {
          if (msgEl) msgEl.textContent = 'Could not read that file.';
          return;
        }
        localStorage.setItem('aclc_proto_grade_rows', JSON.stringify(imported));
        if (msgEl) msgEl.textContent = `Imported ${imported.length} rows.`;
        toast(`Imported ${imported.length} grade rows`);
      } catch {
        if (msgEl) msgEl.textContent = 'Could not read that file.';
      }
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

  // Simulation controls — hooked to BOTH Admin AND Student Dashboard!
  if ($('midterm-toggle')) {
    $('midterm-toggle').onclick = async () => {
      const nextVal = !(portalState && portalState.isMidterm);
      const resp = await apiPost('/api/admin/midterm/toggle', { is_midterm: nextVal });
      if (resp.state) hydrateFromState(resp.state);
      toast(nextVal ? 'Midterm mode ON — notifications visible' : 'Midterm mode OFF');
    };
  }

  $('fill').onclick = async () => {
    localStorage.removeItem('aclc_proto_grade_rows');
    const resp = await apiPost('/api/admin/simulation/load', {});
    if (resp.state) hydrateFromState(resp.state);
    toast('Sample data loaded for Admin & Dashboard');
  };

  $('blank').onclick = async () => {
    localStorage.removeItem('aclc_proto_grade_rows');
    const resp = await apiPost('/api/admin/simulation/blank', {});
    if (resp.state) hydrateFromState(resp.state);
    toast('Blank slate active for Admin & Dashboard');
  };

  $('x').onclick = $('shade').onclick = closeSheet;

  const now = new Date();
  const h = now.getHours();
  $('hi').textContent = `${h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'}, Admin`;
  $('day').textContent = `Ormoc City · ${now.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}`;

  loadState();
})();

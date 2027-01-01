    (function () {
      const ORIGINAL_AVATAR_SRC = "%%IMG_AVATAR%%";
      const PESO = "\u20B1";

      /* Editable Progress Bar Subjects */
      const INITIAL_PROGRESS_BARS = [
        { id: 's1', subject: 'Data Structures', score: 92, tone: 'blue' },
        { id: 's2', subject: 'Programming', score: 88, tone: 'yellow' },
        { id: 's3', subject: 'Discrete Math', score: 90, tone: 'coral' }
      ];

      const PROGRESS_SUBJECT_QUEUE = [
        { id: 'q1', subject: 'Web Systems', score: 94, tone: 'blue' },
        { id: 'q2', subject: 'Database Mgmt', score: 89, tone: 'yellow' },
        { id: 'q3', subject: 'Networking 1', score: 91, tone: 'coral' },
        { id: 'q4', subject: 'OOP in Java', score: 87, tone: 'blue' },
        { id: 'q5', subject: 'HCI Design', score: 95, tone: 'yellow' },
        { id: 'q6', subject: 'OS Concepts', score: 90, tone: 'coral' },
        { id: 'q7', subject: 'Info Assurance', score: 93, tone: 'blue' },
        { id: 'q8', subject: 'System Analysis', score: 88, tone: 'yellow' },
        { id: 'q9', subject: 'Capstone Prep', score: 96, tone: 'coral' }
      ];

      /* Exact 13-Subject Academics Schedule */
      const CLASS_SCHEDULE = [
        { group: 'MON/THU', days: [1, 4], subject: 'Data Communications and Networking 1 LEC', time: '8:00-9:00', startMin: 480, endMin: 540, room: 'B404' },
        { group: 'MON/THU', days: [1, 4], subject: 'Data Communications and Networking 1 LAB', time: '9:00-10:30', startMin: 540, endMin: 630, room: 'SLAB 2' },
        { group: 'MON/THU', days: [1, 4], subject: 'Human Computer Interaction LAB', time: '10:30-12:00', startMin: 630, endMin: 720, room: 'SLAB 2' },
        { group: 'MON/THU', days: [1, 4], subject: 'Data Analysis', time: '1:00-2:30', startMin: 780, endMin: 870, room: 'C106' },
        { group: 'MON/THU', days: [1, 4], subject: 'Calculus-Based Physics 1', time: '2:30-4:00', startMin: 870, endMin: 960, room: 'C106' },
        { group: 'MON/THU', days: [1, 4], subject: 'Database Management System 1 LAB', time: '4:00-5:30', startMin: 960, endMin: 1050, room: 'SLAB 1' },
        { group: 'MON/THU', days: [1, 4], subject: 'Database Management System 1 LEC', time: '5:30-6:30', startMin: 1050, endMin: 1110, room: 'C106' },

        { group: 'WED', days: [3], subject: 'Human Computer Interaction LEC', time: '8:30-10:30', startMin: 510, endMin: 630, room: 'C106' },
        { group: 'WED', days: [3], subject: 'Homeroom', time: '5:30-6:30', startMin: 1050, endMin: 1110, room: 'C106' },

        { group: 'WED/SAT', days: [3, 6], subject: 'Data Structures and Algorithms LAB', time: '10:30-12:00', startMin: 630, endMin: 720, room: 'SLAB 2' },
        { group: 'WED/SAT', days: [3, 6], subject: 'Data Structures and Algorithms LEC', time: '1:30-2:30', startMin: 810, endMin: 870, room: 'C106' },
        { group: 'WED/SAT', days: [3, 6], subject: 'Science, Technology and Society', time: '4:00-5:30', startMin: 960, endMin: 1050, room: 'C106' },

        { group: 'SAT', days: [6], subject: 'Individual/Dual Sports', time: '2:30-3:30', startMin: 870, endMin: 930, room: 'C106' }
      ];

      const DAY_NAMES = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

      /* Reactive Portal State */
      const state = {
        isAdminSession: false,
        student: {
          first: 'Juan',
          full: 'Juan Dela Cruz',
          email: 'juan.delacruz@aclc.edu.ph',
          phone: '+63 912 345 6789',
          address: 'Ormoc City',
          guardian: 'Maria Dela Cruz',
          avatar: ORIGINAL_AVATAR_SRC
        },
        attendancePct: 93,
        activeBars: INITIAL_PROGRESS_BARS.slice(),
        subjectQueue: PROGRESS_SUBJECT_QUEUE.slice(),
        nextPhaseIsAdd: true,
        isUserDraggingBars: false,
        /* Starts at 0 of 5, ALL Missing! */
        requirements: [
          { id: 'form138', name: 'Form 138', submitted: false, note: 'Registrar original & photocopy needed' },
          { id: 'goodmoral', name: 'Good Moral', submitted: false, note: 'Signed certificate from previous school' },
          { id: 'birthcert', name: 'Birth Certificate', submitted: false, note: 'PSA copy required for enrollment' },
          { id: 'photo2x2', name: '2x2 Photo', submitted: false, note: 'White background ID photo (2 pcs)' },
          { id: 'medcert', name: 'Medical Certificate', submitted: false, note: 'Campus Clinic clearance needed' }
        ],
        duesMonths: [
          { key: 'Oct', full: 'OCTOBER 2026', amount: 50, status: 'paid', ref: '#014729', date: 'Oct 10, 2026' },
          { key: 'Nov', full: 'NOVEMBER 2026', amount: 50, status: 'paid', ref: '#019482', date: 'Nov 12, 2026' },
          { key: 'Dec', full: 'DECEMBER 2026', amount: 50, status: 'paid', ref: '#023812', date: 'Dec 15, 2026' },
          { key: 'Jan', full: 'JANUARY 2027', amount: 50, status: 'due', ref: null, date: null },
          { key: 'Feb', full: 'FEBRUARY 2027', amount: 50, status: 'upcoming', ref: null, date: null }
        ],
        extraDuesItems: [],
        /* Zero receipts at start — appears only after demo GCash payment! */
        receipts: [],
        quizzes: [
          { id: 'qz4', subject: 'Computer Programming', title: 'Quiz 4 · Arrays & Pointers', due: 'Jan 8', done: false },
          { id: 'qz5', subject: 'Data Structures', title: 'Quiz 3 · Binary Trees', due: 'Jan 11', done: false }
        ],
        daySchedules: {
          'Mon, Dec 28': ['8:00-9:00 · Data Comm & Networking 1 LEC (B404)', '9:00-10:30 · Data Comm & Networking 1 LAB (SLAB 2)', '10:30-12:00 · HCI LAB (SLAB 2)', '1:00-2:30 · Data Analysis (C106)'],
          'Tue, Dec 29': ['Self-paced module review & lab prep'],
          'Wed, Dec 30': ['8:30-10:30 · HCI LEC (C106)', '10:30-12:00 · Data Structures LAB (SLAB 2)', '1:30-2:30 · Data Structures LEC (C106)', '4:00-5:30 · STS (C106)', '5:30-6:30 · Homeroom (C106)'],
          'Thu, Dec 31': ['8:00-9:00 · Data Comm & Networking 1 LEC (B404)', '2:30-4:00 · Calculus-Based Physics 1 (C106)', '4:00-6:30 · DBMS 1 LAB/LEC'],
          'Fri, Jan 1': ["New Year's Day · No Classes"],
          'Sat, Jan 2': ['10:30-12:00 · Data Structures LAB (SLAB 2)', '1:30-2:30 · Data Structures LEC (C106)', '2:30-3:30 · Individual/Dual Sports (C106)', '4:00-5:30 · STS (C106)'],
          'Sun, Jan 3': ['Rest Day · Midterm Module Review']
        },
        notifications: [
          { time: '2h', title: 'Midterm permit cleared', detail: 'Exams start January 18.', unread: true },
          { time: '1d', title: `January dues, ${PESO}50.00`, detail: 'GCash or cash to your officer.', unread: true },
          { time: '2d', title: 'Requirements needed', detail: '', unread: false }
        ],
        prefs: {
          examAlerts: true,
          duesReminders: true,
          gradePosts: true,
          quietHours: false,
          accentMode: 'ACLC Blue',
          textSize: 'Standard',
          compactCards: false,
          twoFactorLogin: true,
          hideGradesPreview: false,
          shareWithGuardian: true
        }
      };

      const params = new URLSearchParams(window.location.search);
      const toolbarBtns = document.querySelectorAll('.preview-toolbar__btn');
      const screens = document.querySelectorAll('.phone-screen');

      const SCREEN_TO_TAB = {
        'screen-home': 0,
        'screen-student-id': 1,
        'screen-profile': 2
      };
      const sharedBottomNav = document.getElementById('app-bottom-nav');
      const shortcutMorphLayer = document.getElementById('shortcut-morph-layer');
      let lastShortcutOrigin = null;

      /* ==========================================================
         POP-UP, OK CONFIRMATION, SUB-PANEL & BELL DROPDOWN
         ========================================================== */
      const vpopupBackdrop = document.getElementById('vpopup-backdrop');
      const vpopupCard = document.getElementById('vpopup-card');
      const vpopupTitle = document.getElementById('vpopup-title');
      const vpopupChip = document.getElementById('vpopup-chip');
      const vpopupBody = document.getElementById('vpopup-body');
      const subpanelOverlay = document.getElementById('subpanel-overlay');
      const subpanelTitle = document.getElementById('subpanel-title');
      const subpanelTag = document.getElementById('subpanel-tag');
      const subpanelContent = document.getElementById('subpanel-content');

      function openPopup(title, chipText, htmlContent, onMount, opts) {
        const isSheet = opts && opts.sheet;
        const isSheetClean = opts && opts.sheetClean;
        const isSheetNotif = opts && opts.sheetNotif;
        const isSheetCal = opts && opts.sheetCal;
        const isAlert = opts && opts.alert;
        const useSigninWidth = !!(isSheetNotif || isSheetCal);
        vpopupBackdrop.classList.toggle('is-sheet-flush', useSigninWidth);
        vpopupCard.classList.toggle('is-sheet', !!(isSheet || isSheetClean));
        vpopupCard.classList.toggle('is-sheet-300', !!(isSheet || isSheetClean));
        vpopupCard.classList.toggle('is-sheet-clean', !!isSheetClean);
        vpopupCard.classList.toggle('is-sheet-notif', useSigninWidth);
        vpopupCard.classList.toggle('is-alert', !!isAlert);
        vpopupCard.classList.remove('is-closing');
        vpopupCard.style.inlineSize = '';
        vpopupCard.style.maxInlineSize = '';
        vpopupCard.style.blockSize = '';
        vpopupCard.style.minBlockSize = '';
        vpopupCard.style.maxBlockSize = '';
        if (useSigninWidth) {
          const signinCard = document.querySelector('#screen-signin .signin-card');
          if (signinCard) {
            const rect = signinCard.getBoundingClientRect();
            if (rect.width > 0 && rect.height > 0) {
              const targetH = isSheetCal
                ? Math.min(Math.round(window.innerHeight * 0.62), Math.round(rect.height + 115))
                : rect.height;
              vpopupCard.style.inlineSize = `${rect.width}px`;
              vpopupCard.style.maxInlineSize = `${rect.width}px`;
              vpopupCard.style.blockSize = `${targetH}px`;
              vpopupCard.style.minBlockSize = `${targetH}px`;
              vpopupCard.style.maxBlockSize = `${targetH}px`;
            }
          }
        }
        vpopupTitle.textContent = title;
        if (vpopupChip) vpopupChip.textContent = chipText || '';
        vpopupBody.innerHTML = htmlContent;
        vpopupBackdrop.classList.add('is-open');
        if (typeof onMount === 'function') onMount(vpopupBody);
      }

      function openOkConfirm(title, message, badgeText) {
        openPopup(title, badgeText || '', `
          <h3 class="alert-popup-title">${title}</h3>
          <p class="alert-popup-msg">${message}</p>
          <button type="button" class="alert-popup-btn" id="ok-confirm-dismiss">OK</button>
        `, (root) => {
          root.querySelector('#ok-confirm-dismiss').addEventListener('click', closePopup);
        }, { alert: true });
      }

      function closePopup() {
        const clearInlineSheetSize = () => {
          vpopupBackdrop.classList.remove('is-open', 'is-sheet-flush');
          vpopupCard.classList.remove('is-closing', 'is-sheet', 'is-sheet-300', 'is-sheet-clean', 'is-sheet-notif', 'is-alert');
          vpopupCard.style.inlineSize = '';
          vpopupCard.style.maxInlineSize = '';
          vpopupCard.style.blockSize = '';
          vpopupCard.style.minBlockSize = '';
          vpopupCard.style.maxBlockSize = '';
          if (typeof activeBellBtn !== 'undefined' && activeBellBtn) {
            activeBellBtn.setAttribute('aria-expanded', 'false');
            activeBellBtn = null;
          }
        };
        if (vpopupCard.classList.contains('is-sheet') && vpopupBackdrop.classList.contains('is-open')) {
          vpopupCard.classList.add('is-closing');
          setTimeout(clearInlineSheetSize, 260);
        } else {
          clearInlineSheetSize();
        }
      }
      document.getElementById('vpopup-close-btn').addEventListener('click', closePopup);
      vpopupBackdrop.addEventListener('click', (e) => { if (e.target === vpopupBackdrop) closePopup(); });

      function openSubpanel(title, tag, htmlContent, onMount) {
        subpanelTitle.textContent = title;
        subpanelTag.textContent = tag || 'ACLC';
        subpanelContent.innerHTML = htmlContent;
        subpanelOverlay.classList.add('is-open');
        if (typeof onMount === 'function') onMount(subpanelContent);
      }

      function closeSubpanel() { subpanelOverlay.classList.remove('is-open'); }
      document.getElementById('subpanel-close-btn').addEventListener('click', closeSubpanel);
      subpanelOverlay.addEventListener('click', (e) => { if (e.target === subpanelOverlay) closeSubpanel(); });

      /* Bell Notification Pop-up (Dashboard) + Exact-Size Sheet (Login page) */
      const notifDropdown = document.getElementById('notif-dropdown');
      const notifBackdrop = document.getElementById('notif-dropdown-backdrop');
      const notifList = document.getElementById('notif-dropdown-list');
      const notifCountEl = document.getElementById('notif-dropdown-count');
      const notifClearWord = document.getElementById('notif-clear-word');
      const notifPointer = document.getElementById('notif-dropdown-pointer');
      let activeBellBtn = null;

      function closeNotifDropdown() {
        if (notifDropdown) {
          notifDropdown.classList.remove('is-open');
          notifDropdown.setAttribute('aria-hidden', 'true');
        }
        if (notifBackdrop) notifBackdrop.classList.remove('is-open');
        if (activeBellBtn) {
          activeBellBtn.setAttribute('aria-expanded', 'false');
          activeBellBtn = null;
        }
      }

      function getVisibleNotifications() {
        const onLoginScreen = document.getElementById('screen-signin')?.classList.contains('is-current');
        const isMidterm = !!state.isMidterm;

        // On Login screen: only show announcements happening today or tomorrow
        if (onLoginScreen) {
          const today = new Date();
          const tomorrow = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1);
          const todayItems = (typeof getLoginCalendarAnnouncements === 'function' ? getLoginCalendarAnnouncements(today) : [])
            .map((it, idx) => ({ id: `login-today-${idx}`, time: 'Today', title: it.subject, detail: it.detail || it.time || '', unread: true }));
          const tmrwItems = (typeof getLoginCalendarAnnouncements === 'function' ? getLoginCalendarAnnouncements(tomorrow) : [])
            .map((it, idx) => ({ id: `login-tmrw-${idx}`, time: 'Tomorrow', title: it.subject, detail: it.detail || it.time || '', unread: true }));
          return todayItems.concat(tmrwItems);
        }

        const midtermNotice = {
          id: 'midterm-public',
          time: 'Midterm',
          title: 'Midterm Examinations',
          detail: 'Exams start January 18. Review your modules and bring your exam permit.',
          unread: true,
        };
        const list = (state.notifications || []).slice();
        if (isMidterm && !list.some((n) => /midterm/i.test(n.title || ''))) {
          list.unshift(midtermNotice);
        }
        return list;
      }

      function populateNotifTarget(countEl, listEl, clearEl, animateStagger) {
        if (!listEl || !countEl) return;
        const visible = getVisibleNotifications();
        const unread = visible.filter((n) => n.unread);
        const read = visible.filter((n) => !n.unread);
        const ordered = unread.concat(read);

        const onLoginScreen = document.getElementById('screen-signin')?.classList.contains('is-current');
        const hasLoggedInBefore = localStorage.getItem('aclc_has_logged_in') === '1';

        countEl.textContent = unread.length > 0 ? `${unread.length} new` : 'All caught up';
        if (clearEl) clearEl.hidden = (onLoginScreen && !hasLoggedInBefore) || visible.length === 0;

        listEl.innerHTML = '';
        if (ordered.length === 0) {
          const emptyMsg = (onLoginScreen && !hasLoggedInBefore)
            ? 'Sign in to view your personal notifications.'
            : 'You have no notifications right now.';
          listEl.innerHTML = `<div class="inline-cal-empty" style="padding:1rem 0 0.25rem;">${emptyMsg}</div>`;
          return;
        }
        let firstReadSeen = false;
        ordered.forEach((n, idx) => {
          const isRead = !n.unread;
          const addDivider = isRead && !firstReadSeen && unread.length > 0;
          if (isRead) firstReadSeen = true;

          const row = document.createElement('button');
          row.type = 'button';
          row.className = `notif-row${animateStagger ? '' : ' is-shown'}${isRead ? ' is-read' : ''}${addDivider ? ' notif-row--divider' : ''}`;
          row.innerHTML = `
            <span class="notif-row__time">${n.time}</span>
            <span class="notif-row__text">
              <span class="notif-row__title">${n.title}</span>
              ${!isRead && n.detail ? `<span class="notif-row__sub">${n.detail}</span>` : ''}
            </span>
          `;
          row.addEventListener('click', () => {
            if (n.unread) {
              n.unread = false;
              renderNotifRows(false);
            }
          });
          listEl.appendChild(row);
          if (animateStagger) {
            setTimeout(() => row.classList.add('is-shown'), 50 + idx * 50);
          }
        });
      }

      function renderNotifRows(animateStagger) {
        const visible = getVisibleNotifications();
        const unread = visible.filter((n) => n.unread);

        // Update red dot visibility on all bell buttons (respects login privacy + midterm mode)
        document.querySelectorAll('.bell-dot, .notif-dot').forEach((d) => {
          d.style.display = unread.length > 0 ? '' : 'none';
        });

        // Update Dashboard bell dropdown pop-up
        populateNotifTarget(notifCountEl, notifList, notifClearWord, !!animateStagger);

        // Update Login notification sheet if currently mounted
        const sheetCountEl = vpopupBody.querySelector('#notif-sheet-count');
        const sheetListEl = vpopupBody.querySelector('#notif-sheet-list');
        const sheetClearEl = vpopupBody.querySelector('#notif-sheet-clear');
        if (sheetListEl && sheetCountEl) {
          populateNotifTarget(sheetCountEl, sheetListEl, sheetClearEl, false);
        }
      }

      if (notifClearWord) {
        notifClearWord.addEventListener('click', async (e) => {
          e.stopPropagation();
          state.notifications = [];
          renderNotifRows(false);
          if (typeof apiPost === 'function') await apiPost('/api/notifications/clear', {});
        });
      }

      function openNotifDropdown(bellEl) {
        const isLoginBell = !!(bellEl && bellEl.closest('#screen-signin'));
        if (isLoginBell) {
          closeNotifDropdown();
          activeBellBtn = bellEl;
          bellEl.setAttribute('aria-expanded', 'true');
          openPopup('', '', `
            <div class="sheet-handle" aria-hidden="true"></div>
            <div class="notif-dropdown__header-row">
              <div class="notif-dropdown__count" id="notif-sheet-count">All caught up</div>
              <button type="button" class="notif-clear-word" id="notif-sheet-clear">Clear</button>
            </div>
            <div class="notif-dropdown__list" id="notif-sheet-list"></div>
          `, (root) => {
            renderNotifRows(false);
            const clearBtn = root.querySelector('#notif-sheet-clear');
            if (clearBtn) {
              clearBtn.addEventListener('click', async (e) => {
                e.stopPropagation();
                state.notifications = [];
                renderNotifRows(false);
                if (typeof apiPost === 'function') await apiPost('/api/notifications/clear', {});
              });
            }
          }, { sheet: true, sheetClean: true, sheetNotif: true });
          return;
        }

        // Dashboard / app screens: open the classic bell-anchored pop-up with pointer
        if (notifDropdown.classList.contains('is-open') && activeBellBtn === bellEl) {
          closeNotifDropdown();
          return;
        }
        activeBellBtn = bellEl;
        if (bellEl) bellEl.setAttribute('aria-expanded', 'true');
        const r = bellEl.getBoundingClientRect();
        const topPx = Math.min(window.innerHeight - 260, r.bottom + 12);
        notifDropdown.style.top = `${topPx}px`;

        const bellCenterX = r.left + r.width / 2;
        const ddWidth = Math.min(window.innerWidth - 32, 398);
        const ddLeft = Math.max(16, (window.innerWidth - ddWidth) / 2);
        const pointerLeft = Math.max(24, Math.min(ddWidth - 28, bellCenterX - ddLeft - 7));
        if (notifPointer) {
          notifPointer.style.left = `${pointerLeft.toFixed(1)}px`;
          notifPointer.style.right = 'auto';
        }
        notifDropdown.style.transformOrigin = `${(pointerLeft + 7).toFixed(1)}px -8px`;

        renderNotifRows(true);
        notifBackdrop.classList.add('is-open');
        requestAnimationFrame(() => {
          notifDropdown.classList.add('is-open');
          notifDropdown.setAttribute('aria-hidden', 'false');
        });
      }

      document.querySelectorAll('.js-bell-btn').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          openNotifDropdown(btn);
        });
      });
      if (notifBackdrop) notifBackdrop.addEventListener('click', closeNotifDropdown);

      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') { closePopup(); closeSubpanel(); closeNotifDropdown(); }
      });

      /* ==========================================================
         3-TAB BOTTOM NAV, SHORTCUT MORPH (C), KEYBOARD HIDE (6)
         ========================================================== */
      function syncNavHighlight(activeIdx) {
        if (!sharedBottomNav) return;
        sharedBottomNav.style.setProperty('--active-idx', String(activeIdx));
        sharedBottomNav.querySelectorAll('.bottom-nav__item').forEach((item, idx) => {
          const active = idx === activeIdx;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-current', active ? 'page' : 'false');
        });
      }

      const ROUTE_TO_SCREEN = {
        '/': 'screen-signin',
        '/login': 'screen-signin',
        '/dashboard': 'screen-home',
        '/grades': 'screen-grades',
        '/student-id': 'screen-student-id',
        '/requirements': 'screen-requirements',
        '/dues': 'screen-dues',
        '/profile': 'screen-profile',
      };
      const SCREEN_TO_ROUTE = {
        'screen-signin': '/',
        'screen-home': '/dashboard',
        'screen-grades': '/grades',
        'screen-student-id': '/student-id',
        'screen-requirements': '/requirements',
        'screen-dues': '/dues',
        'screen-profile': '/profile',
      };

      function showScreen(screenId, withEnterAnim, skipUrlSync) {
        closeNotifDropdown();
        document.body.setAttribute('data-view-mode', 'single');
        screens.forEach((s) => {
          const match = s.id === screenId;
          s.classList.toggle('is-current', match);
          s.classList.remove('is-entering');
          if (match && withEnterAnim) {
            void s.offsetWidth;
            s.classList.add('is-entering');
          }
        });
        if (!skipUrlSync && window.history && SCREEN_TO_ROUTE[screenId]) {
          const targetPath = SCREEN_TO_ROUTE[screenId];
          if (window.location.pathname !== targetPath) {
            window.history.replaceState(null, '', targetPath);
          }
        }
        if (sharedBottomNav) {
          const isMainTab = screenId in SCREEN_TO_TAB;
          sharedBottomNav.classList.toggle('is-hidden', !isMainTab);
          if (isMainTab) syncNavHighlight(SCREEN_TO_TAB[screenId]);
        }
        if (screenId === 'screen-student-id' && typeof window.__aclcLanyardSync === 'function') {
          window.__aclcLanyardSync(true);
        }
      }

      /* Micro-animation C: Shortcut round button expands into page, Back shrinks into button */
      function openFromShortcut(targetScreenId, triggerEl) {
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!triggerEl || !shortcutMorphLayer || reduced) {
          showScreen(targetScreenId, true);
          return;
        }
        const circle = triggerEl.querySelector('.quick-action__circle') || triggerEl;
        const r = circle.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        const maxR = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy));
        lastShortcutOrigin = { cx, cy, startR: Math.max(20, r.width / 2), maxR };

        shortcutMorphLayer.style.transition = 'none';
        shortcutMorphLayer.style.clipPath = `circle(${lastShortcutOrigin.startR}px at ${cx}px ${cy}px)`;
        shortcutMorphLayer.classList.add('is-active');
        void shortcutMorphLayer.offsetWidth;

        shortcutMorphLayer.style.transition = 'clip-path 350ms cubic-bezier(0.4, 0, 0.2, 1), opacity 180ms cubic-bezier(0.4, 0, 0.2, 1)';
        shortcutMorphLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;

        const iconClone = circle.cloneNode(true);
        iconClone.style.position = 'fixed';
        iconClone.style.left = `${r.left}px`;
        iconClone.style.top = `${r.top}px`;
        iconClone.style.width = `${r.width}px`;
        iconClone.style.height = `${r.height}px`;
        iconClone.style.zIndex = '56';
        iconClone.style.pointerEvents = 'none';
        iconClone.style.transition = 'transform 200ms cubic-bezier(0.4,0,0.2,1), opacity 200ms cubic-bezier(0.4,0,0.2,1)';
        document.body.appendChild(iconClone);

        setTimeout(() => {
          showScreen(targetScreenId, true);
          iconClone.style.transform = 'scale(0.01)';
          iconClone.style.opacity = '0';
          shortcutMorphLayer.style.opacity = '0';
          setTimeout(() => {
            iconClone.remove();
            shortcutMorphLayer.classList.remove('is-active');
            shortcutMorphLayer.style.opacity = '';
          }, 210);
        }, 350);
      }

      function returnToDashboardFromSubpage() {
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!lastShortcutOrigin || !shortcutMorphLayer || reduced) {
          showScreen('screen-home', false);
          return;
        }
        const { cx, cy, startR, maxR } = lastShortcutOrigin;
        shortcutMorphLayer.style.transition = 'none';
        shortcutMorphLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;
        shortcutMorphLayer.classList.add('is-active');
        showScreen('screen-home', false);
        void shortcutMorphLayer.offsetWidth;
        shortcutMorphLayer.style.transition = 'clip-path 260ms cubic-bezier(0.4, 0, 0.2, 1), opacity 180ms cubic-bezier(0.4, 0, 0.2, 1)';
        shortcutMorphLayer.style.clipPath = `circle(${startR}px at ${cx}px ${cy}px)`;
        setTimeout(() => {
          shortcutMorphLayer.classList.remove('is-active');
          lastShortcutOrigin = null;
        }, 260);
      }

      const cleanPathname = (window.location.pathname || '/').replace(/\/+$/, '') || '/';
      const initialScreen = params.get('screen') || ROUTE_TO_SCREEN[cleanPathname] || 'screen-signin';
      showScreen(initialScreen, false, true);

      document.querySelectorAll('.bottom-nav__item').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          const idx = Number(btn.getAttribute('data-nav-idx'));
          const target = btn.getAttribute('data-goto');
          syncNavHighlight(idx);
          showScreen(target, false);
        });
      });

      document.querySelectorAll('[data-goto]:not(.bottom-nav__item)').forEach((el) => {
        el.addEventListener('click', () => {
          const target = el.getAttribute('data-goto');
          if (el.classList.contains('quick-action') || el.classList.contains('mini-stat-card')) openFromShortcut(target, el);
          else showScreen(target, true);
        });
      });

      document.querySelectorAll('[data-back-home]').forEach((btn) => {
        btn.addEventListener('click', returnToDashboardFromSubpage);
      });

      /* Item 6: Hide bottom nav while keyboard is open */
      document.addEventListener('focusin', (e) => {
        if (e.target && e.target.matches && e.target.matches('input, textarea, select')) {
          document.body.classList.add('is-keyboard-open');
        }
      });
      document.addEventListener('focusout', () => {
        setTimeout(() => {
          const ae = document.activeElement;
          if (!ae || !ae.matches || !ae.matches('input, textarea, select')) {
            document.body.classList.remove('is-keyboard-open');
          }
        }, 90);
      });
      if (window.visualViewport) {
        let baseVh = window.visualViewport.height;
        window.visualViewport.addEventListener('resize', () => {
          const vh = window.visualViewport.height;
          if (vh > baseVh) baseVh = vh;
          const kbLikely = baseVh - vh > 140;
          document.body.classList.toggle('is-keyboard-open', kbLikely);
        });
      }

      /* Item 1 & Micro-animation M: Sign-In scroll shrinks ACLC logo into topbar following finger */
      const signinScroll = document.querySelector('#screen-signin .screen-scroll');
      const signinNotch = document.getElementById('signin-black-notch');
      const signinTopLogo = document.getElementById('signin-topbar-logo');
      if (signinScroll && signinNotch && signinTopLogo) {
        const updateSigninLogoScroll = () => {
          const p = Math.max(0, Math.min(1, signinScroll.scrollTop / 110));
          signinNotch.style.transform = `translateX(-50%) scale(${(1 - p * 0.34).toFixed(3)}) translateY(${(-p * 18).toFixed(1)}px)`;
          signinNotch.style.opacity = String((1 - p * 1.15).toFixed(3));
          signinTopLogo.style.opacity = String(Math.max(0, Math.min(1, (p - 0.32) / 0.55)).toFixed(3));
          signinTopLogo.style.transform = `translate(-50%, -50%) scale(${(0.68 + p * 0.14).toFixed(3)})`;
        };
        signinScroll.addEventListener('scroll', updateSigninLogoScroll, { passive: true });
        updateSigninLogoScroll();
      }

      /* ==========================================================
         HOME: AUTO PING-PONG 4-SLIDE CAROUSEL + STRETCHING PILL DOT
         ========================================================== */
      const promoTrack = document.getElementById('promo-carousel-track');
      const promoArrowBtn = document.getElementById('promo-arrow-btn');
      const promoDotsWrap = document.getElementById('promo-dots');
      let promoDotBtns = Array.from(document.querySelectorAll('#promo-dots .promo-dot-btn'));
      const promoPill = document.getElementById('promo-dots-pill');
      const DEFAULT_BANNER_SLIDES_HTML = promoTrack ? promoTrack.innerHTML : '';
      let TOTAL_SLIDES = 4;
      let currentSlide = 0;
      let slideDir = 1;

      function positionPromoPill(idx, stretch) {
        if (!promoPill || !promoDotBtns[idx]) return;
        const dot = promoDotBtns[idx];
        const centerPx = dot.offsetLeft + dot.offsetWidth / 2;
        if (stretch) {
          promoPill.style.inlineSize = '1.4rem';
          setTimeout(() => { promoPill.style.inlineSize = '0.95rem'; }, 220);
        }
        promoPill.style.left = `${centerPx.toFixed(1)}px`;
      }

      function updateCarouselUI(idx, animatePill) {
        currentSlide = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        promoDotBtns.forEach((d, i) => d.classList.toggle('is-active', i === currentSlide));
        const isLast = currentSlide === TOTAL_SLIDES - 1;
        promoArrowBtn.classList.toggle('is-on-left', isLast);
        promoArrowBtn.setAttribute('aria-label', isLast ? 'Previous slide' : 'Next slide');
        positionPromoPill(currentSlide, !!animatePill);
      }

      function easeStandard(t) {
        // Matches cubic-bezier(0.4, 0, 0.2, 1)
        return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      }

      let promoAnimRaf = null;
      let isAutoScrolling = false;
      function goToSlide(idx) {
        const target = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        const slideW = promoTrack.clientWidth || 350;
        const startLeft = promoTrack.scrollLeft;
        const endLeft = target * slideW;
        updateCarouselUI(target, true);

        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (reduced || Math.abs(endLeft - startLeft) < 1) {
          promoTrack.scrollLeft = endLeft;
          return;
        }
        if (promoAnimRaf) cancelAnimationFrame(promoAnimRaf);
        isAutoScrolling = true;
        promoTrack.style.scrollSnapType = 'none';
        const duration = 500;
        const t0 = performance.now();
        const step = (now) => {
          const p = Math.min(1, (now - t0) / duration);
          promoTrack.scrollLeft = startLeft + (endLeft - startLeft) * easeStandard(p);
          if (p < 1) {
            promoAnimRaf = requestAnimationFrame(step);
          } else {
            promoTrack.scrollLeft = endLeft;
            promoTrack.style.scrollSnapType = '';
            isAutoScrolling = false;
            promoAnimRaf = null;
          }
        };
        promoAnimRaf = requestAnimationFrame(step);
      }

      let promoScrollTimer = null;
      promoTrack.addEventListener('scroll', () => {
        if (isAutoScrolling) return;
        clearTimeout(promoScrollTimer);
        promoScrollTimer = setTimeout(() => {
          if (promoTrack.clientWidth > 0) {
            updateCarouselUI(Math.round(promoTrack.scrollLeft / promoTrack.clientWidth), false);
          }
        }, 60);
      });

      let bannerAutoTimer = null;
      function scheduleNextBannerTick() {
        clearTimeout(bannerAutoTimer);
        bannerAutoTimer = setTimeout(() => {
          const homeScreen = document.getElementById('screen-home');
          if (homeScreen && homeScreen.classList.contains('is-current') && !bannerUserTouching && TOTAL_SLIDES > 1) {
            if (currentSlide >= TOTAL_SLIDES - 1) slideDir = -1;
            else if (currentSlide <= 0) slideDir = 1;
            goToSlide(currentSlide + slideDir);
          }
          scheduleNextBannerTick();
        }, 4000);
      }

      function bindPromoDotClicks() {
        promoDotBtns.forEach((btn) => {
          btn.addEventListener('click', () => {
            goToSlide(Number(btn.getAttribute('data-slide')));
            scheduleNextBannerTick();
          });
        });
      }

      function bindDefaultSlideClicks() {
        promoTrack.querySelectorAll('.promo-slide').forEach((slide) => {
          slide.addEventListener('click', () => {
            const customTitle = slide.getAttribute('data-custom-title');
            const customSub = slide.getAttribute('data-custom-sub');
            if (slide.hasAttribute('data-custom-banner')) {
              if (customTitle || customSub) {
                openOkConfirm(customTitle || 'Campus Announcement', customSub || '', '');
              }
              return;
            }
            const idx = Number(slide.getAttribute('data-slide-idx'));
            if (idx === 0) launchSubpanelByKey('exams');
            else if (idx === 1) openOkConfirm('BS HM & BS TM Enrollment', 'Enroll now for A.Y. 2026–2027 at ACLC College of Ormoc Admissions Office.', '');
            else if (idx === 2) openOkConfirm('BS Criminology — New Course', 'Now accepting freshmen and transferees for BS Criminology A.Y. 2026–2027.', '');
            else openOkConfirm('BSIT & BSCS Enrollment', 'Enroll now in BS Information Technology or BS Computer Science at ACLC College of Ormoc.', '');
          });
        });
      }

      function syncDashboardBanners(customBanners) {
        if (!promoTrack || !promoDotsWrap) return;
        const extras = Array.isArray(customBanners) ? customBanners : [];
        const customHtml = extras.map((b, i) => {
          const esc = (v) => String(v || '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
          return `
            <article class="promo-slide" data-slide-idx="${4 + i}" data-custom-banner="1" data-custom-title="${esc(b.title)}" data-custom-sub="${esc(b.subtitle)}" role="button" tabindex="0" aria-label="${esc(b.title || 'Custom Banner')}">
              <img class="promo-slide__img" src="${esc(b.image_url)}" alt="${esc(b.title || 'Campus Banner')}" />
            </article>
          `;
        }).join('');
        promoTrack.innerHTML = DEFAULT_BANNER_SLIDES_HTML + customHtml;
        TOTAL_SLIDES = 4 + extras.length;

        // Rebuild dots preserving the stretching pill element
        promoDotsWrap.querySelectorAll('.promo-dot-btn').forEach((el) => el.remove());
        for (let i = 0; i < TOTAL_SLIDES; i++) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `promo-dot-btn${i === 0 ? ' is-active' : ''}`;
          btn.setAttribute('data-slide', String(i));
          btn.setAttribute('aria-label', `Slide ${i + 1}`);
          promoDotsWrap.appendChild(btn);
        }
        promoDotBtns = Array.from(promoDotsWrap.querySelectorAll('.promo-dot-btn'));
        bindPromoDotClicks();
        bindDefaultSlideClicks();
        currentSlide = Math.min(currentSlide, TOTAL_SLIDES - 1);
        updateCarouselUI(currentSlide, false);
        requestAnimationFrame(() => positionPromoPill(currentSlide, false));
      }
      window.syncDashboardBanners = syncDashboardBanners;

      promoArrowBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (currentSlide === TOTAL_SLIDES - 1) { slideDir = -1; goToSlide(currentSlide - 1); }
        else if (currentSlide === 0) { slideDir = 1; goToSlide(currentSlide + 1); }
        else goToSlide(currentSlide + slideDir);
        scheduleNextBannerTick();
      });

      bindPromoDotClicks();

      let bannerUserTouching = false;
      const onBannerTouchStart = () => {
        bannerUserTouching = true;
        if (promoAnimRaf) {
          cancelAnimationFrame(promoAnimRaf);
          promoAnimRaf = null;
          isAutoScrolling = false;
          promoTrack.style.scrollSnapType = '';
        }
      };
      const onBannerTouchEnd = () => {
        bannerUserTouching = false;
        scheduleNextBannerTick();
      };
      promoTrack.addEventListener('pointerdown', onBannerTouchStart, { passive: true });
      promoTrack.addEventListener('pointerup', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('pointercancel', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('touchend', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('touchcancel', onBannerTouchEnd, { passive: true });

      scheduleNextBannerTick();
      requestAnimationFrame(() => positionPromoPill(0, false));
      window.addEventListener('resize', () => positionPromoPill(currentSlide, false));

      promoTrack.querySelectorAll('.promo-slide').forEach((slide) => {
        slide.addEventListener('click', () => {
          const idx = Number(slide.getAttribute('data-slide-idx'));
          if (idx === 0) launchSubpanelByKey('exams');
          else if (idx === 1) openOkConfirm('BS HM & BS TM Enrollment', 'Enroll now for A.Y. 2026–2027 at ACLC College of Ormoc Admissions Office.', '');
          else if (idx === 2) openOkConfirm('BS Criminology — New Course', 'Now accepting freshmen and transferees for BS Criminology A.Y. 2026–2027.', '');
          else openOkConfirm('BSIT & BSCS Enrollment', 'Enroll now in BS Information Technology or BS Computer Science at ACLC College of Ormoc.', '');
        });
      });

      /* ==========================================================
         ACADEMICS: 5s ANIMATED PROGRESS BARS + 13-SUBJECT SCHEDULE & UP NEXT
         ========================================================== */
      const barsViewport = document.getElementById('bars-viewport');
      const barsTrack = document.getElementById('bars-track');

      function formatSubjectTwoLine(name) {
        const parts = name.trim().split(/\s+/);
        if (parts.length === 2) return `${parts[0]}<br/>${parts[1]}`;
        return name;
      }

      function createBarNode(item, startZero) {
        const col = document.createElement('div');
        col.className = 'bar-col';
        col.dataset.subject = item.subject;
        col.dataset.score = String(item.score);
        const initHeight = startZero ? '0%' : `${Math.max(25, Math.min(100, item.score))}%`;
        col.innerHTML = `
          <span class="bar-Bubble" style="${startZero ? 'opacity:0;transform:translateY(8px);' : ''}">${item.score}</span>
          <div class="bar-track">
            <div class="bar-fill bar-fill--${item.tone}" style="block-size:${initHeight};"></div>
          </div>
          <div class="bar-subject">${formatSubjectTwoLine(item.subject)}</div>
        `;
        col.addEventListener('click', () => {
          openOkConfirm(
            item.subject,
            `Grade: <strong>${item.score}</strong><br/>2nd Sem 2026–2027 · Standing: Passed`,
            ''
          );
        });
        return col;
      }

      function animateScrollLeft(el, targetLeft, durationMs, onDone) {
        const startLeft = el.scrollLeft;
        const delta = targetLeft - startLeft;
        if (Math.abs(delta) < 0.5) { el.scrollLeft = targetLeft; if (onDone) onDone(); return; }
        const t0 = performance.now();
        function frame(now) {
          const p = Math.min(1, (now - t0) / durationMs);
          const ease = 1 - Math.pow(1 - p, 3);
          el.scrollLeft = startLeft + delta * ease;
          if (p < 1) requestAnimationFrame(frame);
          else { el.scrollLeft = targetLeft; if (onDone) onDone(); }
        }
        requestAnimationFrame(frame);
      }

      function renderInitialBars() {
        barsTrack.innerHTML = '';
        state.activeBars.forEach((item) => barsTrack.appendChild(createBarNode(item, false)));
        barsViewport.scrollLeft = 0;
        recalcAverage();
      }

      function recalcAverage() {
        if (!state.activeBars.length) return;
        const avg = Math.round(state.activeBars.reduce((acc, b) => acc + Number(b.score), 0) / state.activeBars.length);
        const avgEl = document.getElementById('grades-avg-val');
        if (avgEl) avgEl.textContent = String(avg);
      }

      function stepProgressCycle() {
        if (state.isUserDraggingBars) return;
        const vpWidth = barsViewport.clientWidth;
        if (state.nextPhaseIsAdd) {
          if (!state.subjectQueue.length) return;
          const nextItem = state.subjectQueue.shift();
          state.activeBars.push(nextItem);
          const newNode = createBarNode(nextItem, true);
          barsTrack.appendChild(newNode);
          recalcAverage();
          requestAnimationFrame(() => requestAnimationFrame(() => {
            const fill = newNode.querySelector('.bar-fill');
            const bub = newNode.querySelector('.bar-Bubble');
            if (fill) fill.style.blockSize = `${Math.max(25, Math.min(100, nextItem.score))}%`;
            if (bub) { bub.style.opacity = '1'; bub.style.transform = 'translateY(0)'; }
            if (vpWidth > 0) animateScrollLeft(barsViewport, vpWidth / 3, 500);
          }));
          state.nextPhaseIsAdd = false;
        } else {
          if (state.activeBars.length <= 3) { state.nextPhaseIsAdd = true; return; }
          const firstNode = barsTrack.firstElementChild;
          const removed = state.activeBars.shift();
          state.subjectQueue.push(removed);
          recalcAverage();
          if (!firstNode) { state.nextPhaseIsAdd = true; return; }
          const colW = vpWidth > 0 ? vpWidth / 3 : 0;
          firstNode.style.opacity = '0';
          if (vpWidth > 0 && barsViewport.scrollLeft < colW - 2) {
            animateScrollLeft(barsViewport, colW, 500, () => { firstNode.remove(); barsViewport.scrollLeft = 0; });
          } else {
            setTimeout(() => {
              const prevScroll = barsViewport.scrollLeft;
              firstNode.remove();
              barsViewport.scrollLeft = Math.max(0, prevScroll - colW);
            }, 500);
          }
          state.nextPhaseIsAdd = true;
        }
      }

      let dragStartX = 0, dragScrollStart = 0;
      barsViewport.addEventListener('pointerdown', (e) => {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        state.isUserDraggingBars = true; dragStartX = e.clientX; dragScrollStart = barsViewport.scrollLeft;
      });
      window.addEventListener('pointermove', (e) => {
        if (!state.isUserDraggingBars) return;
        const dx = e.clientX - dragStartX;
        if (Math.abs(dx) > 4) barsViewport.scrollLeft = dragScrollStart - dx;
      });
      window.addEventListener('pointerup', () => {
        if (state.isUserDraggingBars) setTimeout(() => { state.isUserDraggingBars = false; }, 800);
      });

      renderInitialBars();
      setInterval(stepProgressCycle, 5000);

      /* Live Next-Class Resolver + Grouped Scrollable Schedule */
      function getNextClass(now) {
        const nowDay = now.getDay();
        const nowMin = now.getHours() * 60 + now.getMinutes();
        for (let offset = 0; offset <= 7; offset++) {
          const checkDay = (nowDay + offset) % 7;
          const todays = CLASS_SCHEDULE
            .filter((c) => c.days.includes(checkDay))
            .sort((a, b) => a.startMin - b.startMin);
          for (const cls of todays) {
            if (offset > 0 || cls.startMin > nowMin) {
              return { ...cls, dayLabel: offset === 0 ? 'Today' : (offset === 1 ? 'Tomorrow' : DAY_NAMES[checkDay]) };
            }
          }
        }
        return { ...CLASS_SCHEDULE[0], dayLabel: 'Mon' };
      }

      function renderScheduleAndUpNext() {
        const next = getNextClass(new Date());
        document.getElementById('upnext-class-title').textContent = next.subject;
        document.getElementById('upnext-class-sub').textContent = `${next.dayLabel} · ${next.time} · ${next.room}`;

        const upCard = document.getElementById('upnext-class-card');
        upCard.onclick = () => openOkConfirm(
          'Up Next Class',
          `<strong>${next.subject}</strong><br/>${next.dayLabel} · ${next.time}<br/>Room: ${next.room} (${next.group})`,
          'NEXT'
        );

        const listWrap = document.getElementById('academics-schedule-list');
        listWrap.innerHTML = '';
        ['MON/THU', 'WED', 'WED/SAT', 'SAT'].forEach((grp) => {
          const items = CLASS_SCHEDULE.filter((c) => c.group === grp);
          const card = document.createElement('div');
          card.className = 'schedule-group-card';
          card.innerHTML = `<div class="schedule-day-badge">${grp}</div>`;
          items.forEach((cls) => {
            const isNext = cls.subject === next.subject && cls.group === next.group && cls.time === next.time;
            const row = document.createElement('button');
            row.type = 'button';
            row.className = `schedule-row ${isNext ? 'is-next' : ''}`;
            row.innerHTML = `
              <div class="schedule-row__info">
                <div class="schedule-row__title">${cls.subject}</div>
                <div class="schedule-row__time">${cls.time}${isNext ? ' · Up next' : ''}</div>
              </div>
              <span class="schedule-row__room">${cls.room}</span>
            `;
            row.addEventListener('click', () => openOkConfirm(
              cls.subject,
              `Schedule: ${cls.group} · ${cls.time}<br/>Room: ${cls.room}`,
              'CLASS'
            ));
            card.appendChild(row);
          });
          listWrap.appendChild(card);
        });
      }

      renderScheduleAndUpNext();
      setInterval(renderScheduleAndUpNext, 60000);

      /* ==========================================================
         STUDENT ID: REAL-IMAGE LANYARD + SMOOTH 4-WAY SPRING PHYSICS
         (Uses real lanyard_strap.png textured onto a smooth Bezier
         mesh + metal hook clasp; effortless 4-way drag including up,
         zero buckling, zero snapping, mathematically locked hook)
         ========================================================== */
      class LanyardImageSim {
        constructor(rigEl) {
          this.rigEl = rigEl;
          this.canvas = document.getElementById('sid-ribbon-canvas');
          this.gl = null;
          this.glOk = false;
          this.ctx = null;
          this.dringEl = document.getElementById('sid-dring-img');
          this.hookEl = document.getElementById('sid-hook-img');
          this.collarEl = document.getElementById('sid-collar-loop');
          this.cardWrap = document.getElementById('sid-card-flip');
          this.card3d = document.getElementById('sid-card-3d');

          this.initGL();

          this.strapImg = new Image();
          this.strapLoaded = false;
          this.strapImg.onload = () => {
            this.strapLoaded = true;
            this.uploadStrapTexture();
            this.render();
          };
          if (this.canvas && this.canvas.dataset.strapSrc) {
            this.strapImg.src = this.canvas.dataset.strapSrc;
            if (this.strapImg.complete && this.strapImg.naturalWidth > 0) {
              this.strapLoaded = true;
              this.uploadStrapTexture();
            }
          }

          this.cardW = 204;
          this.cardH = 340;
          this.holeOffset = 19;
          this.dRingOriginY = 10;
          this.CLASP_LEN = 66;
          this.HOLE_TO_COM = this.cardH / 2 - this.holeOffset; // 151px

          this.rigW = 390;
          this.rigH = 556;
          this.dpr = 1;
          this.pinX = 195;
          this.pinY = -14;
          this.baseRopeLen = 164;

          // Smooth clip (D-ring) state
          this.clipX = this.pinX;
          this.clipY = this.pinY + this.baseRopeLen;
          this.vx = 0;
          this.vy = 0;
          this.prevVx = 0;

          // Smooth Bezier control point for natural strap drape & whip
          this.ctrlX = this.pinX;
          this.ctrlY = this.pinY + this.baseRopeLen * 0.5;
          this.ctrlVx = 0;
          this.ctrlVy = 0;
          this.bowSign = 0.65;

          // Secondary card pendulum angle (radians; 0 = straight down, + = bottom right)
          this.swayClock = 0;
          this.cardAng = 0.155; // ~9 deg natural sway start (never stuck dead upright)
          this.cardAngVel = 0;
          this.claspAng = 0;
          this.lastSlackRatio = 0;
          this.swivelAng = 0;
          this.swivelVel = 0;
          this.focused = false;
          this.hintEl = document.getElementById('sid-flip-hint');

          // Drag state
          this.drag = {
            active: false,
            pointerId: null,
            grabOffX: 0,
            grabOffY: 0,
            targetX: this.clipX,
            targetY: this.clipY,
          };

          this.fixedDt = 1 / 120;
          this.maxSubSteps = 6;
          this.acc = 0;
          this.measuredOnce = false;

          this.measure(false);
          this.bindEvents();
          if (typeof ResizeObserver !== 'undefined') {
            this.ro = new ResizeObserver(() => this.measure(false));
            this.ro.observe(this.rigEl);
          }
          this.lastTime = performance.now();
          this.loop = (now) => this.tick(now);
          requestAnimationFrame(this.loop);
        }

        measure(withEntranceSwing) {
          const w = this.rigEl.clientWidth || 390;
          const h = this.rigEl.clientHeight || 584;
          if (w < 40 || h < 40) return;

          const sizeChanged = !this.measuredOnce || Math.abs(w - this.rigW) > 2 || Math.abs(h - this.rigH) > 2;
          this.rigW = w;
          this.rigH = h;
          this.dpr = Math.min(window.devicePixelRatio || 1, 2.5);
          this.pinX = Math.round(this.rigW * 0.50);
          this.pinY = -14;
          this.baseRopeLen = 110;

          if (this.canvas) {
            this.canvas.width = Math.round(this.rigW * this.dpr);
            this.canvas.height = Math.round(this.rigH * this.dpr);
          }

          if (sizeChanged) {
            this.clipX = this.pinX;
            this.clipY = this.pinY + this.baseRopeLen;
            this.vx = 0;
            this.vy = 0;
            this.prevVx = 0;
            this.ctrlX = this.pinX;
            this.ctrlY = this.pinY + this.baseRopeLen * 0.5;
            this.ctrlVx = 0;
            this.ctrlVy = 0;
            this.cardAng = 0;
            this.cardAngVel = 0;
            this.claspAng = 0;
            this.swivelAng = 0;
            this.swivelVel = 0;
            this.measuredOnce = true;
          }

          if (withEntranceSwing) {
            this.vx = 165;
            this.cardAngVel = -0.65;
            this.swivelVel = 2.4;
          }
          this.render();
        }

        softClampTarget(rawX, rawY) {
          // Keep card and lanyard strictly inside screen and never covering the "Student ID" title
          const minX = Math.max(108, this.cardW * 0.54);
          const maxX = this.rigW - Math.max(108, this.cardW * 0.54);
          const minY = 26; // Full upward lift range
          const maxY = this.rigH - 195;

          let tx = Math.max(minX, Math.min(maxX, rawX));
          let ty = Math.max(minY, Math.min(maxY, rawY));

          // Smooth asymptotic rubber-band beyond rest length (never a hard snap wall)
          const dx = tx - this.pinX;
          const dy = ty - this.pinY;
          const d = Math.hypot(dx, dy) || 1;
          if (d > this.baseRopeLen) {
            const maxStretch = 46;
            const effD = this.baseRopeLen + maxStretch * Math.tanh((d - this.baseRopeLen) / maxStretch);
            tx = this.pinX + (dx / d) * effD;
            ty = this.pinY + (dy / d) * effD;
          }
          return { x: tx, y: ty };
        }

        bindEvents() {
          this.rigEl.addEventListener('pointerdown', (e) => {
            if (!this.measuredOnce) this.measure(false);
            const onCard = !!(e.target && e.target.closest && e.target.closest('#sid-card-flip'));
            // Only intercept touch/drag on the ID card itself so swiping outside it scrolls the panel freely!
            if (!onCard) return;

            this.drag.startX = e.clientX;
            this.drag.startY = e.clientY;
            this.drag.moved = 0;
            this.drag.onCard = true;
            this.drag.active = true;
            this.drag.pointerId = e.pointerId;

            const r = this.rigEl.getBoundingClientRect();
            const px = e.clientX - r.left;
            const py = e.clientY - r.top;
            this.drag.grabOffX = px - this.clipX;
            this.drag.grabOffY = py - this.clipY;
            this.drag.targetX = this.clipX;
            this.drag.targetY = this.clipY;
            try { this.rigEl.setPointerCapture(e.pointerId); } catch (_) {}
          });

          this.rigEl.addEventListener('pointermove', (e) => {
            if (!this.drag.active) return;
            this.drag.moved = Math.max(this.drag.moved, Math.hypot(e.clientX - this.drag.startX, e.clientY - this.drag.startY));
            // If user starts dragging while in focused inspect mode, smoothly exit focus so they can drag immediately!
            if (this.focused) {
              if (this.drag.moved > 12) {
                this.exitFocusImmediate();
              } else {
                return;
              }
            }
            const r = this.rigEl.getBoundingClientRect();
            const px = e.clientX - r.left;
            const py = e.clientY - r.top;
            const clamped = this.softClampTarget(px - this.drag.grabOffX, py - this.drag.grabOffY);
            this.drag.targetX = clamped.x;
            this.drag.targetY = clamped.y;
          });

          const end = (e) => {
            if (!this.drag.active) return;
            this.drag.active = false;
            this.drag.pointerId = null;
            if (e && e.type === 'pointerup' && this.drag.moved <= 8 && this.drag.onCard) {
              this.toggleFocus();
              return;
            }
            if (this.focused) return;
            this.vx = Math.max(-1100, Math.min(1100, this.vx));
            this.vy = Math.max(-1100, Math.min(1100, this.vy));
            this.swivelVel = Math.max(-3.6, Math.min(3.6, this.swivelVel - this.vx * 0.0032));
          };
          this.rigEl.addEventListener('pointerup', end);
          this.rigEl.addEventListener('pointercancel', end);
        }

        exitFocusImmediate() {
          this.focused = false;
          this.rigEl.classList.remove('is-focused');
          if (this.hintEl) this.hintEl.textContent = 'Drag to swing · Tap card to inspect';
          if (this.canvas) { this.canvas.style.transition = ''; this.canvas.style.transform = 'translate3d(0, 0, 0)'; }
          if (this.dringEl) this.dringEl.style.transition = '';
          if (this.hookEl) this.hookEl.style.transition = '';
          if (this.collarEl) this.collarEl.style.transition = '';
          if (this.cardWrap) this.cardWrap.classList.remove('is-focus-anim');
          if (this.card3d) this.card3d.classList.remove('is-focus-anim');
        }

        toggleFocus() {
          this.focused = !this.focused;
          if (this.focused) {
            // Micro-animation G: Lanyard slides up & out (250ms), then card straightens, centers, and grows (400ms)
            this.rigEl.classList.add('is-focused');
            if (this.hintEl) this.hintEl.textContent = 'Tap card to go back';
            const slideUp = 'translate3d(0, -220px, 0)';
            if (this.canvas) { this.canvas.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.canvas.style.transform = slideUp; }
            if (this.dringEl) { this.dringEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.dringEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(1)}px, -220px, 0)`; }
            if (this.hookEl) { this.hookEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.hookEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(1)}px, -220px, 0)`; }
            if (this.collarEl) { this.collarEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.collarEl.style.transform = `translate3d(${(this.clipX - 19).toFixed(1)}px, -220px, 0)`; }

            setTimeout(() => {
              if (!this.focused) return;
              const cx = (this.rigW - this.cardW) * 0.5;
              const rigRect = this.rigEl.getBoundingClientRect();
              const headEl = document.querySelector('#screen-student-id .sid-top-stage');
              const navEl = document.getElementById('app-bottom-nav');
              const qrBtn = document.getElementById('open-qr-popup');
              const headBot = headEl ? headEl.getBoundingClientRect().bottom : 100;
              const navTop = navEl ? navEl.getBoundingClientRect().top : (window.innerHeight - 72);
              const qrBtnH = qrBtn ? qrBtn.getBoundingClientRect().height : 48;
              const targetCenterY = (headBot + navTop) * 0.5;
              const cy = Math.max(24, targetCenterY - rigRect.top - this.cardH * 0.5 - qrBtnH);
              if (this.cardWrap) {
                this.cardWrap.classList.add('is-focus-anim');
                this.cardWrap.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0) rotate(0deg) scale(1.03)`;
              }
              if (this.card3d) {
                this.card3d.classList.add('is-focus-anim');
                this.card3d.style.transform = 'rotateX(0deg) rotateY(0deg)';
              }
            }, 130);
          } else {
            if (this.hintEl) this.hintEl.textContent = 'Drag to swing · Tap card to inspect';
            this.vx = 0; this.vy = 0; this.cardAngVel = 0; this.swivelAng = 0; this.swivelVel = 0;
            this.clipX = this.pinX; this.clipY = this.pinY + this.baseRopeLen;
            const holeX = this.clipX;
            const holeY = this.clipY + this.CLASP_LEN;
            if (this.cardWrap) {
              this.cardWrap.classList.add('is-focus-anim');
              this.cardWrap.style.transform = `translate3d(${(holeX - 102).toFixed(1)}px, ${(holeY - this.holeOffset).toFixed(1)}px, 0) rotate(0deg) scale(1)`;
            }
            setTimeout(() => {
              this.rigEl.classList.remove('is-focused');
              if (this.canvas) this.canvas.style.transform = 'translate3d(0, 0, 0)';
              setTimeout(() => {
                if (this.canvas) this.canvas.style.transition = '';
                if (this.dringEl) this.dringEl.style.transition = '';
                if (this.hookEl) this.hookEl.style.transition = '';
                if (this.collarEl) this.collarEl.style.transition = '';
                if (this.cardWrap) this.cardWrap.classList.remove('is-focus-anim');
                if (this.card3d) this.card3d.classList.remove('is-focus-anim');
              }, 280);
            }, 160);
          }
        }

        stepPhysics(dt) {
          if (this.focused) return;
          this.prevVx = this.vx;

          if (this.drag.active) {
            // Ultra-responsive critically-damped 1:1 follow in all 4 directions
            const follow = 1 - Math.exp(-36 * dt);
            const nx = this.clipX + (this.drag.targetX - this.clipX) * follow;
            const ny = this.clipY + (this.drag.targetY - this.clipY) * follow;
            const instVx = (nx - this.clipX) / dt;
            const instVy = (ny - this.clipY) / dt;
            const vBlend = 1 - Math.exp(-26 * dt);
            this.vx += (instVx - this.vx) * vBlend;
            this.vy += (instVy - this.vy) * vBlend;
            this.clipX = nx;
            this.clipY = ny;
          } else {
            // Free gravity + unilateral elastic rope tension (pulls when taut, free-falls smoothly when slack)
            const gravity = 2050;
            this.vy += gravity * dt;

            const dx = this.clipX - this.pinX;
            const dy = this.clipY - this.pinY;
            const dist = Math.hypot(dx, dy) || 1e-4;
            const rx = dx / dist;
            const ry = dy / dist;

            if (dist > this.baseRopeLen) {
              const stretch = dist - this.baseRopeLen;
              const vRad = this.vx * rx + this.vy * ry;
              const aRad = -260 * stretch - 16 * vRad;
              this.vx += rx * aRad * dt;
              this.vy += ry * aRad * dt;
            }

            // Smooth viscous air damping
            const air = Math.exp(-1.2 * dt);
            this.vx *= air;
            this.vy *= air;

            this.clipX += this.vx * dt;
            this.clipY += this.vy * dt;

            // Gentle safety cap on extreme flicks so card never leaves screen
            const ndx = this.clipX - this.pinX;
            const ndy = this.clipY - this.pinY;
            const nd = Math.hypot(ndx, ndy) || 1;
            const maxLen = this.baseRopeLen + 52;
            if (nd > maxLen) {
              const s = maxLen / nd;
              this.clipX = this.pinX + ndx * s;
              this.clipY = this.pinY + ndy * s;
              const vOut = (this.vx * ndx + this.vy * ndy) / nd;
              if (vOut > 0) {
                this.vx -= (ndx / nd) * vOut * 0.85;
                this.vy -= (ndy / nd) * vOut * 0.85;
              }
            }
            this.clipX = Math.max(106, Math.min(this.rigW - 106, this.clipX));
            this.clipY = Math.max(20, Math.min(this.rigH - 175, this.clipY));
          }

          // Advance continuous sway clock
          this.swayClock += dt;

          // Smooth cubic Bezier lower control point (no sideways hairpin kinks!)
          const dx = this.clipX - this.pinX;
          const dy = this.clipY - this.pinY;
          const dist = Math.hypot(dx, dy) || 1;
          const lowerX = this.pinX * 0.35 + this.clipX * 0.65;
          const lowerY = this.pinY * 0.35 + this.clipY * 0.65;

          const slack = Math.max(0, this.baseRopeLen - dist);
          this.lastSlackRatio = Math.min(1, slack / (this.baseRopeLen * 0.72));

          const cAx = (lowerX - this.ctrlX) * 145 - this.ctrlVx * 17;
          const cAy = (lowerY - this.ctrlY) * 145 - this.ctrlVy * 17;
          this.ctrlVx += cAx * dt;
          this.ctrlVy += cAy * dt;
          this.ctrlX += this.ctrlVx * dt;
          this.ctrlY += this.ctrlVy * dt;

          // Gentle continuous natural sway (~6° to 12° pendulum feel, never frozen dead-upright)
          const idleTargetAng = (9.0 * Math.sin(this.swayClock * 1.15) + 2.6 * Math.sin(this.swayClock * 0.53)) * (Math.PI / 180);

          // Secondary card pendulum angle (smooth inertia, zero hard clamps!)
          // A slack ribbon exerts no torque on the card — only taut tension couples the angle
          const taut = Math.max(0, 1 - this.lastSlackRatio * 1.15);
          const ropeEndAng = Math.atan2(this.clipX - this.ctrlX, Math.max(18, this.clipY - this.ctrlY));
          const clipAx = Math.max(-1800, Math.min(1800, (this.vx - this.prevVx) / dt));

          let angTorque = -24 * Math.sin(this.cardAng - idleTargetAng)
            + (ropeEndAng - this.cardAng) * (9.5 * taut)
            - clipAx * 0.00052;

          // Soft smooth angular restoring cushion past ±34 deg (never snaps)
          const softLim = 0.59;
          if (Math.abs(this.cardAng) > softLim) {
            angTorque -= (this.cardAng - Math.sign(this.cardAng) * softLim) * 42;
          }

          this.cardAngVel += angTorque * dt;
          this.cardAngVel *= Math.exp(-3.4 * dt);
          this.cardAng += this.cardAngVel * dt;

          this.claspAng = ropeEndAng * (0.42 * taut) + this.cardAng * (1 - 0.42 * taut);

          // Single swivel joint between D-ring and hook (capped at scaleX >= 0.80, settles flat)
          const maxSwivel = 0.6435; // acos(0.80) ≈ 36.87 deg
          const swivelAcc = -24 * this.swivelAng - 2.3 * this.swivelVel - clipAx * 0.00085;
          this.swivelVel += swivelAcc * dt;
          this.swivelAng += this.swivelVel * dt;
          if (Math.abs(this.swivelAng) > maxSwivel) {
            this.swivelAng = Math.sign(this.swivelAng) * maxSwivel;
            this.swivelVel *= -0.25;
          }
          if (!this.drag.active && Math.abs(this.swivelAng) < 0.004 && Math.abs(this.swivelVel) < 0.015) {
            this.swivelAng = 0;
            this.swivelVel = 0;
          }
        }

        drawTexturedTri(ctx, img, x0, y0, x1, y1, x2, y2, u0, v0, u1, v1, u2, v2, expAmt, brightness) {
          const area2 = Math.abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0));
          if (area2 < 0.25) return;

          // Slight outward expansion eliminates anti-aliasing hairline seams without poking past fold crests
          const cx = (x0 + x1 + x2) / 3;
          const cy = (y0 + y1 + y2) / 3;
          const exp = expAmt;
          const ex = (x, y) => {
            const dx = x - cx;
            const dy = y - cy;
            const l = Math.hypot(dx, dy) || 1;
            return [x + (dx / l) * exp, y + (dy / l) * exp];
          };
          const [px0, py0] = ex(x0, y0);
          const [px1, py1] = ex(x1, y1);
          const [px2, py2] = ex(x2, y2);

          const denom = u0 * (v1 - v2) + u1 * (v2 - v0) + u2 * (v0 - v1);
          if (Math.abs(denom) < 1e-6) return;

          const a = (x0 * (v1 - v2) + x1 * (v2 - v0) + x2 * (v0 - v1)) / denom;
          const b = (y0 * (v1 - v2) + y1 * (v2 - v0) + y2 * (v0 - v1)) / denom;
          const c = (x0 * (u2 - u1) + x1 * (u0 - u2) + x2 * (u1 - u0)) / denom;
          const d = (y0 * (u2 - u1) + y1 * (u0 - u2) + y2 * (u1 - u0)) / denom;
          const e = (x0 * (u1 * v2 - u2 * v1) + x1 * (u2 * v0 - u0 * v2) + x2 * (u0 * v1 - u1 * v0)) / denom;
          const f = (y0 * (u1 * v2 - u2 * v1) + y1 * (u2 * v0 - u0 * v2) + y2 * (u0 * v1 - u1 * v0)) / denom;

          ctx.save();
          if (brightness < 0.99) {
            ctx.filter = `brightness(${brightness.toFixed(2)})`;
          }
          ctx.beginPath();
          ctx.moveTo(px0, py0);
          ctx.lineTo(px1, py1);
          ctx.lineTo(px2, py2);
          ctx.closePath();
          ctx.clip();
          ctx.transform(a, b, c, d, e, f);
          ctx.drawImage(img, 0, 0);
          ctx.restore();
        }

        initGL() {
          if (!this.canvas) return;
          try {
            const gl = this.canvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true });
            if (!gl) throw new Error('no-webgl');
            const vsSrc = `
              attribute vec2 a_pos;
              attribute vec2 a_uv;
              attribute float a_shade;
              uniform vec2 u_res;
              varying vec2 v_uv;
              varying float v_shade;
              void main() {
                vec2 clip = (a_pos / u_res) * 2.0 - 1.0;
                gl_Position = vec4(clip.x, -clip.y, 0.0, 1.0);
                v_uv = a_uv;
                v_shade = a_shade;
              }
            `;
            const fsSrc = `
              precision mediump float;
              uniform sampler2D u_tex;
              varying vec2 v_uv;
              varying float v_shade;
              void main() {
                vec4 c = texture2D(u_tex, v_uv);
                gl_FragColor = vec4(c.rgb * v_shade, c.a);
              }
            `;
            const compile = (type, src) => {
              const s = gl.createShader(type);
              gl.shaderSource(s, src);
              gl.compileShader(s);
              if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
              return s;
            };
            const prog = gl.createProgram();
            gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
            gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
            gl.linkProgram(prog);
            if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));

            this.gl = gl;
            this.glProg = prog;
            this.aPos = gl.getAttribLocation(prog, 'a_pos');
            this.aUv = gl.getAttribLocation(prog, 'a_uv');
            this.aShade = gl.getAttribLocation(prog, 'a_shade');
            this.uRes = gl.getUniformLocation(prog, 'u_res');
            this.uTex = gl.getUniformLocation(prog, 'u_tex');
            this.glBuf = gl.createBuffer();
            this.glTex = gl.createTexture();
            this.glOk = true;
          } catch (_) {
            this.gl = null;
            this.glOk = false;
            this.ctx = this.canvas.getContext('2d');
          }
        }

        uploadStrapTexture() {
          if (!this.glOk || !this.gl || !this.strapLoaded) return;
          const gl = this.gl;
          gl.bindTexture(gl.TEXTURE_2D, this.glTex);
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.strapImg);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          this.glTexReady = true;
        }

        renderStrap() {
          if (!this.strapLoaded || (!this.glOk && !this.ctx)) return;

          const img = this.strapImg;
          const sw = img.naturalWidth;
          const sh = img.naturalHeight;
          const halfW = ((this.baseRopeLen + 4) * (sw / sh)) * 0.5;

          // Base monotonic cubic Bezier: p0 & p1 stay straight down at the top edge
          // and p1y never drops below p3y so the cross-section normal NEVER flips!
          const p0x = this.pinX;
          const p0y = this.pinY;
          // Tuck strap end 9px into D-ring along claspAng so collar & D-ring are permanently welded
          const p3x = this.clipX + Math.sin(this.claspAng) * 9;
          const p3y = this.clipY + Math.cos(this.claspAng) * 9;
          const spanY = Math.max(18, p3y - p0y);
          const p1x = this.pinX;
          const p1y = p0y + Math.min(72, spanY * 0.48);
          const p2x = this.ctrlX;
          const p2y = Math.max(p1y + 4, Math.min(p3y - 2, this.ctrlY));

          // 3D Y-Z arc fold amount when lifted upward (folds smoothly over itself in Z, zero 2D inversion!)
          const dist = Math.hypot(p3x - p0x, p3y - p0y);
          const slack = Math.max(0, this.baseRopeLen - dist);

          const steps = 64;
          const leftPts = new Array(steps + 1);
          const rightPts = new Array(steps + 1);
          const zVals = new Array(steps + 1);
          const yVals = new Array(steps + 1);
          const vShades = new Array(steps + 1);

          for (let i = 0; i <= steps; i++) {
            const t = i / steps;
            const mt = 1 - t;
            const mt2 = mt * mt;
            const t2 = t * t;

            const bx = mt2 * mt * p0x + 3 * mt2 * t * p1x + 3 * mt * t2 * p2x + t2 * t * p3x;
            const baseY = mt2 * mt * p0y + 3 * mt2 * t * p1y + 3 * mt * t2 * p2y + t2 * t * p3y;

            // Smooth 3D cloth arc in Y-Z plane: z(0)=0 and z(1)=0 so bottom collar width ALWAYS matches D-ring 1:1
            const foldY = slack > 0.5 ? slack * 0.34 * Math.sin(Math.PI * t) : 0;
            const z = slack > 0.5 ? slack * 0.42 * Math.sin(Math.PI * t) : 0;
            const by = baseY + foldY;

            // Width normal comes from monotonic base curve, smoothly welded to exact claspAng at bottom (t -> 1)
            let tx = 3 * mt2 * (p1x - p0x) + 6 * mt * t * (p2x - p1x) + 3 * t2 * (p3x - p2x);
            let ty = 3 * mt2 * (p1y - p0y) + 6 * mt * t * (p2y - p1y) + 3 * t2 * (p3y - p2y);
            ty = Math.max(12, ty);
            const len = Math.hypot(tx, ty) || 1;
            tx /= len;
            ty /= len;
            let nx = ty;
            let ny = -tx;
            if (t > 0.70) {
              const wWeld = (t - 0.70) / 0.30;
              const sWeld = wWeld * wWeld * (3 - 2 * wWeld);
              const cNx = Math.cos(this.claspAng);
              const cNy = -Math.sin(this.claspAng);
              nx = nx * (1 - sWeld) + cNx * sWeld;
              ny = ny * (1 - sWeld) + cNy * sWeld;
              const nl = Math.hypot(nx, ny) || 1;
              nx /= nl;
              ny /= nl;
            }

            // Subtle 3D perspective lift as the front of the fold arches closer to the viewer
            const perspW = halfW * (1 + z * 0.00075);
            leftPts[i] = [bx - nx * perspW, by - ny * perspW];
            rightPts[i] = [bx + nx * perspW, by + ny * perspW];
            zVals[i] = z;
            yVals[i] = by;
          }

          // Smooth per-vertex cylindrical fold shading
          for (let i = 0; i <= steps; i++) {
            const i0 = Math.max(0, i - 1);
            const i1 = Math.min(steps, i + 1);
            const dySeg = yVals[i1] - yVals[i0];
            const dzSeg = zVals[i1] - zVals[i0];
            const seg3d = Math.hypot(dySeg, dzSeg) || 1;
            const facing = Math.abs(dySeg) / seg3d;
            const shade = slack > 2 ? (1 - facing) * 0.22 + (dySeg < 0 ? 0.0 : 0.04 * (slack / this.baseRopeLen)) : 0;
            vShades[i] = Math.max(0.74, 1 - shade);
          }

          // Painter-sort quads back-to-front by Z so the folded arc overlaps cleanly over itself
          const quads = new Array(steps);
          for (let i = 0; i < steps; i++) {
            quads[i] = {
              i,
              avgZ: (zVals[i] + zVals[i + 1]) * 0.5,
              segH: Math.abs(yVals[i + 1] - yVals[i]),
            };
          }
          quads.sort((a, b) => a.avgZ - b.avgZ || a.i - b.i);

          // WebGL GPU rendering of real lanyard_strap.png -> ZERO white seams between triangles!
          if (this.glOk && this.gl && this.glTexReady) {
            const gl = this.gl;
            gl.viewport(0, 0, this.canvas.width, this.canvas.height);
            gl.clearColor(0, 0, 0, 0);
            gl.clear(gl.COLOR_BUFFER_BIT);
            gl.enable(gl.BLEND);
            gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
            gl.useProgram(this.glProg);
            gl.uniform2f(this.uRes, this.rigW, this.rigH);
            gl.activeTexture(gl.TEXTURE0);
            gl.bindTexture(gl.TEXTURE_2D, this.glTex);
            gl.uniform1i(this.uTex, 0);

            const verts = new Float32Array(steps * 6 * 5);
            let p = 0;
            for (let q = 0; q < quads.length; q++) {
              const i = quads[q].i;
              const v0 = i / steps;
              const v1 = (i + 1) / steps;
              const [lx0, ly0] = leftPts[i];
              const [rx0, ry0] = rightPts[i];
              const [lx1, ly1] = leftPts[i + 1];
              const [rx1, ry1] = rightPts[i + 1];
              const s0 = vShades[i];
              const s1 = vShades[i + 1];

              // Tri 1: L0, R0, L1
              verts[p++] = lx0; verts[p++] = ly0; verts[p++] = 0; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = rx0; verts[p++] = ry0; verts[p++] = 1; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = lx1; verts[p++] = ly1; verts[p++] = 0; verts[p++] = v1; verts[p++] = s1;
              // Tri 2: R0, R1, L1
              verts[p++] = rx0; verts[p++] = ry0; verts[p++] = 1; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = rx1; verts[p++] = ry1; verts[p++] = 1; verts[p++] = v1; verts[p++] = s1;
              verts[p++] = lx1; verts[p++] = ly1; verts[p++] = 0; verts[p++] = v1; verts[p++] = s1;
            }

            gl.bindBuffer(gl.ARRAY_BUFFER, this.glBuf);
            gl.bufferData(gl.ARRAY_BUFFER, verts, gl.DYNAMIC_DRAW);
            const stride = 5 * 4;
            gl.enableVertexAttribArray(this.aPos);
            gl.vertexAttribPointer(this.aPos, 2, gl.FLOAT, false, stride, 0);
            gl.enableVertexAttribArray(this.aUv);
            gl.vertexAttribPointer(this.aUv, 2, gl.FLOAT, false, stride, 2 * 4);
            gl.enableVertexAttribArray(this.aShade);
            gl.vertexAttribPointer(this.aShade, 1, gl.FLOAT, false, stride, 4 * 4);
            gl.drawArrays(gl.TRIANGLES, 0, steps * 6);
            return;
          }

          // Canvas 2D fallback (only if WebGL is unavailable)
          if (!this.ctx) return;
          const ctx = this.ctx;
          ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
          ctx.clearRect(0, 0, this.rigW, this.rigH);
          ctx.imageSmoothingEnabled = true;
          ctx.imageSmoothingQuality = 'high';
          for (let q = 0; q < quads.length; q++) {
            const { i, segH } = quads[q];
            const v0 = (i / steps) * sh;
            const v1 = ((i + 1) / steps) * sh;
            const [lx0, ly0] = leftPts[i];
            const [rx0, ry0] = rightPts[i];
            const [lx1, ly1] = leftPts[i + 1];
            const [rx1, ry1] = rightPts[i + 1];
            const expAmt = Math.min(0.55, Math.max(0.15, segH * 0.35));
            const brightness = (vShades[i] + vShades[i + 1]) * 0.5;
            this.drawTexturedTri(ctx, img, lx0, ly0, rx0, ry0, lx1, ly1, 0, v0, sw, v0, 0, v1, expAmt, brightness);
            this.drawTexturedTri(ctx, img, rx0, ry0, rx1, ry1, lx1, ly1, sw, v0, sw, v1, 0, v1, expAmt, brightness);
          }
        }

        render() {
          if (this.focused) return;
          const radToDeg = 180 / Math.PI;
          const claspDeg = -this.claspAng * radToDeg;
          const cardDeg = -this.cardAng * radToDeg;

          // Mathematically welded hook throat position
          const holeX = this.clipX + Math.sin(this.claspAng) * this.CLASP_LEN;
          const holeY = this.clipY + Math.cos(this.claspAng) * this.CLASP_LEN;

          this.renderStrap();

          const swivelScale = Math.max(0.80, Math.cos(this.swivelAng));
          const swivelDeg = this.swivelAng * radToDeg;

          if (this.dringEl) {
            this.dringEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(2)}px, ${(this.clipY - this.dRingOriginY).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg)`;
          }

          if (this.collarEl) {
            this.collarEl.style.transform = `translate3d(${(this.clipX - 19).toFixed(2)}px, ${(this.clipY - 21).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg)`;
          }

          if (this.hookEl) {
            this.hookEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(2)}px, ${(this.clipY - this.dRingOriginY).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg) scaleX(${swivelScale.toFixed(3)})`;
          }

          if (this.cardWrap) {
            this.cardWrap.style.transform = `translate3d(${(holeX - 102).toFixed(2)}px, ${(holeY - this.holeOffset).toFixed(2)}px, 0) rotate(${cardDeg.toFixed(2)}deg)`;
          }

          if (this.card3d) {
            const tiltX = Math.max(-5, Math.min(5, this.vy * 0.006));
            this.card3d.style.transform = `rotateX(${tiltX.toFixed(2)}deg) rotateY(${swivelDeg.toFixed(2)}deg)`;
          }
        }

        tick(now) {
          const dt = Math.min(0.08, Math.max(0, (now - this.lastTime) / 1000));
          this.lastTime = now;
          this.acc += dt;
          let steps = 0;
          while (this.acc >= this.fixedDt && steps < this.maxSubSteps) {
            this.stepPhysics(this.fixedDt);
            this.acc -= this.fixedDt;
            steps++;
          }
          if (steps === this.maxSubSteps) this.acc = 0;
          if (this.measuredOnce) this.render();
          requestAnimationFrame(this.loop);
        }
      }

      const sidRig = document.getElementById('sid-lanyard-rig');
      const lanyardSim = sidRig ? new LanyardImageSim(sidRig) : null;
      window.__aclcLanyardSync = (withEntrance) => {
        if (lanyardSim) {
          requestAnimationFrame(() => lanyardSim.measure(!!withEntrance));
        }
      };
      window.__aclcLanyardState = () => {
        if (!lanyardSim) return null;
        const holeX = lanyardSim.clipX + Math.sin(lanyardSim.claspAng) * lanyardSim.CLASP_LEN;
        const holeY = lanyardSim.clipY + Math.cos(lanyardSim.claspAng) * lanyardSim.CLASP_LEN;
        return {
          clip: { x: Math.round(lanyardSim.clipX), y: Math.round(lanyardSim.clipY) },
          hole: { x: Math.round(holeX), y: Math.round(holeY) },
          cardAngleDeg: Number((-lanyardSim.cardAng * 180 / Math.PI).toFixed(2)),
          slack: Number((lanyardSim.lastSlackRatio || 0).toFixed(2)),
          strapLoaded: !!lanyardSim.strapLoaded,
        };
      };
      if (document.getElementById('screen-student-id')?.classList.contains('is-current')) {
        window.__aclcLanyardSync(true);
      }

      document.getElementById('open-qr-popup').addEventListener('click', () => {
        openPopup('Campus Gate QR Pass', 'ACTIVE', `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">QR</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">${state.student.full}</div>
              <div class="bento-dark-strip__sub">ID No. 2026-00123 · 2nd Sem Enrolled</div>
            </div>
            <span class="bento-dark-strip__tag">VALID</span>
          </div>
          <div style="inline-size:11.8rem;block-size:11.8rem;margin:0.25rem auto;padding:0.6rem;border-radius:1rem;border:1.5px solid #dce5f4;background:#fff;">
            ${window.__ACLC_ASSETS__.QR_SVG}
          </div>
          <button type="button" class="bento-action-btn bento-action-btn--blue" id="qr-ok-btn">OK</button>
        `, (root) => root.querySelector('#qr-ok-btn').addEventListener('click', closePopup));
      });

      /* ==========================================================
         REQUIREMENTS (Starts 0 of 5, Animates Gauge + Number on Upload!)
         ========================================================== */
      const REQ_ICONS = [
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 14h6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="10" r="5"/><path d="m9.5 14.5-1 6 3.5-2 3.5 2-1-6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3.5" width="14" height="17" rx="2"/><circle cx="12" cy="10" r="2.2"/><path d="M8.8 15.8c.7-1.4 1.8-2.1 3.2-2.1s2.5.7 3.2 2.1"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2.5"/><circle cx="9" cy="9" r="1.5"/><path d="m20 15-4.5-4.5L6 20"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M12 11v5m-2.5-2.5h5"/></svg>'
      ];

      let lastGaugeRatio = 0;
      let gaugeAnimId = null;

      function paintGaugeDots(ratio) {
        document.querySelectorAll('#req-gauge-svg .req-dot').forEach((dot) => {
          const i = Number(dot.getAttribute('data-idx'));
          const cnt = Number(dot.getAttribute('data-total'));
          const t = i / Math.max(1, cnt - 1);
          const cutoff = Math.round(cnt * ratio);
          if (i < cutoff) {
            dot.setAttribute('fill', t < 0.35 ? '#0d5bd9' : (t < 0.65 ? '#1a68e8' : '#2b76f0'));
          } else {
            dot.setAttribute('fill', '#d6dfec');
          }
        });
      }

      function animateGaugeTo(targetRatio, newCount, total) {
        if (gaugeAnimId) cancelAnimationFrame(gaugeAnimId);
        const startRatio = lastGaugeRatio;
        const countEl = document.getElementById('req-gauge-count');
        countEl.innerHTML = `${newCount} <span>of</span> ${total}`;
        countEl.classList.remove('is-pop');
        void countEl.offsetWidth;
        countEl.classList.add('is-pop');
        setTimeout(() => countEl.classList.remove('is-pop'), 320);

        const t0 = performance.now();
        function frame(now) {
          const p = Math.min(1, (now - t0) / 620);
          const ease = 1 - Math.pow(1 - p, 3);
          const cur = startRatio + (targetRatio - startRatio) * ease;
          paintGaugeDots(cur);
          if (p < 1) {
            gaugeAnimId = requestAnimationFrame(frame);
          } else {
            lastGaugeRatio = targetRatio;
            paintGaugeDots(targetRatio);
          }
        }
        gaugeAnimId = requestAnimationFrame(frame);
      }

      function renderRequirements(animate, justSubmittedId) {
        const total = state.requirements.length;
        const subCount = state.requirements.filter((r) => r.submitted).length;
        const missing = total - subCount;
        const ratio = subCount / Math.max(1, total);

        if (animate) {
          setTimeout(() => animateGaugeTo(ratio, subCount, total), 220);
        } else {
          lastGaugeRatio = ratio;
          document.getElementById('req-gauge-count').innerHTML = `${subCount} <span>of</span> ${total}`;
          paintGaugeDots(ratio);
        }

        document.getElementById('req-gauge-sub').textContent =
          missing === 0 ? 'All complete! Cleared for semester.' : `${missing} remaining to submit.`;

        const badge = document.getElementById('home-req-badge');
        const homeSub = document.getElementById('home-req-sub');
        const uploadSub = document.getElementById('req-upload-sub');
        if (badge) badge.classList.toggle('is-hidden', missing === 0);
        if (homeSub) homeSub.textContent = missing === 0 ? 'All complete' : `${missing} missing`;
        if (uploadSub) uploadSub.textContent = missing === 0 ? 'All requirements submitted' : 'Tap to submit next requirement';

        const card = document.getElementById('req-checklist-card');
        card.innerHTML = '';
        state.requirements.forEach((req, idx) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `checklist-row ${req.id === justSubmittedId ? 'is-just-submitted is-just-uploaded' : ''}`;
          btn.innerHTML = `
            <span class="checklist-row__icon" aria-hidden="true">${REQ_ICONS[idx % REQ_ICONS.length]}</span>
            <span class="checklist-row__name">${req.name}</span>
            <span class="checklist-row__status ${req.submitted ? 'checklist-row__status--ok' : 'checklist-row__status--missing'}">${req.submitted ? 'Submitted' : 'Missing'}</span>
          `;
          btn.addEventListener('click', () => {
            if (req.submitted) {
              openOkConfirm(req.name, `${req.name} is already marked Submitted.<br/>${req.note}`, 'OK');
            } else {
              req.submitted = true;
              req.note = 'Uploaded via Student Portal · Dec 30, 2026';
              renderRequirements(true, req.id);
            }
          });
          card.appendChild(btn);
        });
      }

      /* Each Upload tap submits one missing requirement & animates gauge + counter */
      document.getElementById('req-upload-btn').addEventListener('click', () => {
        const nextMissing = state.requirements.find((r) => !r.submitted);
        if (!nextMissing) {
          openOkConfirm('Requirements Complete', 'All 5 requirements are already submitted.', '5 / 5');
          return;
        }
        nextMissing.submitted = true;
        nextMissing.note = 'Uploaded via Student Portal · Dec 30, 2026';
        renderRequirements(true, nextMissing.id);
      });

      renderRequirements(false, null);

      /* ==========================================================
         COUNCIL DUES (Items 11, 12, 13 & Micro-animations J, K)
         ========================================================== */
      function computePendingDues() {
        const monthDue = state.duesMonths.filter((m) => m.status === 'due');
        const extraDue = state.extraDuesItems.filter((x) => !x.paid);
        const total = monthDue.reduce((s, m) => s + m.amount, 0) + extraDue.reduce((s, x) => s + x.amount, 0);
        const headline = extraDue.length
          ? `${monthDue[0] ? monthDue[0].full : 'COUNCIL DUES'} + ${extraDue.length} FEE`
          : (monthDue[0] ? monthDue[0].full : 'ALL COUNCIL DUES PAID');
        return { total, headline, monthDue, extraDue };
      }

      const INSTAPAY_QR_PLACEHOLDER = `<svg viewBox="0 0 120 120" fill="#0a2351" aria-label="InstaPay QR Placeholder">
        <rect width="120" height="120" rx="6" fill="#ffffff"/>
        <rect x="10" y="10" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="18" y="18" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="82" y="10" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="90" y="18" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="10" y="82" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="18" y="90" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="48" y="14" width="8" height="8" rx="1.5" fill="#9fb2cf"/>
        <rect x="62" y="14" width="10" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="30" width="18" height="7" rx="1.5" fill="#c5d4ea"/>
        <rect x="16" y="50" width="18" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="44" y="48" width="32" height="24" rx="5" fill="#e8f1ff" stroke="#0d5bd9" stroke-width="2"/>
        <text x="60" y="63" text-anchor="middle" font-size="8.5" font-weight="800" fill="#0b51c9" font-family="Plus Jakarta Sans, sans-serif">QR Ph</text>
        <rect x="86" y="50" width="18" height="8" rx="1.5" fill="#9fb2cf"/>
        <rect x="84" y="66" width="22" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="84" width="14" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="68" y="84" width="10" height="18" rx="1.5" fill="#9fb2cf"/>
        <rect x="86" y="84" width="20" height="10" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="100" width="22" height="8" rx="1.5" fill="#c5d4ea"/>
        <rect x="86" y="100" width="14" height="8" rx="1.5" fill="#0d5bd9"/>
      </svg>`;

      function formatRealDateShort(d) {
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
      }

      function openGcashCheckout(singleMonth) {
        const info = singleMonth
          ? { total: singleMonth.amount, headline: singleMonth.full }
          : computePendingDues();
        if (info.total <= 0) {
          openOkConfirm('No Balance Due', 'All Council Dues are already paid.', '');
          return;
        }
        openPopup('GCash Checkout', '', `
          <div class="gcash-instapay-box">
            <div class="gcash-instapay-qr">${INSTAPAY_QR_PLACEHOLDER}</div>
            <span class="gcash-instapay-amt">${PESO}${Math.round(info.total)}</span>
          </div>
          <form id="gcash-pay-form" style="display:flex;flex-direction:column;gap:0.52rem;">
            <label class="bento-field-label" for="gcash-mobile-input">GCash Mobile Number</label>
            <input class="bento-input" id="gcash-mobile-input" type="tel" placeholder="09XX XXX XXXX" value="" required />
            <div id="gcash-err" style="display:none;font-size:0.68rem;color:#c93d2b;font-weight:700;">Please enter at least 10 digits.</div>
            <button type="submit" class="bento-action-btn bento-action-btn--blue btn-morph-circle" id="gcash-submit-btn">Pay ${PESO}${Math.round(info.total)}</button>
          </form>
        `, (root) => {
          root.querySelector('#gcash-pay-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const rawNum = (root.querySelector('#gcash-mobile-input').value || '').trim();
            if (rawNum.replace(/\D/g, '').length < 10) {
              root.querySelector('#gcash-err').style.display = 'block';
              return;
            }
            const submitBtn = root.querySelector('#gcash-submit-btn');
            submitBtn.disabled = true;
            // Micro-animation J: button shrinks into circle & draws animated checkmark (400ms)
            submitBtn.classList.add('is-checking');
            submitBtn.innerHTML = `<svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>`;

            const ref = '#0' + Math.floor(25000 + Math.random() * 7000);
            const todayStr = formatRealDateShort(new Date());

            setTimeout(() => {
              // Item 13: check mark animation, amount, reference number and Done (no repeated title, no "demo")
              vpopupTitle.textContent = 'Payment Complete';
              vpopupBody.innerHTML = `
                <div class="pay-success-fade">
                  <div style="inline-size:3.1rem;block-size:3.1rem;border-radius:50%;background:#16a34a;color:#fff;display:inline-flex;align-items:center;justify-content:center;">
                    <svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>
                  </div>
                  <div style="font-size:1.55rem;font-weight:800;color:var(--ink-navy);margin-block-start:0.15rem;">${PESO}${info.total.toFixed(2)}</div>
                  <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);">Reference No. ${ref}</div>
                  <button type="button" class="bento-action-btn bento-action-btn--blue" id="pay-done-btn" style="inline-size:100%;margin-block-start:0.5rem;">Done</button>
                </div>
              `;
              vpopupBody.querySelector('#pay-done-btn').addEventListener('click', () => {
                // Micro-animation K: sheet slides down, month fills, line draws left-to-right, Feb turns all green
                closePopup();
                setTimeout(() => {
                  let newlyPaidIdx = -1;
                  if (singleMonth) {
                    singleMonth.status = 'paid';
                    singleMonth.date = todayStr;
                    singleMonth.ref = ref;
                    newlyPaidIdx = state.duesMonths.indexOf(singleMonth);
                    const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
                    if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) nextUp.status = 'due';
                  } else {
                    state.duesMonths.forEach((m, idx) => {
                      if (m.status === 'due') { m.status = 'paid'; m.date = todayStr; m.ref = ref; newlyPaidIdx = idx; }
                    });
                    const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
                    if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) nextUp.status = 'due';
                    state.extraDuesItems.forEach((x) => { x.paid = true; });
                  }
                  state.receipts.unshift({
                    date: todayStr,
                    ref,
                    amount: info.total,
                    label: info.headline,
                    channel: `GCash · ${rawNum}`
                  });
                  renderDues(newlyPaidIdx);
                }, 260);
              });
            }, 460);
          });
        }, { sheet: true });
      }

      function renderDues(animateIdx) {
        const info = computePendingDues();
        document.getElementById('dues-active-month').textContent = info.headline;
        document.getElementById('dues-total-amount').textContent = `${PESO}${info.total.toFixed(2)}`;

        const stepper = document.getElementById('dues-stepper');
        const allPaid = state.duesMonths.every((m) => m.status === 'paid');
        stepper.classList.toggle('is-all-paid', allPaid);
        stepper.innerHTML = '';

        state.duesMonths.forEach((m, idx) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `dues-step ${m.status === 'paid' ? 'is-paid' : (m.status === 'due' ? 'is-due' : '')}`;
          btn.innerHTML = `
            <span class="dues-step__node">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>
            </span>
            <span class="dues-step__label">${m.key}</span>
          `;
          btn.addEventListener('click', () => {
            if (m.status === 'paid') {
              openOkConfirm(`${m.full} Council Due`, `Status: Paid<br/>Amount: ${PESO}${m.amount.toFixed(2)} (${m.ref || 'Verified'})`, '');
            } else {
              openGcashCheckout(m);
            }
          });
          stepper.appendChild(btn);
          if (idx < state.duesMonths.length - 1) {
            const seg = document.createElement('span');
            const isPaidSeg = m.status === 'paid';
            seg.className = `dues-step__seg ${isPaidSeg && animateIdx !== idx ? 'is-paid' : ''}`;
            seg.setAttribute('aria-hidden', 'true');
            const fill = document.createElement('span');
            fill.className = 'dues-step__seg-fill';
            if (allPaid) fill.style.transitionDelay = `${180 + idx * 70}ms`;
            seg.appendChild(fill);
            stepper.appendChild(seg);
            if (isPaidSeg && animateIdx === idx) {
              requestAnimationFrame(() => requestAnimationFrame(() => seg.classList.add('is-paid')));
            }
          }
        });

        const rList = document.getElementById('dues-receipts-list');
        rList.innerHTML = '';
        if (state.receipts.length === 0) {
          rList.innerHTML = '<div class="receipt-empty">No receipts yet.<br/>Tap <strong>Pay with GCash</strong> to record a payment.</div>';
          return;
        }
        state.receipts.slice(0, 6).forEach((r) => {
          const row = document.createElement('button');
          row.type = 'button';
          row.className = 'receipt-row';
          row.innerHTML = `
            <span class="receipt-row__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3Z"/><path d="M9 8h6M9 12h6M9 15.5h4"/>
              </svg>
            </span>
            <div class="receipt-row__body">
              <div class="receipt-row__date">${r.date}</div>
              <div class="receipt-row__ref">Ref: ${r.ref}</div>
            </div>
            <span class="receipt-row__amt">${PESO}${r.amount.toFixed(2)}</span>
            <svg class="receipt-row__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
          `;
          row.addEventListener('click', () => {
            openOkConfirm('Payment Receipt', `${r.label}<br/><strong>${PESO}${r.amount.toFixed(2)}</strong> · ${r.channel}<br/>Ref: ${r.ref} · ${r.date}`, '');
          });
          rList.appendChild(row);
        });
      }

      document.getElementById('open-gcash-popup').addEventListener('click', () => openGcashCheckout(null));
      renderDues(-1);

      /* ==========================================================
         HOME: REAL DATE (2), INLINE CALENDAR (3 & E), SEARCH (5)
         ========================================================== */
      const todayReal = new Date();
      const homeDateEl = document.getElementById('home-real-date');
      if (homeDateEl) {
        homeDateEl.textContent = todayReal.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
      }
      document.querySelectorAll('.js-real-date-short').forEach((el) => {
        el.textContent = formatRealDateShort(todayReal);
      });

      function getScheduleRowsForDate(dateObj) {
        const dow = dateObj.getDay(); // 0=Sun..6=Sat
        if (Array.isArray(state.schedules) && state.schedules.length) {
          return state.schedules
            .filter((c) => Number(c.day_of_week) === dow)
            .map((c) => ({
              time: (c.time_range || '').split('–')[0].trim(),
              subject: c.subject,
              meta: `${c.time_range} · ${c.room}${c.teacher ? ' · ' + c.teacher : ''}`
            }));
        }
        return CLASS_SCHEDULE
          .filter((c) => c.days.includes(dow))
          .map((c) => ({
            time: (c.time || '').split('-')[0].trim(),
            subject: c.subject,
            meta: `${c.time} · ${c.room}`
          }));
      }

      const calShell = document.getElementById('home-cal-shell');
      const weekStripEl = document.getElementById('home-week-strip');
      const inlineCalPanel = document.getElementById('inline-cal-panel');
      const inlineCalMonth = document.getElementById('inline-cal-month');
      const inlineCalGrid = document.getElementById('inline-cal-grid');
      const inlineCalSched = document.getElementById('inline-cal-sched');
      const calActivePill = document.getElementById('cal-active-pill');
      let selectedCalDate = new Date(todayReal.getFullYear(), todayReal.getMonth(), todayReal.getDate());

      // Wrap inline-cal-panel children in .inline-cal-inner for smooth CSS grid-template-rows stretch
      if (inlineCalPanel && !inlineCalPanel.querySelector('.inline-cal-inner')) {
        const inner = document.createElement('div');
        inner.className = 'inline-cal-inner';
        while (inlineCalPanel.firstChild) inner.appendChild(inlineCalPanel.firstChild);
        inlineCalPanel.appendChild(inner);
      }

      function sameDay(a, b) {
        return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
      }

      function renderWeekStrip() {
        if (!weekStripEl) return;
        weekStripEl.innerHTML = '';
        const dow = todayReal.getDay();
        const mondayOffset = dow === 0 ? -6 : 1 - dow;
        const dows = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
        for (let i = 0; i < 7; i++) {
          const d = new Date(todayReal.getFullYear(), todayReal.getMonth(), todayReal.getDate() + mondayOffset + i);
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `week-day ${sameDay(d, selectedCalDate) ? 'is-today' : ''}`;
          btn.innerHTML = `<span class="week-day__dow">${dows[i]}</span><span class="week-day__num">${d.getDate()}</span>`;
          btn.addEventListener('click', () => {
            selectedCalDate = d;
            renderWeekStrip();
            openInlineCalendar(d);
          });
          weekStripEl.appendChild(btn);
        }
      }

      function moveCalPillToCell(cellBtn) {
        if (!calActivePill || !cellBtn) return;
        const wrapRect = document.getElementById('inline-cal-grid-wrap').getBoundingClientRect();
        const cellRect = cellBtn.getBoundingClientRect();
        const x = cellRect.left - wrapRect.left + (cellRect.width - 32) / 2;
        const y = cellRect.top - wrapRect.top + (cellRect.height - 32) / 2;
        calActivePill.style.opacity = '1';
        calActivePill.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      }

      function renderInlineSchedule(d) {
        const label = d.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
        const rows = getScheduleRowsForDate(d);
        const countText = rows.length === 0 ? 'Free day' : `${rows.length} ${rows.length === 1 ? 'class' : 'classes'}`;
        inlineCalSched.innerHTML = `
          <div class="inline-cal-sched__head">
            <span class="inline-cal-sched__title">${label}</span>
            <span class="inline-cal-sched__count">${countText}</span>
          </div>
          ${rows.length === 0
            ? '<div class="inline-cal-empty">No classes scheduled for this day.</div>'
            : rows.map((r, idx) => `
                <div class="inline-cal-row" style="animation-delay:${idx * 35}ms;">
                  <span class="inline-cal-row__time"><span class="inline-cal-row__dot" aria-hidden="true"></span>${r.time}</span>
                  <div class="inline-cal-row__body">
                    <div class="inline-cal-row__subj">${r.subject}</div>
                  </div>
                </div>
              `).join('')}
        `;
      }

      function toYmd(d) {
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, '0');
        const day = String(d.getDate()).padStart(2, '0');
        return `${y}-${m}-${day}`;
      }

      const CAMPUS_CALENDAR_EVENTS = [
        { start: '2026-12-30', end: '2026-12-30', tag: 'Holiday', title: 'Rizal Day', detail: 'Regular National Holiday · No Classes' },
        { start: '2026-12-31', end: '2027-01-01', tag: 'Holiday', title: "New Year's Break", detail: "New Year's Eve & New Year's Day · No Classes" },
        { start: '2027-01-18', end: '2027-01-18', tag: 'Midterm', title: 'Midterm Examinations', detail: '2nd Sem Midterm Exams (Jan 18)', midtermOnly: true },
        { start: '2027-01-28', end: '2027-01-30', tag: 'ACLC', title: 'ACLC Ormoc Intramurals', detail: '3-Day Sports, Cultural & House Competitions' },
        { start: '2027-01-30', end: '2027-01-30', tag: 'Evening', title: 'ACLC Socials Night', detail: 'Acquaintance & Socialization Night · 6:00 PM' },
        { start: '2027-02-10', end: '2027-02-10', tag: 'Holiday', title: 'Chinese New Year', detail: 'Special Non-Working Holiday' },
        { start: '2027-02-25', end: '2027-02-25', tag: 'Holiday', title: 'EDSA People Power Anniversary', detail: 'Special Non-Working Holiday' },
        { start: '2027-03-25', end: '2027-03-27', tag: 'Holiday', title: 'Holy Week Break', detail: 'Maundy Thursday to Black Saturday · No Classes' },
        { start: '2027-04-09', end: '2027-04-09', tag: 'Holiday', title: 'Araw ng Kagitingan', detail: 'Regular National Holiday · No Classes' },
        { start: '2027-04-12', end: '2027-04-14', tag: 'Exams', title: 'Final Examinations', detail: '2nd Sem Final Exams · Clearance Required' },
        { start: '2027-04-16', end: '2027-04-16', tag: 'Campus', title: 'End of 2nd Semester', detail: 'Semester Culmination & Recognition Day' },
      ];

      function getCalendarSpanClass(dateObj) {
        const ymd = toYmd(dateObj);
        const dw = dateObj.getDay(); // 0=Sun, 1=Mon..6=Sat
        const colIdx = dw === 0 ? 6 : dw - 1;
        for (const ev of CAMPUS_CALENDAR_EVENTS) {
          if (ev.midtermOnly && !state.isMidterm) continue;
          if (ev.start !== ev.end && ymd >= ev.start && ymd <= ev.end) {
            const cls = ['is-span'];
            if (ymd === ev.start || colIdx === 0) cls.push('is-span-start');
            if (ymd === ev.end || colIdx === 6) cls.push('is-span-end');
            return cls.join(' ');
          }
        }
        return '';
      }

      function getLoginCalendarAnnouncements(dateObj) {
        const ymd = toYmd(dateObj);
        const items = [];
        CAMPUS_CALENDAR_EVENTS.forEach((ev) => {
          if (ev.midtermOnly && !state.isMidterm) return;
          if (ymd >= ev.start && ymd <= ev.end) {
            items.push({ time: ev.tag, subject: ev.title, detail: ev.detail });
          }
        });
        if (sameDay(dateObj, todayReal) && Array.isArray(state.banners) && state.banners.length > 0) {
          state.banners.forEach((b) => {
            const title = (b && (b.title || b.subtitle)) ? String(b.title || b.subtitle).trim() : '';
            if (title) items.push({ time: 'Admin', subject: title, detail: (b.subtitle || '').trim() });
          });
        }
        return items;
      }

      function openCalendarSheet(targetDate) {
        const isOnLogin = !!document.getElementById('screen-signin')?.classList.contains('is-current');
        let activeDate = targetDate || selectedCalDate || todayReal;
        let viewYear = activeDate.getFullYear();
        let viewMonth = activeDate.getMonth();
        const getRows = isOnLogin ? getLoginCalendarAnnouncements : getScheduleRowsForDate;

        openPopup('', '', `
          <div class="sheet-handle" aria-hidden="true"></div>
          <div class="inline-cal-header" style="margin-block-end:0.35rem;">
            <div class="inline-cal-month-nav">
              <button type="button" class="inline-cal-nav-btn" id="sheet-cal-prev" aria-label="Previous month">‹</button>
              <span class="inline-cal-month" id="sheet-cal-month" style="font-size:1rem;"></span>
              <button type="button" class="inline-cal-nav-btn" id="sheet-cal-next" aria-label="Next month">›</button>
            </div>
            <button type="button" class="inline-cal-close" id="sheet-cal-close">Done</button>
          </div>
          <div class="inline-cal-dows" aria-hidden="true">
            <span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span><span>S</span>
          </div>
          <div class="inline-cal-grid-wrap" id="sheet-cal-grid-wrap">
            <span class="cal-active-pill" id="sheet-cal-pill" aria-hidden="true"></span>
            <div class="inline-cal-grid" id="sheet-cal-grid"></div>
          </div>
          <div class="inline-cal-sched" id="sheet-cal-sched"></div>
        `, (root) => {
          const monthLabel = root.querySelector('#sheet-cal-month');
          const grid = root.querySelector('#sheet-cal-grid');
          const wrap = root.querySelector('#sheet-cal-grid-wrap');
          const pill = root.querySelector('#sheet-cal-pill');
          const sched = root.querySelector('#sheet-cal-sched');

          function moveSheetPill(cellBtn) {
            if (!pill || !cellBtn || !wrap) return;
            const wrapRect = wrap.getBoundingClientRect();
            const cellRect = cellBtn.getBoundingClientRect();
            const x = cellRect.left - wrapRect.left + (cellRect.width - 32) / 2;
            const yPos = cellRect.top - wrapRect.top + (cellRect.height - 32) / 2;
            pill.style.opacity = '1';
            pill.style.transform = `translate(${x.toFixed(1)}px, ${yPos.toFixed(1)}px)`;
          }

          function drawSheetSched(d) {
            const label = d.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
            const rows = getRows(d);
            const countText = isOnLogin
              ? (rows.length === 0 ? 'No announcements' : `${rows.length} ${rows.length === 1 ? 'announcement' : 'announcements'}`)
              : (rows.length === 0 ? 'Free day' : `${rows.length} ${rows.length === 1 ? 'class' : 'classes'}`);
            const emptyText = isOnLogin ? 'No announcements for this day.' : 'No classes scheduled for this day.';
            sched.innerHTML = `
              <div class="inline-cal-sched__head">
                <span class="inline-cal-sched__title">${label}</span>
                <span class="inline-cal-sched__count">${countText}</span>
              </div>
              ${rows.length === 0
                ? `<div class="inline-cal-empty">${emptyText}</div>`
                : rows.map((r, idx) => `
                    <div class="inline-cal-row" style="animation-delay:${idx * 35}ms;">
                      <span class="inline-cal-row__time"><span class="inline-cal-row__dot" aria-hidden="true"></span>${r.time}</span>
                      <div class="inline-cal-row__body">
                        <div class="inline-cal-row__subj">${r.subject}</div>
                      </div>
                    </div>
                  `).join('')}
            `;
          }

          function drawMonthGrid() {
            const viewDate = new Date(viewYear, viewMonth, 1);
            monthLabel.textContent = viewDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
            grid.innerHTML = '';
            pill.style.opacity = '0';

            const startOffset = viewDate.getDay() === 0 ? 6 : viewDate.getDay() - 1;
            const daysInMonth = new Date(viewYear, viewMonth + 1, 0).getDate();
            let selectedCell = null;

            for (let i = 0; i < startOffset; i++) {
              const pad = document.createElement('span');
              pad.className = 'cal-cell is-muted';
              grid.appendChild(pad);
            }
            for (let day = 1; day <= daysInMonth; day++) {
              const d = new Date(viewYear, viewMonth, day);
              const cell = document.createElement('button');
              cell.type = 'button';
              const spanCls = getCalendarSpanClass(d);
              cell.className = `cal-cell${spanCls ? ' ' + spanCls : ''}`;
              if (getRows(d).length > 0 && !spanCls) cell.classList.add('has-events');
              if (sameDay(d, todayReal)) cell.classList.add('is-today-ring');
              if (sameDay(d, activeDate)) { cell.classList.add('is-selected'); selectedCell = cell; }
              cell.textContent = String(day);
              cell.addEventListener('click', () => {
                activeDate = d;
                selectedCalDate = d;
                renderWeekStrip();
                grid.querySelectorAll('.cal-cell').forEach((c) => c.classList.remove('is-selected'));
                cell.classList.add('is-selected');
                moveSheetPill(cell);
                drawSheetSched(d);
              });
              grid.appendChild(cell);
            }
            setTimeout(() => { if (selectedCell) moveSheetPill(selectedCell); }, 60);
          }

          root.querySelector('#sheet-cal-prev').addEventListener('click', () => {
            viewMonth -= 1;
            if (viewMonth < 0) { viewMonth = 11; viewYear -= 1; }
            activeDate = new Date(viewYear, viewMonth, 1);
            drawMonthGrid();
            drawSheetSched(activeDate);
          });
          root.querySelector('#sheet-cal-next').addEventListener('click', () => {
            viewMonth += 1;
            if (viewMonth > 11) { viewMonth = 0; viewYear += 1; }
            activeDate = new Date(viewYear, viewMonth, 1);
            drawMonthGrid();
            drawSheetSched(activeDate);
          });

          drawMonthGrid();
          drawSheetSched(activeDate);
          root.querySelector('#sheet-cal-close').addEventListener('click', closePopup);
        }, { sheet: true, sheetClean: true, sheetCal: isOnLogin });
      }

      function openInlineCalendar(targetDate) {
        const y = targetDate.getFullYear();
        const m = targetDate.getMonth();
        inlineCalMonth.textContent = targetDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
        inlineCalGrid.innerHTML = '';

        const firstDay = new Date(y, m, 1);
        const startOffset = firstDay.getDay() === 0 ? 6 : firstDay.getDay() - 1;
        const daysInMonth = new Date(y, m + 1, 0).getDate();
        let selectedCell = null;

        for (let i = 0; i < startOffset; i++) {
          const pad = document.createElement('span');
          pad.className = 'cal-cell is-muted';
          inlineCalGrid.appendChild(pad);
        }
        for (let day = 1; day <= daysInMonth; day++) {
          const d = new Date(y, m, day);
          const cell = document.createElement('button');
          cell.type = 'button';
          cell.className = 'cal-cell';
          if (getScheduleRowsForDate(d).length > 0) cell.classList.add('has-events');
          if (sameDay(d, todayReal)) cell.classList.add('is-today-ring');
          if (sameDay(d, targetDate)) { cell.classList.add('is-selected'); selectedCell = cell; }
          cell.textContent = String(day);
          cell.addEventListener('click', () => {
            selectedCalDate = d;
            renderWeekStrip();
            inlineCalGrid.querySelectorAll('.cal-cell').forEach((c) => c.classList.remove('is-selected'));
            cell.classList.add('is-selected');
            moveCalPillToCell(cell);
            renderInlineSchedule(d);
          });
          inlineCalGrid.appendChild(cell);
        }

        calShell.classList.add('is-expanded');
        inlineCalPanel.setAttribute('aria-hidden', 'false');
        renderInlineSchedule(targetDate);
        setTimeout(() => { if (selectedCell) moveCalPillToCell(selectedCell); }, 60);
      }

      document.querySelectorAll('.js-calendar-sheet-btn').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          openCalendarSheet(selectedCalDate);
        });
      });

      document.getElementById('inline-cal-close').addEventListener('click', () => {
        calShell.classList.remove('is-expanded');
        inlineCalPanel.setAttribute('aria-hidden', 'true');
      });

      renderWeekStrip();

      /* Item 5: Working Search with "No results" */
      const searchInput = document.getElementById('portal-search-input');
      const searchResultsBox = document.getElementById('search-results-box');

      function buildSearchIndex() {
        const items = [
          { title: 'Grades & Schedule', sub: 'Academics', screen: 'screen-grades', action: () => showScreen('screen-grades', true) },
          { title: 'Student ID & QR', sub: 'ID Card', screen: 'screen-student-id', action: () => showScreen('screen-student-id', true) },
          { title: 'Requirements', sub: 'Upload documents', screen: 'screen-requirements', action: () => showScreen('screen-requirements', true) },
          { title: 'Council Dues', sub: 'GCash & receipts', screen: 'screen-dues', action: () => showScreen('screen-dues', true) },
          { title: 'Profile & Appearance', sub: 'Settings & Theme', screen: 'screen-profile', action: () => showScreen('screen-profile', true) },
          { title: 'Quizzes & Practice', sub: 'Academics', action: () => launchSubpanelByKey('quizzes') },
          { title: 'Attendance Record', sub: 'Academics', action: () => launchSubpanelByKey('attendance') },
          { title: 'Midterm Examinations', sub: 'Jan 18', action: () => launchSubpanelByKey('exams') }
        ];
        CLASS_SCHEDULE.forEach((c) => {
          items.push({ title: c.subject, sub: `${c.group} · ${c.time} · ${c.room}`, action: () => showScreen('screen-grades', true) });
        });
        state.requirements.forEach((r) => {
          items.push({ title: r.name, sub: r.submitted ? 'Submitted' : 'Missing', action: () => showScreen('screen-requirements', true) });
        });
        return items;
      }

      function runPortalSearch(rawQuery) {
        const q = (rawQuery || '').trim().toLowerCase();
        if (!q) {
          searchResultsBox.classList.remove('is-open');
          searchResultsBox.innerHTML = '';
          return;
        }
        const matches = buildSearchIndex().filter((it) =>
          it.title.toLowerCase().includes(q) || it.sub.toLowerCase().includes(q)
        ).slice(0, 6);

        searchResultsBox.innerHTML = '';
        if (matches.length === 0) {
          searchResultsBox.innerHTML = '<div class="search-no-results">No results</div>';
        } else {
          matches.forEach((m) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'search-result-item';
            btn.innerHTML = `<span>${m.title}</span><small>${m.sub}</small>`;
            btn.addEventListener('click', () => {
              searchResultsBox.classList.remove('is-open');
              searchInput.value = '';
              if (m.screen) openFromShortcut(m.screen, btn); else m.action();
            });
            searchResultsBox.appendChild(btn);
          });
        }
        searchResultsBox.classList.add('is-open');
      }

      searchInput.addEventListener('input', () => runPortalSearch(searchInput.value));
      document.getElementById('portal-search-form').addEventListener('submit', (e) => {
        e.preventDefault();
        runPortalSearch(searchInput.value);
      });

      /* ==========================================================
         PROFILE: INLINE EDIT CONFIRM (14, 15, H, I) & PHOTO FLY-IN (16, N)
         ========================================================== */
      function makeInitialsAvatarSvg(fullName) {
        const parts = String(fullName || 'Juan Dela Cruz').trim().split(/\s+/).filter(Boolean);
        const initials = (parts.length >= 2 ? parts[0][0] + parts[1][0] : (parts[0] || 'JD').slice(0, 2)).toUpperCase();
        return 'data:image/svg+xml;base64,' + btoa(
          `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">` +
          `<circle cx="50" cy="50" r="50" fill="#0a1f44"/>` +
          `<text x="50" y="54" text-anchor="middle" dominant-baseline="middle" font-family="Plus Jakarta Sans,system-ui,sans-serif" font-weight="800" font-size="38" letter-spacing="1" fill="#ffffff">${initials}</text>` +
          `</svg>`
        );
      }

      function applyAvatarToImg(img, src) {
        const fallback = makeInitialsAvatarSvg(state.student.full || 'Juan Dela Cruz');
        img.onerror = () => {
          img.onerror = null;
          img.src = fallback;
        };
        img.src = src || fallback;
      }

      function syncProfileDOM() {
        document.querySelectorAll('.js-student-first').forEach((el) => { el.textContent = state.student.first; });
        document.querySelectorAll('.js-student-full').forEach((el) => { el.textContent = state.student.full; });
        document.querySelectorAll('.js-email-val').forEach((el) => { el.textContent = state.student.email; });
        document.querySelectorAll('.js-phone-val').forEach((el) => { el.textContent = state.student.phone; });
        document.querySelectorAll('.js-address-val').forEach((el) => { el.textContent = state.student.address; });
        document.querySelectorAll('.js-guardian-val').forEach((el) => { el.textContent = state.student.guardian; });
        document.querySelectorAll('.user-greet__avatar, .profile-hero-card__avatar, .sid-id-avatar-overlay').forEach((img) => {
          applyAvatarToImg(img, state.student.avatar);
        });
      }

      // Neat navy circle with white initials ("JD") replacing blue person icon
      const PRESET_AVATARS = [
        { label: 'Default', src: ORIGINAL_AVATAR_SRC },
        { label: 'JD', src: makeInitialsAvatarSvg('Juan Dela Cruz') },
        { label: 'Gold', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="#e6a800"/><text x="50" y="54" text-anchor="middle" dominant-baseline="middle" font-family="Plus Jakarta Sans,system-ui,sans-serif" font-weight="800" font-size="38" fill="#0a1f44">JD</text></svg>') },
        { label: 'Slate', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="#1e293b"/><text x="50" y="54" text-anchor="middle" dominant-baseline="middle" font-family="Plus Jakarta Sans,system-ui,sans-serif" font-weight="800" font-size="38" fill="#ffffff">JD</text></svg>') }
      ];

      const photoInput = document.getElementById('profile-photo-input');
      photoInput.addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          state.student.avatar = String(reader.result);
          syncProfileDOM();
        };
        reader.readAsDataURL(file);
        e.target.value = '';
      });

      function flyAvatarToProfile(sourceImg, newSrc) {
        const targetImg = document.querySelector('#screen-profile .profile-hero-card__avatar');
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!sourceImg || !targetImg || reduced) {
          state.student.avatar = newSrc;
          syncProfileDOM();
          closePopup();
          return;
        }
        const sRect = sourceImg.getBoundingClientRect();
        const tRect = targetImg.getBoundingClientRect();
        const clone = document.createElement('img');
        clone.src = newSrc;
        clone.className = 'flying-avatar-clone';
        clone.style.left = `${sRect.left}px`;
        clone.style.top = `${sRect.top}px`;
        clone.style.width = `${sRect.width}px`;
        clone.style.height = `${sRect.height}px`;
        document.body.appendChild(clone);
        closePopup();
        requestAnimationFrame(() => {
          clone.style.transform = `translate(${(tRect.left - sRect.left).toFixed(1)}px, ${(tRect.top - sRect.top).toFixed(1)}px)`;
          clone.style.width = `${tRect.width}px`;
          clone.style.height = `${tRect.height}px`;
        });
        setTimeout(() => {
          state.student.avatar = newSrc;
          syncProfileDOM();
          clone.remove();
        }, 410);
      }

      function openChangePhotoModal() {
        openPopup('Change Photo', '', `
          <div class="avatar-swatch-grid">
            ${PRESET_AVATARS.map((p, i) => `
              <button type="button" class="avatar-swatch" data-preset="${i}">
                <img src="${p.src}" alt="${p.label}" />
                <span>${p.label}</span>
              </button>
            `).join('')}
          </div>
          <button type="button" class="bento-action-btn bento-action-btn--blue" id="upload-device-photo">Upload from Device</button>
        `, (root) => {
          root.querySelector('#upload-device-photo').addEventListener('click', () => {
            closePopup();
            photoInput.click();
          });
          root.querySelectorAll('[data-preset]').forEach((b) => {
            b.addEventListener('click', () => {
              const p = PRESET_AVATARS[Number(b.getAttribute('data-preset'))];
              flyAvatarToProfile(b.querySelector('img'), p.src);
            });
          });
        }, { sheet: true });
      }

      document.querySelectorAll('.js-change-photo').forEach((el) => el.addEventListener('click', openChangePhotoModal));

      /* Items 14 & 15 + Micro-animations H & I: Inline Confirm -> Inline Field -> Save Circle Check */
      const infoCard = document.getElementById('profile-student-info-card');
      function clearInlineDrawers() {
        if (!infoCard) return;
        infoCard.querySelectorAll('.inline-row-drawer').forEach((d) => d.remove());
      }

      function morphSaveAndFinish(saveBtn, onDone) {
        saveBtn.disabled = true;
        saveBtn.classList.add('btn-morph-circle', 'is-checking');
        saveBtn.innerHTML = `<svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>`;
        setTimeout(onDone, 360);
      }

      function openInlineRowEdit(row) {
        const field = row.getAttribute('data-field');
        const label = row.getAttribute('data-label');
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <label class="bento-field-label" style="margin:0;">${label}</label>
          <input class="bento-input" type="text" value="${state.student[field] || ''}" />
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-inline-save">Save</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-inline-cancel">Cancel</button>
          </div>
        `;
        row.insertAdjacentElement('afterend', drawer);
        const inp = drawer.querySelector('input');
        inp.focus();
        drawer.querySelector('.js-inline-cancel').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-inline-save').addEventListener('click', (e) => {
          const val = (inp.value || '').trim();
          if (val) { state.student[field] = val; syncProfileDOM(); }
          morphSaveAndFinish(e.currentTarget, () => {
            drawer.classList.add('is-shrinking');
            setTimeout(() => drawer.remove(), 170);
          });
        });
      }

      function openInlineAllRowsEdit() {
        clearInlineDrawers();
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <label class="bento-field-label" style="margin:0;">Email</label>
          <input class="bento-input" data-f="email" value="${state.student.email}" />
          <label class="bento-field-label" style="margin:0;">Phone</label>
          <input class="bento-input" data-f="phone" value="${state.student.phone}" />
          <label class="bento-field-label" style="margin:0;">Address</label>
          <input class="bento-input" data-f="address" value="${state.student.address}" />
          <label class="bento-field-label" style="margin:0;">Guardian</label>
          <input class="bento-input" data-f="guardian" value="${state.student.guardian}" />
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-all-save">Save</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-all-cancel">Cancel</button>
          </div>
        `;
        infoCard.appendChild(drawer);
        drawer.querySelector('.js-all-cancel').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-all-save').addEventListener('click', (e) => {
          drawer.querySelectorAll('input[data-f]').forEach((inp) => {
            const v = (inp.value || '').trim();
            if (v) state.student[inp.getAttribute('data-f')] = v;
          });
          syncProfileDOM();
          morphSaveAndFinish(e.currentTarget, () => {
            drawer.classList.add('is-shrinking');
            setTimeout(() => drawer.remove(), 170);
          });
        });
      }

      function askInlineEditConfirm(anchorEl, onYes) {
        clearInlineDrawers();
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <div class="inline-row-drawer__q">Are you sure you want to edit?</div>
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-confirm-yes">Yes</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-confirm-no">Cancel</button>
          </div>
        `;
        if (anchorEl) anchorEl.insertAdjacentElement('afterend', drawer);
        else infoCard.prepend(drawer);

        drawer.querySelector('.js-confirm-no').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-confirm-yes').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => { drawer.remove(); onYes(); }, 165);
        });
      }

      document.querySelectorAll('.js-edit-info').forEach((row) => {
        row.addEventListener('click', () => askInlineEditConfirm(row, () => openInlineRowEdit(row)));
      });

      document.getElementById('edit-profile-btn').addEventListener('click', () => {
        askInlineEditConfirm(null, openInlineAllRowsEdit);
      });

      /* Sign-In Hamburger Left Sidepanel (FAQs + Who to Approach) & Forgot Password */
      const loginSideDrawer = document.getElementById('login-side-drawer');
      const loginSideBackdrop = document.getElementById('login-side-backdrop');
      const loginSideBody = document.getElementById('login-side-body');
      const loginSideClose = document.getElementById('login-side-close');

      function closeLoginSideDrawer() {
        if (loginSideDrawer) {
          loginSideDrawer.classList.remove('is-open');
          loginSideDrawer.setAttribute('aria-hidden', 'true');
        }
        if (loginSideBackdrop) loginSideBackdrop.classList.remove('is-open');
      }

      function openLoginSideDrawer() {
        const contacts = (Array.isArray(state.campusContacts) && state.campusContacts.length)
          ? state.campusContacts
          : [
              { role: 'Registrar & Enrollment', name: 'Ms. Elena Santos', place: 'Registrar Window 1 · Mon–Sat' },
              { role: 'MIS / Portal Support', name: 'Mr. Marco Villanueva', place: 'MIS Office, Rm 102' },
              { role: 'Cashier & Council Dues', name: 'Ms. Carla Mendoza', place: 'Finance Counter · Ground Floor' },
              { role: 'BSIT Student Council', name: 'Mr. Kevin Bautista', place: 'Student Lounge · 2nd Floor' },
            ];
        if (loginSideBody) {
          loginSideBody.innerHTML = `
            <div>
              <div class="login-side-sec-title">Frequently Asked Questions</div>
              <div class="login-faq-item">
                <div class="login-faq-item__q">How do I get my Student ID &amp; password?</div>
                <div class="login-faq-item__a">Accounts are issued by the Admin / MIS office using your Student ID and campus email.</div>
              </div>
              <div class="login-faq-item">
                <div class="login-faq-item__q">I forgot my password. What should I do?</div>
                <div class="login-faq-item__a">Tap <strong>Forgot password?</strong> on the Sign in card, enter your email, and tap <strong>Contact Admin</strong>.</div>
              </div>
              <div class="login-faq-item">
                <div class="login-faq-item__q">Where do I check Midterm &amp; exam dates?</div>
                <div class="login-faq-item__a">Tap the calendar or bell icon on the Sign in card for public campus announcements.</div>
              </div>
            </div>
            <div>
              <div class="login-side-sec-title">Who to Approach</div>
              <div style="display:flex;flex-direction:column;gap:0.48rem;">
                ${contacts.map((c) => `
                  <div class="login-contact-row">
                    <span class="login-contact-row__role">${c.role || ''}</span>
                    <span class="login-contact-row__name">${c.name || ''}</span>
                    <span class="login-contact-row__place">${c.place || ''}</span>
                  </div>
                `).join('')}
              </div>
            </div>
          `;
        }
        if (loginSideBackdrop) loginSideBackdrop.classList.add('is-open');
        if (loginSideDrawer) {
          loginSideDrawer.classList.add('is-open');
          loginSideDrawer.setAttribute('aria-hidden', 'false');
        }
      }

      document.getElementById('signin-menu-btn').addEventListener('click', openLoginSideDrawer);
      if (loginSideClose) loginSideClose.addEventListener('click', closeLoginSideDrawer);
      if (loginSideBackdrop) loginSideBackdrop.addEventListener('click', closeLoginSideDrawer);

      document.addEventListener('click', (e) => {
        if (!e.target.closest('#forgot-pw-btn')) return;
        openPopup('', '', `
          <div class="sheet-handle" aria-hidden="true"></div>
          <h3 class="alert-popup-title" style="text-align:start;font-size:1.08rem;">Forgot Password</h3>
          <p class="alert-popup-msg" style="text-align:start;margin-block:0.15rem 0.65rem;">Enter your email address so the Admin can reset your account.</p>
          <form id="reset-pw-form" style="display:flex;flex-direction:column;gap:0.65rem;">
            <input class="bento-input" id="rst-id" type="email" placeholder="Enter your email (e.g. juan@aclc.edu.ph)" required />
            <button type="submit" class="forgot-contact-btn" id="forgot-contact-btn"><span>Contact Admin</span></button>
          </form>
        `, (root) => {
          const form = root.querySelector('#reset-pw-form');
          const btn = root.querySelector('#forgot-contact-btn');
          const btnSpan = btn.querySelector('span');
          form.addEventListener('submit', async (ev) => {
            ev.preventDefault();
            if (btn.classList.contains('is-waiting')) return;
            const contactVal = (root.querySelector('#rst-id').value || '').trim();
            if (!contactVal) return;
            if (typeof apiPost === 'function') {
              apiPost('/api/forgot-password', { contact: contactVal });
            }
            btn.classList.add('is-waiting');
            btnSpan.textContent = 'Wait response';
          });
        }, { sheet: true, sheetClean: true });
      });

      const pwBtn = document.getElementById('toggle-pw');
      const pwInput = document.getElementById('password-input');
      if (pwBtn && pwInput) {
        pwBtn.addEventListener('click', () => { pwInput.type = pwInput.type === 'password' ? 'text' : 'password'; });
      }

      document.getElementById('signin-form').addEventListener('submit', (e) => {
        e.preventDefault();
        const sidVal = (document.getElementById('student-id-input').value || '').trim().toLowerCase();
        const pwVal = (document.getElementById('password-input').value || '').trim();
        if (sidVal === 'admin' && pwVal === 'ICT*UN1T') activateTeacherAdmin();
        else showScreen('screen-home');
      });

      document.getElementById('logout-btn').addEventListener('click', () => {
        state.isAdminSession = false;
        document.body.classList.remove('is-admin-session');
        showScreen('screen-signin');
      });
      document.getElementById('reopen-teacher-panel').addEventListener('click', () => activateTeacherAdmin());

      /* ==========================================================
         DEDICATED SUB-PANELS (4 Distinct Settings Panels + Teacher Sim)
         ========================================================== */
      function activateTeacherAdmin() {
        state.isAdminSession = true;
        document.body.classList.add('is-admin-session');
        openSubpanel('Teacher & Council Simulator', 'ADMIN1234', '', (container) => renderTeacherSimulator(container));
      }

      function renderTeacherSimulator(container) {
        const duesInfo = computePendingDues();
        const subReqs = state.requirements.filter((r) => r.submitted).length;
        container.innerHTML = `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">⚡</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">Faculty &amp; Council Simulation</div>
              <div class="bento-dark-strip__sub">Every change updates Juan's Student Portal live</div>
            </div>
            <span class="bento-dark-strip__tag">LIVE</span>
          </div>
          <div class="bento-grid">
            <div class="bento-tile bento-tile--sky" style="cursor:default;">
              <span class="bento-tile__icon">${PESO}</span>
              <div class="bento-tile__title">Dues: ${PESO}${duesInfo.total.toFixed(0)}</div>
              <div class="bento-tile__sub">${duesInfo.monthDue.length + duesInfo.extraDue.length} active unpaid item(s)</div>
            </div>
            <div class="bento-tile bento-tile--lime" style="cursor:default;">
              <span class="bento-tile__icon">★</span>
              <div class="bento-tile__title">${state.activeBars.length + state.subjectQueue.length} Subjects</div>
              <div class="bento-tile__sub">Reqs: ${subReqs}/${state.requirements.length} · Quizzes: ${state.quizzes.filter(q => !q.done).length}</div>
            </div>
          </div>
          <div class="bento-form-card">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <strong style="font-size:0.84rem;">1. Council Dues Controls</strong>
              <span style="font-size:0.68rem;color:#0d5bd9;font-weight:700;">Total Due: ${PESO}${duesInfo.total.toFixed(2)}</span>
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-dues-label" value="FEB 2027 COUNCIL FEE" placeholder="Fee Label" />
              <input class="bento-input" id="sim-dues-amt" type="number" min="10" step="5" value="50" style="max-inline-size:5.8rem;" />
              <input class="bento-input" id="sim-dues-qty" type="number" min="1" max="10" value="1" style="max-inline-size:4.4rem;" />
            </div>
            <div class="bento-input-row">
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-add-dues-btn" style="flex:1;">+ Add Council Due(s)</button>
              <button type="button" class="bento-action-btn bento-action-btn--lime" id="sim-mark-cash-btn">Mark All Paid</button>
            </div>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">2. Publish Grade to Progress Chart</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-sub-name" value="Mobile Dev" />
              <input class="bento-input" id="sim-sub-score" type="number" min="65" max="100" value="95" style="max-inline-size:5.2rem;" />
            </div>
            <button type="button" class="bento-action-btn" id="sim-push-grade-btn">Push Subject to Progress Queue</button>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">3. Toggle Requirement Clearance (${subReqs} of ${state.requirements.length})</strong>
            <div>
              ${state.requirements.map((r, idx) => `
                <div class="toggle-row">
                  <span>${r.name}</span>
                  <button type="button" class="pill-switch ${r.submitted ? 'is-on' : ''}" data-req-toggle="${idx}" aria-label="Toggle ${r.name}"></button>
                </div>
              `).join('')}
            </div>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">4. What's My Grade? (Random Demo)</strong>
            <div style="font-size:0.74rem;color:#5a6b86;">Check a random grade preview for any subject (demo only).</div>
            <div class="bento-input-row">
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-whats-grade-btn" style="flex:1;">What's my grade?</button>
              <button type="button" class="bento-action-btn" id="sim-clear-all-btn" style="background:#ffeae6;color:#b83227;border:1px solid #f5c2ba;">Clear all simulation</button>
            </div>
          </div>
        `;
        container.querySelector('#sim-add-dues-btn').addEventListener('click', () => {
          const lbl = (container.querySelector('#sim-dues-label').value || 'COUNCIL FEE').trim().toUpperCase();
          const amt = Math.max(5, Number(container.querySelector('#sim-dues-amt').value) || 50);
          const qty = Math.max(1, Math.min(12, Number(container.querySelector('#sim-dues-qty').value) || 1));
          for (let i = 0; i < qty; i++) {
            const upMonth = state.duesMonths.find((m) => m.status === 'upcoming');
            if (upMonth) { upMonth.status = 'due'; upMonth.amount = amt; }
            else state.extraDuesItems.push({ label: qty > 1 ? `${lbl} #${i + 1}` : lbl, amount: amt, paid: false });
          }
          renderDues();
          renderTeacherSimulator(container);
        });
        container.querySelector('#sim-mark-cash-btn').addEventListener('click', () => {
          const info = computePendingDues();
          if (info.total > 0) {
            const ref = '#0' + Math.floor(31000 + Math.random() * 8000);
            state.duesMonths.forEach((m) => { if (m.status === 'due') { m.status = 'paid'; m.date = 'Dec 30, 2026'; m.ref = ref; } });
            state.extraDuesItems.forEach((x) => { x.paid = true; });
            state.receipts.unshift({ date: 'Dec 30, 2026', ref, amount: info.total, label: 'Cash Cleared by Teacher/Council', channel: 'Cash · Council' });
            renderDues();
            renderTeacherSimulator(container);
          }
        });
        container.querySelector('#sim-push-grade-btn').addEventListener('click', () => {
          const name = (container.querySelector('#sim-sub-name').value || 'Elective').trim();
          const score = Math.max(60, Math.min(100, Number(container.querySelector('#sim-sub-score').value) || 92));
          const tones = ['blue', 'yellow', 'coral'];
          state.subjectQueue.unshift({ id: 't' + Date.now(), subject: name, score, tone: tones[(state.subjectQueue.length + state.activeBars.length) % 3] });
          state.nextPhaseIsAdd = true;
          stepProgressCycle();
          renderTeacherSimulator(container);
        });
        container.querySelectorAll('[data-req-toggle]').forEach((sw) => {
          sw.addEventListener('click', () => {
            const idx = Number(sw.getAttribute('data-req-toggle'));
            state.requirements[idx].submitted = !state.requirements[idx].submitted;
            renderRequirements(true, state.requirements[idx].submitted ? state.requirements[idx].id : null);
            renderTeacherSimulator(container);
          });
        });
        container.querySelector('#sim-whats-grade-btn').addEventListener('click', () => {
          const allSubs = [...state.activeBars, ...state.subjectQueue];
          const pick = allSubs.length ? allSubs[Math.floor(Math.random() * allSubs.length)] : { subject: 'Data Structures' };
          const randScore = Math.floor(80 + Math.random() * 19); // 80-98
          const remark = randScore >= 95 ? 'Excellent (1.00)' : randScore >= 90 ? 'Very Good (1.25)' : randScore >= 85 ? 'Good (1.75)' : 'Passed (2.00)';
          openOkConfirm(
            "What's My Grade?",
            `<strong>${pick.subject}</strong><br/>Random Demo Grade: <strong>${randScore}</strong><br/>Standing: ${remark}`,
            'RANDOM'
          );
        });
        container.querySelector('#sim-clear-all-btn').addEventListener('click', () => {
          state.duesMonths.forEach((m, i) => {
            m.status = i < 3 ? 'paid' : (i === 3 ? 'due' : 'upcoming');
            if (m.status === 'due') m.amount = 50;
          });
          state.extraDuesItems = [];
          state.receipts = [];
          state.requirements.forEach((r) => { r.submitted = false; });
          state.quizzes.forEach((q) => { q.done = false; });
          renderDues();
          renderRequirements(false, null);
          syncQuizCounters();
          renderTeacherSimulator(container);
          openOkConfirm('Simulation Cleared', 'All simulated dues, receipts, requirements, and quiz statuses have been reset.', 'RESET');
        });
      }

      function syncQuizCounters() {
        const pending = state.quizzes.filter((q) => !q.done);
        const subEl = document.getElementById('home-quizzes-sub');
        if (subEl) subEl.textContent = pending.length === 0 ? 'All done!' : `${pending.length} to take`;
      }

      function launchSubpanelByKey(key) {
        if (key === 'notifications') {
          openSubpanel('Notifications', `${state.notifications.length} NEW`, state.notifications.map((n, i) => `
            <div class="bento-tile ${i === 0 ? 'bento-tile--lime' : (i === 1 ? 'bento-tile--sky' : 'bento-tile--peach')}" style="cursor:default;">
              <div style="display:flex;justify-content:space-between;font-size:0.65rem;font-weight:700;"><span>ACLC PORTAL</span><span>${n.time}</span></div>
              <div class="bento-tile__title">${n.title}</div>
              <div class="bento-tile__sub">${n.detail}</div>
            </div>
          `).join(''));
        } else if (key === 'quizzes') {
          openSubpanel('Quizzes & Practice', 'ACADEMICS', '', (container) => {
            function drawQuizzes() {
              container.innerHTML = state.quizzes.map((q, idx) => `
                <div class="bento-form-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.84rem;">${q.subject}</strong>
                    <span style="font-size:0.68rem;font-weight:800;color:${q.done ? 'var(--green-ok)' : '#0d5bd9'};">${q.done ? 'Completed' : 'Due ' + q.due}</span>
                  </div>
                  <div style="font-size:0.74rem;color:var(--ink-muted);">${q.title}</div>
                  <button type="button" class="bento-action-btn ${q.done ? '' : 'bento-action-btn--lime'}" data-take-quiz="${idx}">${q.done ? 'Retake Practice' : 'Start Quiz Now'}</button>
                </div>
              `).join('');
              container.querySelectorAll('[data-take-quiz]').forEach((b) => {
                b.addEventListener('click', () => {
                  const q = state.quizzes[Number(b.getAttribute('data-take-quiz'))];
                  q.done = true; syncQuizCounters(); drawQuizzes();
                  openOkConfirm('Quiz Submitted', `Completed ${q.subject} — ${q.title}.`, 'DONE');
                });
              });
            }
            drawQuizzes();
          });
        } else if (key === 'attendance') {
          openSubpanel('Attendance Record', `${state.attendancePct}%`, `
            <div class="bento-grid">
              <div class="bento-tile bento-tile--lime" style="cursor:default;"><span class="bento-tile__icon">✓</span><div class="bento-tile__title">42 Present</div><div class="bento-tile__sub">Gate QR scans</div></div>
              <div class="bento-tile bento-tile--peach" style="cursor:default;"><span class="bento-tile__icon">!</span><div class="bento-tile__title">3 Excused</div><div class="bento-tile__sub">0 unexcused</div></div>
            </div>
            <div class="bento-form-card">
              <div class="toggle-row"><span>Data Comm &amp; Networking 1</span><span style="color:var(--green-ok);">95%</span></div>
              <div class="toggle-row"><span>Human Computer Interaction</span><span style="color:var(--green-ok);">92%</span></div>
              <div class="toggle-row"><span>Data Structures &amp; Algorithms</span><span style="color:var(--green-ok);">96%</span></div>
              <div class="toggle-row"><span>Calculus-Based Physics 1</span><span style="color:var(--green-ok);">91%</span></div>
            </div>
          `);
        } else if (key === 'gradeslip') {
          const allSubs = state.activeBars.concat(state.subjectQueue.slice(0, 4));
          openSubpanel('2nd Sem Grade Slip', 'GWA 90', `
            <div class="bento-form-card">
              ${allSubs.map((s) => `<div class="toggle-row"><span>${s.subject}</span><span style="color:#0d5bd9;font-weight:800;">${s.score}</span></div>`).join('')}
            </div>
          `);
        } else if (key === 'exams') {
          openSubpanel('Midterm Examinations', 'JAN 18', `
            <div class="bento-form-card">
              <div class="toggle-row"><span>Jan 18 · Data Comm &amp; Net 1</span><span>8:00 AM · B404</span></div>
              <div class="toggle-row"><span>Jan 18 · Data Analysis</span><span>1:00 PM · C106</span></div>
              <div class="toggle-row"><span>Jan 19 · Data Structures</span><span>10:30 AM · SLAB 2</span></div>
              <div class="toggle-row"><span>Jan 20 · Calculus-Based Physics 1</span><span>2:30 PM · C106</span></div>
            </div>
          `);
        } else if (key === 'cash-council') {
          const info = computePendingDues();
          openSubpanel('Council Cash Verification', 'SSC PASS', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">${PESO}</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">Show to SSC Treasurer</div>
                <div class="bento-dark-strip__sub">${state.student.full} · Amount: ${PESO}${info.total.toFixed(2)}</div>
              </div>
              <span class="bento-dark-strip__tag">CASH</span>
            </div>
            <div style="inline-size:11.5rem;block-size:11.5rem;margin:0.2rem auto;padding:0.6rem;background:#fff;border-radius:1rem;border:1.5px solid #dce5f4;">${window.__ACLC_ASSETS__.QR_SVG}</div>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="cash-ok-btn">OK</button>
          `, (root) => root.querySelector('#cash-ok-btn').addEventListener('click', () => openOkConfirm('Cash Pass Ready', 'Present this pass at the Student Council Office to record payment.', 'OK')));
        } else if (key === 'settings-notif') {
          openSubpanel('Notifications', 'ALERTS', '', (container) => {
            const rows = [
              ['examAlerts', 'Midterm & Quiz Push Alerts'],
              ['duesReminders', 'Monthly Council Dues Reminders'],
              ['gradePosts', 'New Grade Published Alerts'],
              ['quietHours', 'Quiet Hours (10 PM – 6 AM)']
            ];
            container.innerHTML = `
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Notification Channels</strong>
                ${rows.map(([k, lbl]) => `<div class="toggle-row"><span>${lbl}</span><button type="button" class="pill-switch ${state.prefs[k] ? 'is-on' : ''}" data-pref="${k}"></button></div>`).join('')}
              </div>
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="notif-save-btn">Save Alert Preferences</button>
            `;
            container.querySelectorAll('[data-pref]').forEach((sw) => sw.addEventListener('click', () => {
              const k = sw.getAttribute('data-pref'); state.prefs[k] = !state.prefs[k]; sw.classList.toggle('is-on', state.prefs[k]);
            }));
            container.querySelector('#notif-save-btn').addEventListener('click', () => openOkConfirm('Notifications Saved', 'Your push alert preferences have been saved.', 'OK'));
          });
        } else if (key === 'settings-appearance') {
          openSubpanel('Appearance', 'THEME', '', (container) => {
            const isDark = document.body.classList.contains('theme-dark');
            container.innerHTML = `
              <div class="theme-toggle-card">
                <div>
                  <strong style="font-size:0.86rem;display:block;color:var(--ink-navy);">Theme</strong>
                  <span id="theme-mode-label" style="font-size:0.72rem;color:var(--ink-muted);">${isDark ? 'Dark mode' : 'Light mode'}</span>
                </div>
                <button type="button" class="theme-sunmoon-btn ${isDark ? 'is-dark' : ''}" id="theme-sunmoon-switch" aria-label="Toggle light and dark theme" aria-pressed="${isDark ? 'true' : 'false'}">
                  <span class="theme-sunmoon-btn__thumb" aria-hidden="true"></span>
                  <svg class="theme-icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                    <circle cx="12" cy="12" r="4.2"/>
                    <path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>
                  </svg>
                  <svg class="theme-icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a6.8 6.8 0 0 0 9.8 9.8Z"/>
                  </svg>
                </button>
              </div>
            `;
            const sw = container.querySelector('#theme-sunmoon-switch');
            const lbl = container.querySelector('#theme-mode-label');
            const revealLayer = document.getElementById('theme-reveal-layer');
            sw.addEventListener('click', () => {
              const nextDark = !document.body.classList.contains('theme-dark');
              sw.classList.toggle('is-dark', nextDark);
              sw.setAttribute('aria-pressed', nextDark ? 'true' : 'false');
              lbl.textContent = nextDark ? 'Dark mode' : 'Light mode';

              const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
              if (!revealLayer || reduced) {
                document.body.classList.toggle('theme-dark', nextDark);
                return;
              }
              const r = sw.getBoundingClientRect();
              const cx = r.left + r.width / 2;
              const cy = r.top + r.height / 2;
              const maxR = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy));

              revealLayer.style.transition = 'none';
              revealLayer.style.background = nextDark ? 'rgba(9, 15, 28, 0.92)' : 'rgba(244, 247, 252, 0.92)';
              revealLayer.style.opacity = '1';
              revealLayer.style.clipPath = `circle(18px at ${cx}px ${cy}px)`;
              void revealLayer.offsetWidth;

              revealLayer.style.transition = 'clip-path 500ms cubic-bezier(0.4, 0, 0.2, 1), opacity 220ms cubic-bezier(0.4, 0, 0.2, 1)';
              revealLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;

              setTimeout(() => {
                document.body.classList.toggle('theme-dark', nextDark);
                revealLayer.style.opacity = '0';
              }, 260);
            });
          });
        } else if (key === 'settings-privacy') {
          openSubpanel('Privacy', 'SECURITY', '', (container) => {
            const rows = [
              ['twoFactorLogin', '2-Step Student Email Verification'],
              ['hideGradesPreview', 'Hide Grades on Home Quick View'],
              ['shareWithGuardian', 'Allow Guardian Clearance Updates']
            ];
            container.innerHTML = `
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Account Privacy Controls</strong>
                ${rows.map(([k, lbl]) => `<div class="toggle-row"><span>${lbl}</span><button type="button" class="pill-switch ${state.prefs[k] ? 'is-on' : ''}" data-pref="${k}"></button></div>`).join('')}
              </div>
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="export-data-btn">Download My Portal Data</button>
            `;
            container.querySelectorAll('[data-pref]').forEach((sw) => sw.addEventListener('click', () => {
              const k = sw.getAttribute('data-pref'); state.prefs[k] = !state.prefs[k]; sw.classList.toggle('is-on', state.prefs[k]);
            }));
            container.querySelector('#export-data-btn').addEventListener('click', () => {
              openPopup('', '', `
                <div class="export-sheet-body">
                  <div class="export-sheet-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 4v11m-4-4 4 4 4-4"/><path d="M5 19h14"/>
                    </svg>
                  </div>
                  <h3 class="export-sheet-title">Data Export Requested</h3>
                  <p class="export-sheet-text">A copy of your student portal summary is ready for download.</p>
                  <button type="button" class="primary-navy-btn" id="export-sheet-done" style="inline-size:100%;margin-block-start:0.4rem;">Done</button>
                </div>
              `, (root) => {
                vpopupCard.classList.add('is-sheet-300');
                root.querySelector('#export-sheet-done').addEventListener('click', () => {
                  vpopupCard.classList.remove('is-sheet-300');
                  closePopup();
                });
              }, { sheet: true });
            });
          });
        } else if (key === 'settings-help') {
          openSubpanel('Help and support', '', '', (container) => {
            let selectedTopic = 'Student ID';
            const topics = ['Student ID', 'Enrollment', 'Grades', 'Other'];
            container.innerHTML = `
              <div class="help-clean-wrap">
                <h2 class="help-clean-heading">How can we help?</h2>
                <form class="help-clean-form" id="help-ticket-form">
                  <div class="help-topic-label">Select a topic</div>
                  <div class="help-topic-chips" role="radiogroup" aria-label="Support topic">
                    ${topics.map((t, i) => `<button type="button" class="help-topic-chip ${i === 0 ? 'is-selected' : ''}" data-topic="${t}" aria-pressed="${i === 0 ? 'true' : 'false'}">${t}</button>`).join('')}
                  </div>
                  <label class="help-topic-label" for="help-message">Message</label>
                  <textarea class="help-textarea" id="help-message" rows="4" placeholder="Describe what you need help with..." required></textarea>
                  <button type="submit" class="primary-navy-btn" style="inline-size:100%;min-block-size:3rem;font-size:0.9rem;">Send request</button>
                </form>

                <div class="help-info-list">
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.8 7-11.2A7 7 0 0 0 5 9.8C5 15.2 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.3"/></svg>
                    <span>Room 102</span>
                  </div>
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="m4 7 8 6 8-6"/></svg>
                    <span>mis.ormoc@aclc.edu.ph</span>
                  </div>
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/></svg>
                    <span>Mon–Sat, 8:00 AM–5:00 PM</span>
                  </div>
                </div>
              </div>
            `;
            container.querySelectorAll('.help-topic-chip').forEach((chip) => {
              chip.addEventListener('click', () => {
                selectedTopic = chip.getAttribute('data-topic');
                container.querySelectorAll('.help-topic-chip').forEach((c) => {
                  const sel = c === chip;
                  c.classList.toggle('is-selected', sel);
                  c.setAttribute('aria-pressed', sel ? 'true' : 'false');
                });
              });
            });
            container.querySelector('#help-ticket-form').addEventListener('submit', (e) => {
              e.preventDefault();
              const msg = (container.querySelector('#help-message').value || '').trim();
              container.querySelector('#help-message').value = '';
              openPopup('', '', `
                <div class="export-sheet-body">
                  <div class="export-sheet-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>
                  </div>
                  <h3 class="export-sheet-title">Request Sent</h3>
                  <p class="export-sheet-text">MIS received your <strong>${selectedTopic}</strong> request${msg ? '.' : '.'}</p>
                  <button type="button" class="primary-navy-btn" id="help-sent-done" style="inline-size:100%;margin-block-start:0.4rem;">Done</button>
                </div>
              `, (root) => root.querySelector('#help-sent-done').addEventListener('click', closePopup), { sheet: true });
            });
          });
        }
      }

      document.querySelectorAll('.js-open-subpanel').forEach((el) => {
        el.addEventListener('click', () => launchSubpanelByKey(el.getAttribute('data-subpanel')));
      });

      /* ==========================================================
         SOURCE OF TRUTH: getCurrentStudent(), SQLite API SYNC,
         TIME GREETING, GEOLOCATION, SCHEDULE, MODULES, ABCD EXAMS,
         REQUIREMENT IMAGE UPLOAD, CASH QR SCANNER & ADMIN PANEL
         ========================================================== */
      state.student.student_id_no = '2026-00123';
      state.student.course = 'BS Information Technology';
      state.student.course_short = 'BSIT';
      state.student.year_level = '2nd Year';
      state.student.gate_enrolled = 0;
      state.pendingCourseRequest = null;
      state.courseRequests = [];
      state.schedules = [];
      state.modules = [];
      state.exams = [];
      state.examSubmissions = [];
      state.cashTokens = [];

      function getCurrentStudent() {
        return {
          id: state.student.id || 1,
          student_id_no: state.student.student_id_no || '2026-00123',
          first: state.student.first || 'Juan',
          full: state.student.full || 'Juan Dela Cruz',
          course: state.student.course || 'BS Information Technology',
          course_short: state.student.course_short || 'BSIT',
          year_level: state.student.year_level || '2nd Year',
          email: state.student.email || 'juan.delacruz@aclc.edu.ph',
          phone: state.student.phone || '+63 912 345 6789',
          address: state.student.address || 'Ormoc City',
          guardian: state.student.guardian || 'Maria Dela Cruz',
          avatar: state.student.avatar || ORIGINAL_AVATAR_SRC,
          gate_enrolled: !!state.student.gate_enrolled,
        };
      }
      window.getCurrentStudent = getCurrentStudent;

      async function apiPost(url, payload) {
        try {
          const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload || {}),
          });
          const data = await res.json();
          if (data && data.state) applyServerState(data.state);
          return data;
        } catch (_) {
          return { ok: false, offline: true };
        }
      }

      function updateTimeGreeting() {
        const hr = new Date().getHours();
        const isMorning = hr >= 5 && hr <= 11;
        const isAfternoon = hr >= 12 && hr <= 17;
        const prefix = isMorning ? 'Good morning,' : (isAfternoon ? 'Good afternoon,' : 'Good evening,');
        const greetEl = document.getElementById('home-topbar-greeting');
        if (greetEl) greetEl.textContent = prefix;

        const iconWrap = document.getElementById('home-time-icon');
        if (iconWrap) {
          if (isMorning) {
            // Morning: Crisp Sun
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/></svg>`;
          } else if (isAfternoon) {
            // Afternoon: Cloudy with Sun
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v1.6M17.2 5.2l-1.1 1.1M19.5 10.5H18M6.8 5.2l1.1 1.1"/><path d="M9.5 10.5a3.5 3.5 0 0 1 6.3-2"/><path d="M7.5 19h9.2a3.3 3.3 0 0 0 .5-6.56A4.5 4.5 0 0 0 8.5 11.4a3.2 3.2 0 0 0-1 7.6Z"/></svg>`;
          } else {
            // Evening / Night: Crescent Moon + Star
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 13.8A8 8 0 1 1 10.2 3.5a6.4 6.4 0 0 0 10.3 10.3Z"/><path d="M17.5 4.5v2.2M16.4 5.6h2.2"/></svg>`;
          }
        }
      }

      function syncAllStudentViews() {
        const s = getCurrentStudent();
        syncProfileDOM();
        updateTimeGreeting();
        document.querySelectorAll('.js-student-id-no').forEach((el) => { el.textContent = s.student_id_no; });
        document.querySelectorAll('.js-student-course-year').forEach((el) => { el.textContent = `${s.course_short} · ${s.year_level}`; });
        document.querySelectorAll('.js-home-city').forEach((el) => { el.textContent = s.address; });
        const pendPill = document.getElementById('profile-pending-pill');
        if (pendPill) pendPill.hidden = !state.pendingCourseRequest;

        // Sync red indicator badges (Exams, Requirements, Dues)
        const pendingExams = state.exams.filter((ex) => !ex.submitted).length;
        const examSub = document.getElementById('home-exams-sub');
        const examDot = document.getElementById('home-exams-badge');
        if (examSub) examSub.textContent = pendingExams === 0 ? 'All completed' : `${pendingExams} to take`;
        if (examDot) examDot.classList.toggle('is-hidden', pendingExams === 0);

        const missingReqs = state.requirements.filter((r) => r.status !== 'submitted' && r.status !== 'approved').length;
        const reqDot = document.getElementById('home-req-badge');
        const reqSub = document.getElementById('home-req-sub');
        if (reqDot) reqDot.classList.toggle('is-hidden', missingReqs === 0);
        if (reqSub) reqSub.textContent = missingReqs === 0 ? 'All complete' : `${missingReqs} missing`;

        const duesPending = computePendingDues().total > 0;
        const duesDot = document.getElementById('home-dues-badge');
        if (duesDot) duesDot.classList.toggle('is-hidden', !duesPending);
      }

      function applyServerState(sv) {
        if (!sv || !sv.student) return;
        const st = sv.student;
        state.student.id = st.id;
        state.student.student_id_no = st.student_id_no;
        state.student.first = st.first_name;
        state.student.full = st.full_name;
        state.student.course = st.course;
        state.student.course_short = st.course_short;
        state.student.year_level = st.year_level;
        state.student.email = st.email;
        state.student.phone = st.phone;
        state.student.address = st.address;
        state.student.guardian = st.guardian;
        if (st.avatar) state.student.avatar = st.avatar;
        state.student.gate_enrolled = !!st.gate_enrolled;

        state.pendingCourseRequest = sv.pendingCourseRequest || null;
        state.courseRequests = sv.courseRequests || [];
        state.schedules = sv.schedules || [];
        state.modules = sv.modules || [];
        state.exams = sv.exams || [];
        state.examSubmissions = sv.examSubmissions || [];
        state.cashTokens = sv.cashTokens || [];
        state.banners = Array.isArray(sv.banners) ? sv.banners : [];
        state.supabaseConnected = !!sv.supabaseConnected;
        state.isMidterm = !!sv.isMidterm;
        if (Array.isArray(sv.campusContacts)) {
          state.campusContacts = sv.campusContacts;
        }
        if (typeof window.syncDashboardBanners === 'function') {
          window.syncDashboardBanners(state.banners);
        }

        if (Array.isArray(sv.requirements) && sv.requirements.length) {
          state.requirements = sv.requirements.map((r) => ({
            id: r.id,
            name: r.name,
            status: r.status,
            submitted: r.status === 'submitted' || r.status === 'approved',
            image_data: r.image_data || '',
            note: r.note || '',
          }));
          renderRequirementsWithImages(false, null);
        }
        if (Array.isArray(sv.duesMonths) && sv.duesMonths.length) {
          state.duesMonths = sv.duesMonths.map((m) => ({
            id: m.id,
            key: m.month_key,
            full: m.month_full,
            amount: Number(m.amount),
            status: m.status,
            ref: m.ref_no,
            date: m.paid_at,
          }));
        }
        if (Array.isArray(sv.receipts)) {
          state.receipts = sv.receipts.map((r) => ({
            date: r.paid_at,
            ref: r.ref_no,
            amount: Number(r.amount),
            label: r.label,
            channel: r.channel,
          }));
        }
        if (Array.isArray(sv.grades)) {
          state.activeBars = sv.grades.map((g) => ({
            subject: g.subject,
            score: Number(g.score),
            tone: g.tone || 'blue',
          }));
          if (typeof renderInitialBars === 'function') {
            renderInitialBars();
            if (state.activeBars.length === 0) {
              const avgEl = document.getElementById('grades-avg-val');
              if (avgEl) avgEl.textContent = '--';
              if (barsTrack) {
                barsTrack.innerHTML = '<div style="padding:1.5rem 0.5rem;text-align:center;color:var(--ink-muted);font-size:0.78rem;width:100%;">No grades recorded yet.</div>';
              }
            }
          }
        }
        if (Array.isArray(sv.schedules)) {
          const upTitle = document.getElementById('upnext-class-title');
          const upSub = document.getElementById('upnext-class-sub');
          const schedWrap = document.getElementById('academics-schedule-list');
          if (sv.schedules.length === 0) {
            if (upTitle) upTitle.textContent = 'No classes scheduled';
            if (upSub) upSub.textContent = 'Blank slate — add classes in Admin';
            if (schedWrap) schedWrap.innerHTML = '<div class="bento-form-card" style="text-align:center;color:var(--ink-muted);font-size:0.78rem;">No classes scheduled yet.</div>';
          } else if (typeof renderScheduleAndUpNext === 'function') {
            renderScheduleAndUpNext();
          }
        }
        if (Array.isArray(sv.notifications)) {
          state.notifications = sv.notifications;
          renderNotifRows(false);
        }
        renderDues(-1);
        syncAllStudentViews();
      }

      // Deterministic SVG QR generator from any real database string (for Gate QR & Admin Cash QR)
      function makeDeterministicQrSvg(textVal) {
        let hash = 2166136261;
        for (let i = 0; i < textVal.length; i++) {
          hash ^= textVal.charCodeAt(i);
          hash = Math.imul(hash, 16777619);
        }
        const cells = [];
        const N = 21;
        const inFinder = (r, c) =>
          (r < 7 && c < 7) || (r < 7 && c >= N - 7) || (r >= N - 7 && c < 7);
        let seed = hash >>> 0;
        for (let r = 0; r < N; r++) {
          for (let c = 0; c < N; c++) {
            if (inFinder(r, c)) continue;
            seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
            if ((seed >>> 24) % 2 === 0) {
              cells.push(`<rect x="${8 + c * 5}" y="${8 + r * 5}" width="4.6" height="4.6" rx="0.8"/>`);
            }
          }
        }
        return `<svg viewBox="0 0 120 120" fill="#0a1f44" aria-label="QR Code for ${textVal}">
          <rect width="120" height="120" rx="8" fill="#ffffff"/>
          <path d="M8 8h35v35H8V8zm5 5v25h25V13H13zm5 5h15v15H18V18zm59-10h35v35H77V8zm5 5v25h25V13H82zm5 5h15v15H87V18zM8 77h35v35H8V77zm5 5v25h25V82H13zm5 5h15v15H18V87z"/>
          ${cells.join('')}
        </svg>`;
      }

      // Override Gate QR Pass button to use real database student ID from getCurrentStudent()
      const qrBtn = document.getElementById('open-qr-popup');
      if (qrBtn) {
        const freshQrBtn = qrBtn.cloneNode(true);
        qrBtn.replaceWith(freshQrBtn);
        freshQrBtn.addEventListener('click', () => {
          const s = getCurrentStudent();
          const gatePayload = `ACLC-GATE:${s.student_id_no}`;
          openPopup('', '', `
            <div class="qr-fullscreen-clean">
              <div class="qr-fullscreen-name">${s.full}</div>
              <div class="qr-fullscreen-box">
                ${makeDeterministicQrSvg(gatePayload)}
              </div>
              <div class="qr-fullscreen-id">ID No. ${s.student_id_no}</div>
              <button type="button" class="primary-navy-btn" id="close-gate-qr" style="inline-size:100%;margin-block-start:0.5rem;">Done</button>
            </div>
          `, (root) => root.querySelector('#close-gate-qr').addEventListener('click', closePopup), { sheet: true });
        });
      }

      // Notifications "Clear" word action
      const clearWordBtn = document.getElementById('notif-clear-word');
      if (clearWordBtn) {
        clearWordBtn.addEventListener('click', async (e) => {
          e.stopPropagation();
          state.notifications = [];
          renderNotifRows(false);
          await apiPost('/api/notifications/clear', {});
        });
      }

      // One-time browser Geolocation prompt (never asks again if denied!)
      function requestCityLocationOnce(forceFromProfile) {
        if (!forceFromProfile && localStorage.getItem('aclc_geo_asked') === '1') return;
        if (!navigator.geolocation) return;
        localStorage.setItem('aclc_geo_asked', '1');
        navigator.geolocation.getCurrentPosition(
          async () => {
            // Keep clean city label (Ormoc City) and persist permission state
            localStorage.setItem('aclc_geo_granted', '1');
            const city = state.student.address || 'Ormoc City';
            state.student.address = city;
            syncAllStudentViews();
            await apiPost('/api/profile/update', { address: city });
          },
          () => {
            // Denied: keep current city and never re-prompt automatically
            localStorage.setItem('aclc_geo_granted', '0');
          },
          { timeout: 5000 }
        );
      }
      setTimeout(() => requestCityLocationOnce(false), 1200);

      // Profile: Academic program -> asks "Are you sure you want to edit?" first, then clean sheet with green-fill Submitted button
      const reqCourseBtn = document.getElementById('request-course-btn');
      if (reqCourseBtn) {
        function openCourseChangeSheet() {
          const s = getCurrentStudent();
          openPopup('', '', `
            <div class="sheet-handle" aria-hidden="true"></div>
            <h3 class="alert-popup-title" style="text-align:start;font-size:1.08rem;margin-block-end:0.35rem;">Change course / year</h3>
            <form id="course-req-form" style="display:flex;flex-direction:column;gap:0.62rem;">
              <label class="bento-field-label" for="req-course-sel">Course</label>
              <select class="bento-input" id="req-course-sel">
                <option value="BS Information Technology">BS Information Technology</option>
                <option value="BS Computer Science">BS Computer Science</option>
                <option value="BS Hospitality Management">BS Hospitality Management</option>
                <option value="BS Tourism Management">BS Tourism Management</option>
                <option value="BS Criminology">BS Criminology</option>
              </select>
              <label class="bento-field-label" for="req-year-sel">Year level</label>
              <select class="bento-input" id="req-year-sel">
                <option value="1st Year">1st Year</option>
                <option value="2nd Year">2nd Year</option>
                <option value="3rd Year">3rd Year</option>
                <option value="4th Year">4th Year</option>
              </select>
              <button type="submit" class="course-submit-btn" id="course-req-submit-btn">
                <span class="course-submit-btn__label" id="course-req-submit-lbl">Submit request</span>
              </button>
            </form>
          `, (root) => {
            const cSel = root.querySelector('#req-course-sel');
            const ySel = root.querySelector('#req-year-sel');
            if (cSel && s.course) cSel.value = s.course;
            if (ySel && s.year_level) ySel.value = s.year_level;
            root.querySelector('#course-req-form').addEventListener('submit', async (e) => {
              e.preventDefault();
              const btn = root.querySelector('#course-req-submit-btn');
              const lbl = root.querySelector('#course-req-submit-lbl');
              if (btn.disabled) return;
              btn.disabled = true;
              const rc = cSel.value;
              const ry = ySel.value;
              btn.classList.add('is-submitted');
              if (lbl) lbl.textContent = '✓ Submitted';
              state.pendingCourseRequest = { requested_course: rc, requested_year: ry, status: 'pending' };
              syncAllStudentViews();
              await apiPost('/api/course-requests/create', { requested_course: rc, requested_year: ry });
              setTimeout(() => closePopup(), 780);
            });
          }, { sheet: true, sheetClean: true });
        }
        reqCourseBtn.addEventListener('click', () => {
          askInlineEditConfirm(reqCourseBtn, openCourseChangeSheet);
        });
      }

      // Requirements: Real Image Upload via native storage file picker
      let pendingReqUploadId = null;
      const reqImgInput = document.getElementById('req-image-input');

      function renderRequirementsWithImages(animate, justSubmittedId) {
        const total = state.requirements.length;
        const subCount = state.requirements.filter((r) => r.status === 'submitted' || r.status === 'approved').length;
        const missing = total - subCount;
        const ratio = subCount / Math.max(1, total);

        if (animate) setTimeout(() => animateGaugeTo(ratio, subCount, total), 220);
        else {
          lastGaugeRatio = ratio;
          document.getElementById('req-gauge-count').innerHTML = `${subCount} <span>of</span> ${total}`;
          paintGaugeDots(ratio);
        }
        document.getElementById('req-gauge-sub').textContent =
          missing === 0 ? 'All complete! Cleared for semester.' : `${missing} remaining to submit.`;

        const uploadSub = document.getElementById('req-upload-sub');
        if (uploadSub) uploadSub.textContent = missing === 0 ? 'All requirements uploaded' : 'Tap to choose an image to upload';

        const card = document.getElementById('req-checklist-card');
        card.innerHTML = '';
        state.requirements.forEach((req, idx) => {
          const st = req.status || (req.submitted ? 'submitted' : 'missing');
          const statusLabel = st === 'approved' ? 'Approved' : (st === 'declined' ? 'Declined' : (st === 'submitted' ? 'Submitted' : 'Missing'));
          const statusCls = st === 'approved' ? 'checklist-row__status--approved' : (st === 'declined' ? 'checklist-row__status--declined' : (st === 'submitted' ? 'checklist-row__status--ok' : 'checklist-row__status--missing'));
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `checklist-row ${req.id === justSubmittedId ? 'is-just-submitted is-just-uploaded' : ''}`;
          btn.innerHTML = `
            ${req.image_data ? `<img class="req-thumb" src="${req.image_data}" alt="${req.name}" />` : `<span class="checklist-row__icon" aria-hidden="true">${REQ_ICONS[idx % REQ_ICONS.length]}</span>`}
            <span class="checklist-row__name">${req.name}</span>
            <span class="checklist-row__status ${statusCls}">${statusLabel}</span>
          `;
          btn.addEventListener('click', () => {
            if (st === 'approved') {
              openOkConfirm(req.name, `${req.name} is verified and approved.`, '');
            } else {
              pendingReqUploadId = req.id;
              if (reqImgInput) reqImgInput.click();
            }
          });
          card.appendChild(btn);
        });
        syncAllStudentViews();
      }

      if (reqImgInput) {
        reqImgInput.addEventListener('change', (e) => {
          const file = e.target.files && e.target.files[0];
          if (!file || pendingReqUploadId == null) return;
          const reader = new FileReader();
          reader.onload = async () => {
            const imgData = String(reader.result);
            const target = state.requirements.find((r) => r.id === pendingReqUploadId);
            if (target) {
              target.status = 'submitted';
              target.submitted = true;
              target.image_data = imgData;
              renderRequirementsWithImages(true, target.id);
              await apiPost('/api/requirements/upload', { id: target.id, image_data: imgData });
            }
            pendingReqUploadId = null;
          };
          reader.readAsDataURL(file);
          e.target.value = '';
        });
      }

      const reqUpBtn = document.getElementById('req-upload-btn');
      if (reqUpBtn) {
        const freshReqUp = reqUpBtn.cloneNode(true);
        reqUpBtn.replaceWith(freshReqUp);
        freshReqUp.addEventListener('click', () => {
          const next = state.requirements.find((r) => r.status !== 'submitted' && r.status !== 'approved');
          if (!next) {
            openOkConfirm('Requirements Complete', 'All requirements are already uploaded.', '');
            return;
          }
          pendingReqUploadId = next.id;
          if (reqImgInput) reqImgInput.click();
        });
      }

      // Override Sign In to validate against SQLite student_id_no (or admin1234)
      const signForm = document.getElementById('signin-form');
      if (signForm) {
        const freshForm = signForm.cloneNode(true);
        signForm.replaceWith(freshForm);
        const pwToggle = freshForm.querySelector('#toggle-pw');
        const pwInp = freshForm.querySelector('#password-input');
        if (pwToggle && pwInp) pwToggle.addEventListener('click', () => { pwInp.type = pwInp.type === 'password' ? 'text' : 'password'; });
        freshForm.addEventListener('submit', async (e) => {
          e.preventDefault();
          const sidVal = (freshForm.querySelector('#student-id-input').value || '').trim();
          const pwVal = (freshForm.querySelector('#password-input').value || '').trim();
          const isAdminLogin = (sidVal.toLowerCase() === 'admin' && pwVal === 'ICT*UN1T');
          if (isAdminLogin) {
            activateFullAdminPanel();
            return;
          }
          const resp = await apiPost('/api/signin', { student_id_no: sidVal, password: pwVal });
          if (resp && resp.ok && resp.role === 'admin') {
            activateFullAdminPanel();
            return;
          }
          if (resp && resp.ok === false && resp.error) {
            const styledErr = String(resp.error).replace(/not found/gi, '<span style="color:#dc2626;font-weight:800;">not found</span>');
            openOkConfirm('Sign In', styledErr, '');
            return;
          }
          localStorage.setItem('aclc_has_logged_in', '1');
          renderNotifRows(false);
          showScreen('screen-home', true);
        });
      }

      // Schedule Timetable Subpanel (Days across top, Subject/Room/Teacher, current class highlighted)
      function openScheduleTimetable() {
        const now = new Date();
        const todayDow = now.getDay();
        const nowMin = now.getHours() * 60 + now.getMinutes();
        let activeDay = (todayDow >= 1 && todayDow <= 6) ? todayDow : 1;
        const days = [
          { d: 1, lbl: 'Mon' }, { d: 2, lbl: 'Tue' }, { d: 3, lbl: 'Wed' },
          { d: 4, lbl: 'Thu' }, { d: 5, lbl: 'Fri' }, { d: 6, lbl: 'Sat' }
        ];

        openSubpanel('Class Schedule', 'TIMETABLE', '', (container) => {
          function draw() {
            const items = state.schedules.filter((c) => Number(c.day_of_week) === activeDay);
            container.innerHTML = `
              <div class="tt-days-bar">
                ${days.map((x) => `<button type="button" class="tt-day-btn ${x.d === activeDay ? 'is-active' : ''}" data-tt-day="${x.d}">${x.lbl}</button>`).join('')}
              </div>
              <div style="display:flex;flex-direction:column;gap:0.5rem;">
                ${items.length === 0
                  ? '<div class="bento-form-card" style="text-align:center;color:var(--ink-muted);font-size:0.78rem;">No classes scheduled for this day.</div>'
                  : items.map((cls) => {
                      const isNow = (activeDay === todayDow && nowMin >= cls.start_min && nowMin <= cls.end_min);
                      return `
                        <div class="tt-class-card ${isNow ? 'is-current-class' : ''}">
                          <div class="tt-class-time"><span>${cls.time_range}${isNow ? ' · Up next' : ''}</span><span class="tt-class-room-tag">${cls.room}</span></div>
                          <div class="tt-class-subj">${cls.subject}</div>
                          <div class="tt-class-meta">${cls.teacher}</div>
                        </div>
                      `;
                    }).join('')}
              </div>
            `;
            container.querySelectorAll('[data-tt-day]').forEach((b) => {
              b.addEventListener('click', () => { activeDay = Number(b.getAttribute('data-tt-day')); draw(); });
            });
          }
          draw();
        });
      }

      // Modules Subpanel (Learning materials per subject: Title + Link, Admin-managed)
      function openModulesSubpanel() {
        openSubpanel('Modules', 'MATERIALS', '', (container) => {
          if (!state.modules.length) {
            container.innerHTML = '<div class="bento-form-card" style="text-align:center;color:var(--ink-muted);font-size:0.78rem;">No learning modules uploaded yet.</div>';
            return;
          }
          const bySubj = {};
          state.modules.forEach((m) => {
            if (!bySubj[m.subject]) bySubj[m.subject] = [];
            bySubj[m.subject].push(m);
          });
          container.innerHTML = Object.keys(bySubj).map((subj) => `
            <div class="bento-form-card">
              <strong style="font-size:0.84rem;color:var(--ink-navy);">${subj}</strong>
              ${bySubj[subj].map((m) => `
                <a href="${m.url}" target="_blank" rel="noopener noreferrer" class="toggle-row" style="text-decoration:none;color:var(--ink-navy);">
                  <span style="font-weight:700;font-size:0.76rem;">${m.title}</span>
                  <span style="color:#0d5bd9;font-size:0.7rem;font-weight:800;flex-shrink:0;">Open ↗</span>
                </a>
              `).join('')}
            </div>
          `).join('');
        });
      }

      // Online Exams (ABCD multiple choice, review correct/wrong, sent to Admin, NO retake!)
      function openExamsSubpanel() {
        openSubpanel('Online Exams', 'EXAMS', '', (container) => {
          let activeExamId = null;
          let pickedAnswers = [];
          let flaggedMissingIdx = -1;

          function drawList() {
            flaggedMissingIdx = -1;
            container.innerHTML = state.exams.map((ex) => `
              <div class="bento-form-card">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                  <strong style="font-size:0.84rem;">${ex.subject}</strong>
                  <span style="font-size:0.68rem;font-weight:800;color:${ex.submitted ? '#16a34a' : '#0d5bd9'};">
                    ${ex.submitted ? `Submitted · ${ex.submission.score}/${ex.submission.total}` : `Due ${ex.due}`}
                  </span>
                </div>
                <div style="font-size:0.74rem;color:var(--ink-muted);">${ex.title}</div>
                <button type="button" class="bento-action-btn ${ex.submitted ? '' : 'bento-action-btn--blue'}" data-open-exam="${ex.id}">
                  ${ex.submitted ? 'Review Answers (Locked)' : 'Start Exam'}
                </button>
              </div>
            `).join('');
            container.querySelectorAll('[data-open-exam]').forEach((b) => {
              b.addEventListener('click', () => {
                activeExamId = Number(b.getAttribute('data-open-exam'));
                const ex = state.exams.find((x) => x.id === activeExamId);
                pickedAnswers = ex && ex.submission ? ex.submission.answers.slice() : new Array(ex.questions.length).fill(-1);
                flaggedMissingIdx = -1;
                drawExamDetail(ex);
              });
            });
          }

          function drawExamDetail(ex) {
            const locked = !!ex.submitted;
            const cleanTitle = String(ex.title || '').replace(/\s*—\s*Trees\s*&\s*Complexity/i, '');
            const computedScore = locked
              ? ex.questions.reduce((acc, q, i) => acc + (pickedAnswers[i] === q.answer ? 1 : 0), 0)
              : 0;
            const displayScore = locked ? computedScore : 0;
            const displayTotal = ex.questions.length;
            container.innerHTML = `
              <button type="button" class="inline-mini-btn inline-mini-btn--ghost" id="exam-back-list" style="align-self:flex-start;">← All Exams</button>
              <div style="font-size:0.88rem;font-weight:800;color:var(--ink-navy);">${ex.subject} — ${cleanTitle}</div>
              ${locked ? `<div class="exam-score-box"><div class="exam-score-box__title">Score: ${displayScore} / ${displayTotal}</div></div>` : ''}
              ${ex.questions.map((q, qi) => {
                const isMissing = !locked && flaggedMissingIdx === qi && pickedAnswers[qi] < 0;
                return `
                  <div class="exam-q-wrap" data-q-wrap="${qi}">
                    <div class="exam-q-card ${isMissing ? 'is-unanswered' : ''}">
                      <div class="exam-q-text">${qi + 1}. ${q.q}</div>
                      ${q.options.map((opt, oi) => {
                        let cls = 'exam-opt-btn';
                        if (locked) {
                          if (oi === q.answer) cls += ' is-correct';
                          else if (pickedAnswers[qi] === oi && oi !== q.answer) cls += ' is-wrong';
                        } else if (pickedAnswers[qi] === oi) {
                          cls += ' is-picked';
                        }
                        return `<button type="button" class="${cls}" data-q="${qi}" data-o="${oi}" ${locked ? 'disabled' : ''}>${opt}</button>`;
                      }).join('')}
                    </div>
                    ${isMissing ? '<div class="exam-q-error">Choose an answer</div>' : ''}
                  </div>
                `;
              }).join('')}
              ${locked ? '' : '<button type="button" class="bento-action-btn bento-action-btn--blue" id="exam-submit-btn">Submit Exam</button>'}
            `;
            container.querySelector('#exam-back-list').addEventListener('click', drawList);
            if (!locked) {
              container.querySelectorAll('.exam-opt-btn').forEach((btn) => {
                btn.addEventListener('click', () => {
                  const qIdx = Number(btn.getAttribute('data-q'));
                  pickedAnswers[qIdx] = Number(btn.getAttribute('data-o'));
                  if (flaggedMissingIdx === qIdx) flaggedMissingIdx = -1;
                  drawExamDetail(ex);
                });
              });
              container.querySelector('#exam-submit-btn').addEventListener('click', async () => {
                const firstMissing = pickedAnswers.findIndex((a) => a < 0);
                if (firstMissing >= 0) {
                  flaggedMissingIdx = firstMissing;
                  drawExamDetail(ex);
                  const targetWrap = container.querySelector(`[data-q-wrap="${firstMissing}"]`);
                  if (targetWrap) targetWrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
                  return;
                }
                const resp = await apiPost('/api/exams/submit', { exam_id: ex.id, answers: pickedAnswers });
                const updated = state.exams.find((x) => x.id === ex.id);
                if (updated) {
                  if (!updated.submitted) {
                    const sc = ex.questions.reduce((acc, q, i) => acc + (pickedAnswers[i] === q.answer ? 1 : 0), 0);
                    updated.submitted = true;
                    updated.submission = { answers: pickedAnswers.slice(), score: sc, total: ex.questions.length };
                  }
                  syncAllStudentViews();
                  drawExamDetail(updated);
                }
              });
            }
          }
          drawList();
        });
      }

      // Paid in Cash? -> QR Scanner for Admin-generated Cash QR Code
      function openCashQrScanner() {
        let camStream = null;
        openSubpanel('Scan Cash QR', 'SCANNER', `
          <div class="bento-form-card" style="align-items:center;text-align:center;">
            <video id="cash-qr-video" autoplay playsinline muted style="inline-size:100%;max-block-size:13rem;border-radius:0.8rem;background:#0a1f44;object-fit:cover;"></video>
            <div id="cash-qr-cam-status" style="font-size:0.7rem;color:var(--ink-muted);">Point camera at the Admin Cash QR code, or enter the code below.</div>
          </div>
          <form class="bento-form-card" id="cash-scan-form">
            <label class="bento-field-label" for="cash-qr-token-input">Admin Cash QR Code</label>
            <input class="bento-input" id="cash-qr-token-input" placeholder="e.g. ACLC-CASH-JAN-1234" required />
            <button type="submit" class="bento-action-btn bento-action-btn--blue">Verify &amp; Mark Paid</button>
          </form>
        `, (container) => {
          const video = container.querySelector('#cash-qr-video');
          const statusEl = container.querySelector('#cash-qr-cam-status');
          if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
              .then((stream) => { camStream = stream; video.srcObject = stream; statusEl.textContent = 'Camera active — scan Admin QR or paste token below.'; })
              .catch(() => { statusEl.textContent = 'Camera unavailable — enter the Admin Cash QR token below.'; });
          }
          const stopCam = () => { if (camStream) { camStream.getTracks().forEach((t) => t.stop()); camStream = null; } };
          document.getElementById('subpanel-close-btn').addEventListener('click', stopCam, { once: true });

          container.querySelector('#cash-scan-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const tok = (container.querySelector('#cash-qr-token-input').value || '').trim();
            const resp = await apiPost('/api/dues/cash-scan', { token: tok });
            if (resp && resp.ok) {
              stopCam();
              closeSubpanel();
              openOkConfirm('Cash Payment Verified', `Reference No. <strong>${resp.ref}</strong> (${PESO}${Number(resp.amount).toFixed(2)}) recorded.`, '');
            } else {
              openOkConfirm('Invalid QR Code', (resp && resp.error) || 'Please scan a valid Admin Cash QR token.', '');
            }
          });
        });
      }

      // Full SQLite Admin Panel (Student ID issuance, Course/Year approval, Exam scores, Schedule, Modules, Requirements, Payments, Cash QR, Gate Scanner)
      function activateFullAdminPanel() {
        window.location.href = '/admin';
      }

      function renderFullAdminPanel(container) {
        const s = getCurrentStudent();
        const pendingCourseReqs = state.courseRequests.filter((r) => r.status === 'pending');
        container.innerHTML = `
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">1. Student Record (Single Source of Truth)</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-sid" value="${s.student_id_no}" placeholder="Student ID No." />
              <input class="bento-input" id="adm-name" value="${s.full}" placeholder="Full Name" />
            </div>
            <input class="bento-input" id="adm-addr" value="${s.address}" placeholder="City / Address" />
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-save-student">Save &amp; Sync Student</button>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">2. Course &amp; Year Requests (${pendingCourseReqs.length} pending)</strong>
            ${pendingCourseReqs.length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No pending requests.</div>'
              : pendingCourseReqs.map((r) => `
                  <div style="display:flex;flex-direction:column;gap:0.35rem;padding-block:0.35rem;border-bottom:1px solid var(--border-soft);">
                    <div style="font-size:0.74rem;font-weight:700;">${r.full_name} → ${r.requested_course} (${r.requested_year})</div>
                    <div style="display:flex;gap:0.4rem;">
                      <button type="button" class="inline-mini-btn inline-mini-btn--primary" data-creq-ok="${r.id}">Approve</button>
                      <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-creq-no="${r.id}">Reject</button>
                    </div>
                  </div>
                `).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">3. Campus Gate QR Scanner</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-gate-input" value="ACLC-GATE:${s.student_id_no}" placeholder="Scan or paste ACLC-GATE:..." />
              <button type="button" class="bento-action-btn bento-action-btn--lime" id="adm-gate-scan-btn">Scan &amp; Enroll</button>
            </div>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">4. Cash Dues QR Generator &amp; Payments (${state.receipts.length})</strong>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-gen-cash-qr">Generate Cash Payment QR</button>
            ${state.cashTokens.length ? `<div style="font-size:0.72rem;font-weight:800;color:#0d5bd9;text-align:center;">Active Cash QR: ${state.cashTokens[0].token} (${PESO}${state.cashTokens[0].amount})</div>` : ''}
            ${state.receipts.slice(0, 4).map((r) => `<div class="toggle-row"><span>${r.ref} · ${r.channel}</span><span>${PESO}${r.amount.toFixed(2)}</span></div>`).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">5. Requirements Review</strong>
            ${state.requirements.map((r) => `
              <div class="toggle-row">
                <span style="display:flex;align-items:center;gap:0.4rem;">
                  ${r.image_data ? `<img class="req-thumb" src="${r.image_data}" alt="" />` : ''}
                  <span>${r.name} <small style="color:var(--ink-muted);">(${r.status})</small></span>
                </span>
                <span style="display:flex;gap:0.3rem;">
                  <button type="button" class="inline-mini-btn inline-mini-btn--primary" data-req-ok="${r.id}">✓</button>
                  <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-req-no="${r.id}">✕</button>
                </span>
              </div>
            `).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">6. Exam Submissions (${state.examSubmissions.length})</strong>
            ${state.examSubmissions.length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No exams submitted yet.</div>'
              : state.examSubmissions.map((es) => `<div class="toggle-row"><span>${es.subject} (${es.student_id_no})</span><strong>${es.score}/${es.total}</strong></div>`).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">7. Add Class Schedule Row</strong>
            <div class="bento-input-row">
              <select class="bento-input" id="adm-sch-day" style="max-inline-size:5.2rem;">
                <option value="1">Mon</option><option value="2">Tue</option><option value="3">Wed</option>
                <option value="4">Thu</option><option value="5">Fri</option><option value="6">Sat</option>
              </select>
              <input class="bento-input" id="adm-sch-subj" placeholder="Subject" />
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-sch-time" placeholder="1:00–2:30 PM" />
              <input class="bento-input" id="adm-sch-room" placeholder="Room (C106)" />
              <input class="bento-input" id="adm-sch-teacher" placeholder="Teacher" />
            </div>
            <button type="button" class="bento-action-btn" id="adm-add-sched">Add to Timetable</button>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">8. Add Learning Module</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-mod-subj" placeholder="Subject" />
              <input class="bento-input" id="adm-mod-title" placeholder="Module Title" />
            </div>
            <input class="bento-input" id="adm-mod-url" placeholder="https://..." />
            <button type="button" class="bento-action-btn" id="adm-add-mod">Add Module</button>
          </div>

          <div class="bento-form-card">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:0.4rem;">
              <strong style="font-size:0.84rem;">9. Dashboard Banners (${(state.banners || []).length} custom)</strong>
              <span style="font-size:0.65rem;font-weight:800;padding:0.14rem 0.48rem;border-radius:999px;background:${state.supabaseConnected ? '#dcfce7' : '#eef2f8'};color:${state.supabaseConnected ? '#15803d' : '#475569'};">
                ${state.supabaseConnected ? 'Supabase Live' : 'Local SQLite'}
              </span>
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-banner-title" placeholder="Title (optional)" />
              <input class="bento-input" id="adm-banner-sub" placeholder="Details (optional)" />
            </div>
            <input class="bento-input" id="adm-banner-url" placeholder="Paste image URL (or upload below)" />
            <input type="file" id="adm-banner-file" accept="image/*" style="font-size:0.72rem;" />
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-add-banner">Add Banner</button>
            ${(state.banners || []).length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No custom banners yet. Add as many as you want!</div>'
              : (state.banners || []).map((b) => `
                  <div class="toggle-row" style="gap:0.5rem;">
                    <span style="display:flex;align-items:center;gap:0.48rem;min-inline-size:0;">
                      <img src="${b.image_url}" alt="" style="inline-size:3.2rem;block-size:1.9rem;object-fit:cover;border-radius:0.42rem;flex-shrink:0;border:1px solid var(--border-soft);" />
                      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:0.74rem;font-weight:700;">${b.title || 'Custom Banner'}</span>
                    </span>
                    <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-banner-del="${b.id}">Delete</button>
                  </div>
                `).join('')}
          </div>
        `;

        container.querySelector('#adm-save-student').addEventListener('click', async () => {
          await apiPost('/api/admin/student/issue', {
            student_id_no: container.querySelector('#adm-sid').value,
            full_name: container.querySelector('#adm-name').value,
            address: container.querySelector('#adm-addr').value,
          });
          renderFullAdminPanel(container);
        });
        container.querySelectorAll('[data-creq-ok]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/course-requests/decide', { id: Number(b.getAttribute('data-creq-ok')), decision: 'approved' });
          renderFullAdminPanel(container);
        }));
        container.querySelectorAll('[data-creq-no]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/course-requests/decide', { id: Number(b.getAttribute('data-creq-no')), decision: 'rejected' });
          renderFullAdminPanel(container);
        }));
        container.querySelector('#adm-gate-scan-btn').addEventListener('click', async () => {
          const resp = await apiPost('/api/admin/gate/scan', { qr_value: container.querySelector('#adm-gate-input').value });
          openOkConfirm('Gate Scan', resp && resp.ok ? `Enrolled & verified ${resp.student.full_name} (${resp.student.student_id_no}).` : (resp.error || 'Not found'), '');
          renderFullAdminPanel(container);
        });
        container.querySelector('#adm-gen-cash-qr').addEventListener('click', async () => {
          const resp = await apiPost('/api/admin/cash-qr/generate', { amount: 50 });
          if (resp && resp.ok) {
            openPopup('Admin Cash Payment QR', '', `
              <div style="inline-size:11rem;block-size:11rem;margin:0 auto;padding:0.45rem;background:#fff;border-radius:0.9rem;border:1px solid #dce5f4;">
                ${makeDeterministicQrSvg(resp.token)}
              </div>
              <div style="text-align:center;font-weight:800;font-size:0.86rem;color:#0d5bd9;">${resp.token}</div>
              <div style="text-align:center;font-size:0.72rem;color:var(--ink-muted);">Have the student scan or enter this code in "Paid in cash?"</div>
            `);
          }
          renderFullAdminPanel(container);
        });
        container.querySelectorAll('[data-req-ok]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/requirements/decide', { id: Number(b.getAttribute('data-req-ok')), status: 'approved' });
          renderFullAdminPanel(container);
        }));
        container.querySelectorAll('[data-req-no]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/requirements/decide', { id: Number(b.getAttribute('data-req-no')), status: 'declined' });
          renderFullAdminPanel(container);
        }));
        container.querySelector('#adm-add-sched').addEventListener('click', async () => {
          await apiPost('/api/admin/schedule/add', {
            day_of_week: Number(container.querySelector('#adm-sch-day').value),
            subject: container.querySelector('#adm-sch-subj').value,
            time_range: container.querySelector('#adm-sch-time').value,
            room: container.querySelector('#adm-sch-room').value,
            teacher: container.querySelector('#adm-sch-teacher').value,
          });
          openOkConfirm('Schedule Updated', 'Class added to student timetable.', '');
        });
        container.querySelector('#adm-add-mod').addEventListener('click', async () => {
          await apiPost('/api/admin/modules/add', {
            subject: container.querySelector('#adm-mod-subj').value,
            title: container.querySelector('#adm-mod-title').value,
            url: container.querySelector('#adm-mod-url').value,
          });
          openOkConfirm('Module Added', 'Learning material is now visible in Modules.', '');
        });
        container.querySelector('#adm-add-banner').addEventListener('click', async () => {
          const title = (container.querySelector('#adm-banner-title').value || '').trim();
          const subtitle = (container.querySelector('#adm-banner-sub').value || '').trim();
          const urlVal = (container.querySelector('#adm-banner-url').value || '').trim();
          const fileInput = container.querySelector('#adm-banner-file');
          const file = fileInput && fileInput.files && fileInput.files[0];

          const submitBanner = async (imgSrc) => {
            if (!imgSrc) {
              openOkConfirm('Missing Image', 'Please upload an image or paste an image URL first.', '');
              return;
            }
            const resp = await apiPost('/api/admin/banners/add', {
              title,
              subtitle,
              image_data: imgSrc.startsWith('data:') ? imgSrc : '',
              image_url: imgSrc.startsWith('data:') ? '' : imgSrc,
            });
            if (resp && resp.ok) {
              renderFullAdminPanel(container);
              openOkConfirm('Banner Added', resp.supabase ? 'Saved to Supabase and live on the Dashboard.' : 'Saved and live on the Dashboard.', '');
            } else {
              openOkConfirm('Banner Error', (resp && resp.error) || 'Could not save banner.', '');
            }
          };

          if (file) {
            const reader = new FileReader();
            reader.onload = () => submitBanner(String(reader.result));
            reader.readAsDataURL(file);
          } else {
            await submitBanner(urlVal);
          }
        });
        container.querySelectorAll('[data-banner-del]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/banners/delete', { id: Number(b.getAttribute('data-banner-del')) });
          renderFullAdminPanel(container);
        }));
      }

      // Hook up new subpanels (schedule, modules, exams-abcd, cash-council -> QR scanner)
      document.querySelectorAll('.js-open-subpanel').forEach((el) => {
        const key = el.getAttribute('data-subpanel');
        if (key === 'schedule' || key === 'modules' || key === 'exams-abcd' || key === 'cash-council') {
          const clone = el.cloneNode(true);
          el.replaceWith(clone);
          clone.addEventListener('click', () => {
            if (key === 'schedule') openScheduleTimetable();
            else if (key === 'modules') openModulesSubpanel();
            else if (key === 'exams-abcd') openExamsSubpanel();
            else if (key === 'cash-council') openCashQrScanner();
          });
        }
      });

      const reopenBtn = document.getElementById('reopen-teacher-panel');
      if (reopenBtn) {
        const freshReopen = reopenBtn.cloneNode(true);
        reopenBtn.replaceWith(freshReopen);
        freshReopen.addEventListener('click', activateFullAdminPanel);
      }

      // Initial hydrate from SQLite backend (/api/state)
      fetch('/api/state').then((r) => r.json()).then(applyServerState).catch(() => syncAllStudentViews());
      updateTimeGreeting();

    })();

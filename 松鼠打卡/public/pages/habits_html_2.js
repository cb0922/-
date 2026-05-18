

        const ICONS = ['star','book','sun','activity','moon','heart','check','target','award','trophy','bookmark','edit','file','calendar','clock','user','smile','lightbulb','eye','droplet','home','users'];

        const COLORS = ['#4A7BF7','#22C55E','#F59E0B','#EF4444','#8B5CF6','#EC4899','#14B8A6','#6366F1','#84CC16','#F97316'];

        let currentFilter = 'active';

        let habits = [];

        let selectedIcon = 'star';

        let selectedColor = '#4A7BF7';

        let selectedTemplates = new Set();



        function navigateTo(page) {

            const map = { dashboard: '/', study: '/study-plans', habit: '/habits', stats: '/dashboard', achievements: '/achievements', pet: '/pet', logs: '/logs', help: '/help' };

            if (map[page]) window.location.href = map[page];

        }



        function toggleUserMenu() {

            if (confirm('确定要退出登录吗？)) {

                API.utils.setToken(null); API.utils.setCurrentUser(null); window.location.href = '/login';

            }

        }



        function showToast(msg) {

            const t = document.getElementById('toast'); t.textContent = msg; t.classList.add('show'); setTimeout(() => t.classList.remove('show'), 2500);

        }



        function setFilter(f) {

            currentFilter = f;

            document.querySelectorAll('.filter-btn').forEach(b => b.classList.toggle('active', b.dataset.filter === f));

            renderHabits();

        }



        function initPickers() {

            const ip = document.getElementById('iconPicker');

            ip.innerHTML = ICONS.map(i => `<div class="icon-option ${i===selectedIcon?'active':''}" data-icon="${i}" onclick="selectIcon('${i}')">${getIconSvg(i)}</div>`).join('');

            const cp = document.getElementById('colorPicker');

            cp.innerHTML = COLORS.map(c => `<div class="color-option ${c===selectedColor?'active':''}" style="background:${c}" data-color="${c}" onclick="selectColor('${c}')"></div>`).join('');

        }



        const TEMPLATE_POSITIVE = [

            { name: '按时起床', icon: 'sun', color: '#F59E0B', points: 2 },

            { name: '主动刷牙洗脸', icon: 'droplet', color: '#3B82F6', points: 1 },

            { name: '每日练字(不少于30分钟)', icon: 'edit', color: '#8B5CF6', points: 2 },

            { name: '完成各科作业', icon: 'file', color: '#3B82F6', points: 5 },

            { name: '复习今日所学', icon: 'book', color: '#22C55E', points: 2 },

            { name: '预习明日课程', icon: 'calendar', color: '#F97316', points: 2 },

            { name: '课外书阅读(不少于30分钟)', icon: 'book', color: '#14B8A6', points: 2 },

            { name: '坐姿、握笔标准', icon: 'target', color: '#A855F7', points: 2 },

            { name: '每日运动(跳绳/球类/跑步)', icon: 'activity', color: '#EF4444', points: 3 },

            { name: '主动洗澡、洗漱', icon: 'droplet', color: '#3B82F6', points: 1 },

            { name: '主动整理书包、课桌', icon: 'home', color: '#F59E0B', points: 1 },

            { name: '吃饭认真、不挑食', icon: 'check', color: '#22C55E', points: 1 },

            { name: '睡觉、起床不拖拉', icon: 'moon', color: '#6366F1', points: 2 },

            { name: '自己整理书桌、衣柜', icon: 'home', color: '#F97316', points: 2 },

            { name: '尊敬长辈、不顶嘴', icon: 'heart', color: '#EC4899', points: 3 },

            { name: '主动和认识的人打招呼', icon: 'users', color: '#3B82F6', points: 2 },

            { name: '公共场合不大声喧哗', icon: 'volume-x', color: '#A855F7', points: 2 },

            { name: '遇到难题想办法解决', icon: 'lightbulb', color: '#F97316', points: 5 },

            { name: '遇到问题不哭', icon: 'shield', color: '#3B82F6', points: 5 }

        ];

        const TEMPLATE_NEGATIVE = [

            { name: '不认真完成各科作业', icon: 'alert-circle', color: '#EF4444', points: -5 },

            { name: '没有复习今日所学', icon: 'x-circle', color: '#EF4444', points: -1 },

            { name: '没有预习明日课程', icon: 'x-circle', color: '#EF4444', points: -2 },

            { name: '没有进行每日练字', icon: 'x-circle', color: '#EF4444', points: -1 },

            { name: '坐姿、握笔不标准', icon: 'alert-triangle', color: '#EF4444', points: -2 },

            { name: '没有进行课外书阅读', icon: 'x-circle', color: '#EF4444', points: -2 },

            { name: '做作业好动、不认真', icon: 'alert-circle', color: '#EF4444', points: -5 },

            { name: '不主动洗漱', icon: 'x-circle', color: '#EF4444', points: -2 },

            { name: '不主动整理书包、课桌', icon: 'x-square', color: '#EF4444', points: -1 },

            { name: '吃饭不认真、挑食', icon: 'alert-circle', color: '#EF4444', points: -2 },

            { name: '吃饭超过30分钟', icon: 'x-circle', color: '#EF4444', points: -1 },

            { name: '睡觉、起床拖拉磨蹭', icon: 'alert-triangle', color: '#EF4444', points: -1 },

            { name: '乱扔东西、垃圾', icon: 'trash-2', color: '#EF4444', points: -3 },

            { name: '不尊老爱幼', icon: 'alert-circle', color: '#EF4444', points: -3 },

            { name: '没完成运动任务', icon: 'x-circle', color: '#EF4444', points: -3 },

            { name: '单元测试85分以下', icon: 'alert-triangle', color: '#EF4444', points: -3 },

            { name: '单元测试70分以下', icon: 'alert-circle', color: '#EF4444', points: -5 },

            { name: '单元测试不及格', icon: 'x-circle', color: '#EF4444', points: -10 },

            { name: '被老师批评', icon: 'alert-circle', color: '#EF4444', points: -10 },

            { name: '老师找家长', icon: 'phone-missed', color: '#EF4444', points: -15 },

            { name: '乱发脾气', icon: 'frown', color: '#EF4444', points: -3 },

            { name: '和长辈顶嘴', icon: 'alert-circle', color: '#EF4444', points: -5 },

            { name: '说脏话', icon: 'x-octagon', color: '#EF4444', points: -5 },

            { name: '无故哭闹', icon: 'alert-triangle', color: '#EF4444', points: -3 }

        ];



        const SVG_MAP = {

            star: '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>',

            book: '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>',

            sun: '<circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line>',

            activity: '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>',

            moon: '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>',

            heart: '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>',

            check: '<polyline points="20 6 9 17 4 12"></polyline>',

            target: '<circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle>',

            award: '<circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline>',

            trophy: '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"></path><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"></path><path d="M4 22h16"></path><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"></path><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"></path><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"></path>',

            bookmark: '<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"></path>',

            edit: '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>',

            file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline>',

            calendar: '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line>',

            clock: '<circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>',

            user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle>',

            smile: '<circle cx="12" cy="12" r="10"></circle><path d="M8 14s1.5 2 4 2 4-2 4-2"></path><line x1="9" y1="9" x2="9.01" y2="9"></line><line x1="15" y1="9" x2="15.01" y2="9"></line>',

            lightbulb: '<path d="M9 18h6"></path><path d="M10 22h4"></path><path d="M12 2a7 7 0 0 0-7 7c0 2.38 1.19 4.47 3 5.74V17a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2v-2.26c1.81-1.27 3-3.36 3-5.74a7 7 0 0 0-7-7z"></path>',

            eye: '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle>',

            droplet: '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"></path>',

            home: '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline>',

            users: '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path>',

            headphones: '<path d="M3 18v-6a9 9 0 0 1 18 0v6"></path><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"></path>',

            shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>',

            'volume-x': '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>',

            'alert-circle': '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>',

            'x-circle': '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>',

            'alert-triangle': '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>',

            'x-square': '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="9" y1="9" x2="15" y2="15"></line><line x1="15" y1="9" x2="9" y2="15"></line>',

            'trash-2': '<polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line>',

            'x-octagon': '<polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"></polygon><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>',

            'phone-missed': '<line x1="23" y1="1" x2="17" y2="7"></line><line x1="17" y1="1" x2="23" y2="7"></line><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>',

            frown: '<circle cx="12" cy="12" r="10"></circle><path d="M16 16s-1.5-2-4-2-4 2-4 2"></path><line x1="9" y1="9" x2="9.01" y2="9"></line><line x1="15" y1="9" x2="15.01" y2="9"></line>'

        };

        function getIconSvg(name) {

            return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:18px;height:18px;">${SVG_MAP[name]||SVG_MAP.star}</svg>`;

        }



        function switchTemplateTab(tab, btn) {

            btn.parentElement.querySelectorAll('button').forEach(b => b.classList.remove('active'));

            btn.classList.add('active');

            renderTemplates(tab);

        }



        function renderTemplates(tab) {

            const list = tab === 'positive' ? TEMPLATE_POSITIVE : TEMPLATE_NEGATIVE;

            const el = document.getElementById('templateGrid');

            el.innerHTML = list.map(t => {

                const key = tab + '|' + t.name;

                const selected = selectedTemplates.has(key) ? 'selected' : '';

                return `<div class="template-chip ${selected}" onclick="toggleTemplate('${tab}', '${t.name.replace(/'/g, "\\'")}')">${getIconSvg(t.icon)}<span>${t.name}</span></div>`;

            }).join('');

            const btn = document.getElementById('batchAddBtn');

            if (btn) btn.disabled = selectedTemplates.size === 0;

        }



        function toggleTemplate(tab, name) {

            const key = tab + '|' + name;

            if (selectedTemplates.has(key)) selectedTemplates.delete(key);

            else selectedTemplates.add(key);

            renderTemplates(tab);

        }



        async function batchAddTemplates() {

            if (selectedTemplates.size === 0) return;

            const btn = document.getElementById('batchAddBtn');

            btn.disabled = true; btn.textContent = '添加中..';

            let added = 0;

            for (const key of selectedTemplates) {

                const [tab, name] = key.split('|');

                const list = tab === 'positive' ? TEMPLATE_POSITIVE : TEMPLATE_NEGATIVE;

                const t = list.find(x => x.name === name);

                if (!t) continue;

                const data = {

                    name: t.name,

                    description: (t.points < 0 ? '记录' : '每日') + t.name + (t.points < 0 ? '情况' : '打卡'),

                    icon: t.icon, color: t.color,

                    habit_type: 'daily_once',

                    points: t.points

                };

                try { await API.habits.create(data); added++; } catch(e){}

            }

            selectedTemplates.clear();

            showToast(`成功添加 ${added} 个习惯`);

            renderTemplates(document.querySelector('#templateGroup .filter-btn.active')?.textContent.includes('正向') ? 'positive' : 'negative');

            btn.textContent = '批量添加选中模板';

            closeModal(); loadHabits();

        }



        function applyTemplate(tab, name) {

            const list = tab === 'positive' ? TEMPLATE_POSITIVE : TEMPLATE_NEGATIVE;

            const t = list.find(x => x.name === name);

            if (!t) return;

            document.getElementById('habitName').value = t.name;

            document.getElementById('habitDesc').value = (t.points < 0 ? '记录' : '每日') + t.name + (t.points < 0 ? '情况' : '打卡');

            document.getElementById('habitPoints').value = t.points;

            updatePointsStyle(document.getElementById('habitPoints'));

            document.getElementById('habitType').value = t.points < 0 ? 'daily_once' : (t.name.includes('整理') || t.name.includes('打招呼') || t.name.includes('发脾气') || t.name.includes('哭闹') ? 'daily_multiple' : 'daily_once');

            selectedIcon = t.icon;

            selectedColor = t.color;

            initPickers();

        }



        function updatePointsStyle(input) {

            const val = parseInt(input.value) || 0;

            const tag = document.getElementById('negativeTag');

            if (val < 0) {

                input.style.borderColor = '#EF4444';

                input.style.color = '#EF4444';

                if (tag) tag.style.display = 'block';

            } else {

                input.style.borderColor = '#e5e7eb';

                input.style.color = '#1f2937';

                if (tag) tag.style.display = 'none';

            }

        }



        function selectIcon(i){ selectedIcon=i; initPickers(); }

        function selectColor(c){ selectedColor=c; initPickers(); }



        async function loadHabits() {

            try {

                const res = await API.habits.getList({ status: currentFilter === 'all' ? '' : currentFilter, pageSize: 100 });

                habits = res.data?.list || res.data || [];

                renderHabits();

            } catch(e){ showToast('加载习惯失败'); }

        }



        function renderHabits() {

            const grid = document.getElementById('habitsGrid');

            let list = habits;

            if (currentFilter === 'active') list = habits.filter(h => h.status === 'active');

            else if (currentFilter === 'paused') list = habits.filter(h => h.status === 'paused');

            if (list.length === 0) {

                grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><div class="empty-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:1em;height:1em;display:inline-block;vertical-align:middle;"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg></div><div class="empty-title">还没有习惯</div><div class="empty-desc">添加第一个习惯，开启自律之旅</div><button class="btn-add" onclick="openModal()">添加习惯</button></div>`;

                return;

            }

            grid.innerHTML = list.map(h => `

                <div class="habit-card">

                    <div class="habit-header">

                        <div class="habit-icon" style="background:${h.color}">${getIconSvg(h.icon)}</div>

                        <div class="habit-title">

                            <div class="habit-name">${h.name}</div>

                            <div class="habit-desc">${h.description || '每日'+h.name+'打卡'}</div>

                        </div>

                    </div>

                    <div class="habit-meta">

                        <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:1em;height:1em;display:inline-block;vertical-align:middle;"><polyline points="17 1 21 5 17 9"></polyline><path d="M3 11V9a4 4 0 0 1 4-4h14"></path><polyline points="7 23 3 19 7 15"></polyline><path d="M21 13v2a4 4 0 0 1-4 4H3"></path></svg> ${typeText(h.habit_type)}</span>

                        <span>分${h.points > 0 ? '+' : ''}${h.points}</span>

                        <span>次${h.total_checkins || 0}次</span>

                        ${h.last_checkin ? `<span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:1em;height:1em;display:inline-block;vertical-align:middle;"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg> ${h.last_checkin}</span>` : ''}

                    </div>

                    <div class="habit-actions">

                        <button class="btn-checkin" onclick="checkin(${h.id})" ${h.checkedToday ? 'disabled' : ''}>${h.checkedToday ? '已打卡' : '打卡'}</button>

                        <button class="btn-edit" onclick="editHabit(${h.id})">编辑</button>

                        <button class="btn-delete" onclick="deleteHabit(${h.id})">删除</button>

                    </div>

                </div>

            `).join('');

        }



        function typeText(t){ return { daily_once:'每日一次', daily_multiple:'每日多次', weekly:'每周' }[t] || t; }



        async function checkin(id) {

            try {

                await API.checkins.checkin(id);

                showToast('打卡成功！');

                loadHabits();

            } catch(e){ showToast(e.message || '打卡失败'); }

        }



        function openModal(id=null) {

            document.getElementById('habitModal').classList.add('active');

            if (id) {

                const h = habits.find(x => x.id === id);

                document.getElementById('modalTitle').textContent = '编辑习惯';

                document.getElementById('habitId').value = h.id;

                document.getElementById('habitName').value = h.name;

                document.getElementById('habitDesc').value = h.description || '';

                document.getElementById('habitType').value = h.habit_type;

                document.getElementById('habitPoints').value = h.points;

                updatePointsStyle(document.getElementById('habitPoints'));

                selectedIcon = h.icon; selectedColor = h.color;

            } else {

                document.getElementById('modalTitle').textContent = '添加习惯';

                document.getElementById('habitId').value = '';

                document.getElementById('habitName').value = '';

                document.getElementById('habitDesc').value = '';

                document.getElementById('habitType').value = 'daily_once';

                document.getElementById('habitPoints').value = 1;

                updatePointsStyle(document.getElementById('habitPoints'));

                selectedIcon = 'star'; selectedColor = '#4A7BF7';

            }

            initPickers();

            if (!id) {

                selectedTemplates.clear();

                const btns = document.querySelectorAll('#templateGroup .filter-btn');

                btns.forEach(b => b.classList.remove('active'));

                btns[0].classList.add('active');

                renderTemplates('positive');

            }

        }

        function closeModal(){ document.getElementById('habitModal').classList.remove('active'); }



        async function saveHabit() {

            const id = document.getElementById('habitId').value;

            const data = {

                name: document.getElementById('habitName').value.trim(),

                description: document.getElementById('habitDesc').value.trim(),

                icon: selectedIcon, color: selectedColor,

                habit_type: document.getElementById('habitType').value,

                points: parseInt(document.getElementById('habitPoints').value) || 1

            };

            if (!data.name) { showToast('请输入习惯名称'); return; }

            try {

                if (id) { await API.habits.update(id, data); showToast('修改成功'); }

                else { await API.habits.create(data); showToast('添加成功'); }

                closeModal(); loadHabits();

            } catch(e){ showToast(e.message || '保存失败'); }

        }



        function editHabit(id){ openModal(id); }



        async function deleteHabit(id) {

            if (!confirm('确定要删除这个习惯吗？)) return;

            try { await API.habits.delete(id); showToast('删除成功'); loadHabits(); }

            catch(e){ showToast('删除失败'); }

        }



        document.addEventListener('DOMContentLoaded', async () => {

            if (!API.utils.isLoggedIn()) { window.location.href = '/login'; return; }

            const user = API.utils.getCurrentUser() || {};

            document.getElementById('miniName').textContent = user.nickname || user.username || '用户';

            document.getElementById('miniAvatar').textContent = (user.nickname || user.username || '用').charAt(0);

            initPickers(); await loadHabits();

        });

    
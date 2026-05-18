/**
 * 松鼠打卡 - API 封装
 * 统一处理请求、认证、错误
 */
const API = {
    baseURL: '',

    // 获取 Token
    getToken() {
        return localStorage.getItem('token');
    },

    // 设置 Token
    setToken(token) {
        if (token) {
            localStorage.setItem('token', token);
        } else {
            localStorage.removeItem('token');
        }
    },

    // 获取当前用户
    getCurrentUser() {
        try {
            const user = localStorage.getItem('user');
            return user ? JSON.parse(user) : null;
        } catch {
            return null;
        }
    },

    setCurrentUser(user) {
        if (user) {
            localStorage.setItem('user', JSON.stringify(user));
        } else {
            localStorage.removeItem('user');
        }
    },

    // 检查登录状态
    isLoggedIn() {
        return !!this.getToken();
    },

    // 通用请求封装
    async request(method, endpoint, data = null, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        const token = this.getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const config = {
            method,
            headers,
            ...options
        };

        if (data && method !== 'GET') {
            config.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(url, config);
            const result = await response.json();

            if (!response.ok) {
                if (response.status === 401) {
                    this.setToken(null);
                    this.setCurrentUser(null);
                    window.location.href = '/login';
                }
                throw new Error(result.message || `请求失败: ${response.status}`);
            }

            return result;
        } catch (error) {
            console.error('API 请求错误:', error);
            throw error;
        }
    },

    // 快捷方法
    get(endpoint, options = {}) {
        return this.request('GET', endpoint, null, options);
    },

    post(endpoint, data, options = {}) {
        return this.request('POST', endpoint, data, options);
    },

    put(endpoint, data, options = {}) {
        return this.request('PUT', endpoint, data, options);
    },

    delete(endpoint, options = {}) {
        return this.request('DELETE', endpoint, null, options);
    },

    // ============================================
    // 认证相关
    // ============================================
    auth: {
        register(data) {
            return API.post('/api/auth/register', data);
        },
        login(data) {
            return API.post('/api/auth/login', data);
        },
        getProfile() {
            return API.get('/api/auth/profile');
        },
        logout() {
            API.setToken(null);
            API.setCurrentUser(null);
            return Promise.resolve();
        }
    },

    // ============================================
    // AI 对话（新增）
    // ============================================
    chat: {
        send(message, history = []) {
            return API.post('/api/chat/send', { message, history });
        },
        getHistory(page = 1, pageSize = 50) {
            return API.get(`/api/chat/history?page=${page}&pageSize=${pageSize}`);
        },
        clear() {
            return API.post('/api/chat/clear');
        }
    },

    // ============================================
    // 习惯
    // ============================================
    habits: {
        list() {
            return API.get('/api/habits');
        },
        create(data) {
            return API.post('/api/habits', data);
        },
        checkin(habitId, note = '') {
            return API.post('/api/checkins', { habit_id: habitId, note });
        }
    },

    // ============================================
    // 宠物
    // ============================================
    pet: {
        getStatus() {
            return API.get('/api/points/pet');
        },
        interact(action) {
            return API.post('/api/points/pet/interact', { action });
        },
        feed() {
            return API.post('/api/points/pet/feed');
        },
        play() {
            return API.post('/api/points/pet/play');
        },
        clean() {
            return API.post('/api/points/pet/clean');
        }
    },

    // ============================================
    // 专注计时
    // ============================================
    focus: {
        start(minutes, taskName) {
            return API.post('/api/chat/send', {
                message: `专注${minutes}分钟${taskName ? '做' + taskName : ''}`,
                history: []
            });
        },
        end(sessionId, actualMinutes) {
            return API.post('/api/focus/end', { session_id: sessionId, actual_minutes: actualMinutes });
        },
        stats(period = 'week') {
            return API.get(`/api/focus/stats?period=${period}`);
        }
    },

    // ============================================
    // 积分
    // ============================================
    points: {
        overview() {
            return API.get('/api/points/overview');
        }
    },

    // ============================================
    // 统计
    // ============================================
    analytics: {
        dashboard() {
            return API.get('/api/analytics/dashboard');
        }
    }
};

// 工具函数
API.utils = {
    getToken() {
        return localStorage.getItem('token');
    },

    setToken(token) {
        if (token) {
            localStorage.setItem('token', token);
        } else {
            localStorage.removeItem('token');
        }
    },

    getCurrentUser() {
        try {
            const user = localStorage.getItem('user');
            return user ? JSON.parse(user) : null;
        } catch {
            return null;
        }
    },

    setCurrentUser(user) {
        if (user) {
            localStorage.setItem('user', JSON.stringify(user));
        } else {
            localStorage.removeItem('user');
        }
    },

    isLoggedIn() {
        return !!this.getToken();
    },

    formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('zh-CN', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    },

    formatDuration(minutes) {
        if (minutes < 60) return `${minutes}分钟`;
        const h = Math.floor(minutes / 60);
        const m = minutes % 60;
        return m > 0 ? `${h}小时${m}分钟` : `${h}小时`;
    }
};

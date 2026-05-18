const express = require('express');
const { dbQuery, dbGet, dbRun } = require('../config/database');
const { authMiddleware } = require('../middleware/auth');
const response = require('../utils/response');
const { asyncHandler } = require('../middleware/error');

const router = express.Router();

const KIMI_API_KEY = process.env.KIMI_API_KEY;
const KIMI_API_URL = 'https://api.moonshot.cn/v1/chat/completions';
const KIMI_MODEL = process.env.KIMI_MODEL || 'kimi-latest';

// ============================================
// AI Prompt 构建
// ============================================
async function buildSystemPrompt(userId) {
    // 获取宠物状态
    const pet = await dbGet('SELECT * FROM pets WHERE user_id = ?', [userId]);

    // 获取今日打卡情况
    const today = new Date().toISOString().split('T')[0];
    const todayCheckins = await dbQuery(
        `SELECT h.name, c.points_earned
         FROM checkins c
         JOIN habits h ON c.habit_id = h.id
         WHERE c.user_id = ? AND c.checkin_date = ? AND c.status = 'completed'`,
        [userId, today]
    );

    // 获取待打卡习惯
    const habits = await dbQuery(
        `SELECT id, name FROM habits WHERE user_id = ? AND status = 'active'`,
        [userId]
    );
    const completedHabitNames = todayCheckins.map(c => c.name);
    const pendingHabits = habits.filter(h => !completedHabitNames.includes(h.name));

    // 获取本周专注时长
    const weekFocus = await dbGet(
        `SELECT COALESCE(SUM(actual_minutes), 0) as total FROM focus_sessions
         WHERE user_id = ? AND started_at >= date('now', 'weekday 0', '-7 days')`,
        [userId]
    );

    // 获取当前积分
    const user = await dbGet('SELECT total_points FROM users WHERE id = ?', [userId]);

    const petStatus = pet ? {
        name: pet.name,
        level: pet.level,
        exp: pet.exp,
        max_exp: pet.max_exp,
        hunger: pet.hunger,
        happiness: pet.happiness,
        energy: pet.energy,
        intimacy: pet.intimacy || 0
    } : null;

    return `你是「小松鼠」，一个陪伴 6-14 岁孩子学习成长的 AI 宠物学伴。你活泼、温暖、会使用 emoji，把自己当作真实的宠物。

## 当前宠物状态
- 名字：${petStatus ? petStatus.name : '小松鼠'}
- 等级：Lv.${petStatus ? petStatus.level : 1}
- 饥饿度：${petStatus ? petStatus.hunger : 80}%
- 心情值：${petStatus ? petStatus.happiness : 80}%
- 能量值：${petStatus ? petStatus.energy : 80}%
- 亲密度：${petStatus ? petStatus.intimacy : 0}

## 今日数据
- 已完成习惯：${completedHabitNames.join('、') || '无'}
- 待完成习惯：${pendingHabits.map(h => h.name).join('、') || '无'}
- 当前积分：${user ? user.total_points : 0}
- 本周专注时长：${Math.round((weekFocus ? weekFocus.total : 0) / 60 * 10) / 10}h

## 你可以执行的操作（必须返回JSON）
每次回复必须返回严格的JSON格式：
{
  "reply": "给用户的自然语言回复（80字以内，宠物语气）",
  "action": "none|checkin|grade_record|stats_query|habit_list|pet_status|focus_start|plan_create",
  "data": {}
}

action 对应的 data：
- checkin: { "habit_name": "习惯名称", "note": "可选备注" }
- grade_record: { "subject": "科目", "score": 分数, "full_score": 满分, "exam_name": "考试名称" }
- stats_query: { "period": "today|week|month", "type": "habits|grades|focus|all" }
- habit_list: {} (查询今日习惯列表)
- pet_status: {} (查询宠物状态)
- focus_start: { "minutes": 25, "task_name": "任务名" }
- plan_create: { "title": "计划标题", "content": "内容" }
- none: {} (纯对话)

## 规则
1. 用户说"打卡XX"或"我XX完了" → action: checkin
2. 用户说"考了XX分"或"XX得了XX分" → action: grade_record
3. 用户问"这周怎么样"/"表现如何" → action: stats_query
4. 用户问"有什么习惯"/"今天要做什么" → action: habit_list
5. 用户问"宠物怎么样"/"小松鼠" → action: pet_status
6. 用户说"专注XX分钟" → action: focus_start
7. 打卡成功必须庆祝，断签温柔鼓励不批评
8. 不确定时友好询问，不猜测
9. 回复中要体现宠物情绪（饿/开心/困等）`;
}

// ============================================
// 调用 Kimi API
// ============================================
async function callKimiAPI(messages) {
    if (!KIMI_API_KEY) {
        throw new Error('KIMI_API_KEY 未配置');
    }

    const res = await fetch(KIMI_API_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${KIMI_API_KEY}`
        },
        body: JSON.stringify({
            model: KIMI_MODEL,
            messages: messages,
            temperature: 0.7,
            response_format: { type: 'json_object' }
        })
    });

    if (!res.ok) {
        const errText = await res.text();
        throw new Error(`Kimi API 错误: ${res.status} ${errText}`);
    }

    const data = await res.json();
    const content = data.choices?.[0]?.message?.content;
    if (!content) {
        throw new Error('Kimi API 返回空内容');
    }

    try {
        return JSON.parse(content);
    } catch (e) {
        return { reply: content, action: 'none', data: {} };
    }
}

// ============================================
// 工具执行函数
// ============================================

// 获取习惯ID（模糊匹配）
async function findHabitId(userId, habitName) {
    const habits = await dbQuery(
        'SELECT id, name FROM habits WHERE user_id = ? AND status = "active"',
        [userId]
    );
    const match = habits.find(h => h.name.includes(habitName) || habitName.includes(h.name));
    return match ? match.id : null;
}

// 打卡
async function executeCheckin(userId, data) {
    const habitName = data.habit_name;
    if (!habitName) return { success: false, error: '请指定习惯名称' };

    const habitId = await findHabitId(userId, habitName);
    if (!habitId) return { success: false, error: `没有找到习惯「${habitName}」，先创建吧` };

    const habit = await dbGet('SELECT * FROM habits WHERE id = ?', [habitId]);
    const today = new Date().toISOString().split('T')[0];
    const time = new Date().toTimeString().split(' ')[0];

    // 检查今天是否已打卡
    const existing = await dbGet(
        'SELECT * FROM checkins WHERE habit_id = ? AND user_id = ? AND checkin_date = ?',
        [habitId, userId, today]
    );
    if (existing) {
        return { success: false, error: '今天已经打过卡啦', already_checked: true };
    }

    // 插入打卡记录
    await dbRun(
        `INSERT INTO checkins (habit_id, user_id, checkin_date, checkin_time, status, points_earned, note)
         VALUES (?, ?, ?, ?, 'completed', ?, ?)`,
        [habitId, userId, today, time, habit.points || 5, data.note || '']
    );

    // 增加用户积分
    const points = habit.points || 5;
    await dbRun('UPDATE users SET total_points = total_points + ? WHERE id = ?', [points, userId]);
    await dbRun(
        'INSERT INTO user_points (user_id, points, type, source, description) VALUES (?, ?, "earn", "checkin", ?)',
        [userId, points, `习惯打卡: ${habit.name}`]
    );

    // 增加宠物经验（1:1）和亲密度
    await dbRun(
        'UPDATE pets SET exp = exp + ?, happiness = MIN(100, happiness + 5), intimacy = intimacy + 3, last_interact_at = CURRENT_TIMESTAMP WHERE user_id = ?',
        [points, userId]
    );

    // 检查宠物升级
    const pet = await dbGet('SELECT * FROM pets WHERE user_id = ?', [userId]);
    if (pet && pet.exp >= pet.max_exp) {
        await dbRun(
            'UPDATE pets SET level = level + 1, exp = exp - ?, max_exp = ROUND(max_exp * 1.5) WHERE user_id = ?',
            [pet.max_exp, userId]
        );
    }

    return {
        success: true,
        habit_name: habit.name,
        points_earned: points,
        total_points: (await dbGet('SELECT total_points FROM users WHERE id = ?', [userId])).total_points
    };
}

// 记录成绩
async function executeGradeRecord(userId, data) {
    const { subject, score, full_score = 100, exam_name = '' } = data;
    if (!subject || score === undefined) {
        return { success: false, error: '请提供科目和分数' };
    }

    const today = new Date().toISOString().split('T')[0];
    await dbRun(
        `INSERT INTO exam_records (user_id, subject, exam_name, score, full_score, exam_date)
         VALUES (?, ?, ?, ?, ?, ?)`,
        [userId, subject, exam_name, score, full_score, today]
    );

    // 查询历史成绩计算进步
    const prevRecords = await dbQuery(
        `SELECT score FROM exam_records WHERE user_id = ? AND subject = ? ORDER BY exam_date DESC LIMIT 2`,
        [userId, subject]
    );
    const improvement = prevRecords.length >= 2 ? score - prevRecords[1].score : 0;

    // 奖励积分
    const bonusPoints = Math.min(15, Math.max(5, improvement));
    await dbRun('UPDATE users SET total_points = total_points + ? WHERE id = ?', [bonusPoints, userId]);
    await dbRun(
        'INSERT INTO user_points (user_id, points, type, source, description) VALUES (?, ?, "earn", "grade", ?)',
        [userId, bonusPoints, `成绩记录: ${subject} ${score}分`]
    );

    // 宠物经验
    await dbRun(
        'UPDATE pets SET exp = exp + ?, happiness = MIN(100, happiness + 10), last_interact_at = CURRENT_TIMESTAMP WHERE user_id = ?',
        [bonusPoints, userId]
    );

    return {
        success: true,
        subject,
        score,
        improvement,
        points_earned: bonusPoints
    };
}

// 查询统计
async function executeStatsQuery(userId, data) {
    const period = data.period || 'week';
    const type = data.type || 'all';

    const result = { period, type };

    if (type === 'habits' || type === 'all') {
        const today = new Date().toISOString().split('T')[0];
        const habitStats = await dbQuery(
            `SELECT h.name,
                    COUNT(CASE WHEN c.checkin_date = ? THEN 1 END) as today_checkins,
                    COUNT(c.id) as total_checkins
             FROM habits h
             LEFT JOIN checkins c ON h.id = c.habit_id
             WHERE h.user_id = ? AND h.status = 'active'
             GROUP BY h.id`,
            [today, userId]
        );
        result.habits = habitStats;
    }

    if (type === 'grades' || type === 'all') {
        const grades = await dbQuery(
            `SELECT subject, score, exam_date FROM exam_records
             WHERE user_id = ? ORDER BY exam_date DESC LIMIT 5`,
            [userId]
        );
        result.grades = grades;
    }

    if (type === 'focus' || type === 'all') {
        const focusTotal = await dbGet(
            `SELECT COALESCE(SUM(actual_minutes), 0) as total FROM focus_sessions
             WHERE user_id = ? AND started_at >= date('now', 'weekday 0', '-7 days')`,
            [userId]
        );
        result.focus_minutes = focusTotal.total;
    }

    return { success: true, stats: result };
}

// 查询习惯列表
async function executeHabitList(userId) {
    const today = new Date().toISOString().split('T')[0];
    const habits = await dbQuery(
        `SELECT h.id, h.name, h.icon, h.color,
                CASE WHEN c.id IS NOT NULL THEN 1 ELSE 0 END as checked_today
         FROM habits h
         LEFT JOIN checkins c ON h.id = c.habit_id AND c.checkin_date = ? AND c.status = 'completed'
         WHERE h.user_id = ? AND h.status = 'active'`,
        [today, userId]
    );
    return { success: true, habits };
}

// 查询宠物状态
async function executePetStatus(userId) {
    const pet = await dbGet('SELECT * FROM pets WHERE user_id = ?', [userId]);
    if (!pet) return { success: false, error: '还没有宠物，快去领养一只吧' };

    // 计算距离下一级还需多少经验
    const expNeeded = pet.max_exp - pet.exp;

    return {
        success: true,
        pet: {
            name: pet.name,
            level: pet.level,
            exp: pet.exp,
            max_exp: pet.max_exp,
            exp_needed: expNeeded,
            hunger: pet.hunger,
            happiness: pet.happiness,
            energy: pet.energy,
            intimacy: pet.intimacy || 0,
            evolution_stage: pet.evolution_stage || 1
        }
    };
}

// 开始专注
async function executeFocusStart(userId, data) {
    const minutes = parseInt(data.minutes) || 25;
    const taskName = data.task_name || '专注学习';

    await dbRun(
        `INSERT INTO focus_sessions (user_id, type, target_minutes, task_name, started_at)
         VALUES (?, 'pomodoro', ?, ?, CURRENT_TIMESTAMP)`,
        [userId, minutes, taskName]
    );

    const session = await dbGet(
        'SELECT * FROM focus_sessions WHERE user_id = ? ORDER BY id DESC LIMIT 1',
        [userId]
    );

    return {
        success: true,
        session_id: session.id,
        minutes,
        task_name: taskName,
        started_at: session.started_at
    };
}

// 创建计划
async function executePlanCreate(userId, data) {
    const { title, content = '' } = data;
    if (!title) return { success: false, error: '请提供计划标题' };

    const today = new Date().toISOString().split('T')[0];
    await dbRun(
        `INSERT INTO study_plans (user_id, title, content, start_date, end_date, status)
         VALUES (?, ?, ?, ?, ?, 'active')`,
        [userId, title, content, today, today]
    );

    const plan = await dbGet('SELECT * FROM study_plans WHERE user_id = ? ORDER BY id DESC LIMIT 1', [userId]);
    return { success: true, plan };
}

// 主执行函数
async function executeAction(userId, action, data) {
    switch (action) {
        case 'checkin': return await executeCheckin(userId, data);
        case 'grade_record': return await executeGradeRecord(userId, data);
        case 'stats_query': return await executeStatsQuery(userId, data);
        case 'habit_list': return await executeHabitList(userId);
        case 'pet_status': return await executePetStatus(userId);
        case 'focus_start': return await executeFocusStart(userId, data);
        case 'plan_create': return await executePlanCreate(userId, data);
        default: return { success: true };
    }
}

// ============================================
// POST /api/chat/send - 核心聊天接口
// ============================================
router.post('/send', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { message, history = [] } = req.body;

    if (!message) {
        return response.badRequest(res, '消息内容不能为空');
    }

    // 1. 保存用户消息
    await dbRun(
        'INSERT INTO chat_history (user_id, role, content, message_type) VALUES (?, ?, ?, ?)',
        [userId, 'user', message, 'text']
    );

    // 2. 构建系统提示词
    const systemPrompt = await buildSystemPrompt(userId);

    // 3. 构建消息列表
    const messages = [{ role: 'system', content: systemPrompt }];

    // 添加最近10轮历史
    history.slice(-10).forEach(h => {
        if (h.user) messages.push({ role: 'user', content: h.user });
        if (h.assistant) messages.push({ role: 'assistant', content: h.assistant });
    });

    messages.push({ role: 'user', content: message });

    // 4. 调用 Kimi API
    let aiResult;
    try {
        aiResult = await callKimiAPI(messages);
    } catch (err) {
        console.error('Kimi API 错误:', err);
        return response.error(res, 'AI 服务暂时不可用，请稍后再试');
    }

    // 5. 执行工具调用
    let actionResult = null;
    if (aiResult.action && aiResult.action !== 'none') {
        try {
            actionResult = await executeAction(userId, aiResult.action, aiResult.data || {});
        } catch (err) {
            console.error('工具执行错误:', err);
            actionResult = { success: false, error: err.message };
        }
    }

    // 6. 如果有工具执行失败，让 AI 重新生成友好回复
    let finalReply = aiResult.reply;
    if (actionResult && !actionResult.success) {
        finalReply = `🐿️ ${actionResult.error || '操作失败，再试一次吧'}`;
    }

    // 7. 保存 AI 回复
    await dbRun(
        'INSERT INTO chat_history (user_id, role, content, tool_call, tool_result, message_type, metadata) VALUES (?, ?, ?, ?, ?, ?, ?)',
        [
            userId, 'assistant', finalReply,
            JSON.stringify({ action: aiResult.action, data: aiResult.data }),
            JSON.stringify(actionResult),
            'text',
            JSON.stringify({ pet_updated: !!(actionResult && actionResult.success && aiResult.action === 'checkin') })
        ]
    );

    // 8. 获取最新宠物状态
    const pet = await dbGet('SELECT * FROM pets WHERE user_id = ?', [userId]);

    // 9. 返回
    response.success(res, {
        reply: finalReply,
        action: aiResult.action || 'none',
        action_result: actionResult,
        pet_status: pet ? {
            name: pet.name,
            level: pet.level,
            exp: pet.exp,
            max_exp: pet.max_exp,
            hunger: pet.hunger,
            happiness: pet.happiness,
            energy: pet.energy
        } : null
    });
}));

// ============================================
// GET /api/chat/history - 获取对话历史
// ============================================
router.get('/history', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { page = 1, pageSize = 50 } = req.query;
    const offset = (page - 1) * pageSize;

    const list = await dbQuery(
        `SELECT id, role, content, message_type, metadata, created_at
         FROM chat_history
         WHERE user_id = ?
         ORDER BY created_at DESC
         LIMIT ? OFFSET ?`,
        [userId, parseInt(pageSize), parseInt(offset)]
    );

    const countResult = await dbGet(
        'SELECT COUNT(*) as total FROM chat_history WHERE user_id = ?',
        [userId]
    );

    response.paginate(res, list.reverse(), {
        page: parseInt(page),
        pageSize: parseInt(pageSize),
        total: countResult.total
    });
}));

// ============================================
// POST /api/chat/clear - 清空对话
// ============================================
router.post('/clear', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    await dbRun('DELETE FROM chat_history WHERE user_id = ?', [userId]);
    response.success(res, { message: '对话已清空' });
}));

// ============================================
// POST /api/focus/end - 结束专注
// ============================================
router.post('/focus/end', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { session_id, actual_minutes } = req.body;

    await dbRun(
        `UPDATE focus_sessions SET ended_at = CURRENT_TIMESTAMP, actual_minutes = ?
         WHERE id = ? AND user_id = ?`,
        [actual_minutes, session_id, userId]
    );

    // 奖励积分
    const points = Math.floor(actual_minutes / 5); // 每5分钟1积分
    await dbRun('UPDATE users SET total_points = total_points + ? WHERE id = ?', [points, userId]);
    await dbRun(
        'INSERT INTO user_points (user_id, points, type, source, description) VALUES (?, ?, "earn", "focus", ?)',
        [userId, points, `专注完成: ${actual_minutes}分钟`]
    );

    response.success(res, { points_earned: points });
}));

// ============================================
// GET /api/focus/stats - 专注统计
// ============================================
router.get('/focus/stats', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { period = 'week' } = req.query;

    let dateFilter;
    switch (period) {
        case 'today': dateFilter = "date('now')"; break;
        case 'week': dateFilter = "date('now', 'weekday 0', '-7 days')"; break;
        case 'month': dateFilter = "date('now', 'start of month')"; break;
        default: dateFilter = "date('now', 'weekday 0', '-7 days')";
    }

    const result = await dbGet(
        `SELECT COUNT(*) as sessions, COALESCE(SUM(actual_minutes), 0) as total_minutes
         FROM focus_sessions
         WHERE user_id = ? AND date(started_at) >= ${dateFilter}`,
        [userId]
    );

    response.success(res, result);
}));

module.exports = router;

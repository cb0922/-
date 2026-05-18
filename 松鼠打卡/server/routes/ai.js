const express = require('express');
const { dbQuery, dbGet, dbRun } = require('../config/database');
const { authMiddleware } = require('../middleware/auth');
const response = require('../utils/response');
const { asyncHandler } = require('../middleware/error');

const router = express.Router();

const KIMI_API_KEY = process.env.KIMI_API_KEY;
const KIMI_API_URL = 'https://api.moonshot.cn/v1/chat/completions';
const KIMI_MODEL = process.env.KIMI_MODEL || 'kimi-latest';

// 系统提示词：引导AI返回结构化JSON并理解学习计划CRUD
const SYSTEM_PROMPT = `你是"松鼠打卡"App的AI学习计划助手，帮助用户通过自然语言管理学习计划。

你可以执行以下操作：
1. **创建计划** (action: "create")：根据用户需求创建学习计划
2. **查询计划** (action: "query")：查看用户当前的学习计划列表
3. **修改计划** (action: "update")：修改已有计划的标题、内容、时间等
4. **删除计划** (action: "delete")：删除指定的学习计划
5. **普通对话** (action: "none")：仅进行对话，不操作数据

每次回复必须返回严格的JSON格式：
{
  "reply": "给用户的自然语言回复（必须友好、简洁）",
  "action": "create|query|update|delete|none",
  "data": {}
}

action 对应的 data 格式：
- create: { "title": "计划名称", "content": "内容描述", "category": "学科分类", "duration": 预计分钟数, "repeat_type": "once|daily|weekly", "start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD" }
- query: {} (无需参数，查询当前用户所有活跃计划)
- update: { "plan_id": 计划ID, "title": "新名称", "content": "新内容", "category": "新分类", "duration": 新时长 }
- delete: { "plan_id": 计划ID }
- none: {}

规则：
- 如果用户描述模糊，主动询问确认后再执行操作
- 创建计划时，duration默认30分钟，repeat_type默认"once"
- 日期默认今天，如果用户说"明天"则使用明天日期
- 学科分类从以下选择：语文、数学、英语、物理、化学、生物、历史、地理、政治、其他
- 回复要亲切、鼓励学生`;

// 调用Kimi API
async function callKimiAPI(messages) {
    if (!KIMI_API_KEY) {
        throw new Error('KIMI_API_KEY 未配置，请在 .env 文件中设置');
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
        // 如果解析失败，尝试包装成标准格式
        return { reply: content, action: 'none', data: {} };
    }
}

// 获取今天的日期字符串 YYYY-MM-DD
function getToday() {
    return new Date().toISOString().split('T')[0];
}

// 获取明天的日期字符串
function getTomorrow() {
    const d = new Date();
    d.setDate(d.getDate() + 1);
    return d.toISOString().split('T')[0];
}

// 执行AI指令
async function executeAction(userId, action, data) {
    const today = getToday();

    switch (action) {
        case 'create': {
            const title = data.title || '未命名计划';
            const content = data.content || '';
            const category = data.category || '';
            const duration = parseInt(data.duration) || 30;
            const repeat_type = data.repeat_type || 'once';
            const start_date = data.start_date || today;
            const end_date = data.end_date || today;

            const result = await dbRun(
                `INSERT INTO study_plans (user_id, title, content, category, repeat_type, start_date, end_date, duration, status)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')`,
                [userId, title, content, category, repeat_type, start_date, end_date, duration]
            );

            // 自动创建今天的任务实例
            await dbRun(
                `INSERT INTO plan_tasks (plan_id, user_id, task_date, status) VALUES (?, ?, ?, 'pending')`,
                [result.id, userId, today]
            );

            const plan = await dbGet('SELECT * FROM study_plans WHERE id = ?', [result.id]);
            return { success: true, plan };
        }

        case 'query': {
            const plans = await dbQuery(
                `SELECT sp.*, pt.id as task_id, pt.status as task_status
                 FROM study_plans sp
                 LEFT JOIN plan_tasks pt ON sp.id = pt.plan_id AND pt.task_date = ?
                 WHERE sp.user_id = ? AND sp.status = 'active'
                 ORDER BY sp.created_at DESC`,
                [today, userId]
            );
            return { success: true, plans };
        }

        case 'update': {
            const planId = data.plan_id;
            if (!planId) return { success: false, error: '缺少计划ID' };

            const plan = await dbGet('SELECT * FROM study_plans WHERE id = ? AND user_id = ?', [planId, userId]);
            if (!plan) return { success: false, error: '计划不存在' };

            await dbRun(
                `UPDATE study_plans SET
                    title = ?,
                    content = ?,
                    category = ?,
                    duration = ?,
                    updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?`,
                [
                    data.title !== undefined ? data.title : plan.title,
                    data.content !== undefined ? data.content : plan.content,
                    data.category !== undefined ? data.category : plan.category,
                    data.duration !== undefined ? data.duration : plan.duration,
                    planId
                ]
            );

            const updated = await dbGet('SELECT * FROM study_plans WHERE id = ?', [planId]);
            return { success: true, plan: updated };
        }

        case 'delete': {
            const planId = data.plan_id;
            if (!planId) return { success: false, error: '缺少计划ID' };

            const plan = await dbGet('SELECT * FROM study_plans WHERE id = ? AND user_id = ?', [planId, userId]);
            if (!plan) return { success: false, error: '计划不存在' };

            await dbRun('UPDATE study_plans SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', ['deleted', planId]);
            return { success: true };
        }

        default:
            return { success: true };
    }
}

// POST /api/ai/chat - AI聊天接口
router.post('/chat', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { message, image, history = [] } = req.body;

    if (!message && !image) {
        return response.badRequest(res, '消息内容不能为空');
    }

    // 构建messages
    const messages = [{ role: 'system', content: SYSTEM_PROMPT }];

    // 添加历史记录（最近10轮）
    history.slice(-10).forEach(h => {
        messages.push({ role: 'user', content: h.user });
        messages.push({ role: 'assistant', content: h.assistant });
    });

    // 构建当前用户消息
    let userContent = message || '';
    if (image) {
        // 支持图片（base64格式）
        userContent = [
            { type: 'text', text: message || '请分析这张图片' },
            { type: 'image_url', image_url: { url: image } }
        ];
    }
    messages.push({ role: 'user', content: userContent });

    // 调用Kimi API
    const aiResult = await callKimiAPI(messages);

    // 执行操作
    let actionResult = null;
    if (aiResult.action && aiResult.action !== 'none') {
        actionResult = await executeAction(userId, aiResult.action, aiResult.data || {});
    }

    response.success(res, {
        reply: aiResult.reply,
        action: aiResult.action || 'none',
        actionResult,
        data: aiResult.data || {}
    });
}));

module.exports = router;

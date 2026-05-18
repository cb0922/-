const express = require('express');
const { dbQuery, dbGet, dbRun } = require('../config/database');
const { authMiddleware } = require('../middleware/auth');
const { operationLogger } = require('../middleware/logger');
const response = require('../utils/response');
const { asyncHandler } = require('../middleware/error');
const { checkAndUnlockAchievement } = require('./points');

const router = express.Router();

// 获取学习计划列表（含指定日期任务状态）
router.get('/', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const queryDate = req.query.date || new Date().toISOString().split('T')[0];

    const plans = await dbQuery(
        `SELECT sp.*, pt.id as task_id, pt.status as task_status, pt.completed_at
         FROM study_plans sp
         LEFT JOIN plan_tasks pt ON sp.id = pt.plan_id AND pt.task_date = ?
         WHERE sp.user_id = ? AND sp.status = 'active'
         ORDER BY sp.created_at DESC`,
        [queryDate, userId]
    );

    const list = plans.map(p => ({
        id: p.id,
        title: p.title,
        content: p.content,
        category: p.category,
        duration: p.duration,
        repeat_type: p.repeat_type,
        start_date: p.start_date,
        end_date: p.end_date,
        created_at: p.created_at,
        today_task: p.task_id ? {
            id: p.task_id,
            status: p.task_status,
            completed_at: p.completed_at
        } : null
    }));

    response.success(res, list);
}));

// 创建学习计划
router.post('/', authMiddleware, operationLogger('create_study_plan', 'study_plan'), asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { title, content, category, duration, repeat_type, start_date, end_date } = req.body;

    if (!title) {
        return response.badRequest(res, '计划标题不能为空');
    }

    const today = new Date().toISOString().split('T')[0];
    const planResult = await dbRun(
        `INSERT INTO study_plans (user_id, title, content, category, repeat_type, start_date, end_date, duration, status)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')`,
        [userId, title, content || '', category || '', repeat_type || 'daily', start_date || today, end_date || today, duration || 30]
    );

    // 自动创建今天的任务实例
    await dbRun(
        `INSERT INTO plan_tasks (plan_id, user_id, task_date, status) VALUES (?, ?, ?, 'pending')`,
        [planResult.id, userId, today]
    );

    const plan = await dbGet('SELECT * FROM study_plans WHERE id = ?', [planResult.id]);
    response.success(res, plan, '学习计划创建成功', 201);
}));

// 批量创建学习计划
router.post('/batch', authMiddleware, operationLogger('batch_create_study_plan', 'study_plan'), asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { plans } = req.body;

    if (!Array.isArray(plans) || plans.length === 0) {
        return response.badRequest(res, '请提供至少一个学习计划');
    }

    if (plans.length > 50) {
        return response.badRequest(res, '单次最多批量添加 50 个计划');
    }

    const today = new Date().toISOString().split('T')[0];
    const createdPlans = [];

    for (const item of plans) {
        if (!item.title || !item.title.trim()) continue;

        const planResult = await dbRun(
            `INSERT INTO study_plans (user_id, title, content, category, repeat_type, start_date, end_date, duration, status)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')`,
            [userId, item.title.trim(), item.content || '', item.category || '学习', item.repeat_type || 'daily', item.start_date || today, item.end_date || today, item.duration || 30]
        );

        await dbRun(
            `INSERT INTO plan_tasks (plan_id, user_id, task_date, status) VALUES (?, ?, ?, 'pending')`,
            [planResult.id, userId, today]
        );

        const plan = await dbGet('SELECT * FROM study_plans WHERE id = ?', [planResult.id]);
        createdPlans.push(plan);
    }

    response.success(res, { count: createdPlans.length, plans: createdPlans }, `成功批量添加 ${createdPlans.length} 个学习计划`, 201);
}));

// 更新学习计划
router.put('/:id', authMiddleware, operationLogger('update_study_plan', 'study_plan'), asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { id } = req.params;
    const { title, content, category, duration } = req.body;

    const plan = await dbGet('SELECT * FROM study_plans WHERE id = ? AND user_id = ?', [id, userId]);
    if (!plan) {
        return response.notFound(res, '学习计划不存在');
    }

    await dbRun(
        `UPDATE study_plans SET title = ?, content = ?, category = ?, duration = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?`,
        [title || plan.title, content !== undefined ? content : plan.content, category !== undefined ? category : plan.category, duration !== undefined ? duration : plan.duration, id]
    );

    const updated = await dbGet('SELECT * FROM study_plans WHERE id = ?', [id]);
    response.success(res, updated, '学习计划更新成功');
}));

// 删除学习计划
router.delete('/:id', authMiddleware, operationLogger('delete_study_plan', 'study_plan'), asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { id } = req.params;

    const plan = await dbGet('SELECT * FROM study_plans WHERE id = ? AND user_id = ?', [id, userId]);
    if (!plan) {
        return response.notFound(res, '学习计划不存在');
    }

    await dbRun('UPDATE study_plans SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', ['deleted', id]);
    response.success(res, null, '学习计划已删除');
}));

// 完成指定日期学习任务
router.post('/:id/complete', authMiddleware, operationLogger('complete_study_plan', 'study_plan'), asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { id } = req.params;
    const taskDate = req.body.date || new Date().toISOString().split('T')[0];

    const plan = await dbGet('SELECT * FROM study_plans WHERE id = ? AND user_id = ?', [id, userId]);
    if (!plan) {
        return response.notFound(res, '学习计划不存在');
    }

    let task = await dbGet(
        'SELECT * FROM plan_tasks WHERE plan_id = ? AND user_id = ? AND task_date = ?',
        [id, userId, taskDate]
    );

    if (!task) {
        // 如果指定日期没有任务实例，创建一个
        const result = await dbRun(
            'INSERT INTO plan_tasks (plan_id, user_id, task_date, status) VALUES (?, ?, ?, ?)',
            [id, userId, taskDate, 'pending']
        );
        task = await dbGet('SELECT * FROM plan_tasks WHERE id = ?', [result.id]);
    }

    if (task.status === 'completed') {
        return response.badRequest(res, '该日任务已经完成啦');
    }

    await dbRun(
        `UPDATE plan_tasks SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = ?`,
        [task.id]
    );

    // 奖励积分
    const rewardPoints = 5;
    await dbRun(
        'UPDATE users SET total_points = total_points + ? WHERE id = ?',
        [rewardPoints, userId]
    );

    await dbRun(
        `INSERT INTO user_points (user_id, points, type, source, source_id, description) VALUES (?, ?, 'earn', 'study_plan', ?, ?)`,
        [userId, rewardPoints, task.id, `完成学习计划：${plan.title}`]
    );

    // 检查成就
    await checkAndUnlockAchievement(userId, 'study_count');
    await checkAndUnlockAchievement(userId, 'all_round');

    response.success(res, { task_id: task.id, points_earned: rewardPoints }, `任务完成！+${rewardPoints}⭐`);
}));

module.exports = router;

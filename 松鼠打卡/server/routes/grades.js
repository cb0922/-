const express = require('express');
const { dbQuery, dbGet, dbRun } = require('../config/database');
const { authMiddleware } = require('../middleware/auth');
const response = require('../utils/response');
const { asyncHandler } = require('../middleware/error');

const router = express.Router();

// GET /api/grades/records - 成绩列表
router.get('/records', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { subject, page = 1, pageSize = 20 } = req.query;
    const offset = (page - 1) * pageSize;

    let where = 'WHERE user_id = ?';
    const params = [userId];

    if (subject) {
        where += ' AND subject = ?';
        params.push(subject);
    }

    const list = await dbQuery(
        `SELECT * FROM exam_records ${where} ORDER BY exam_date DESC, created_at DESC LIMIT ? OFFSET ?`,
        [...params, parseInt(pageSize), parseInt(offset)]
    );

    const countResult = await dbGet(
        `SELECT COUNT(*) as total FROM exam_records ${where}`,
        params
    );

    response.paginate(res, list, {
        page: parseInt(page),
        pageSize: parseInt(pageSize),
        total: countResult.total
    });
}));

// POST /api/grades/records - 创建成绩记录
router.post('/records', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { subject, exam_name, score, full_score = 100, exam_date, rank, notes } = req.body;

    if (!subject || score === undefined) {
        return response.badRequest(res, '科目和分数为必填项');
    }

    const date = exam_date || new Date().toISOString().split('T')[0];

    const result = await dbRun(
        `INSERT INTO exam_records (user_id, subject, exam_name, score, full_score, rank, exam_date, notes)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
        [userId, subject, exam_name || '', score, full_score, rank || null, date, notes || '']
    );

    const record = await dbGet('SELECT * FROM exam_records WHERE id = ?', [result.id]);
    response.success(res, record);
}));

// GET /api/grades/analysis/:subject - 单科目分析
router.get('/analysis/:subject', authMiddleware, asyncHandler(async (req, res) => {
    const userId = req.user.id;
    const { subject } = req.params;

    const records = await dbQuery(
        `SELECT * FROM exam_records WHERE user_id = ? AND subject = ? ORDER BY exam_date DESC LIMIT 10`,
        [userId, subject]
    );

    if (!records.length) {
        return response.success(res, { subject, trend: [], weak_points: [], suggestion: '暂无数据，先记录几次成绩吧！' });
    }

    const trend = records.map(r => ({ date: r.exam_date, score: r.score })).reverse();
    const scores = records.map(r => r.score);
    const avg = Math.round(scores.reduce((a, b) => a + b, 0) / scores.length * 10) / 10;
    const max = Math.max(...scores);
    const latest = scores[0];
    const prev = scores[1] || latest;
    const improvement = Math.round((latest - prev) * 10) / 10;

    response.success(res, {
        subject,
        trend,
        avg_score: avg,
        max_score: max,
        improvement: improvement >= 0 ? `+${improvement}` : `${improvement}`,
        suggestion: improvement >= 0 ? '继续保持，势头很好！' : '别灰心，找出薄弱点针对性练习。'
    });
}));

module.exports = router;

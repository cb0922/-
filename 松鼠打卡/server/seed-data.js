const bcrypt = require('bcryptjs');
const { db, dbRun, dbGet } = require('./config/database');

console.log('========================================');
console.log('      导入测试数据');
console.log('========================================\n');

// 测试数据
const seedData = async () => {
    try {
        // 检查是否已有数据
        const existingUsers = await dbGet('SELECT COUNT(*) as count FROM users');
        if (existingUsers.count > 0) {
            console.log('✓ 数据库中已有数据，跳过测试数据导入');
            console.log('  如需重新导入，请先清空数据库：npm run init-db');
            return;
        }

        console.log('开始导入测试数据...\n');

        // 1. 创建测试用户
        console.log('1. 创建测试用户...');
        const adminPassword = await bcrypt.hash('admin123', 10);
        const userPassword = await bcrypt.hash('user123', 10);

        const adminUser = await dbRun(
            `INSERT INTO users (username, password, nickname, email, role, total_points, continuous_days) 
             VALUES (?, ?, ?, ?, ?, ?, ?)`,
            ['admin', adminPassword, '管理员', 'admin@example.com', 'admin', 100, 7]
        );

        const testUser = await dbRun(
            `INSERT INTO users (username, password, nickname, email, role, total_points, continuous_days) 
             VALUES (?, ?, ?, ?, ?, ?, ?)`,
            ['testuser', userPassword, '测试用户', 'test@example.com', 'user', 50, 5]
        );

        console.log(`   ✓ 管理员账号: admin / admin123 (ID: ${adminUser.id})`);
        console.log(`   ✓ 测试账号: testuser / user123 (ID: ${testUser.id})`);

        // 2. 创建习惯数据
        console.log('\n2. 创建习惯数据...');
        // 正向习惯模板
        const positiveHabits = [
            { name: '按时起床', icon: 'sun', color: '#F59E0B', type: 'daily_once', points: 2 },
            { name: '主动刷牙洗脸', icon: 'droplet', color: '#3B82F6', type: 'daily_once', points: 1 },
            { name: '每日练字(不少于10分钟)', icon: 'edit', color: '#8B5CF6', type: 'daily_once', points: 2 },
            { name: '完成各科作业', icon: 'file', color: '#3B82F6', type: 'daily_once', points: 5 },
            { name: '复习今日所学', icon: 'book', color: '#22C55E', type: 'daily_once', points: 2 },
            { name: '预习明日课程', icon: 'calendar', color: '#F97316', type: 'daily_once', points: 2 },
            { name: '课外书阅读(不少于20分钟)', icon: 'book', color: '#14B8A6', type: 'daily_once', points: 2 },
            { name: '坐姿、握笔标准', icon: 'target', color: '#A855F7', type: 'daily_once', points: 2 },
            { name: '每日运动(跳绳/球类/跑步)', icon: 'activity', color: '#EF4444', type: 'daily_once', points: 3 },
            { name: '主动洗澡、洗头', icon: 'droplet', color: '#3B82F6', type: 'daily_once', points: 1 },
            { name: '主动整理书包、课桌', icon: 'home', color: '#F59E0B', type: 'daily_once', points: 1 },
            { name: '吃饭认真、不挑食', icon: 'check', color: '#22C55E', type: 'daily_once', points: 1 },
            { name: '睡觉、起床不拖拉', icon: 'moon', color: '#6366F1', type: 'daily_once', points: 2 },
            { name: '自己整理书桌、衣柜', icon: 'home', color: '#F97316', type: 'daily_once', points: 2 },
            { name: '尊敬长辈、不顶嘴', icon: 'heart', color: '#EC4899', type: 'daily_once', points: 3 },
            { name: '主动和认识的人打招呼', icon: 'users', color: '#3B82F6', type: 'daily_once', points: 2 },
            { name: '公共场合不大声喧哗', icon: 'volume-x', color: '#A855F7', type: 'daily_once', points: 2 },
            { name: '遇到难题想办法解决', icon: 'lightbulb', color: '#F97316', type: 'daily_once', points: 5 },
            { name: '遇到问题不哭', icon: 'shield', color: '#3B82F6', type: 'daily_once', points: 5 }
        ];

        // 负向习惯模板（扣分）
        const negativeHabits = [
            { name: '不认真完成各科作业', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -5 },
            { name: '没有复习今日所学', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -1 },
            { name: '没有预习明日课程', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -2 },
            { name: '没有进行每日练字', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -1 },
            { name: '坐姿、握笔不标准', icon: 'alert-triangle', color: '#EF4444', type: 'daily_once', points: -2 },
            { name: '没有进行课外书阅读', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -2 },
            { name: '做作业好动、不认真', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -5 },
            { name: '不主动洗澡', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -2 },
            { name: '不主动整理书包、课桌', icon: 'x-square', color: '#EF4444', type: 'daily_multiple', points: -1 },
            { name: '吃饭不认真、挑食', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -2 },
            { name: '吃饭超过30分钟', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -1 },
            { name: '睡觉、起床拖拉磨蹭', icon: 'alert-triangle', color: '#EF4444', type: 'daily_once', points: -1 },
            { name: '乱扔东西、垃圾', icon: 'trash-2', color: '#EF4444', type: 'daily_multiple', points: -3 },
            { name: '不尊老爱幼', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -3 },
            { name: '没完成运动任务', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -3 },
            { name: '单元测试85分以下', icon: 'alert-triangle', color: '#EF4444', type: 'daily_once', points: -3 },
            { name: '单元测试70分以下', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -5 },
            { name: '单元测试不及格', icon: 'x-circle', color: '#EF4444', type: 'daily_once', points: -10 },
            { name: '被老师批评', icon: 'alert-circle', color: '#EF4444', type: 'daily_once', points: -10 },
            { name: '老师找家长', icon: 'phone-missed', color: '#EF4444', type: 'daily_once', points: -15 },
            { name: '乱发脾气', icon: 'frown', color: '#EF4444', type: 'daily_multiple', points: -3 },
            { name: '和长辈顶嘴', icon: 'alert-circle', color: '#EF4444', type: 'daily_multiple', points: -5 },
            { name: '说脏话', icon: 'x-octagon', color: '#EF4444', type: 'daily_multiple', points: -5 },
            { name: '无故哭闹', icon: 'alert-triangle', color: '#EF4444', type: 'daily_multiple', points: -3 }
        ];

        const habits = [...positiveHabits, ...negativeHabits];

        const habitIds = [];
        for (const habit of habits) {
            const result = await dbRun(
                `INSERT INTO habits (user_id, name, icon, color, habit_type, points, description) 
                 VALUES (?, ?, ?, ?, ?, ?, ?)`,
                [testUser.id, habit.name, habit.icon, habit.color, habit.type, habit.points, `每日${habit.name}打卡`]
            );
            habitIds.push(result.id);
        }
        console.log(`   ✓ 创建了 ${habits.length} 个习惯`);

        // 3. 创建打卡记录（最近30天）
        console.log('\n3. 创建打卡记录...');
        const today = new Date();
        let checkinCount = 0;
        let pointsTotal = 0;

        for (let i = 0; i < 30; i++) {
            const date = new Date(today);
            date.setDate(date.getDate() - i);
            const dateStr = date.toISOString().split('T')[0];

            // 随机选择2-4个习惯打卡
            const numCheckins = Math.floor(Math.random() * 3) + 2;
            const selectedHabits = habitIds.sort(() => 0.5 - Math.random()).slice(0, numCheckins);

            for (const habitId of selectedHabits) {
                const habit = habits[habitIds.indexOf(habitId)];
                const hour = 6 + Math.floor(Math.random() * 12); // 6点到18点
                const minute = Math.floor(Math.random() * 60);
                const timeStr = `${hour.toString().padStart(2, '0')}:${minute.toString().padStart(2, '0')}:00`;

                await dbRun(
                    `INSERT INTO checkins (habit_id, user_id, checkin_date, checkin_time, status, points_earned) 
                     VALUES (?, ?, ?, ?, 'completed', ?)`,
                    [habitId, testUser.id, dateStr, timeStr, habit.points]
                );

                checkinCount++;
                pointsTotal += habit.points;
            }
        }
        console.log(`   ✓ 创建了 ${checkinCount} 条打卡记录`);
        console.log(`   ✓ 累计积分: ${pointsTotal}`);

        // 4. 创建积分记录
        console.log('\n4. 创建积分记录...');
        const pointsRecords = [
            { points: 10, type: 'earn', source: 'checkin', desc: '完成早起打卡' },
            { points: 15, type: 'earn', source: 'checkin', desc: '完成晨读打卡' },
            { points: 10, type: 'earn', source: 'checkin', desc: '完成运动打卡' },
            { points: 5, type: 'earn', source: 'checkin', desc: '完成背单词打卡' },
            { points: 10, type: 'earn', source: 'checkin', desc: '完成早睡打卡' }
        ];

        for (const record of pointsRecords) {
            await dbRun(
                `INSERT INTO user_points (user_id, points, type, source, description) 
                 VALUES (?, ?, ?, ?, ?)`,
                [testUser.id, record.points, record.type, record.source, record.desc]
            );
        }
        console.log(`   ✓ 创建了 ${pointsRecords.length} 条积分记录`);

        // 5. 创建默认成就数据
        console.log('\n5. 创建默认成就数据...');
        const achievements = [
            { key: 'first_checkin', name: '初次打卡', description: '完成第一次习惯打卡', icon: '🌟', condition_type: 'checkin_count', threshold: 1, reward_points: 5 },
            { key: 'checkin_7', name: '坚持一周', description: '累计完成7次打卡', icon: '🔥', condition_type: 'checkin_count', threshold: 7, reward_points: 20 },
            { key: 'checkin_30', name: '习惯养成', description: '累计完成30次打卡', icon: '🏆', condition_type: 'checkin_count', threshold: 30, reward_points: 50 },
            { key: 'checkin_100', name: '打卡达人', description: '累计完成100次打卡', icon: '👑', condition_type: 'checkin_count', threshold: 100, reward_points: 100 },
            { key: 'study_first', name: '学霸起步', description: '完成第一次学习计划', icon: '📚', condition_type: 'study_count', threshold: 1, reward_points: 5 },
            { key: 'study_10', name: '勤学苦练', description: '累计完成10次学习计划', icon: '🎓', condition_type: 'study_count', threshold: 10, reward_points: 30 },
            { key: 'points_100', name: '积分新手', description: '累计获得100积分', icon: '💰', condition_type: 'total_earned_points', threshold: 100, reward_points: 10 },
            { key: 'points_500', name: '积分达人', description: '累计获得500积分', icon: '💎', condition_type: 'total_earned_points', threshold: 500, reward_points: 50 },
            { key: 'points_1000', name: '积分富豪', description: '累计获得1000积分', icon: '👑', condition_type: 'total_earned_points', threshold: 1000, reward_points: 100 },
            { key: 'wish_first', name: '愿望成真', description: '兑换第一个愿望', icon: '🎁', condition_type: 'wish_redeemed', threshold: 1, reward_points: 10 },
            { key: 'pet_adopt', name: '宠物主人', description: '领养第一只宠物', icon: '🐱', condition_type: 'pet_adopted', threshold: 1, reward_points: 10 },
            { key: 'continuous_7', name: '持之以恒', description: '连续打卡7天', icon: '📅', condition_type: 'continuous_days', threshold: 7, reward_points: 30 },
            { key: 'all_round', name: '全面发展', description: '同一天完成习惯打卡和学习计划', icon: '⭐', condition_type: 'all_round', threshold: 1, reward_points: 15 }
        ];

        for (const ach of achievements) {
            await dbRun(
                `INSERT OR IGNORE INTO achievements (key, name, description, icon, condition_type, threshold, reward_points) 
                 VALUES (?, ?, ?, ?, ?, ?, ?)`,
                [ach.key, ach.name, ach.description, ach.icon, ach.condition_type, ach.threshold, ach.reward_points]
            );
        }
        console.log(`   ✓ 创建了 ${achievements.length} 个成就`);

        // 6. 创建学习计划
        console.log('\n5. 创建学习计划...');
        const studyPlans = [
            { title: '数学练习', category: '数学', repeat: 'daily' },
            { title: '英语阅读', category: '英语', repeat: 'daily' },
            { title: '物理实验', category: '物理', repeat: 'weekly' }
        ];

        for (const plan of studyPlans) {
            await dbRun(
                `INSERT INTO study_plans (user_id, title, category, repeat_type, start_date, content) 
                 VALUES (?, ?, ?, ?, date('now'), ?)`,
                [testUser.id, plan.title, plan.category, plan.repeat, `${plan.title}每日练习`]
            );
        }
        console.log(`   ✓ 创建了 ${studyPlans.length} 个学习计划`);

        // 6. 更新用户统计
        console.log('\n6. 更新用户统计...');
        await dbRun(
            'UPDATE users SET total_points = ?, total_checkins = ? WHERE id = ?',
            [pointsTotal, checkinCount, testUser.id]
        );
        console.log(`   ✓ 用户统计已更新`);

        // 7. 创建系统日志
        console.log('\n7. 创建系统日志...');
        const systemLogs = [
            { action: 'user_login', target: 'user', desc: '用户登录' },
            { action: 'create_habit', target: 'habit', desc: '创建习惯' },
            { action: 'checkin', target: 'checkin', desc: '打卡' },
            { action: 'update_profile', target: 'user', desc: '更新个人资料' }
        ];

        for (const log of systemLogs) {
            await dbRun(
                `INSERT INTO system_logs (user_id, username, action, target_type, new_value) 
                 VALUES (?, ?, ?, ?, ?)`,
                [testUser.id, 'testuser', log.action, log.target, log.desc]
            );
        }
        console.log(`   ✓ 创建了 ${systemLogs.length} 条系统日志`);

        console.log('\n========================================');
        console.log('     测试数据导入完成！');
        console.log('========================================');
        console.log('\n测试账号：');
        console.log('  管理员: admin / admin123');
        console.log('  用户:   testuser / user123');
        console.log('\n现在您可以启动服务进行测试：');
        console.log('  npm start');
        console.log('========================================');

    } catch (error) {
        console.error('\n✗ 导入测试数据失败:', error.message);
        console.error(error.stack);
    } finally {
        db.close((err) => {
            if (err) console.error('数据库关闭失败:', err.message);
            else console.log('\n✓ 数据库连接已关闭');
        });
    }
};

seedData();

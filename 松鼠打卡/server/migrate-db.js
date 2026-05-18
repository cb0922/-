const { db } = require('./config/database');

console.log('开始数据库迁移...');

db.serialize(() => {
    // 1. 检查 habits 表是否已有 max_checkins 字段
    db.all("PRAGMA table_info(habits)", (err, columns) => {
        if (err) {
            console.error('获取表结构失败:', err);
            return;
        }
        
        const hasMaxCheckins = columns.some(c => c.name === 'max_checkins');
        
        if (!hasMaxCheckins) {
            console.log('添加 max_checkins 字段到 habits 表...');
            db.run("ALTER TABLE habits ADD COLUMN max_checkins INTEGER DEFAULT 1", (err) => {
                if (err) console.error('添加字段失败:', err);
                else console.log('✓ max_checkins 字段添加成功');
            });
        } else {
            console.log('✓ max_checkins 字段已存在');
        }
        
        // 2. 更新现有习惯的 max_checkins
        db.run("UPDATE habits SET max_checkins = 1 WHERE max_checkins IS NULL", (err) => {
            if (err) console.error('更新失败:', err);
            else console.log('✓ 现有习惯 max_checkins 已设置为 1');
        });
        
        // 3. 检查 checkins 表的唯一约束
        db.all("PRAGMA index_list(checkins)", (err, indexes) => {
            if (err) {
                console.error('获取索引失败:', err);
                return;
            }
            
            const uniqueIndex = indexes.find(idx => idx.unique === 1 && idx.name.includes('habit_id'));
            
            if (uniqueIndex) {
                console.log('发现唯一约束索引:', uniqueIndex.name);
                console.log('注意：SQLite 不支持直接删除唯一约束。');
                console.log('如需完全移除约束，需要重建表。当前应用层已做次数限制。');
            } else {
                console.log('✓ checkins 表没有唯一约束索引');
            }
            
            console.log('数据库迁移完成');
        });
    });
});

setTimeout(() => process.exit(0), 1000);

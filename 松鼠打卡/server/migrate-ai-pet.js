const { db, dbRun, dbQuery } = require('./config/database');

console.log('========================================');
console.log('  AI 宠物学伴 - 数据库迁移');
console.log('========================================\n');

const migrations = [
    {
        name: '创建对话历史表 chat_history',
        sql: `CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role VARCHAR(20) NOT NULL,
            content TEXT NOT NULL,
            tool_call JSON,
            tool_result JSON,
            message_type VARCHAR(20) DEFAULT 'text',
            metadata JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )`
    },
    {
        name: '创建成绩记录表 exam_records',
        sql: `CREATE TABLE IF NOT EXISTS exam_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject VARCHAR(50) NOT NULL,
            exam_name VARCHAR(100),
            score DECIMAL(5,1) NOT NULL,
            full_score INTEGER DEFAULT 100,
            rank INTEGER,
            exam_date DATE NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )`
    },
    {
        name: '创建专注记录表 focus_sessions',
        sql: `CREATE TABLE IF NOT EXISTS focus_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type VARCHAR(20) NOT NULL DEFAULT 'pomodoro',
            target_minutes INTEGER,
            actual_minutes INTEGER,
            task_name VARCHAR(200),
            started_at TIMESTAMP NOT NULL,
            ended_at TIMESTAMP,
            interrupted BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )`
    },
    {
        name: '创建阅读记录表 reading_records',
        sql: `CREATE TABLE IF NOT EXISTS reading_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_title VARCHAR(200) NOT NULL,
            author VARCHAR(100),
            pages INTEGER,
            duration_minutes INTEGER,
            notes TEXT,
            read_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )`
    },
    {
        name: '扩展 pets 表：增加亲密度和进化阶段',
        sql: `ALTER TABLE pets ADD COLUMN intimacy INTEGER DEFAULT 0`,
        fallback: true
    },
    {
        name: '扩展 pets 表：进化阶段',
        sql: `ALTER TABLE pets ADD COLUMN evolution_stage INTEGER DEFAULT 1`,
        fallback: true
    },
    {
        name: '扩展 pets 表：特殊形态',
        sql: `ALTER TABLE pets ADD COLUMN special_form VARCHAR(50)`,
        fallback: true
    },
    {
        name: '扩展 pets 表：特殊形态过期时间',
        sql: `ALTER TABLE pets ADD COLUMN special_form_expires DATE`,
        fallback: true
    },
    {
        name: '创建 chat_history 索引',
        sql: `CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_history(user_id)`
    },
    {
        name: '创建 exam_records 索引',
        sql: `CREATE INDEX IF NOT EXISTS idx_exam_user ON exam_records(user_id)`
    },
    {
        name: '创建 focus_sessions 索引',
        sql: `CREATE INDEX IF NOT EXISTS idx_focus_user ON focus_sessions(user_id)`
    }
];

async function runMigration() {
    for (const migration of migrations) {
        try {
            await dbRun(migration.sql);
            console.log(`✓ ${migration.name}`);
        } catch (err) {
            if (migration.fallback) {
                // SQLite ALTER TABLE 可能已存在该列
                if (err.message.includes('duplicate column') || err.message.includes('already exists')) {
                    console.log(`○ ${migration.name} (已存在，跳过)`);
                } else {
                    console.error(`✗ ${migration.name}: ${err.message}`);
                }
            } else {
                console.error(`✗ ${migration.name}: ${err.message}`);
            }
        }
    }
    console.log('\n========================================');
    console.log('     数据库迁移完成！');
    console.log('========================================');
}

runMigration().then(() => {
    process.exit(0);
}).catch(err => {
    console.error('迁移失败:', err);
    process.exit(1);
});

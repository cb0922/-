/**
 * AI作文批改系统 V3 - 前端逻辑
 * 功能：单次批改、批量批改、结果查看
 */

// ========== 全局状态 ==========
const state = {
    currentPage: 'single',
    batchList: [],  // 批量列表
    historyList: [], // 历史记录
    isCorrecting: false,
    apiStatus: {
        ocr: false,
        ai: false
    }
};

// ========== DOM 元素缓存 ==========
const elements = {};

// ========== 初始化 ==========
document.addEventListener('DOMContentLoaded', () => {
    initElements();
    initEventListeners();
    initPage();
    checkApiStatus();
});

function initElements() {
    // 页面切换
    elements.navItems = document.querySelectorAll('.nav-item');
    elements.pages = document.querySelectorAll('.page');
    elements.pageTitle = document.getElementById('page-title');
    
    // 单次批改
    elements.singleTitle = document.getElementById('single-title');
    elements.singleGrade = document.getElementById('single-grade');
    elements.singleType = document.getElementById('single-type');
    elements.singleContent = document.getElementById('single-content');
    elements.singleWordCount = document.getElementById('single-word-count');
    elements.singleResultCard = document.getElementById('single-result-card');
    elements.singleResultContent = document.getElementById('single-result-content');
    elements.singleEmpty = document.getElementById('single-empty');
    
    // 批量批改
    elements.batchList = document.getElementById('batch-list');
    elements.batchTotal = document.getElementById('batch-total');
    elements.batchTime = document.getElementById('batch-time');
    elements.batchSubmit = document.getElementById('btn-batch-submit');
    elements.batchProgressCard = document.getElementById('batch-progress-card');
    elements.batchProgressFill = document.getElementById('batch-progress-fill');
    elements.batchProgressText = document.getElementById('batch-progress-text');
    elements.batchProgressPercent = document.getElementById('batch-progress-percent');
    elements.batchProgressDetails = document.getElementById('batch-progress-details');
    
    // 结果查看
    elements.historyTbody = document.getElementById('history-tbody');
    elements.historySearch = document.getElementById('history-search');
    elements.historyFilterGrade = document.getElementById('history-filter-grade');
    elements.historyFilterType = document.getElementById('history-filter-type');
    elements.historyFilterScore = document.getElementById('history-filter-score');
    
    // 统计
    elements.statTotal = document.getElementById('stat-total');
    elements.statAvg = document.getElementById('stat-avg');
    elements.statExcellent = document.getElementById('stat-excellent');
    elements.statToday = document.getElementById('stat-today');
    
    // 弹窗
    elements.overlay = document.getElementById('overlay');
}

function initEventListeners() {
    // 页面导航
    elements.navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const page = item.dataset.page;
            switchPage(page);
        });
    });
    
    // 单次批改 - 输入标签切换
    document.querySelectorAll('#page-single .tab-btn').forEach(btn => {
        btn.addEventListener('click', () => switchSingleTab(btn.dataset.tab));
    });
    
    // 单次批改 - 字数统计
    elements.singleContent.addEventListener('input', updateSingleWordCount);
    
    // 单次批改 - 提交
    document.getElementById('btn-single-submit').addEventListener('click', submitSingle);
    document.getElementById('btn-single-clear').addEventListener('click', clearSingle);
    document.getElementById('btn-single-export').addEventListener('click', exportSingle);
    document.getElementById('btn-single-save').addEventListener('click', saveSingleResult);
    
    // 单次批改 - 文件上传
    initSingleUpload();
    
    // 批量批改 - 添加作文
    document.getElementById('btn-batch-add-text').addEventListener('click', () => openModal('modal-add-text'));
    document.getElementById('btn-batch-add-image').addEventListener('click', () => addBatchImage());
    document.getElementById('btn-modal-text-confirm').addEventListener('click', confirmAddBatchText);
    document.getElementById('btn-batch-submit').addEventListener('click', submitBatch);
    
    // 批量批改 - 导入
    document.getElementById('btn-batch-import').addEventListener('click', () => {
        document.getElementById('batch-import-file').click();
    });
    document.getElementById('batch-import-file').addEventListener('change', handleBatchImport);
    
    // 结果查看 - 筛选
    document.getElementById('btn-history-filter').addEventListener('click', filterHistory);
    document.getElementById('btn-history-export').addEventListener('click', exportHistory);
    document.getElementById('btn-history-clear').addEventListener('click', clearHistory);
    
    // 弹窗关闭
    document.querySelectorAll('.modal-close, [data-modal]').forEach(btn => {
        btn.addEventListener('click', () => {
            const modalId = btn.dataset.modal;
            if (modalId) closeModal(modalId);
        });
    });
    
    // 点击遮罩关闭弹窗
    elements.overlay.addEventListener('click', closeAllModals);
}

function initPage() {
    // 加载历史记录
    loadHistory();
}

// ========== 页面切换 ==========
function switchPage(page) {
    state.currentPage = page;
    
    // 更新导航
    elements.navItems.forEach(item => {
        item.classList.toggle('active', item.dataset.page === page);
    });
    
    // 更新页面
    elements.pages.forEach(p => {
        p.classList.toggle('active', p.id === `page-${page}`);
    });
    
    // 更新标题
    const titles = {
        single: '单次批改',
        batch: '批量批改',
        history: '结果查看'
    };
    elements.pageTitle.textContent = titles[page];
    
    // 页面特定初始化
    if (page === 'history') {
        renderHistory();
        updateStats();
    }
}

// ========== API 状态检查 ==========
async function checkApiStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        state.apiStatus.ocr = data.ocr_available;
        state.apiStatus.ai = data.corrector_available;
        
        const statusEl = document.getElementById('api-status');
        if (data.corrector_available) {
            statusEl.classList.add('online');
            statusEl.querySelector('.status-text').textContent = '服务正常';
        } else {
            statusEl.classList.add('offline');
            statusEl.querySelector('.status-text').textContent = '模拟模式';
        }
    } catch (e) {
        console.error('API状态检查失败:', e);
    }
}

// ========== 单次批改 ==========
function switchSingleTab(tab) {
    document.querySelectorAll('#page-single .tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tab);
    });
    document.querySelectorAll('#page-single .tab-content').forEach(content => {
        content.classList.toggle('active', content.id === `tab-${tab}`);
    });
}

function updateSingleWordCount() {
    const count = elements.singleContent.value.length;
    elements.singleWordCount.textContent = count;
}

function initSingleUpload() {
    const uploadZone = document.getElementById('single-upload');
    const fileInput = document.getElementById('single-file');
    const preview = document.getElementById('single-preview');
    const previewImg = preview.querySelector('img');
    const removeBtn = document.getElementById('single-remove');
    const ocrResult = document.getElementById('single-ocr-result');
    
    uploadZone.addEventListener('click', () => fileInput.click());
    
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });
    
    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });
    
    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleSingleFile(files[0]);
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleSingleFile(e.target.files[0]);
    });
    
    removeBtn.addEventListener('click', () => {
        preview.hidden = true;
        uploadZone.hidden = false;
        fileInput.value = '';
        ocrResult.innerHTML = '';
    });
    
    async function handleSingleFile(file) {
        if (!file.type.startsWith('image/')) {
            showToast('请选择图片文件', 'error');
            return;
        }
        
        // 显示预览
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            preview.hidden = false;
            uploadZone.hidden = true;
        };
        reader.readAsDataURL(file);
        
        // OCR识别
        ocrResult.innerHTML = '<p class="text-info"><i class="fas fa-spinner fa-spin"></i> 识别中...</p>';
        
        try {
            const formData = new FormData();
            formData.append('image', file);
            
            const response = await fetch('/api/ocr', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                elements.singleContent.value = data.text;
                updateSingleWordCount();
                ocrResult.innerHTML = `<p class="text-success"><i class="fas fa-check"></i> 识别成功 (${data.text.length}字)</p>`;
            } else {
                ocrResult.innerHTML = `<p class="text-error">识别失败: ${data.error}</p>`;
            }
        } catch (e) {
            ocrResult.innerHTML = `<p class="text-error">识别出错: ${e.message}</p>`;
        }
    }
}

async function submitSingle() {
    const content = elements.singleContent.value.trim();
    
    if (!content || content.length < 50) {
        showToast('请输入至少50字的作文内容', 'error');
        return;
    }
    
    const btn = document.getElementById('btn-single-submit');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 批改中...';
    
    try {
        const response = await fetch('/api/correct/v2', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: elements.singleTitle.value.trim(),
                content: content,
                grade: elements.singleGrade.value,
                type: elements.singleType.value,
                verification: true
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displaySingleResult(data.result);
            
            // 保存到历史
            addToHistory({
                id: Date.now().toString(),
                title: elements.singleTitle.value.trim() || '无标题',
                grade: elements.singleGrade.value,
                type: elements.singleType.value,
                content: content,
                wordCount: content.length,
                result: data.result,
                timestamp: new Date().toISOString()
            });
            
            showToast('批改完成！', 'success');
        } else {
            showToast(data.error || '批改失败', 'error');
        }
    } catch (e) {
        showToast('请求失败: ' + e.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-magic"></i> 开始批改';
    }
}

function displaySingleResult(result) {
    elements.singleEmpty.hidden = true;
    elements.singleResultContent.hidden = false;
    document.querySelector('.result-actions').hidden = false;
    
    const dimensions = result.dimensions || {};
    const dimOrder = ['content', 'structure', 'language', 'writing'];
    const dimNames = { content: '内容', structure: '结构', language: '语言', writing: '书写' };
    
    let dimensionsHtml = '';
    dimOrder.forEach(key => {
        const dim = dimensions[key] || {};
        const score = dim.score || 0;
        const maxScore = dim.max_score || 25;
        const percentage = (score / maxScore) * 100;
        
        dimensionsHtml += `
            <div class="dimension-item">
                <div class="dimension-header">
                    <span class="dimension-name">${dimNames[key]}</span>
                    <span class="dimension-score">${score}/${maxScore}分</span>
                </div>
                <div class="dimension-bar">
                    <div class="dimension-bar-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="dimension-comment">${dim.comment || ''}</div>
            </div>
        `;
    });
    
    elements.singleResultContent.innerHTML = `
        <div class="result-score">
            <div class="result-score-value">${result.total_score || 0}</div>
            <div class="result-score-label">总分</div>
            <div class="result-score-level">${result.level || ''}</div>
        </div>
        
        <div class="result-dimensions">
            ${dimensionsHtml}
        </div>
        
        <div class="result-section">
            <h4><i class="fas fa-comment"></i> 总体评价</h4>
            <p>${result.overall_comment || ''}</p>
        </div>
        
        ${result.highlights?.length ? `
            <div class="result-section">
                <h4><i class="fas fa-star"></i> 文章亮点</h4>
                <ul>${result.highlights.map(h => `<li>${h}</li>`).join('')}</ul>
            </div>
        ` : ''}
        
        ${result.suggestions?.length ? `
            <div class="result-section">
                <h4><i class="fas fa-lightbulb"></i> 改进建议</h4>
                <ul>${result.suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
            </div>
        ` : ''}
        
        ${result.reference_improvements?.polished_version ? `
            <div class="result-section">
                <h4><i class="fas fa-magic"></i> 润色版本</h4>
                <div class="polished-text">${result.reference_improvements.polished_version}</div>
            </div>
        ` : ''}
    `;
}

function clearSingle() {
    elements.singleTitle.value = '';
    elements.singleContent.value = '';
    updateSingleWordCount();
    elements.singleEmpty.hidden = false;
    elements.singleResultContent.hidden = true;
    document.querySelector('.result-actions').hidden = true;
}

function exportSingle() {
    // 导出当前结果
    showToast('导出功能开发中...', 'info');
}

function saveSingleResult() {
    showToast('已保存到结果查看', 'success');
    switchPage('history');
}

// ========== 批量批改 ==========
function updateBatchList() {
    const listEl = elements.batchList;
    const total = state.batchList.length;
    
    elements.batchTotal.textContent = total;
    elements.batchTime.textContent = Math.ceil(total * 0.5); // 估算每篇30秒
    elements.batchSubmit.disabled = total === 0;
    document.getElementById('batch-count').textContent = total;
    
    if (total === 0) {
        listEl.innerHTML = `
            <div class="batch-empty">
                <i class="fas fa-inbox"></i>
                <p>暂无作文，点击上方按钮添加</p>
            </div>
        `;
        return;
    }
    
    listEl.innerHTML = state.batchList.map((item, index) => `
        <div class="batch-item" data-index="${index}">
            <div class="batch-item-number">${index + 1}</div>
            <div class="batch-item-info">
                <div class="batch-item-title">${item.title || '无标题'}</div>
                <div class="batch-item-meta">
                    ${item.grade} · ${item.type} · ${item.content?.length || 0}字
                    ${item.source === 'image' ? '· <i class="fas fa-image"></i> 图片' : ''}
                </div>
            </div>
            <div class="batch-item-actions">
                <button class="btn btn-sm btn-secondary" onclick="removeBatchItem(${index})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `).join('');
}

function openModal(modalId) {
    document.getElementById(modalId).hidden = false;
    document.getElementById('overlay').hidden = false;
}

function closeModal(modalId) {
    document.getElementById(modalId).hidden = true;
    document.getElementById('overlay').hidden = true;
}

function closeAllModals() {
    document.querySelectorAll('.modal').forEach(m => m.hidden = true);
    document.getElementById('overlay').hidden = true;
}

function confirmAddBatchText() {
    const title = document.getElementById('modal-text-title').value.trim();
    const content = document.getElementById('modal-text-content').value.trim();
    
    if (!content) {
        showToast('请输入作文内容', 'error');
        return;
    }
    
    // 支持用 --- 分隔多篇作文
    const essays = content.split(/---+/).map(e => e.trim()).filter(e => e);
    
    essays.forEach((essay, idx) => {
        state.batchList.push({
            id: Date.now() + idx,
            title: title || `作文 ${state.batchList.length + 1}`,
            content: essay,
            grade: document.getElementById('batch-grade').value,
            type: document.getElementById('batch-type').value,
            source: 'text'
        });
    });
    
    updateBatchList();
    closeModal('modal-add-text');
    
    // 清空弹窗
    document.getElementById('modal-text-title').value = '';
    document.getElementById('modal-text-content').value = '';
    
    showToast(`已添加 ${essays.length} 篇作文`, 'success');
}

async function addBatchImage() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = 'image/*';
    input.multiple = true;
    
    input.onchange = async (e) => {
        const files = Array.from(e.target.files);
        
        for (const file of files) {
            showToast(`正在识别 ${file.name}...`, 'info');
            
            try {
                const formData = new FormData();
                formData.append('image', file);
                
                const response = await fetch('/api/ocr', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    state.batchList.push({
                        id: Date.now(),
                        title: file.name.replace(/\.[^/.]+$/, ''),
                        content: data.text,
                        grade: document.getElementById('batch-grade').value,
                        type: document.getElementById('batch-type').value,
                        source: 'image'
                    });
                }
            } catch (err) {
                console.error('OCR失败:', err);
            }
        }
        
        updateBatchList();
        showToast(`成功添加 ${files.length} 张图片`, 'success');
    };
    
    input.click();
}

async function handleBatchImport(e) {
    const files = Array.from(e.target.files);
    
    for (const file of files) {
        const text = await file.text();
        
        if (file.name.endsWith('.json')) {
            // JSON格式导入
            try {
                const data = JSON.parse(text);
                const essays = Array.isArray(data) ? data : [data];
                state.batchList.push(...essays);
            } catch (e) {
                showToast(`${file.name} 解析失败`, 'error');
            }
        } else {
            // TXT或CSV格式，按分隔符分割
            const essays = text.split(/---+|\n\n+/).map(e => e.trim()).filter(e => e);
            essays.forEach((content, idx) => {
                state.batchList.push({
                    id: Date.now() + idx,
                    title: `导入作文 ${state.batchList.length + idx + 1}`,
                    content: content,
                    grade: document.getElementById('batch-grade').value,
                    type: document.getElementById('batch-type').value,
                    source: 'import'
                });
            });
        }
    }
    
    updateBatchList();
    showToast(`成功导入 ${files.length} 个文件`, 'success');
}

function removeBatchItem(index) {
    state.batchList.splice(index, 1);
    updateBatchList();
}

async function submitBatch() {
    if (state.batchList.length === 0) return;
    
    const total = state.batchList.length;
    let completed = 0;
    
    elements.batchProgressCard.hidden = false;
    elements.batchSubmit.disabled = true;
    state.isCorrecting = true;
    
    const grade = document.getElementById('batch-grade').value;
    const type = document.getElementById('batch-type').value;
    
    for (let i = 0; i < state.batchList.length; i++) {
        const item = state.batchList[i];
        
        // 更新进度
        elements.batchProgressDetails.innerHTML += `<p>正在批改: ${item.title}...</p>`;
        
        try {
            const response = await fetch('/api/correct/v2', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: item.title,
                    content: item.content,
                    grade: item.grade || grade,
                    type: item.type || type,
                    verification: false // 批量时跳过验证加快速度
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // 保存结果
                addToHistory({
                    id: 'batch_' + item.id,
                    title: item.title,
                    grade: item.grade || grade,
                    type: item.type || type,
                    content: item.content,
                    wordCount: item.content.length,
                    result: data.result,
                    timestamp: new Date().toISOString(),
                    batchId: Date.now().toString()
                });
                
                item.result = data.result;
                item.status = 'completed';
            } else {
                item.status = 'failed';
                item.error = data.error;
            }
        } catch (e) {
            item.status = 'error';
            item.error = e.message;
        }
        
        completed++;
        const percent = Math.round((completed / total) * 100);
        
        elements.batchProgressFill.style.width = percent + '%';
        elements.batchProgressText.textContent = `${completed}/${total}`;
        elements.batchProgressPercent.textContent = percent + '%';
    }
    
    elements.batchProgressDetails.innerHTML += `<p class="text-success"><i class="fas fa-check"></i> 批量批改完成！</p>`;
    elements.batchSubmit.disabled = false;
    state.isCorrecting = false;
    
    // 清空列表
    state.batchList = [];
    updateBatchList();
    
    showToast('批量批改完成！', 'success');
    
    // 跳转到结果查看
    setTimeout(() => {
        switchPage('history');
    }, 1500);
}

// ========== 结果查看 ==========
function loadHistory() {
    // 从 localStorage 加载
    const saved = localStorage.getItem('essay_history');
    if (saved) {
        state.historyList = JSON.parse(saved);
    }
}

function saveHistory() {
    localStorage.setItem('essay_history', JSON.stringify(state.historyList));
}

function addToHistory(item) {
    state.historyList.unshift(item);
    saveHistory();
}

function renderHistory() {
    const tbody = elements.historyTbody;
    
    if (state.historyList.length === 0) {
        tbody.innerHTML = `
            <tr class="empty-row">
                <td colspan="9" class="text-center">
                    <i class="fas fa-inbox"></i>
                    <p>暂无批改记录</p>
                </td>
            </tr>
        `;
        return;
    }
    
    // 筛选
    const search = elements.historySearch.value.toLowerCase();
    const gradeFilter = elements.historyFilterGrade.value;
    const typeFilter = elements.historyFilterType.value;
    const scoreFilter = elements.historyFilterScore.value;
    
    let filtered = state.historyList.filter(item => {
        if (search && !item.title.toLowerCase().includes(search) && !item.content.includes(search)) return false;
        if (gradeFilter && item.grade !== gradeFilter) return false;
        if (typeFilter && item.type !== typeFilter) return false;
        if (scoreFilter) {
            const score = item.result?.total_score || 0;
            const [min, max] = scoreFilter.split('-').map(Number);
            if (score < min || score > max) return false;
        }
        return true;
    });
    
    tbody.innerHTML = filtered.map(item => {
        const score = item.result?.total_score || 0;
        const level = item.result?.level || '';
        let badgeClass = 'fail';
        if (score >= 90) badgeClass = 'excellent';
        else if (score >= 80) badgeClass = 'good';
        else if (score >= 60) badgeClass = 'pass';
        
        const date = new Date(item.timestamp);
        const dateStr = `${date.getMonth()+1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`;
        
        return `
            <tr>
                <td><input type="checkbox" class="history-checkbox" data-id="${item.id}"></td>
                <td>${item.title}</td>
                <td>${item.grade}</td>
                <td>${item.type}</td>
                <td>${item.wordCount || item.content?.length || 0}</td>
                <td><span class="score-badge ${badgeClass}">${score}</span></td>
                <td>${level}</td>
                <td>${dateStr}</td>
                <td>
                    <button class="btn btn-sm btn-outline" onclick="viewDetail('${item.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

function updateStats() {
    const total = state.historyList.length;
    const avg = total > 0 ? Math.round(state.historyList.reduce((sum, item) => sum + (item.result?.total_score || 0), 0) / total) : 0;
    const excellent = total > 0 ? Math.round(state.historyList.filter(item => (item.result?.total_score || 0) >= 90).length / total * 100) : 0;
    
    const today = new Date().toDateString();
    const todayCount = state.historyList.filter(item => new Date(item.timestamp).toDateString() === today).length;
    
    elements.statTotal.textContent = total;
    elements.statAvg.textContent = avg;
    elements.statExcellent.textContent = excellent + '%';
    elements.statToday.textContent = todayCount;
}

function filterHistory() {
    renderHistory();
}

function viewDetail(id) {
    const item = state.historyList.find(h => h.id === id);
    if (!item) return;
    
    const modalBody = document.getElementById('modal-detail-body');
    const result = item.result || {};
    
    modalBody.innerHTML = `
        <div class="detail-header">
            <h2>${item.title}</h2>
            <p>${item.grade} · ${item.type} · ${item.wordCount}字</p>
        </div>
        <div class="detail-score">
            <span class="score-big">${result.total_score || 0}</span>
            <span class="level-tag">${result.level || ''}</span>
        </div>
        <div class="detail-content">
            <h4>作文原文</h4>
            <div class="original-text">${item.content}</div>
            
            <h4>总体评价</h4>
            <p>${result.overall_comment || ''}</p>
            
            ${result.highlights?.length ? `
                <h4>亮点</h4>
                <ul>${result.highlights.map(h => `<li>${h}</li>`).join('')}</ul>
            ` : ''}
            
            ${result.suggestions?.length ? `
                <h4>建议</h4>
                <ul>${result.suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
            ` : ''}
        </div>
    `;
    
    openModal('modal-detail');
}

function exportHistory() {
    const data = JSON.stringify(state.historyList, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `作文批改记录_${new Date().toLocaleDateString()}.json`;
    a.click();
    
    URL.revokeObjectURL(url);
    showToast('导出成功！', 'success');
}

function clearHistory() {
    if (!confirm('确定要清空所有记录吗？此操作不可恢复。')) return;
    
    state.historyList = [];
    saveHistory();
    renderHistory();
    updateStats();
    showToast('记录已清空', 'success');
}

// ========== 工具函数 ==========
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    Object.assign(toast.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        padding: '12px 20px',
        background: type === 'success' ? '#5CB85C' : type === 'error' ? '#D9534F' : '#5BC0DE',
        color: 'white',
        borderRadius: '8px',
        display: 'flex',
        alignItems: 'center',
        gap: '8px',
        zIndex: '9999',
        animation: 'slideIn 0.3s ease'
    });
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    .text-success { color: #5CB85C; }
    .text-error { color: #D9534F; }
    .text-info { color: #5BC0DE; }
`;
document.head.appendChild(style);

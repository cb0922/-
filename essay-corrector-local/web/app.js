/**
 * AI作文批改工具 - 前端交互逻辑 V3
 * 功能：单次批改、批量批改、结果查看
 */

// API基础URL
const API_BASE = '';

// 全局状态
const state = {
    currentPage: 'single',
    currentImage: null,
    isCorrecting: false,
    batchList: [], // 批量列表
    historyList: [], // 历史记录
    currentDetail: null // 当前查看的详情
};

// DOM元素缓存
const elements = {};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initElements();
    initEventListeners();
    initPage();
    checkServerStatus();
    loadHistory();
    console.log('AI作文批改工具 V3 - 已加载');
});

// 初始化DOM元素引用
function initElements() {
    // 导航
    elements.navTabs = document.querySelectorAll('.nav-tab');
    elements.pageSections = document.querySelectorAll('.page-section');
    
    // 单次批改
    elements.essayTitle = document.getElementById('essay-title');
    elements.essayGrade = document.getElementById('essay-grade');
    elements.essayType = document.getElementById('essay-type');
    elements.essayContent = document.getElementById('essay-content');
    elements.wordCount = document.getElementById('word-count');
    elements.btnCorrect = document.getElementById('btn-correct');
    elements.btnClear = document.getElementById('btn-clear');
    elements.btnExport = document.getElementById('btn-export');
    elements.resultCard = document.getElementById('result-card');
    elements.emptyState = document.getElementById('empty-state');
    elements.loading = document.getElementById('loading');
    
    // 批量批改
    elements.batchList = document.getElementById('batch-list');
    elements.batchBadge = document.getElementById('batch-badge');
    elements.batchTotal = document.getElementById('batch-total');
    elements.batchProgress = document.getElementById('batch-progress');
    elements.batchProgressFill = document.getElementById('batch-progress-fill');
    elements.batchProgressText = document.getElementById('batch-progress-text');
    elements.btnBatchStart = document.getElementById('btn-batch-start');
    
    // 结果查看
    elements.historyTbody = document.getElementById('history-tbody');
    elements.statTotal = document.getElementById('stat-total');
    elements.statAvg = document.getElementById('stat-avg');
    elements.statExcellent = document.getElementById('stat-excellent');
    elements.statToday = document.getElementById('stat-today');
}

// 初始化事件监听
function initEventListeners() {
    // 页面导航
    elements.navTabs.forEach(tab => {
        tab.addEventListener('click', () => switchPage(tab.dataset.page));
    });
    
    // 单次批改 - 输入标签切换
    document.querySelectorAll('#page-single .tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('#page-single .tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('#page-single .tab-content').forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.dataset.tab + '-tab').classList.add('active');
        });
    });
    
    // 单次批改 - 字数统计
    elements.essayContent.addEventListener('input', updateWordCount);
    
    // 单次批改 - 按钮
    elements.btnCorrect.addEventListener('click', submitSingle);
    elements.btnClear.addEventListener('click', clearSingle);
    elements.btnExport.addEventListener('click', exportSingle);
    
    // 单次批改 - 文件上传
    initSingleUpload();
    
    // 批量批改
    document.getElementById('btn-batch-add-text').addEventListener('click', () => openModal('modal-batch-text'));
    document.getElementById('btn-batch-add-image').addEventListener('click', addBatchImage);
    document.getElementById('btn-batch-clear').addEventListener('click', clearBatch);
    document.getElementById('btn-modal-batch-confirm').addEventListener('click', confirmAddBatchText);
    elements.btnBatchStart.addEventListener('click', submitBatch);
    
    // 结果查看
    document.getElementById('btn-history-filter').addEventListener('click', renderHistory);
    document.getElementById('btn-history-export').addEventListener('click', exportHistory);
    document.getElementById('btn-history-clear').addEventListener('click', clearHistory);
    document.getElementById('history-search').addEventListener('input', renderHistory);
    document.getElementById('history-filter-grade').addEventListener('change', renderHistory);
    document.getElementById('history-filter-type').addEventListener('change', renderHistory);
    document.getElementById('history-filter-score').addEventListener('change', renderHistory);
}

// 初始化页面
function initPage() {
    updateWordCount();
    updateBatchUI();
    initAutoSave(); // 初始化自动保存
    restoreDraft(); // 恢复草稿
    initBatchDropzone(); // 初始化批量拖拽上传
    initCameraUpload(); // 初始化相机上传
}

// ========== 页面切换 ==========
function switchPage(page) {
    state.currentPage = page;
    
    // 更新导航
    elements.navTabs.forEach(tab => {
        tab.classList.toggle('active', tab.dataset.page === page);
    });
    
    // 更新页面
    elements.pageSections.forEach(section => {
        section.classList.toggle('active', section.id === 'page-' + page);
    });
    
    // 页面特定初始化
    if (page === 'history') {
        renderHistory();
        updateStats();
    }
}

// ========== 单次批改 ==========
function updateWordCount() {
    const count = elements.essayContent.value.length;
    elements.wordCount.textContent = count;
    
    // 根据年级提示字数
    const grade = elements.essayGrade.value;
    const ranges = { '小学': [300, 600], '初中': [600, 1000], '高中': [800, 1200] };
    const range = ranges[grade];
    
    if (count < range[0]) {
        elements.wordCount.style.color = '#f59e0b';
    } else if (count > range[1] * 1.2) {
        elements.wordCount.style.color = '#ef4444';
    } else {
        elements.wordCount.style.color = '#10b981';
    }
}

function initSingleUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const preview = document.getElementById('image-preview');
    const previewImg = document.getElementById('preview-img');
    const removeBtn = document.getElementById('remove-image');
    const ocrStatus = document.getElementById('ocr-status');
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleFile(files[0]);
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });
    
    removeBtn.addEventListener('click', () => {
        state.currentImage = null;
        preview.hidden = true;
        uploadArea.hidden = false;
        fileInput.value = '';
        ocrStatus.innerHTML = '';
    });
    
    async function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            showNotification('请选择图片文件', 'error');
            return;
        }
        
        state.currentImage = file;
        
        // 显示预览
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            preview.hidden = false;
            uploadArea.hidden = true;
        };
        reader.readAsDataURL(file);
        
        // OCR识别
        ocrStatus.innerHTML = '<p style="color: #2563eb;">🔄 识别中...</p>';
        
        try {
            const formData = new FormData();
            formData.append('image', file);
            
            const response = await fetch('/api/ocr', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                elements.essayContent.value = data.text;
                updateWordCount();
                ocrStatus.innerHTML = `<p style="color: #10b981;">✅ 识别成功 (${data.text.length}字)</p>`;
            } else {
                ocrStatus.innerHTML = `<p style="color: #ef4444;">❌ ${data.error}</p>`;
            }
        } catch (e) {
            ocrStatus.innerHTML = `<p style="color: #ef4444;">❌ 识别失败</p>`;
        }
    }
}

async function submitSingle() {
    const content = elements.essayContent.value.trim();
    
    if (!content || content.length < 50) {
        showNotification('请输入至少50字的作文内容', 'error');
        return;
    }
    
    elements.btnCorrect.disabled = true;
    elements.btnCorrect.innerHTML = '<span class="btn-icon">⏳</span><span class="btn-text">批改中...</span>';
    elements.emptyState.hidden = true;
    elements.resultCard.hidden = true;
    elements.loading.hidden = false;
    
    try {
        const response = await fetch('/api/correct/v2', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: elements.essayTitle.value.trim(),
                content: content,
                grade: elements.essayGrade.value,
                type: elements.essayType.value,
                verification: true
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResult(data.result);
            
            // 保存到历史
            const record = {
                id: Date.now().toString(),
                title: elements.essayTitle.value.trim() || '无标题',
                grade: elements.essayGrade.value,
                type: elements.essayType.value,
                wordCount: content.length,
                result: data.result,
                timestamp: new Date().toISOString()
            };
            addToHistory(record);
            
            showNotification('批改完成！', 'success');
        } else {
            showNotification(data.error || '批改失败', 'error');
        }
    } catch (e) {
        showNotification('请求失败，请检查服务是否启动', 'error');
    } finally {
        elements.btnCorrect.disabled = false;
        elements.btnCorrect.innerHTML = '<span class="btn-icon">✨</span><span class="btn-text">开始批改</span>';
        elements.loading.hidden = true;
    }
}

function displayResult(result) {
    elements.resultCard.hidden = false;
    
    // 总分
    const totalScore = result.total_score || 0;
    document.getElementById('total-score').textContent = totalScore;
    
    // 等级
    const level = result.level || '';
    document.getElementById('score-level').textContent = level;
    document.getElementById('score-desc').textContent = result.level_description || '';
    
    // 分数圆环颜色
    const scoreCircle = document.querySelector('.score-circle');
    let color = '#ef4444';
    if (totalScore >= 90) color = '#10b981';
    else if (totalScore >= 80) color = '#2563eb';
    else if (totalScore >= 60) color = '#f59e0b';
    scoreCircle.style.background = `conic-gradient(${color} ${totalScore * 3.6}deg, #e2e8f0 0deg)`;
    
    // 分项得分（V2详细版）
    const dimensions = result.dimensions || {};
    const dimContainer = document.getElementById('dimension-scores');
    const dimNames = { content: '内容', structure: '结构', language: '语言', writing: '书写' };
    const dimColors = { content: '#3b82f6', structure: '#10b981', language: '#f59e0b', writing: '#8b5cf6' };
    
    dimContainer.innerHTML = Object.entries(dimensions).map(([key, data]) => {
        const score = data.score || 0;
        const max = data.max_score || 25;
        const percent = (score / max) * 100;
        
        // V2新增：关键发现和改进建议
        const keyFindings = data.key_findings || [];
        const improvements = data.improvement_suggestions || [];
        
        let v2Details = '';
        if (keyFindings.length > 0 || improvements.length > 0) {
            v2Details = `
                <div class="dimension-v2-details" style="margin-top: 12px; padding-top: 12px; border-top: 1px dashed #e2e8f0;">
                    ${keyFindings.length > 0 ? `
                        <div style="margin-bottom: 8px;">
                            <span style="color: #10b981; font-size: 12px; font-weight: 600;">✓ 优点</span>
                            <ul style="margin: 4px 0 0 0; padding-left: 16px; font-size: 13px; color: #64748b;">
                                ${keyFindings.map(f => `<li>${f}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                    ${improvements.length > 0 ? `
                        <div>
                            <span style="color: #f59e0b; font-size: 12px; font-weight: 600;">△ 建议</span>
                            <ul style="margin: 4px 0 0 0; padding-left: 16px; font-size: 13px; color: #64748b;">
                                ${improvements.map(s => `<li>${s}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        }
        
        return `
            <div class="dimension-item" style="background: #f8fafc; padding: 16px; border-radius: 8px; margin-bottom: 12px;">
                <div class="dimension-info" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span class="dimension-name" style="font-weight: 600; color: #1e293b;">${dimNames[key] || key}</span>
                    <span class="dimension-score" style="color: ${dimColors[key] || '#64748b'}; font-weight: 700;">${score}/${max}分</span>
                </div>
                <div class="dimension-bar" style="height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden; margin-bottom: 8px;">
                    <div class="dimension-fill" style="width: ${percent}%; background: ${dimColors[key] || '#64748b'}; height: 100%; border-radius: 4px; transition: width 0.5s ease;"></div>
                </div>
                <div class="dimension-comment" style="font-size: 14px; color: #475569; line-height: 1.5;">${data.comment || ''}</div>
                ${v2Details}
            </div>
        `;
    }).join('');
    
    // 总体评价
    document.getElementById('overall-comment').textContent = result.overall_comment || '';
    
    // 评分依据（V2新增）
    if (result.score_justification) {
        document.getElementById('overall-comment').innerHTML += `
            <div style="margin-top: 12px; padding: 12px; background: #eff6ff; border-radius: 8px; border-left: 4px solid #3b82f6;">
                <div style="font-size: 12px; color: #3b82f6; font-weight: 600; margin-bottom: 4px;">💡 评分依据</div>
                <div style="font-size: 13px; color: #1e40af;">${result.score_justification}</div>
            </div>
        `;
    }
    
    // 亮点
    const highlights = result.highlights || [];
    document.getElementById('highlights').innerHTML = highlights.map(h => `<li>${h}</li>`).join('');
    
    // 建议
    const suggestions = result.suggestions || [];
    document.getElementById('suggestions').innerHTML = suggestions.map(s => `<li>${s}</li>`).join('');
    
    // 细粒度错误（V2新增）
    const errors = result.detailed_errors || [];
    if (errors.length > 0) {
        document.getElementById('suggestions').innerHTML += `
            <div style="margin-top: 16px; padding: 16px; background: #fef3c7; border-radius: 8px;">
                <div style="font-size: 14px; font-weight: 600; color: #92400e; margin-bottom: 12px;">📝 详细错误</div>
                ${errors.map(err => `
                    <div style="margin-bottom: 12px; padding: 12px; background: white; border-radius: 6px; border-left: 3px solid #f59e0b;">
                        <div style="font-size: 12px; color: #64748b; margin-bottom: 4px;">${err.location || ''} · ${err.type || '错误'}</div>
                        <div style="text-decoration: line-through; color: #ef4444; margin-bottom: 4px;">${err.original}</div>
                        <div style="color: #10b981; font-weight: 500;">→ ${err.suggestion}</div>
                        <div style="font-size: 12px; color: #64748b; margin-top: 4px;">💡 ${err.explanation}</div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    // 润色版本
    const polished = result.reference_improvements?.polished_version || result.polished_version;
    const polishedSection = document.getElementById('polished-section');
    if (polished) {
        polishedSection.hidden = false;
        document.getElementById('polished-version').textContent = polished;
    } else {
        polishedSection.hidden = true;
    }
    
    // 弱句改进（V2新增）
    const weakSentences = result.reference_improvements?.weak_sentences || [];
    if (weakSentences.length > 0) {
        document.getElementById('polished-version').innerHTML += `
            <div style="margin-top: 16px; padding: 16px; background: #f0fdf4; border-radius: 8px;">
                <div style="font-size: 14px; font-weight: 600; color: #166534; margin-bottom: 12px;">✍️ 句子润色示例</div>
                ${weakSentences.map(sent => `
                    <div style="margin-bottom: 12px; padding: 12px; background: white; border-radius: 6px;">
                        <div style="text-decoration: line-through; color: #64748b; margin-bottom: 4px; font-size: 13px;">${sent.original}</div>
                        <div style="color: #059669; font-weight: 500; margin-bottom: 4px;">${sent.improved}</div>
                        <div style="font-size: 12px; color: #64748b;">💡 ${sent.reason}</div>
                    </div>
                `).join('')}
            </div>
        `;
    }
}

function clearSingle() {
    elements.essayTitle.value = '';
    elements.essayContent.value = '';
    updateWordCount();
    elements.resultCard.hidden = true;
    elements.emptyState.hidden = false;
    document.getElementById('image-preview').hidden = true;
    document.getElementById('upload-area').hidden = false;
    document.getElementById('ocr-status').innerHTML = '';
}

function exportSingle() {
    const result = {
        title: elements.essayTitle.value,
        grade: elements.essayGrade.value,
        type: elements.essayType.value,
        content: elements.essayContent.value,
        timestamp: new Date().toISOString()
    };
    
    downloadJSON(result, `作文批改_${Date.now()}.json`);
    showNotification('已导出', 'success');
}

// ========== 批量批改 ==========
function updateBatchUI() {
    const total = state.batchList.length;
    elements.batchTotal.textContent = total;
    elements.batchBadge.textContent = total;
    elements.btnBatchStart.disabled = total === 0;
    
    if (total === 0) {
        elements.batchList.innerHTML = `
            <div class="batch-empty">
                <p>暂无作文，点击上方按钮添加</p>
            </div>
        `;
        return;
    }
    
    elements.batchList.innerHTML = state.batchList.map((item, index) => `
        <div class="batch-item">
            <div class="batch-number">${index + 1}</div>
            <div class="batch-info">
                <div class="batch-title">${item.title || '无标题'}</div>
                <div class="batch-meta">${item.grade} · ${item.type} · ${item.content?.length || 0}字</div>
            </div>
            <div class="batch-actions">
                <button class="btn btn-sm btn-danger" onclick="removeBatchItem(${index})">删除</button>
            </div>
        </div>
    `).join('');
}

function removeBatchItem(index) {
    state.batchList.splice(index, 1);
    updateBatchUI();
}

function clearBatch() {
    if (state.batchList.length === 0) return;
    if (!confirm('确定要清空列表吗？')) return;
    
    state.batchList = [];
    updateBatchUI();
}

function openModal(id) {
    document.getElementById(id).hidden = false;
    document.getElementById('overlay').hidden = false;
}

function closeModal(id) {
    document.getElementById(id).hidden = true;
    document.getElementById('overlay').hidden = true;
}

function closeAllModals() {
    document.querySelectorAll('.modal').forEach(m => m.hidden = true);
    document.getElementById('overlay').hidden = true;
}

function confirmAddBatchText() {
    const title = document.getElementById('modal-batch-title').value.trim();
    const content = document.getElementById('modal-batch-content').value.trim();
    
    if (!content) {
        showNotification('请输入作文内容', 'error');
        return;
    }
    
    // 支持用 --- 分隔多篇
    const essays = content.split(/---+/).map(e => e.trim()).filter(e => e);
    const grade = document.getElementById('batch-grade').value;
    const type = document.getElementById('batch-type').value;
    
    essays.forEach((essay, idx) => {
        state.batchList.push({
            id: Date.now() + idx,
            title: essays.length > 1 ? `${title || '作文'} ${idx + 1}` : (title || `作文 ${state.batchList.length + 1}`),
            content: essay,
            grade: grade,
            type: type
        });
    });
    
    updateBatchUI();
    closeModal('modal-batch-text');
    document.getElementById('modal-batch-title').value = '';
    document.getElementById('modal-batch-content').value = '';
    showNotification(`已添加 ${essays.length} 篇作文`, 'success');
}

// ========== 批量拖拽上传功能 ==========
function initBatchDropzone() {
    const dropzone = document.getElementById('batch-dropzone');
    const fileInput = document.getElementById('batch-file-input');
    
    if (!dropzone) return;
    
    // 点击上传
    dropzone.addEventListener('click', () => fileInput.click());
    
    // 文件选择
    fileInput.addEventListener('change', async (e) => {
        const files = Array.from(e.target.files);
        if (files.length > 0) {
            await handleBatchFiles(files);
        }
    });
    
    // 拖拽事件
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('dragover');
    });
    
    dropzone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
    });
    
    dropzone.addEventListener('drop', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
        
        const files = Array.from(e.dataTransfer.files);
        if (files.length > 0) {
            await handleBatchFiles(files);
        }
    });
}

async function handleBatchFiles(files) {
    const grade = document.getElementById('batch-grade').value;
    const type = document.getElementById('batch-type').value;
    let addedCount = 0;
    
    showNotification(`正在处理 ${files.length} 个文件...`, 'info');
    
    for (const file of files) {
        try {
            if (file.type.startsWith('image/')) {
                // 图片文件 - OCR识别
                const formData = new FormData();
                formData.append('image', file);
                
                const response = await fetch('/api/ocr', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                if (data.success) {
                    state.batchList.push({
                        id: Date.now() + Math.random(),
                        title: file.name.replace(/\.[^/.]+$/, ''),
                        content: data.text,
                        grade: grade,
                        type: type
                    });
                    addedCount++;
                }
            } else if (file.type === 'text/plain' || file.name.endsWith('.txt')) {
                // 文本文件
                const text = await file.text();
                // 支持用 --- 分隔多篇
                const essays = text.split(/---+/).map(e => e.trim()).filter(e => e);
                essays.forEach((essay, idx) => {
                    state.batchList.push({
                        id: Date.now() + Math.random() + idx,
                        title: essays.length > 1 ? `文本文件-${idx + 1}` : file.name.replace(/\.[^/.]+$/, ''),
                        content: essay,
                        grade: grade,
                        type: type
                    });
                });
                addedCount += essays.length;
            }
        } catch (err) {
            console.error('处理文件失败:', err);
        }
    }
    
    updateBatchUI();
    showNotification(`成功添加 ${addedCount} 篇作文`, 'success');
}

// ========== 相机拍照上传功能 ==========
function initCameraUpload() {
    const cameraBtn = document.getElementById('btn-batch-camera');
    const cameraInput = document.getElementById('camera-input');
    
    if (!cameraBtn || !cameraInput) return;
    
    // 检测是否为移动设备
    const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
    
    if (isMobile) {
        cameraBtn.style.display = 'inline-flex';
    }
    
    cameraBtn.addEventListener('click', () => {
        cameraInput.click();
    });
    
    cameraInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        
        const grade = document.getElementById('batch-grade').value;
        const type = document.getElementById('batch-type').value;
        
        showNotification('正在识别照片...', 'info');
        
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
                    title: `拍照-${new Date().toLocaleTimeString('zh-CN')}`,
                    content: data.text,
                    grade: grade,
                    type: type
                });
                updateBatchUI();
                showNotification('照片识别成功！', 'success');
            } else {
                showNotification('识别失败: ' + data.error, 'error');
            }
        } catch (err) {
            showNotification('上传失败: ' + err.message, 'error');
        }
        
        // 清空input，允许重复选择同一文件
        cameraInput.value = '';
    });
}

async function addBatchImage() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = 'image/*';
    input.multiple = true;
    
    input.onchange = async (e) => {
        const files = Array.from(e.target.files);
        const grade = document.getElementById('batch-grade').value;
        const type = document.getElementById('batch-type').value;
        
        for (const file of files) {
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
                        grade: grade,
                        type: type
                    });
                }
            } catch (err) {
                console.error('OCR失败:', err);
            }
        }
        
        updateBatchUI();
        showNotification(`成功添加 ${files.length} 张图片`, 'success');
    };
    
    input.click();
}

async function submitBatch() {
    if (state.batchList.length === 0) return;
    
    const total = state.batchList.length;
    let completed = 0;
    
    elements.batchProgress.hidden = false;
    elements.btnBatchStart.disabled = true;
    
    for (let i = 0; i < state.batchList.length; i++) {
        const item = state.batchList[i];
        
        try {
            const response = await fetch('/api/correct/v2', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: item.title,
                    content: item.content,
                    grade: item.grade,
                    type: item.type,
                    verification: false
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                addToHistory({
                    id: 'batch_' + item.id,
                    title: item.title,
                    grade: item.grade,
                    type: item.type,
                    wordCount: item.content.length,
                    result: data.result,
                    timestamp: new Date().toISOString()
                });
            }
        } catch (e) {
            console.error('批改失败:', e);
        }
        
        completed++;
        const percent = Math.round((completed / total) * 100);
        elements.batchProgressFill.style.width = percent + '%';
        elements.batchProgressText.textContent = `${completed}/${total}`;
    }
    
    elements.btnBatchStart.disabled = false;
    state.batchList = [];
    updateBatchUI();
    
    showNotification('批量批改完成！', 'success');
    
    setTimeout(() => {
        elements.batchProgress.hidden = true;
        switchPage('history');
    }, 1000);
}

// ========== 结果查看 ==========
function loadHistory() {
    const saved = localStorage.getItem('essay_history_v3');
    if (saved) {
        state.historyList = JSON.parse(saved);
    }
}

function saveHistory() {
    localStorage.setItem('essay_history_v3', JSON.stringify(state.historyList));
}

function addToHistory(record) {
    state.historyList.unshift(record);
    saveHistory();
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

function renderHistory() {
    const search = document.getElementById('history-search').value.toLowerCase();
    const gradeFilter = document.getElementById('history-filter-grade').value;
    const typeFilter = document.getElementById('history-filter-type').value;
    const scoreFilter = document.getElementById('history-filter-score').value;
    
    let filtered = state.historyList.filter(item => {
        if (search && !item.title.toLowerCase().includes(search)) return false;
        if (gradeFilter && item.grade !== gradeFilter) return false;
        if (typeFilter && item.type !== typeFilter) return false;
        if (scoreFilter) {
            const score = item.result?.total_score || 0;
            const [min, max] = scoreFilter.split('-').map(Number);
            if (score < min || score > max) return false;
        }
        return true;
    });
    
    if (filtered.length === 0) {
        elements.historyTbody.innerHTML = `
            <tr><td colspan="8" style="text-align: center; padding: 48px; color: #94a3b8;">暂无记录</td></tr>
        `;
        return;
    }
    
    elements.historyTbody.innerHTML = filtered.map(item => {
        const score = item.result?.total_score || 0;
        const level = item.result?.level || '';
        let scoreClass = 'score-fail';
        if (score >= 90) scoreClass = 'score-excellent';
        else if (score >= 80) scoreClass = 'score-good';
        else if (score >= 60) scoreClass = 'score-pass';
        
        const date = new Date(item.timestamp);
        const dateStr = `${date.getMonth()+1}/${date.getDate()} ${String(date.getHours()).padStart(2,'0')}:${String(date.getMinutes()).padStart(2,'0')}`;
        
        return `
            <tr>
                <td>${item.title}</td>
                <td>${item.grade}</td>
                <td>${item.type}</td>
                <td>${item.wordCount}</td>
                <td><span class="score-tag ${scoreClass}">${score}</span></td>
                <td>${level}</td>
                <td>${dateStr}</td>
                <td>
                    <button class="btn btn-sm btn-primary" onclick="viewDetail('${item.id}')">查看</button>
                </td>
            </tr>
        `;
    }).join('');
}

function viewDetail(id) {
    // 在新标签页打开详情页面
    window.open(`detail.html?id=${id}`, '_blank');
}

function clearHistory() {
    if (!confirm('确定要清空所有记录吗？')) return;
    
    state.historyList = [];
    saveHistory();
    renderHistory();
    updateStats();
    showNotification('记录已清空', 'success');
}

function exportHistory() {
    downloadJSON(state.historyList, `批改记录_${new Date().toLocaleDateString()}.json`);
    showNotification('导出成功', 'success');
}

// ========== 工具函数 ==========
function downloadJSON(data, filename) {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

function showNotification(message, type = 'info') {
    const div = document.createElement('div');
    div.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 16px 24px;
        border-radius: 8px;
        color: white;
        font-size: 14px;
        z-index: 9999;
        animation: slideIn 0.3s ease;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
    `;
    div.textContent = message;
    document.body.appendChild(div);
    
    setTimeout(() => {
        div.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => div.remove(), 300);
    }, 3000);
}

async function checkServerStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        console.log('服务状态:', data);
    } catch (e) {
        console.log('服务未启动或检查失败');
    }
}

// ========== 自动保存草稿功能 ==========
let autoSaveInterval = null;
let lastSavedTime = null;

function initAutoSave() {
    // 每5秒自动保存一次
    autoSaveInterval = setInterval(() => {
        saveDraft();
    }, 5000);
    
    // 监听输入变化，延迟保存
    let timeout = null;
    elements.essayTitle.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(saveDraft, 1000);
        updateSaveStatus('保存中...');
    });
    
    elements.essayContent.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(saveDraft, 1000);
        updateSaveStatus('保存中...');
    });
    
    elements.essayGrade.addEventListener('change', saveDraft);
    elements.essayType.addEventListener('change', saveDraft);
}

function saveDraft() {
    const draft = {
        title: elements.essayTitle.value,
        content: elements.essayContent.value,
        grade: elements.essayGrade.value,
        type: elements.essayType.value,
        timestamp: Date.now(),
        savedAt: new Date().toLocaleString('zh-CN')
    };
    
    localStorage.setItem('essay_draft_v3', JSON.stringify(draft));
    lastSavedTime = Date.now();
    updateSaveStatus('已保存');
    
    console.log('[自动保存] 草稿已保存:', draft.savedAt);
}

function restoreDraft() {
    const saved = localStorage.getItem('essay_draft_v3');
    if (!saved) return;
    
    try {
        const draft = JSON.parse(saved);
        
        // 检查是否超过7天，超过则丢弃
        const daysOld = (Date.now() - draft.timestamp) / (1000 * 60 * 60 * 24);
        if (daysOld > 7) {
            localStorage.removeItem('essay_draft_v3');
            return;
        }
        
        // 恢复数据
        elements.essayTitle.value = draft.title || '';
        elements.essayContent.value = draft.content || '';
        elements.essayGrade.value = draft.grade || '初中';
        elements.essayType.value = draft.type || '记叙文';
        
        updateWordCount();
        
        // 显示恢复提示
        if (draft.content && draft.content.length > 0) {
            showNotification(`已恢复 ${draft.savedAt} 的草稿`, 'success');
            updateSaveStatus('已恢复');
        }
        
        console.log('[自动保存] 草稿已恢复:', draft.savedAt);
    } catch (e) {
        console.error('[自动保存] 恢复失败:', e);
    }
}

function updateSaveStatus(status) {
    // 查找或创建保存状态指示器
    let indicator = document.getElementById('save-status');
    if (!indicator) {
        indicator = document.createElement('span');
        indicator.id = 'save-status';
        indicator.style.cssText = `
            font-size: 12px;
            color: #64748b;
            margin-left: 8px;
            transition: all 0.3s;
        `;
        const cardHeader = document.querySelector('.input-section .card-header h3');
        if (cardHeader) {
            cardHeader.appendChild(indicator);
        }
    }
    
    indicator.textContent = `(${status})`;
    
    if (status === '已保存' || status === '已恢复') {
        indicator.style.color = '#10b981';
        setTimeout(() => {
            indicator.style.opacity = '0.5';
        }, 2000);
    } else {
        indicator.style.color = '#f59e0b';
        indicator.style.opacity = '1';
    }
}

// 清空时同时清除草稿
const originalClearSingle = clearSingle;
clearSingle = function() {
    localStorage.removeItem('essay_draft_v3');
    originalClearSingle();
    updateSaveStatus('已清空');
};

// ========== 动画样式 ==========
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
`;
document.head.appendChild(style);

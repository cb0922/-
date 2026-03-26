/**
 * AI作文批改工具 V2 - 前端逻辑
 */

// 全局状态
let currentGrade = '初中';
let currentImage = null;

// DOM 元素
const elements = {
    // 输入相关
    essayTitle: document.getElementById('essay-title'),
    essayType: document.getElementById('essay-type'),
    essayContent: document.getElementById('essay-content'),
    wordCount: document.getElementById('word-count'),
    gradeButtons: document.querySelectorAll('.grade-btn'),
    
    // 按钮
    btnCorrect: document.getElementById('btn-correct'),
    btnClear: document.getElementById('btn-clear'),
    btnExport: document.getElementById('btn-export'),
    
    // 结果展示
    resultCard: document.getElementById('result-card'),
    loading: document.getElementById('loading'),
    totalScore: document.getElementById('total-score'),
    scoreLevel: document.getElementById('score-level'),
    scoreDesc: document.getElementById('score-desc'),
    verificationStatus: document.getElementById('verification-status'),
    overallComment: document.getElementById('overall-comment'),
    highlightsList: document.getElementById('highlights-list'),
    scoreJustification: document.getElementById('score-justification'),
    dimensionsContainer: document.getElementById('dimensions-container'),
    errorsContainer: document.getElementById('errors-container'),
    suggestionsList: document.getElementById('suggestions-list'),
    weakSentencesSection: document.getElementById('weak-sentences-section'),
    weakSentencesContainer: document.getElementById('weak-sentences-container'),
    polishedSection: document.getElementById('polished-section'),
    polishedContent: document.getElementById('polished-content'),
    
    // 文件上传
    uploadArea: document.getElementById('upload-area'),
    fileInput: document.getElementById('file-input'),
    imagePreview: document.getElementById('image-preview'),
    previewImg: document.getElementById('preview-img'),
    removeImage: document.getElementById('remove-image'),
    ocrStatus: document.getElementById('ocr-status')
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    checkStatus();
});

// 事件监听
function initEventListeners() {
    // 字数统计
    elements.essayContent.addEventListener('input', updateWordCount);
    
    // 年级选择
    elements.gradeButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.gradeButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentGrade = btn.dataset.grade;
        });
    });
    
    // 批改按钮
    elements.btnCorrect.addEventListener('click', startCorrection);
    
    // 清空按钮
    elements.btnClear.addEventListener('click', clearAll);
    
    // 导出按钮
    elements.btnExport.addEventListener('click', exportReport);
    
    // 文件上传
    elements.uploadArea.addEventListener('click', () => elements.fileInput.click());
    elements.uploadArea.addEventListener('dragover', handleDragOver);
    elements.uploadArea.addEventListener('drop', handleDrop);
    elements.fileInput.addEventListener('change', handleFileSelect);
    elements.removeImage.addEventListener('click', removeUploadedImage);
    
    // 输入标签切换
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => switchInputTab(btn));
    });
    
    // 结果标签切换
    document.querySelectorAll('.result-tab').forEach(tab => {
        tab.addEventListener('click', () => switchResultTab(tab));
    });
}

// 检查服务状态
async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        console.log('服务状态:', data);
        
        if (!data.corrector_available) {
            showNotification('⚠️ AI批改未配置，将使用模拟模式', 'warning');
        }
    } catch (e) {
        console.error('状态检查失败:', e);
    }
}

// 更新字数统计
function updateWordCount() {
    const count = elements.essayContent.value.length;
    elements.wordCount.textContent = count;
    
    // 根据年级给出提示
    const ranges = {
        '小学': [300, 600],
        '初中': [600, 1000],
        '高中': [800, 1200]
    };
    const range = ranges[currentGrade];
    
    if (count < range[0]) {
        elements.wordCount.style.color = '#F0AD4E';
    } else if (count > range[1] * 1.2) {
        elements.wordCount.style.color = '#d9534f';
    } else {
        elements.wordCount.style.color = '#5CB85C';
    }
}

// 切换输入标签
function switchInputTab(btn) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    
    btn.classList.add('active');
    const tabId = btn.dataset.tab + '-tab';
    document.getElementById(tabId).classList.add('active');
}

// 切换结果标签
function switchResultTab(tab) {
    document.querySelectorAll('.result-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content-panel').forEach(p => p.classList.remove('active'));
    
    tab.classList.add('active');
    const panelId = tab.dataset.resultTab + '-panel';
    document.getElementById(panelId).classList.add('active');
}

// 文件上传处理
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    elements.uploadArea.classList.add('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    elements.uploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        processImageFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        processImageFile(files[0]);
    }
}

function processImageFile(file) {
    if (!file.type.startsWith('image/')) {
        showNotification('请选择图片文件', 'error');
        return;
    }
    
    currentImage = file;
    
    // 显示预览
    const reader = new FileReader();
    reader.onload = (e) => {
        elements.previewImg.src = e.target.result;
        elements.imagePreview.hidden = false;
        elements.uploadArea.hidden = true;
    };
    reader.readAsDataURL(file);
    
    // 自动进行OCR
    performOCR(file);
}

function removeUploadedImage(e) {
    e.stopPropagation();
    currentImage = null;
    elements.imagePreview.hidden = true;
    elements.uploadArea.hidden = false;
    elements.previewImg.src = '';
    elements.fileInput.value = '';
    elements.ocrStatus.innerHTML = '';
}

// OCR识别
async function performOCR(file) {
    elements.ocrStatus.innerHTML = '<p style="color: #4A90E2;">🔄 正在识别图片...</p>';
    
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
            
            if (data.mock) {
                elements.ocrStatus.innerHTML = `<p style="color: #F0AD4E;">⚠️ ${data.message || '使用示例文本'}</p>`;
            } else {
                elements.ocrStatus.innerHTML = `<p style="color: #5CB85C;">✅ 识别成功 (${data.text.length}字)</p>`;
            }
        } else {
            elements.ocrStatus.innerHTML = `<p style="color: #d9534f;">❌ ${data.error || '识别失败'}</p>`;
        }
    } catch (e) {
        elements.ocrStatus.innerHTML = `<p style="color: #d9534f;">❌ 识别出错: ${e.message}</p>`;
    }
}

// 开始批改
async function startCorrection() {
    const content = elements.essayContent.value.trim();
    
    if (!content || content.length < 50) {
        showNotification('请输入至少50字的作文内容', 'error');
        return;
    }
    
    // 显示加载状态
    elements.loading.hidden = false;
    elements.resultCard.hidden = true;
    elements.btnCorrect.disabled = true;
    elements.btnCorrect.innerHTML = '<span class="btn-icon">⏳</span><span class="btn-text">批改中...</span>';
    
    try {
        const requestData = {
            title: elements.essayTitle.value.trim(),
            content: content,
            type: elements.essayType.value,
            grade: currentGrade,
            verification: true
        };
        
        console.log('发送批改请求:', requestData);
        
        const response = await fetch('/api/correct/v2', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        const data = await response.json();
        console.log('批改结果:', data);
        
        if (data.success) {
            displayResult(data.result, data.mock);
            elements.resultCard.hidden = false;
            
            if (data.mock) {
                showNotification('⚠️ 当前为模拟批改模式', 'warning');
            } else {
                showNotification('✅ 批改完成！', 'success');
            }
        } else {
            showNotification('❌ ' + (data.error || '批改失败'), 'error');
        }
    } catch (e) {
        console.error('批改出错:', e);
        showNotification('❌ 批改出错: ' + e.message, 'error');
    } finally {
        elements.loading.hidden = true;
        elements.btnCorrect.disabled = false;
        elements.btnCorrect.innerHTML = '<span class="btn-icon">✨</span><span class="btn-text">开始精细化批改</span>';
    }
}

// 展示批改结果
function displayResult(result, isMock) {
    // 总分和等级
    const totalScore = result.total_score || 0;
    elements.totalScore.textContent = totalScore;
    elements.scoreLevel.textContent = result.level || '--';
    elements.scoreDesc.textContent = result.level_description || '';
    
    // 验证状态
    if (isMock) {
        elements.verificationStatus.innerHTML = '<span class="verification-badge mock">⚠️ 模拟模式</span>';
    } else {
        elements.verificationStatus.innerHTML = '<span class="verification-badge verified">✓ 已验证</span>';
    }
    
    // 设置分数圆环颜色
    const scoreCircle = document.querySelector('.score-circle');
    let color = '#4A90E2';
    if (totalScore >= 90) color = '#5CB85C';
    else if (totalScore >= 80) color = '#4A90E2';
    else if (totalScore >= 60) color = '#F0AD4E';
    else color = '#d9534f';
    scoreCircle.style.background = `conic-gradient(${color} ${totalScore * 3.6}deg, #f0f0f0 0deg)`;
    
    // 总体评价
    elements.overallComment.textContent = result.overall_comment || '暂无评价';
    
    // 评分依据
    if (result.score_justification) {
        elements.scoreJustification.textContent = '💡 ' + result.score_justification;
        elements.scoreJustification.style.display = 'block';
    } else {
        elements.scoreJustification.style.display = 'none';
    }
    
    // 亮点
    const highlights = result.highlights || [];
    elements.highlightsList.innerHTML = highlights.map(h => `<li>${h}</li>`).join('');
    
    // 分项得分
    displayDimensions(result.dimensions);
    
    // 错误详情
    displayErrors(result.detailed_errors || []);
    
    // 改进建议
    const suggestions = result.suggestions || [];
    elements.suggestionsList.innerHTML = suggestions.map(s => `<li>${s}</li>`).join('');
    
    // 弱句改进
    const improvements = result.reference_improvements || {};
    const weakSentences = improvements.weak_sentences || [];
    if (weakSentences.length > 0) {
        elements.weakSentencesSection.hidden = false;
        elements.weakSentencesContainer.innerHTML = weakSentences.map(ws => `
            <div class="sentence-comparison">
                <div class="sentence-original">原文：${ws.original}</div>
                <div class="sentence-improved">改进：${ws.improved}</div>
                <div class="sentence-reason">原因：${ws.reason}</div>
            </div>
        `).join('');
    } else {
        elements.weakSentencesSection.hidden = true;
    }
    
    // 润色版本
    const polished = improvements.polished_version || result.polished_version;
    if (polished && polished.trim()) {
        elements.polishedSection.hidden = false;
        elements.polishedContent.textContent = polished;
    } else {
        elements.polishedSection.hidden = true;
    }
}

// 展示分项得分
function displayDimensions(dimensions) {
    if (!dimensions) {
        elements.dimensionsContainer.innerHTML = '<p>暂无详细评分</p>';
        return;
    }
    
    const dimConfig = {
        content: { name: '内容', color: '#4A90E2' },
        structure: { name: '结构', color: '#5CB85C' },
        language: { name: '语言', color: '#F0AD4E' },
        writing: { name: '书写', color: '#9B59B6' }
    };
    
    elements.dimensionsContainer.innerHTML = Object.entries(dimensions).map(([key, data]) => {
        const config = dimConfig[key] || { name: key, color: '#888' };
        const score = data.score || 0;
        const maxScore = data.max_score || 25;
        const percentage = (score / maxScore) * 100;
        const findings = data.key_findings || [];
        const suggestions = data.improvement_suggestions || [];
        
        return `
            <div class="dimension-detail">
                <div class="dimension-header">
                    <span class="dimension-name">${config.name}</span>
                    <span class="dimension-score">${score}/${maxScore}</span>
                </div>
                <div class="score-bar">
                    <div class="score-bar-fill" style="width: ${percentage}%; background: ${config.color};"></div>
                </div>
                <div class="dimension-comment">${data.comment || ''}</div>
                ${findings.length > 0 ? `
                    <div class="key-findings">
                        <h5>✓ 优点</h5>
                        <ul>${findings.map(f => `<li>${f}</li>`).join('')}</ul>
                    </div>
                ` : ''}
                ${suggestions.length > 0 ? `
                    <div class="improvement-suggestions">
                        <h5>△ 建议</h5>
                        <ul>${suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
}

// 展示错误详情
function displayErrors(errors) {
    if (!errors || errors.length === 0) {
        elements.errorsContainer.innerHTML = '<p style="color: #5CB85C;">✅ 未发现明显错误，继续保持！</p>';
        return;
    }
    
    const typeLabels = {
        spelling: '错别字',
        grammar: '语法错误',
        punctuation: '标点错误',
        expression: '表达不当'
    };
    
    const severityLabels = {
        minor: '轻微',
        moderate: '中等',
        major: '严重'
    };
    
    elements.errorsContainer.innerHTML = errors.map(err => `
        <div class="error-item">
            <div class="error-location">${err.location || ''} · ${typeLabels[err.type] || err.type} · ${severityLabels[err.severity] || err.severity}</div>
            <div class="error-original">${err.original}</div>
            <div class="error-suggestion">→ ${err.suggestion}</div>
            <div class="error-explanation">💡 ${err.explanation}</div>
        </div>
    `).join('');
}

// 清空所有
function clearAll() {
    elements.essayTitle.value = '';
    elements.essayContent.value = '';
    elements.wordCount.textContent = '0';
    elements.resultCard.hidden = true;
    removeUploadedImage({ stopPropagation: () => {} });
}

// 导出报告
function exportReport() {
    const result = {
        title: elements.essayTitle.value || '无标题',
        grade: currentGrade,
        type: elements.essayType.value,
        content: elements.essayContent.value,
        // 这里应该包含完整的批改结果
    };
    
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `作文批改报告_${new Date().toLocaleDateString()}.json`;
    a.click();
    URL.revokeObjectURL(url);
    
    showNotification('✅ 报告已导出', 'success');
}

// 显示通知
function showNotification(message, type = 'info') {
    // 创建通知元素
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 10000;
        animation: slideDown 0.3s ease;
        ${type === 'success' ? 'background: #d4edda; color: #155724;' : ''}
        ${type === 'error' ? 'background: #f8d7da; color: #721c24;' : ''}
        ${type === 'warning' ? 'background: #fff3cd; color: #856404;' : ''}
        ${type === 'info' ? 'background: #d1ecf1; color: #0c5460;' : ''}
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideUp 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown {
        from { transform: translate(-50%, -100%); opacity: 0; }
        to { transform: translate(-50%, 0); opacity: 1; }
    }
    @keyframes slideUp {
        from { transform: translate(-50%, 0); opacity: 1; }
        to { transform: translate(-50%, -100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

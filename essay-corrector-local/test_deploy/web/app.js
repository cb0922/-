/**
 * AI作文批改工具 - 前端交互逻辑
 * 真实API版本 - 连接后端OCR和AI服务
 */

// API基础URL
const API_BASE = '';

// 全局状态
const state = {
    currentImage: null,
    isCorrecting: false
};

// DOM元素
const elements = {
    essayTitle: document.getElementById('essay-title'),
    essayType: document.getElementById('essay-type'),
    essayContent: document.getElementById('essay-content'),
    wordCount: document.getElementById('word-count'),
    tabBtns: document.querySelectorAll('.tab-btn'),
    tabContents: document.querySelectorAll('.tab-content'),
    uploadArea: document.getElementById('upload-area'),
    fileInput: document.getElementById('file-input'),
    imagePreview: document.getElementById('image-preview'),
    previewImg: document.getElementById('preview-img'),
    removeImage: document.getElementById('remove-image'),
    ocrStatus: document.getElementById('ocr-status'),
    btnCorrect: document.getElementById('btn-correct'),
    btnClear: document.getElementById('btn-clear'),
    btnExport: document.getElementById('btn-export'),
    resultCard: document.getElementById('result-card'),
    emptyState: document.getElementById('empty-state'),
    loadingState: document.getElementById('loading-state'),
    totalScore: document.getElementById('total-score'),
    scoreLevel: document.getElementById('score-level'),
    dimensionScores: document.getElementById('dimension-scores'),
    overallComment: document.getElementById('overall-comment'),
    highlights: document.getElementById('highlights'),
    suggestions: document.getElementById('suggestions'),
    polishedVersion: document.getElementById('polished-version')
};

// 初始化
function init() {
    bindEvents();
    updateWordCount();
    checkServerStatus();
    console.log('AI Essay Correction Tool - Real API Mode');
}

// 检查服务器状态
async function checkServerStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        console.log('Server status:', data);
        if (data.ocr_available) {
            console.log('[OK] OCR engine available');
        } else {
            console.warn('[!] OCR engine not available');
        }
        if (data.corrector_available) {
            console.log('[OK] AI corrector available');
        } else {
            console.warn('[!] AI corrector not available');
        }
    } catch (e) {
        console.error('[ERROR] Cannot connect to server:', e);
        alert('无法连接到服务器，请确保服务器已启动！\n运行: python app.py');
    }
}

function bindEvents() {
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
    
    elements.essayContent.addEventListener('input', updateWordCount);
    elements.uploadArea.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', handleFileSelect);
    elements.uploadArea.addEventListener('dragover', handleDragOver);
    elements.uploadArea.addEventListener('dragleave', handleDragLeave);
    elements.uploadArea.addEventListener('drop', handleDrop);
    elements.removeImage.addEventListener('click', removeImage);
    elements.btnCorrect.addEventListener('click', startCorrection);
    elements.btnClear.addEventListener('click', clearAll);
    elements.btnExport.addEventListener('click', exportResult);
}

function switchTab(tabName) {
    elements.tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    elements.tabContents.forEach(content => {
        content.classList.toggle('active', content.id === `${tabName}-tab`);
    });
}

function updateWordCount() {
    const text = elements.essayContent.value;
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length;
    elements.wordCount.textContent = chineseChars;
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) processImage(file);
}

function handleDragOver(e) {
    e.preventDefault();
    elements.uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    elements.uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    elements.uploadArea.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        processImage(file);
    }
}

function processImage(file) {
    state.currentImage = file;
    
    const reader = new FileReader();
    reader.onload = (e) => {
        elements.previewImg.src = e.target.result;
        elements.imagePreview.hidden = false;
        elements.uploadArea.hidden = true;
    };
    reader.readAsDataURL(file);
    
    // 调用真实OCR API
    callOCRAPI(file);
}

// 调用真实OCR API
async function callOCRAPI(file) {
    elements.ocrStatus.textContent = '正在识别图片中的文字...';
    elements.ocrStatus.className = 'ocr-status';
    elements.ocrStatus.hidden = false;
    
    try {
        // Read file as ArrayBuffer and send raw binary
        const arrayBuffer = await file.arrayBuffer();
        
        const response = await fetch('/api/ocr', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/octet-stream'
            },
            body: arrayBuffer
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        
        if (result.success) {
            elements.essayContent.value = result.text;
            updateWordCount();
            switchTab('text');
            
            if (result.mock) {
                elements.ocrStatus.textContent = '识别完成！（模拟模式）';
            } else {
                elements.ocrStatus.textContent = `识别完成！引擎: ${result.engine || 'OCR'}`;
            }
            elements.ocrStatus.className = 'ocr-status success';
        } else {
            throw new Error(result.error || '识别失败');
        }
    } catch (error) {
        console.error('OCR请求失败:', error);
        elements.ocrStatus.textContent = '识别失败: ' + error.message;
        elements.ocrStatus.className = 'ocr-status error';
    }
}

function removeImage() {
    state.currentImage = null;
    elements.imagePreview.hidden = true;
    elements.previewImg.src = '';
    elements.uploadArea.hidden = false;
    elements.ocrStatus.hidden = true;
    elements.fileInput.value = '';
}

async function startCorrection() {
    const content = elements.essayContent.value.trim();
    
    if (!content) {
        alert('请先输入作文内容');
        return;
    }
    
    if (state.isCorrecting) return;
    
    state.isCorrecting = true;
    elements.btnCorrect.disabled = true;
    elements.btnCorrect.querySelector('.btn-text').textContent = '批改中...';
    
    elements.emptyState.hidden = true;
    elements.resultCard.hidden = true;
    elements.loadingState.hidden = false;
    
    try {
        const result = await callCorrectionAPI(content);
        displayResult(result);
    } catch (error) {
        console.error('批改失败:', error);
        alert('批改失败: ' + error.message);
    } finally {
        state.isCorrecting = false;
        elements.btnCorrect.disabled = false;
        elements.btnCorrect.querySelector('.btn-text').textContent = '开始批改';
        elements.loadingState.hidden = true;
    }
}

// 调用真实AI批改API
async function callCorrectionAPI(content) {
    const essayType = elements.essayType.value;
    
    const response = await fetch('/api/correct', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            content: content,
            type: essayType
        })
    });
    
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    
    if (data.success) {
        return data.result;
    } else {
        throw new Error(data.error || '批改失败');
    }
}

function displayResult(result) {
    elements.totalScore.textContent = result.total_score;
    elements.scoreLevel.textContent = result.level;
    
    const scoreDeg = (result.total_score / 100) * 360;
    document.querySelector('.score-circle').style.setProperty('--score-deg', `${scoreDeg}deg`);
    
    const dimensions = result.dimensions || {};
    const dimNames = {
        content: '内容',
        structure: '结构',
        language: '语言',
        writing: '书写'
    };
    const dimMaxScores = {
        content: 30,
        structure: 25,
        language: 25,
        writing: 20
    };
    
    elements.dimensionScores.innerHTML = Object.entries(dimensions).map(([key, data]) => {
        const percentage = (data.score / dimMaxScores[key]) * 100;
        return `
            <div class="dimension-item">
                <div class="dimension-name">${dimNames[key]}</div>
                <div class="dimension-bar">
                    <div class="dimension-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="dimension-score">${data.score}</div>
            </div>
        `;
    }).join('');
    
    elements.overallComment.textContent = result.overall_comment;
    
    elements.highlights.innerHTML = (result.highlights || [])
        .map(h => `<li>${h}</li>`)
        .join('');
    
    elements.suggestions.innerHTML = (result.suggestions || [])
        .map(s => `<li>${s}</li>`)
        .join('');
    
    elements.polishedVersion.textContent = result.polished_version || '';
    
    elements.loadingState.hidden = true;
    elements.emptyState.hidden = true;
    elements.resultCard.hidden = false;
}

function clearAll() {
    if (confirm('确定要清空所有内容吗？')) {
        elements.essayTitle.value = '';
        elements.essayContent.value = '';
        updateWordCount();
        removeImage();
        elements.resultCard.hidden = true;
        elements.emptyState.hidden = false;
    }
}

function exportResult() {
    const resultText = elements.polishedVersion.textContent;
    if (!resultText) {
        alert('没有可导出的内容');
        return;
    }
    
    const blob = new Blob([resultText], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `作文批改结果_${new Date().toLocaleDateString()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

document.addEventListener('DOMContentLoaded', init);

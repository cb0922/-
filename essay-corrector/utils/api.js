const app = getApp()

/**
 * 调用阿里通义千问 API 批改作文
 * @param {Object} params - 参数
 * @param {string} params.apiKey - API Key
 * @param {string} params.title - 作文标题
 * @param {string} params.content - 作文内容
 * @param {string} params.essayType - 作文类型
 * @param {string} params.grade - 年级
 * @returns {Promise<Object>} 批改结果
 */
function correctEssay({ apiKey, title, content, essayType, grade }) {
  return new Promise((resolve, reject) => {
    // 构建 Prompt
    const prompt = buildCorrectionPrompt({ title, content, essayType, grade })

    // 调用阿里通义千问 API
    wx.request({
      url: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
      method: 'POST',
      header: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiKey}`
      },
      data: {
        model: 'qwen-turbo',
        input: {
          messages: [
            {
              role: 'system',
              content: '你是一位资深的中文作文批改老师，拥有丰富的作文教学经验。你需要以专业、客观、鼓励性的态度批改学生的作文，给出详细的分析和建议。'
            },
            {
              role: 'user',
              content: prompt
            }
          ]
        },
        parameters: {
          result_format: 'message',
          max_tokens: 4000,
          temperature: 0.7
        }
      },
      success: (res) => {
        if (res.statusCode === 200 && res.data.output && res.data.output.choices) {
          const responseText = res.data.output.choices[0].message.content
          try {
            // 解析 AI 返回的结果
            const result = parseCorrectionResult(responseText)
            resolve(result)
          } catch (error) {
            reject(new Error('解析批改结果失败：' + error.message))
          }
        } else {
          const errorMsg = res.data?.message || `请求失败：${res.statusCode}`
          reject(new Error(errorMsg))
        }
      },
      fail: (err) => {
        reject(new Error('网络请求失败：' + err.errMsg))
      }
    })
  })
}

/**
 * 构建批改 Prompt
 */
function buildCorrectionPrompt({ title, content, essayType, grade }) {
  const typeMap = {
    narrative: '记叙文',
    argumentative: '议论文',
    expository: '说明文',
    practical: '应用文',
    prose: '散文',
    other: '其他'
  }

  const typeName = typeMap[essayType] || '作文'
  const gradeInfo = grade ? `，作者为${grade}学生` : ''

  return `请对以下${typeName}进行详细批改${gradeInfo}。

【作文标题】${title || '无标题'}

【作文内容】
${content}

请按照以下 JSON 格式返回批改结果：

{
  "totalScore": <总分，0-100的整数>,
  "level": <等级，如"优秀"、"良好"、"合格"、"待提高">,
  "dimensions": [
    {"name": "内容", "score": <0-100>, "color": "#4A90E2"},
    {"name": "结构", "score": <0-100>, "color": "#5CB85C"},
    {"name": "语言", "score": <0-100>, "color": "#F0AD4E"},
    {"name": "书写", "score": <0-100>, "color": "#9B59B6"}
  ],
  "overallEvaluation": <总体评价，200字左右>,
  "errors": [
    {
      "type": "spelling|grammar",
      "original": <错误原文>,
      "suggestion": <修改建议>,
      "explanation": <错误说明>
    }
  ],
  "structure": {
    "evaluation": <结构评价>,
    "points": [<结构分析要点1>, <结构分析要点2>, ...]
  },
  "content": {
    "theme": <主题立意评价>,
    "material": <选材取材评价>,
    "depth": <思想深度评价>
  },
  "language": {
    "expression": <文采修辞评价>,
    "sentence": <句式运用评价>,
    "vocabulary": <词汇运用评价>
  },
  "highlights": [<亮点1>, <亮点2>, ...],
  "suggestions": [<改进建议1>, <改进建议2>, ...],
  "example": <参考修改段落，可选>
}

评分标准：
- 内容（30分）：主题明确、立意深刻、选材恰当、内容充实
- 结构（25分）：层次清晰、详略得当、过渡自然、首尾呼应
- 语言（25分）：语言流畅、表达准确、善用修辞、有文采
- 书写（20分）：标点正确、格式规范、卷面整洁

注意事项：
1. 请确保返回的是有效的 JSON 格式
2. 评价要客观公正，既指出优点也指出不足
3. 建议要具体可行，有助于学生提高
4. 鼓励性语言为主，保护学生写作积极性`}

/**
 * 解析批改结果
 */
function parseCorrectionResult(responseText) {
  try {
    // 尝试直接解析 JSON
    return JSON.parse(responseText)
  } catch (e) {
    // 尝试从 Markdown 代码块中提取 JSON
    const jsonMatch = responseText.match(/```(?:json)?\s*([\s\S]*?)```/)
    if (jsonMatch) {
      return JSON.parse(jsonMatch[1].trim())
    }
    
    // 尝试提取花括号包裹的内容
    const braceMatch = responseText.match(/\{[\s\S]*\}/)
    if (braceMatch) {
      return JSON.parse(braceMatch[0])
    }
    
    throw new Error('无法解析返回结果')
  }
}

module.exports = {
  correctEssay
}

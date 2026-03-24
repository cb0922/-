const app = getApp()
const { correctEssay } = require('../../utils/api.js')

Page({
  data: {
    essayTypes: [
      { label: '记叙文', value: 'narrative' },
      { label: '议论文', value: 'argumentative' },
      { label: '说明文', value: 'expository' },
      { label: '应用文', value: 'practical' },
      { label: '散文', value: 'prose' },
      { label: '其他', value: 'other' }
    ],
    essayType: 'narrative',
    title: '',
    content: '',
    grades: ['小学低年级（1-3年级）', '小学高年级（4-6年级）', '初中', '高中', '大学', '成人'],
    gradeIndex: -1,
    isSubmitting: false
  },

  onLoad() {
    // 页面加载时的初始化
  },

  selectType(e) {
    this.setData({
      essayType: e.currentTarget.dataset.type
    })
  },

  onTitleInput(e) {
    this.setData({
      title: e.detail.value
    })
  },

  onContentInput(e) {
    this.setData({
      content: e.detail.value
    })
  },

  onGradeChange(e) {
    this.setData({
      gradeIndex: parseInt(e.detail.value)
    })
  },

  async submitEssay() {
    const { title, content, essayType, grades, gradeIndex } = this.data
    const apiKey = wx.getStorageSync('apiKey')

    if (!content.trim()) {
      wx.showToast({
        title: '请输入作文内容',
        icon: 'none'
      })
      return
    }

    if (!apiKey) {
      wx.showModal({
        title: '提示',
        content: '请先设置 API Key',
        showCancel: false,
        success: () => {
          wx.navigateBack()
        }
      })
      return
    }

    this.setData({ isSubmitting: true })

    try {
      const grade = gradeIndex >= 0 ? grades[gradeIndex] : ''
      const result = await correctEssay({
        apiKey,
        title,
        content: content.trim(),
        essayType,
        grade
      })

      // 保存结果到本地存储
      wx.setStorageSync('correctionResult', result)
      wx.setStorageSync('essayData', {
        title,
        content: content.trim(),
        essayType,
        grade
      })

      // 跳转到结果页
      wx.navigateTo({
        url: '/pages/result/result'
      })
    } catch (error) {
      console.error('批改失败:', error)
      wx.showModal({
        title: '批改失败',
        content: error.message || '请检查 API Key 是否正确，或稍后重试',
        showCancel: false
      })
    } finally {
      this.setData({ isSubmitting: false })
    }
  }
})

Page({
  data: {
    result: null,
    scoreColor: '#4A90E2'
  },

  onLoad() {
    this.loadResult()
  },

  onShow() {
    this.loadResult()
  },

  loadResult() {
    const result = wx.getStorageSync('correctionResult')
    if (result) {
      // 根据分数设置颜色
      let scoreColor = '#4A90E2'
      if (result.totalScore >= 90) {
        scoreColor = '#5CB85C'
      } else if (result.totalScore >= 80) {
        scoreColor = '#4A90E2'
      } else if (result.totalScore >= 60) {
        scoreColor = '#F0AD4E'
      } else {
        scoreColor = '#D9534F'
      }

      this.setData({
        result,
        scoreColor
      })
    }
  },

  goBack() {
    wx.navigateBack()
  },

  newEssay() {
    wx.navigateTo({
      url: '/pages/input/input'
    })
  },

  // 分享功能
  onShareAppMessage() {
    const { result } = this.data
    if (result) {
      return {
        title: `我的作文得了 ${result.totalScore} 分！`,
        path: '/pages/index/index'
      }
    }
    return {
      title: 'AI作文批改 - 智能分析你的作文',
      path: '/pages/index/index'
    }
  }
})

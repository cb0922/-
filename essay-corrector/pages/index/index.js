const app = getApp()

Page({
  data: {
    apiKey: ''
  },

  onLoad() {
    // 加载保存的 API Key
    const apiKey = wx.getStorageSync('apiKey')
    if (apiKey) {
      this.setData({ apiKey })
    }
  },

  onApiKeyInput(e) {
    this.setData({
      apiKey: e.detail.value
    })
  },

  saveApiKey() {
    const { apiKey } = this.data
    if (!apiKey.trim()) {
      wx.showToast({
        title: '请输入 API Key',
        icon: 'none'
      })
      return
    }

    wx.setStorageSync('apiKey', apiKey)
    app.globalData.apiKey = apiKey

    wx.showToast({
      title: '保存成功',
      icon: 'success'
    })
  },

  startCorrection() {
    const apiKey = wx.getStorageSync('apiKey')
    if (!apiKey) {
      wx.showModal({
        title: '提示',
        content: '请先设置 API Key 才能使用批改功能',
        showCancel: false
      })
      return
    }

    wx.navigateTo({
      url: '/pages/input/input'
    })
  }
})

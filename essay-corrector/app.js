App({
  globalData: {
    apiKey: '', // 请在这里填写你的阿里通义千问 API Key
    apiEndpoint: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
  },

  onLaunch() {
    console.log('AI作文批改小程序启动')
    
    // 检查本地存储的API Key
    const apiKey = wx.getStorageSync('apiKey')
    if (apiKey) {
      this.globalData.apiKey = apiKey
    }
  }
})

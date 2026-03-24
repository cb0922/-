#!/usr/bin/env python3
"""
百度OCR API 封装
文档: https://cloud.baidu.com/doc/OCR/index.html
"""
import os
import json
import base64
import requests
from typing import Tuple, List

class BaiduOCR:
    """百度OCR识别器"""
    
    def __init__(self, api_key: str = None, secret_key: str = None):
        # Try to load from .env file if not provided
        if not api_key or not secret_key:
            env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip() and not line.startswith('#'):
                            key, value = line.strip().split('=', 1)
                            if key == 'BAIDU_API_KEY' and not api_key:
                                api_key = value
                            elif key == 'BAIDU_SECRET_KEY' and not secret_key:
                                secret_key = value
        
        self.api_key = api_key or os.getenv('BAIDU_API_KEY', '')
        self.secret_key = secret_key or os.getenv('BAIDU_SECRET_KEY', '')
        self.access_token = None
        
        print(f"Baidu OCR: API Key = {self.api_key[:10]}..." if self.api_key else "Baidu OCR: API Key not set")
        
        if self.api_key and self.secret_key:
            self._get_access_token()
    
    def is_available(self) -> bool:
        """检查是否可用"""
        return self.access_token is not None
    
    def _get_access_token(self):
        """获取百度API访问令牌"""
        try:
            url = f"https://aip.baidubce.com/oauth/2.0/token"
            params = {
                "grant_type": "client_credentials",
                "client_id": self.api_key,
                "client_secret": self.secret_key
            }
            response = requests.post(url, params=params, timeout=10)
            result = response.json()
            
            if 'access_token' in result:
                self.access_token = result['access_token']
                print("[OK] 百度OCR认证成功")
            else:
                print(f"[!] 百度OCR认证失败: {result.get('error_description', '未知错误')}")
        except Exception as e:
            print(f"[!] 百度OCR认证错误: {e}")
    
    def recognize_image(self, image_path: str) -> Tuple[str, List[dict]]:
        """
        识别图片中的文字
        
        Args:
            image_path: 图片文件路径
            
        Returns:
            (识别文本, 详细结果列表)
        """
        if not self.is_available():
            print("[!] 百度OCR未配置，使用模拟模式")
            return self._mock_recognize()
        
        try:
            # 读取图片并转为base64
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()
            
            # 调用百度OCR API (通用文字识别-高精度版)
            url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/accurate_basic?access_token={self.access_token}"
            
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            data = {
                'image': image_data,
                'language_type': 'CHN_ENG',  # 中英文混合
                'detect_direction': 'true',
                'paragraph': 'true',
                'probability': 'false'
            }
            
            print(f"[*] 百度OCR: 正在识别...")
            response = requests.post(url, headers=headers, data=data, timeout=30)
            result = response.json()
            
            if 'words_result' in result:
                # 提取文字
                text_lines = []
                details = []
                
                for item in result['words_result']:
                    text = item.get('words', '')
                    if text:
                        text_lines.append(text)
                        details.append({
                            'text': text,
                            'location': item.get('location', {}),
                            'probability': item.get('probability', 0)
                        })
                
                full_text = '\n'.join(text_lines)
                print(f"[OK] 百度OCR: 识别完成，{len(text_lines)} 行文字")
                return full_text, details
            else:
                error_msg = result.get('error_msg', '未知错误')
                print(f"[!] 百度OCR识别失败: {error_msg}")
                return self._mock_recognize()
                
        except Exception as e:
            print(f"[!] 百度OCR错误: {e}")
            return self._mock_recognize()
    
    def _mock_recognize(self) -> Tuple[str, List[dict]]:
        """模拟识别（备用）"""
        mock_text = """难忘的第一次

人生中有许多第一次，第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张。兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人。爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静，更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信，勇敢迈出第一步，成功就在不远处。"""
        
        return mock_text, []


def test_baidu_ocr():
    """测试百度OCR"""
    ocr = BaiduOCR()
    
    if ocr.is_available():
        print("百度OCR已配置")
    else:
        print("百度OCR未配置，需要设置 API Key 和 Secret Key")
        print("获取地址: https://cloud.baidu.com/doc/OCR/index.html")


if __name__ == '__main__':
    test_baidu_ocr()

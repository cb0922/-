"""
OCR识别模块 - 支持多种OCR引擎
优先使用Tesseract（Windows推荐），备选EasyOCR，都不用时使用模拟模式
"""
import os
import re
import sys
from pathlib import Path
from typing import List, Tuple, Optional

# 尝试导入OCR库
try:
    import pytesseract
    from PIL import Image
    PIL_AVAILABLE = True
    
    # Windows下配置Tesseract路径
    if sys.platform == 'win32':
        # 常见安装路径
        tesseract_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        ]
        for path in tesseract_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                break
    
    # 测试Tesseract是否可用
    try:
        pytesseract.get_tesseract_version()
        TESSERACT_AVAILABLE = True
    except Exception as e:
        print(f"Tesseract不可用: {e}")
        TESSERACT_AVAILABLE = False
        
except ImportError:
    PIL_AVAILABLE = False
    TESSERACT_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False


class EssayOCR:
    """作文OCR识别器"""
    
    def __init__(self, use_gpu: bool = False):
        self.reader = None
        self.use_gpu = use_gpu
        self.engine = None
        self._init_ocr()
    
    def _init_ocr(self):
        """初始化OCR引擎"""
        # 优先使用Tesseract（Windows推荐）
        if TESSERACT_AVAILABLE:
            self.engine = 'tesseract'
            print("[OK] Tesseract OCR已就绪")
            return
        
        # 备选EasyOCR
        if EASYOCR_AVAILABLE:
            try:
                print("正在加载EasyOCR模型（首次使用会自动下载，请耐心等待）...")
                self.reader = easyocr.Reader(
                    ['ch_sim', 'en'],  # 中文简体 + 英文
                    gpu=self.use_gpu,
                    verbose=False
                )
                self.engine = 'easyocr'
                print("[OK] EasyOCR模型加载完成")
                return
            except Exception as e:
                print(f"EasyOCR初始化失败: {e}")
                self.reader = None
        
        print("[!] 未找到可用的OCR引擎，将使用模拟模式")
        print("    安装Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
        print("    或安装EasyOCR: pip install easyocr")
        self.engine = None
    
    def is_available(self) -> bool:
        """检查OCR是否可用"""
        return self.engine is not None
    
    def recognize_image(self, image_path: str) -> Tuple[str, List[dict]]:
        """
        识别图片中的文字
        
        Args:
            image_path: 图片文件路径
            
        Returns:
            (识别文本, 详细结果列表)
        """
        if not self.is_available():
            return self._mock_recognize(image_path)
        
        try:
            if self.engine == 'tesseract':
                return self._recognize_with_tesseract(image_path)
            elif self.engine == 'easyocr':
                return self._recognize_with_easyocr(image_path)
            else:
                return self._mock_recognize(image_path)
                
        except Exception as e:
            print(f"识别失败: {e}")
            return self._mock_recognize(image_path)
    
    def _recognize_with_tesseract(self, image_path: str) -> Tuple[str, List[dict]]:
        """使用Tesseract识别"""
        if not PIL_AVAILABLE:
            return "", []
        
        image = Image.open(image_path)
        
        # 使用中文+英文识别
        text = pytesseract.image_to_string(image, lang='chi_sim+eng')
        
        # 获取详细数据
        try:
            data = pytesseract.image_to_data(image, lang='chi_sim+eng', output_type=pytesseract.Output.DICT)
            
            details = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0 and data['text'][i].strip():
                    details.append({
                        'text': data['text'][i],
                        'bbox': [
                            [data['left'][i], data['top'][i]],
                            [data['left'][i] + data['width'][i], data['top'][i]],
                            [data['left'][i] + data['width'][i], data['top'][i] + data['height'][i]],
                            [data['left'][i], data['top'][i] + data['height'][i]]
                        ],
                        'confidence': data['conf'][i] / 100.0
                    })
        except:
            details = []
        
        text = self._clean_text(text)
        return text, details
    
    def _recognize_with_easyocr(self, image_path: str) -> Tuple[str, List[dict]]:
        """使用EasyOCR识别"""
        result = self.reader.readtext(image_path)
        
        text_lines = []
        details = []
        
        for detection in result:
            bbox = detection[0]  # 文本框坐标
            text = detection[1]  # 识别文本
            confidence = detection[2]  # 置信度
            
            text_lines.append(text)
            details.append({
                'text': text,
                'bbox': bbox,
                'confidence': confidence
            })
        
        full_text = '\n'.join(text_lines)
        full_text = self._clean_text(full_text)
        
        return full_text, details
    
    def recognize_pdf(self, pdf_path: str) -> Tuple[str, List[dict]]:
        """
        识别PDF中的文字
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            (识别文本, 详细结果列表)
        """
        if not self.is_available():
            print("OCR引擎不可用，无法识别PDF")
            return "", []
        
        try:
            from pdf2image import convert_from_path
            
            print(f"正在转换PDF: {pdf_path}")
            images = convert_from_path(pdf_path, dpi=300)
            
            all_text = []
            all_details = []
            
            for i, image in enumerate(images):
                print(f"正在识别第 {i+1}/{len(images)} 页...")
                
                # 临时保存图片
                temp_path = f"temp_page_{i}.png"
                image.save(temp_path, 'PNG')
                
                # 识别
                text, details = self.recognize_image(temp_path)
                
                if text:
                    all_text.append(f"--- 第{i+1}页 ---\n{text}")
                    all_details.extend(details)
                
                # 清理临时文件
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            
            full_text = '\n\n'.join(all_text)
            return full_text, all_details
            
        except ImportError:
            print("错误: 需要安装pdf2image和poppler才能识别PDF")
            print("Windows用户请下载poppler并添加到PATH")
            return "", []
        except Exception as e:
            print(f"PDF识别失败: {e}")
            return "", []
    
    def _clean_text(self, text: str) -> str:
        """清理识别后的文本"""
        # 移除多余的空格
        text = re.sub(r' +', ' ', text)
        # 移除行首行尾空格
        text = '\n'.join(line.strip() for line in text.split('\n'))
        # 移除空行
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    
    def _mock_recognize(self, file_path: str) -> Tuple[str, List[dict]]:
        """模拟识别（用于测试）"""
        print("[模拟模式] 返回示例文本")
        mock_text = """难忘的第一次

人生中有许多第一次，第一次做饭、第一次骑自行车、第一次独自在家……但最让我难忘的，是第一次参加演讲比赛。

那是五年级的时候，班主任选我代表班级参加学校的演讲比赛。接到任务的那一刻，我既兴奋又紧张。兴奋的是老师信任我，紧张的是我从来没有在那么多人面前演讲过。

为了准备这次比赛，我付出了很多努力。每天放学回家，我都会对着镜子练习，注意自己的表情和手势。妈妈也帮我修改演讲稿，让内容更加生动感人。爸爸则充当我的观众，给我提出改进意见。

比赛那天终于到来了。站在后台，听着前面选手的精彩演讲，我的心怦怦直跳，手心都出汗了。轮到我上台时，我的腿都有些发软。但是，当我看到台下老师和同学们鼓励的目光时，我深吸一口气，开始了我的演讲。

刚开始，我的声音有些颤抖，但渐渐地，我沉浸在了自己的故事里。我讲到了准备过程中的辛苦，讲到了父母的支持，也讲到了自己对勇气的理解。当我结束演讲，鞠躬致谢时，台下响起了热烈的掌声。

虽然最后我只获得了三等奖，但这次的收获远不止一个奖项。我学会了如何面对恐惧，如何在压力下保持冷静，更重要的是，我明白了只要努力，就没有做不到的事情。

这次演讲比赛，成为了我成长道路上一个重要的里程碑。它让我相信，勇敢迈出第一步，成功就在不远处。"""
        
        return mock_text, []


def test_ocr():
    """测试OCR功能"""
    ocr = EssayOCR()
    
    print(f"\nOCR引擎状态: {'可用' if ocr.is_available() else '不可用（模拟模式）'}")
    print(f"使用引擎: {ocr.engine or 'None'}")
    
    # 测试图片识别
    test_image = "test_essay.jpg"
    if os.path.exists(test_image):
        text, details = ocr.recognize_image(test_image)
        print(f"\n识别结果:\n{text[:500]}...")
        print(f"共识别 {len(details)} 个文本区域")
    else:
        print(f"\n测试文件不存在: {test_image}")
        print("使用模拟模式...")
        text, _ = ocr.recognize_image("mock")
        print(f"\n示例文本:\n{text[:500]}")


if __name__ == "__main__":
    test_ocr()

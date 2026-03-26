#!/usr/bin/env python3
"""
图像预处理模块 - 提升OCR识别准确率
"""
import cv2
import numpy as np
from PIL import Image
import tempfile
import os


class ImagePreprocessor:
    """图像预处理器"""
    
    @staticmethod
    def preprocess(image_path, output_path=None):
        """
        完整的图像预处理流程
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径（可选）
            
        Returns:
            预处理后的图像路径
        """
        # 读取图像
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"无法读取图像: {image_path}")
        
        # 1. 自动旋转校正
        img = ImagePreprocessor.auto_rotate(img)
        
        # 2. 透视校正（纠偏）
        img = ImagePreprocessor.deskew(img)
        
        # 3. 图像增强
        img = ImagePreprocessor.enhance(img)
        
        # 4. 去噪
        img = ImagePreprocessor.denoise(img)
        
        # 5. 二值化
        img = ImagePreprocessor.binarize(img)
        
        # 保存结果
        if output_path is None:
            fd, output_path = tempfile.mkstemp(suffix='.png')
            os.close(fd)
        
        cv2.imwrite(output_path, img)
        return output_path
    
    @staticmethod
    def auto_rotate(img):
        """自动旋转校正"""
        # 检测文字方向
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 使用霍夫变换检测直线
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLines(edges, 1, np.pi/180, 200)
        
        if lines is not None:
            # 计算平均角度
            angles = []
            for line in lines:
                rho, theta = line[0]
                angle = np.degrees(theta)
                if angle < 45:
                    angles.append(angle)
                elif angle > 135:
                    angles.append(angle - 180)
            
            if angles:
                median_angle = np.median(angles)
                if abs(median_angle) > 1:  # 角度大于1度才旋转
                    # 旋转图像
                    h, w = img.shape[:2]
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    img = cv2.warpAffine(img, M, (w, h), 
                                        borderMode=cv2.BORDER_CONSTANT,
                                        borderValue=(255, 255, 255))
        
        return img
    
    @staticmethod
    def deskew(img):
        """透视校正 - 纠偏"""
        # 转换为灰度
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 二值化
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # 查找轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) > 0:
            # 找到最大的轮廓（应该是纸张）
            largest_contour = max(contours, key=cv2.contourArea)
            
            # 如果轮廓足够大
            if cv2.contourArea(largest_contour) > img.shape[0] * img.shape[1] * 0.1:
                # 获取最小外接矩形
                rect = cv2.minAreaRect(largest_contour)
                box = cv2.boxPoints(rect)
                box = np.int0(box)
                
                # 计算透视变换
                width = int(rect[1][0])
                height = int(rect[1][1])
                
                if width > 0 and height > 0:
                    # 确保宽度大于高度
                    if width < height:
                        width, height = height, width
                    
                    dst_pts = np.array([
                        [0, 0],
                        [width - 1, 0],
                        [width - 1, height - 1],
                        [0, height - 1]
                    ], dtype=np.float32)
                    
                    # 排序角点
                    box = box.astype(np.float32)
                    box_sorted = ImagePreprocessor.order_points(box)
                    
                    # 透视变换
                    M = cv2.getPerspectiveTransform(box_sorted, dst_pts)
                    img = cv2.warpPerspective(img, M, (width, height),
                                             borderMode=cv2.BORDER_CONSTANT,
                                             borderValue=(255, 255, 255))
        
        return img
    
    @staticmethod
    def order_points(pts):
        """按顺序排列四个角点"""
        rect = np.zeros((4, 2), dtype=np.float32)
        
        # 计算每个点的坐标和
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]  # 左上
        rect[2] = pts[np.argmax(s)]  # 右下
        
        # 计算差值
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]  # 右上
        rect[3] = pts[np.argmax(diff)]  # 左下
        
        return rect
    
    @staticmethod
    def enhance(img):
        """图像增强"""
        # 转换为LAB颜色空间
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # CLAHE（对比度受限的自适应直方图均衡化）
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # 合并通道
        lab = cv2.merge([l, a, b])
        img = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        return img
    
    @staticmethod
    def denoise(img):
        """去噪"""
        # 非局部均值去噪（保留边缘）
        return cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)
    
    @staticmethod
    def binarize(img):
        """自适应二值化"""
        # 转换为灰度
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img
        
        # 自适应阈值
        binary = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11, 2
        )
        
        return binary
    
    @staticmethod
    def remove_lines(img):
        """去除横线（作文纸格子）"""
        # 转换为灰度
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img
        
        # 创建水平结构元素
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
        
        # 检测水平线
        detected_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        
        # 去除检测到的线
        no_lines = cv2.subtract(gray, detected_lines)
        
        return no_lines
    
    @staticmethod
    def get_image_info(image_path):
        """获取图像信息"""
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        height, width = img.shape[:2]
        file_size = os.path.getsize(image_path)
        
        return {
            'width': width,
            'height': height,
            'size_mb': round(file_size / (1024 * 1024), 2),
            'aspect_ratio': round(width / height, 2)
        }


if __name__ == '__main__':
    # 测试
    import sys
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
        output_path = ImagePreprocessor.preprocess(input_path)
        print(f"预处理完成: {output_path}")
        
        # 显示对比信息
        info_before = ImagePreprocessor.get_image_info(input_path)
        info_after = ImagePreprocessor.get_image_info(output_path)
        
        print(f"原图: {info_before}")
        print(f"处理后: {info_after}")

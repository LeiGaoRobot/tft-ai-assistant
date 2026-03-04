from PIL import Image, ImageChops, ImageStat
from typing import Optional

class FrameDiffDetector:
    """帧差检测器：用于判断当前图像是否与上一帧高度相似，避免无谓的解析。"""
    
    def __init__(self, threshold: float = 2.0):
        self.threshold = threshold
        self.last_image: Optional[Image.Image] = None

    def is_similar(self, current_image: Image.Image) -> bool:
        if self.last_image is None:
            self.last_image = current_image
            return False

        # 为了更快的对比，可以仅比较像素平均差值
        diff = ImageChops.difference(current_image, self.last_image)
        stat = ImageStat.Stat(diff)
        avg_diff = sum(stat.mean) / len(stat.mean)
        
        if avg_diff < self.threshold:
            return True
            
        self.last_image = current_image
        return False

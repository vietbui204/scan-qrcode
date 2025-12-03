"""
Module xử lý file I/O: lưu ảnh và text kết quả
"""

import os
import cv2
from datetime import datetime
from typing import Tuple


class FileHandler:
    """Xử lý lưu file kết quả"""
    
    def __init__(self, output_dir: str = "output"):
        """
        Khởi tạo FileHandler
        
        Args:
            output_dir: Thư mục lưu kết quả
        """
        self.output_dir = output_dir
        self.create_output_folder()
    
    def create_output_folder(self):
        """Tạo thư mục output nếu chưa tồn tại"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_filename(self, extension: str) -> str:
        """
        Tạo tên file với timestamp
        
        Args:
            extension: Phần mở rộng file (vd: 'png', 'txt')
            
        Returns:
            Đường dẫn file đầy đủ
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"qr_{timestamp}.{extension}"
        return os.path.join(self.output_dir, filename)
    
    def save_image(self, image, filename: str = None) -> Tuple[str, bool]:
        """
        Lưu ảnh
        
        Args:
            image: Ảnh cần lưu (numpy array)
            filename: Tên file (optional, sẽ tự động tạo nếu None)
            
        Returns:
            Tuple (đường dẫn file, success)
        """
        try:
            if filename is None:
                filename = self.generate_filename("png")
            
            # Đảm bảo đường dẫn đầy đủ
            if not os.path.isabs(filename):
                filename = os.path.join(self.output_dir, filename)
            
            cv2.imwrite(filename, image)
            return filename, True
        except Exception as e:
            return f"Lỗi khi lưu ảnh: {str(e)}", False
    
    def save_text(self, text: str, filename: str = None) -> Tuple[str, bool]:
        """
        Lưu nội dung text
        
        Args:
            text: Nội dung cần lưu
            filename: Tên file (optional, sẽ tự động tạo nếu None)
            
        Returns:
            Tuple (đường dẫn file, success)
        """
        try:
            if filename is None:
                filename = self.generate_filename("txt")
            
            # Đảm bảo đường dẫn đầy đủ
            if not os.path.isabs(filename):
                filename = os.path.join(self.output_dir, filename)
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(text)
            
            return filename, True
        except Exception as e:
            return f"Lỗi khi lưu text: {str(e)}", False
    
    def save_results(self, qr_image, decoded_text: str) -> Tuple[str, str, bool]:
        """
        Lưu cả ảnh và text với cùng timestamp
        
        Args:
            qr_image: Ảnh QR đã cắt
            decoded_text: Nội dung đã giải mã
            
        Returns:
            Tuple (đường dẫn ảnh, đường dẫn text, success)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Lưu ảnh
        image_filename = f"qr_{timestamp}.png"
        image_path, img_success = self.save_image(qr_image, image_filename)
        
        # Lưu text
        text_filename = f"qr_{timestamp}.txt"
        text_path, txt_success = self.save_text(decoded_text, text_filename)
        
        success = img_success and txt_success
        
        return image_path, text_path, success

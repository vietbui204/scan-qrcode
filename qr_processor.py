"""
Module xử lý ảnh và phát hiện QR Code
Bao gồm: tiền xử lý, phát hiện biên Sobel, Hough Transform, và giải mã QR
"""

import cv2
import numpy as np
from typing import Tuple, Optional, Dict


class ImagePreprocessor:
    """Tiền xử lý ảnh để chuẩn bị cho việc phát hiện QR code"""
    
    @staticmethod
    def preprocess(image: np.ndarray) -> np.ndarray:
        """
        Tiền xử lý ảnh: grayscale -> Gaussian blur -> adaptive threshold
        
        Args:
            image: Ảnh đầu vào (BGR hoặc grayscale)
            
        Returns:
            Ảnh đã được tiền xử lý
        """
        # Chuyển sang grayscale nếu cần
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Gaussian blur để giảm noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Adaptive threshold để tăng độ tương phản
        thresh = cv2.adaptiveThreshold(
            blurred, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 
            11, 2
        )
        
        return thresh


class EdgeDetector:
    """Phát hiện biên sử dụng Sobel operator"""
    
    @staticmethod
    def detect_edges(image: np.ndarray) -> np.ndarray:
        """
        Phát hiện biên sử dụng Sobel operator
        
        Args:
            image: Ảnh đầu vào (grayscale)
            
        Returns:
            Ảnh biên (edge map)
        """
        # Sobel X
        sobelx = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
        sobelx = np.absolute(sobelx)
        sobelx = np.uint8(sobelx)
        
        # Sobel Y
        sobely = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
        sobely = np.absolute(sobely)
        sobely = np.uint8(sobely)
        
        # Kết hợp Sobel X và Y
        sobel_combined = cv2.bitwise_or(sobelx, sobely)
        
        # Làm nổi bật các biên mạnh
        _, edges = cv2.threshold(sobel_combined, 50, 255, cv2.THRESH_BINARY)
        
        return edges


class QRDetector:
    """Phát hiện và cắt vùng QR code"""
    
    def __init__(self):
        self.qr_detector = cv2.QRCodeDetector()
    
    def detect_and_crop(
        self, 
        original_image: np.ndarray, 
        preprocessed_image: np.ndarray
    ) -> Tuple[Optional[np.ndarray], Optional[np.ndarray], bool]:
        """
        Phát hiện và cắt vùng QR code
        
        Args:
            original_image: Ảnh gốc màu
            preprocessed_image: Ảnh đã tiền xử lý
            
        Returns:
            Tuple (ảnh QR đã cắt, điểm góc, success)
        """
        h, w = original_image.shape[:2]
        image_area = h * w
        
        # Thử phát hiện QR code bằng OpenCV QRCodeDetector
        retval, points = self.qr_detector.detect(original_image)
        
        if retval and points is not None:
            # Lấy bounding box từ points
            points = points[0]  # points có shape (1, 4, 2)
            x_coords = points[:, 0]
            y_coords = points[:, 1]
            
            x_min = int(np.min(x_coords))
            x_max = int(np.max(x_coords))
            y_min = int(np.min(y_coords))
            y_max = int(np.max(y_coords))
            
            # Tính diện tích QR code
            qr_width = x_max - x_min
            qr_height = y_max - y_min
            qr_area = qr_width * qr_height
            
            # Nếu QR code chiếm >80% ảnh, trả về toàn bộ ảnh gốc
            # (trường hợp ảnh QR code nguyên gốc)
            if qr_area > 0.8 * image_area:
                return original_image, points, True
            
            # Thêm padding
            padding = 10
            x_min = max(0, x_min - padding)
            x_max = min(w, x_max + padding)
            y_min = max(0, y_min - padding)
            y_max = min(h, y_max + padding)
            
            # Cắt vùng QR
            qr_cropped = original_image[y_min:y_max, x_min:x_max]
            
            return qr_cropped, points, True
        
        # Nếu không phát hiện được, thử phương pháp dự phòng với contours
        return self._detect_by_contours(original_image, preprocessed_image)
    
    def _detect_by_contours(
        self, 
        original_image: np.ndarray, 
        preprocessed_image: np.ndarray
    ) -> Tuple[Optional[np.ndarray], Optional[np.ndarray], bool]:
        """
        Phương pháp dự phòng: phát hiện QR bằng contours
        
        Args:
            original_image: Ảnh gốc
            preprocessed_image: Ảnh đã tiền xử lý
            
        Returns:
            Tuple (ảnh QR đã cắt, None, success)
        """
        # Tìm contours
        contours, _ = cv2.findContours(
            preprocessed_image, 
            cv2.RETR_TREE, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        if not contours:
            return None, None, False
        
        # Tìm contour lớn nhất có dạng hình vuông
        for contour in sorted(contours, key=cv2.contourArea, reverse=True)[:10]:
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            
            # QR code thường có 4 góc
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                aspect_ratio = w / float(h)
                
                # Kiểm tra tỷ lệ gần vuông
                if 0.8 <= aspect_ratio <= 1.2 and w > 50 and h > 50:
                    # Thêm padding
                    padding = 10
                    img_h, img_w = original_image.shape[:2]
                    x = max(0, x - padding)
                    y = max(0, y - padding)
                    w = min(img_w - x, w + 2 * padding)
                    h = min(img_h - y, h + 2 * padding)
                    
                    qr_cropped = original_image[y:y+h, x:x+w]
                    return qr_cropped, None, True
        
        return None, None, False


class QRDecoder:
    """Giải mã nội dung QR code"""
    
    def __init__(self):
        self.qr_detector = cv2.QRCodeDetector()
    
    def decode(self, qr_image: np.ndarray) -> Tuple[str, bool]:
        """
        Giải mã QR code
        
        Args:
            qr_image: Ảnh chứa QR code
            
        Returns:
            Tuple (nội dung, success)
        """
        try:
            # Thử giải mã trực tiếp
            data, points, _ = self.qr_detector.detectAndDecode(qr_image)
            
            if data:
                return data, True
            
            # Thử với ảnh grayscale
            if len(qr_image.shape) == 3:
                gray = cv2.cvtColor(qr_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = qr_image
            
            data, points, _ = self.qr_detector.detectAndDecode(gray)
            if data:
                return data, True
            
            # Thử với threshold cố định
            _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
            data, points, _ = self.qr_detector.detectAndDecode(thresh)
            if data:
                return data, True
            
            # Thử với Otsu threshold
            _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            data, points, _ = self.qr_detector.detectAndDecode(otsu)
            if data:
                return data, True
            
            # Thử với adaptive threshold
            adaptive = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            data, points, _ = self.qr_detector.detectAndDecode(adaptive)
            if data:
                return data, True
            
            # Thử với inverse threshold (đảo màu)
            _, inv_thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
            data, points, _ = self.qr_detector.detectAndDecode(inv_thresh)
            if data:
                return data, True
            
            return "Không thể giải mã QR code", False
            
        except Exception as e:
            return f"Lỗi khi giải mã: {str(e)}", False


class QRProcessor:
    """Pipeline xử lý QR code hoàn chỉnh"""
    
    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.edge_detector = EdgeDetector()
        self.qr_detector = QRDetector()
        self.qr_decoder = QRDecoder()
    
    def process(self, image: np.ndarray) -> Dict:
        """
        Xử lý ảnh qua toàn bộ pipeline
        
        Args:
            image: Ảnh đầu vào (BGR)
            
        Returns:
            Dictionary chứa kết quả từng bước:
            {
                'original': ảnh gốc,
                'preprocessed': ảnh tiền xử lý,
                'edges': ảnh biên,
                'qr_cropped': vùng QR đã cắt,
                'decoded_text': nội dung đã giải mã,
                'success': True/False
            }
        """
        result = {
            'original': image.copy(),
            'preprocessed': None,
            'edges': None,
            'qr_cropped': None,
            'decoded_text': '',
            'success': False
        }
        
        # Bước 1: Tiền xử lý
        preprocessed = self.preprocessor.preprocess(image)
        result['preprocessed'] = preprocessed
        
        # Bước 2: Phát hiện biên
        edges = self.edge_detector.detect_edges(preprocessed)
        result['edges'] = edges
        
        # Bước 3: Phát hiện và cắt QR
        qr_cropped, points, detected = self.qr_detector.detect_and_crop(
            image, preprocessed
        )
        
        if not detected or qr_cropped is None:
            result['decoded_text'] = "Không tìm thấy QR code trong ảnh"
            return result
        
        result['qr_cropped'] = qr_cropped
        
        # Bước 4: Giải mã
        decoded_text, decode_success = self.qr_decoder.decode(qr_cropped)
        result['decoded_text'] = decoded_text
        result['success'] = decode_success
        
        return result

"""
Dialog chụp ảnh từ camera
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QMessageBox
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import cv2
import numpy as np


class CameraDialog(QDialog):
    """Dialog để chụp ảnh từ webcam"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Chụp Ảnh Từ Camera")
        self.setModal(True)
        self.resize(800, 600)
        
        self.camera = None
        self.captured_image = None
        self.timer = QTimer()
        
        self.init_ui()
        self.init_camera()
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        layout = QVBoxLayout()
        
        # Label hiển thị camera feed
        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                border: 2px solid #3d3d3d;
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.camera_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.capture_btn = QPushButton("📸 Chụp Ảnh")
        self.capture_btn.setMinimumHeight(40)
        self.capture_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #4CAF50, stop:1 #45a049);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #45a049, stop:1 #3d8b40);
            }
            QPushButton:pressed {
                background: #3d8b40;
            }
        """)
        self.capture_btn.clicked.connect(self.capture_image)
        
        self.cancel_btn = QPushButton("❌ Hủy")
        self.cancel_btn.setMinimumHeight(40)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f44336, stop:1 #da190b);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #da190b, stop:1 #c41408);
            }
            QPushButton:pressed {
                background: #c41408;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.capture_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        # Apply dark theme
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
            }
        """)
    
    def init_camera(self):
        """Khởi tạo camera"""
        try:
            self.camera = cv2.VideoCapture(0)
            
            if not self.camera.isOpened():
                QMessageBox.critical(
                    self, 
                    "Lỗi Camera", 
                    "Không thể mở camera. Vui lòng kiểm tra kết nối."
                )
                return
            
            # Set camera resolution
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            # Start timer to update frames
            self.timer.timeout.connect(self.update_frame)
            self.timer.start(30)  # 30ms = ~33 FPS
            
        except Exception as e:
            QMessageBox.critical(
                self, 
                "Lỗi", 
                f"Không thể khởi tạo camera: {str(e)}"
            )
    
    def update_frame(self):
        """Cập nhật frame từ camera"""
        if self.camera is None or not self.camera.isOpened():
            return
        
        ret, frame = self.camera.read()
        
        if ret:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to QImage
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(
                rgb_frame.data, w, h, 
                bytes_per_line, QImage.Format_RGB888
            )
            
            # Scale to label size while maintaining aspect ratio
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.camera_label.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            
            self.camera_label.setPixmap(scaled_pixmap)
    
    def capture_image(self):
        """Chụp ảnh từ camera"""
        if self.camera is None or not self.camera.isOpened():
            QMessageBox.warning(
                self, 
                "Cảnh báo", 
                "Camera chưa sẵn sàng"
            )
            return
        
        ret, frame = self.camera.read()
        
        if ret:
            self.captured_image = frame
            self.accept()
        else:
            QMessageBox.warning(
                self, 
                "Cảnh báo", 
                "Không thể chụp ảnh"
            )
    
    def get_captured_image(self) -> np.ndarray:
        """Lấy ảnh đã chụp"""
        return self.captured_image
    
    def closeEvent(self, event):
        """Xử lý khi đóng dialog"""
        self.cleanup()
        event.accept()
    
    def cleanup(self):
        """Dọn dẹp tài nguyên"""
        self.timer.stop()
        if self.camera is not None:
            self.camera.release()

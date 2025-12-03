"""
Cửa sổ chính của ứng dụng QR Code Detector
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QTextEdit, QFileDialog, QMessageBox,
    QGroupBox, QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap, QFont
import cv2
import numpy as np

from qr_processor import QRProcessor
from file_handler import FileHandler
from camera_dialog import CameraDialog


class MainWindow(QMainWindow):
    """Cửa sổ chính của ứng dụng"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔍 QR Code Detector - Phát Hiện và Giải Mã QR Code")
        self.setGeometry(100, 100, 1400, 900)
        
        # Initialize processors
        self.qr_processor = QRProcessor()
        self.file_handler = FileHandler()
        
        # Current processing results
        self.current_results = None
        self.current_image = None
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("🔍 QR CODE DETECTOR")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                padding: 20px;
                border-radius: 12px;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # Control buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.open_btn = self.create_button(
            "📁 Mở Ảnh", 
            "#2196F3", "#1976D2", 
            self.open_image
        )
        self.camera_btn = self.create_button(
            "📷 Camera", 
            "#9C27B0", "#7B1FA2", 
            self.open_camera
        )
        self.process_btn = self.create_button(
            "⚙️ Xử Lý", 
            "#FF9800", "#F57C00", 
            self.process_image
        )
        self.save_btn = self.create_button(
            "💾 Lưu Kết Quả", 
            "#4CAF50", "#388E3C", 
            self.save_results
        )
        
        self.process_btn.setEnabled(False)
        self.save_btn.setEnabled(False)
        
        button_layout.addWidget(self.open_btn)
        button_layout.addWidget(self.camera_btn)
        button_layout.addWidget(self.process_btn)
        button_layout.addWidget(self.save_btn)
        
        main_layout.addLayout(button_layout)
        
        # Image display area (2x2 grid)
        images_layout = QGridLayout()
        images_layout.setSpacing(15)
        
        # Preprocessed image
        self.preprocessed_group = self.create_image_group("🔧 Ảnh Tiền Xử Lý")
        self.preprocessed_label = self.preprocessed_group.findChild(QLabel, "image_label")
        images_layout.addWidget(self.preprocessed_group, 0, 0)
        
        # Edge detection
        self.edges_group = self.create_image_group("🔲 Phát Hiện Biên (Sobel)")
        self.edges_label = self.edges_group.findChild(QLabel, "image_label")
        images_layout.addWidget(self.edges_group, 0, 1)
        
        # Cropped QR
        self.qr_group = self.create_image_group("✂️ Vùng QR Đã Cắt")
        self.qr_label = self.qr_group.findChild(QLabel, "image_label")
        images_layout.addWidget(self.qr_group, 1, 0)
        
        # Decoded text
        self.text_group = self.create_text_group("📝 Nội Dung QR Code")
        self.text_display = self.text_group.findChild(QTextEdit, "text_display")
        images_layout.addWidget(self.text_group, 1, 1)
        
        main_layout.addLayout(images_layout, stretch=1)
        
        # Status bar
        self.status_label = QLabel("📌 Sẵn sàng. Vui lòng mở ảnh hoặc chụp từ camera.")
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #37474F;
                color: #B0BEC5;
                padding: 12px;
                border-radius: 8px;
                font-size: 13px;
            }
        """)
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
    
    def create_button(self, text, color1, color2, callback):
        """Tạo button với style gradient"""
        btn = QPushButton(text)
        btn.setMinimumHeight(50)
        btn.setFont(QFont("Arial", 12, QFont.Bold))
        btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color1}, stop:1 {color2});
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color2}, stop:1 {color1});
            }}
            QPushButton:pressed {{
                background: {color2};
            }}
            QPushButton:disabled {{
                background: #424242;
                color: #757575;
            }}
        """)
        btn.clicked.connect(callback)
        return btn
    
    def create_image_group(self, title):
        """Tạo group box cho hiển thị ảnh"""
        group = QGroupBox(title)
        group.setFont(QFont("Arial", 11, QFont.Bold))
        group.setStyleSheet("""
            QGroupBox {
                background-color: #2d2d2d;
                border: 2px solid #444444;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 15px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 5px 10px;
                background-color: #3d3d3d;
                border-radius: 5px;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Scroll area for image
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
        """)
        
        image_label = QLabel()
        image_label.setObjectName("image_label")
        image_label.setAlignment(Qt.AlignCenter)
        image_label.setMinimumSize(300, 250)
        image_label.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                color: #757575;
                padding: 20px;
            }
        """)
        image_label.setText("Chưa có dữ liệu")
        
        scroll.setWidget(image_label)
        layout.addWidget(scroll)
        
        group.setLayout(layout)
        return group
    
    def create_text_group(self, title):
        """Tạo group box cho hiển thị text"""
        group = QGroupBox(title)
        group.setFont(QFont("Arial", 11, QFont.Bold))
        group.setStyleSheet("""
            QGroupBox {
                background-color: #2d2d2d;
                border: 2px solid #444444;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 15px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 5px 10px;
                background-color: #3d3d3d;
                border-radius: 5px;
            }
        """)
        
        layout = QVBoxLayout()
        
        text_display = QTextEdit()
        text_display.setObjectName("text_display")
        text_display.setReadOnly(True)
        text_display.setFont(QFont("Consolas", 11))
        text_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: none;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        text_display.setText("Chưa có dữ liệu")
        
        layout.addWidget(text_display)
        group.setLayout(layout)
        return group
    
    def apply_styles(self):
        """Áp dụng stylesheet tổng thể"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a1a;
            }
            QWidget {
                color: #ffffff;
            }
        """)
    
    def display_image(self, label, image, max_width=400, max_height=350):
        """Hiển thị ảnh lên label"""
        if image is None:
            label.setText("Không có dữ liệu")
            return
        
        # Convert to RGB if needed
        if len(image.shape) == 2:  # Grayscale
            rgb_image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 3:  # BGR
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            rgb_image = image
        
        # Convert to QImage
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # Scale to fit
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(
            max_width, max_height,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        
        label.setPixmap(scaled_pixmap)
    
    def open_image(self):
        """Mở ảnh từ file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn Ảnh",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            image = cv2.imread(file_path)
            if image is not None:
                self.current_image = image
                self.process_btn.setEnabled(True)
                self.update_status(f"✅ Đã tải ảnh: {file_path}")
                
                # Clear previous results
                self.clear_displays()
            else:
                QMessageBox.warning(self, "Lỗi", "Không thể đọc ảnh")
    
    def open_camera(self):
        """Mở camera để chụp ảnh"""
        dialog = CameraDialog(self)
        
        if dialog.exec_():
            image = dialog.get_captured_image()
            if image is not None:
                self.current_image = image
                self.process_btn.setEnabled(True)
                self.update_status("✅ Đã chụp ảnh từ camera")
                
                # Clear previous results
                self.clear_displays()
    
    def process_image(self):
        """Xử lý ảnh qua pipeline"""
        if self.current_image is None:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng mở ảnh trước")
            return
        
        self.update_status("⚙️ Đang xử lý ảnh...")
        
        # Process
        results = self.qr_processor.process(self.current_image)
        self.current_results = results
        
        # Display results
        self.display_image(self.preprocessed_label, results['preprocessed'])
        self.display_image(self.edges_label, results['edges'])
        
        if results['qr_cropped'] is not None:
            self.display_image(self.qr_label, results['qr_cropped'])
        else:
            self.qr_label.setText("Không tìm thấy QR code")
        
        self.text_display.setText(results['decoded_text'])
        
        # Update status
        if results['success']:
            self.update_status("✅ Xử lý thành công! QR code đã được giải mã.")
            self.save_btn.setEnabled(True)
        else:
            self.update_status("⚠️ " + results['decoded_text'])
            self.save_btn.setEnabled(False)
    
    def save_results(self):
        """Lưu kết quả"""
        if self.current_results is None or not self.current_results['success']:
            QMessageBox.warning(self, "Cảnh báo", "Không có kết quả để lưu")
            return
        
        qr_image = self.current_results['qr_cropped']
        decoded_text = self.current_results['decoded_text']
        
        img_path, txt_path, success = self.file_handler.save_results(
            qr_image, decoded_text
        )
        
        if success:
            QMessageBox.information(
                self,
                "Thành công",
                f"Đã lưu kết quả:\n\n📷 Ảnh: {img_path}\n📝 Text: {txt_path}"
            )
            self.update_status(f"💾 Đã lưu kết quả vào thư mục output/")
        else:
            QMessageBox.warning(self, "Lỗi", "Không thể lưu kết quả")
    
    def clear_displays(self):
        """Xóa các hiển thị cũ"""
        self.preprocessed_label.setText("Chưa xử lý")
        self.edges_label.setText("Chưa xử lý")
        self.qr_label.setText("Chưa xử lý")
        self.text_display.setText("Chưa có dữ liệu")
        self.save_btn.setEnabled(False)
    
    def update_status(self, message):
        """Cập nhật status bar"""
        self.status_label.setText(message)

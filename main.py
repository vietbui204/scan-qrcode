"""
Entry point của ứng dụng QR Code Detector
"""

import sys
from PyQt5.QtWidgets import QApplication
from main_window import MainWindow


def main():
    """Khởi chạy ứng dụng"""
    app = QApplication(sys.argv)
    
    # Set application info
    app.setApplicationName("QR Code Detector")
    app.setOrganizationName("QR Detector")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

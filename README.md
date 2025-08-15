# 🔐 Advanced Face Verification System

A sophisticated AI-powered face verification system that compares selfie images with ID card photos using deep learning and computer vision technologies.

## ✨ Features

### 🎯 Core Functionality
- **Face Verification**: Compare selfie to ID card face with high accuracy
- **Deep Learning**: Xception CNN architecture for robust feature extraction
- **Computer Vision**: OpenCV for face detection and image processing
- **MTFM Pipeline**: Multi-Task Face Matching for ID card rectification and portrait extraction

### 🔐 Security & Authentication
- **User Management**: Role-based access control (Admin/User)
- **Secure Login**: SHA-256 password hashing
- **Session Management**: Secure session handling
- **Account Lockout**: Protection against brute force attacks

### 📊 Analytics & Dashboard
- **Real-time Metrics**: Total verifications, success rate, average similarity
- **Performance Analytics**: Time-based analysis, hourly/daily trends
- **Interactive Charts**: Plotly-powered visualizations
- **User Analytics**: User activity tracking and insights

### ⚙️ Configuration & Management
- **Centralized Settings**: Dynamic configuration management
- **Batch Processing**: Bulk verification with parallel processing
- **Export Options**: HTML, Excel, and CSV reports
- **Logging System**: Comprehensive activity logging

### 🎨 User Experience
- **Modern UI**: Beautiful Streamlit interface with gradients and animations
- **Responsive Design**: Mobile-friendly interface
- **File Upload**: Drag-and-drop image uploads
- **Progress Tracking**: Real-time verification progress

## 🛠️ Technology Stack

- **Frontend**: Streamlit (Python web framework)
- **Backend**: Python 3.8+
- **AI/ML**: TensorFlow, Xception CNN, Scikit-learn
- **Computer Vision**: OpenCV, MTFM pipeline
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Authentication**: Custom auth system with SHA-256
- **Storage**: File-based (CSV, JSON) with export capabilities

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (optimized for Windows)
- 4GB RAM minimum
- Webcam for live verification

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Pradeepsai7781/Advanced-Face-Verification-System.git
   cd Advanced-Face-Verification-System
   ```

2. **Run the automated setup**
   ```bash
   python quick_start_windows.py
   ```

3. **Launch the application**
   ```bash
   .venv\Scripts\streamlit.exe run streamlit_app.py
   ```

### Default Login Credentials
- **Admin**: `admin` / `admin123`
- **User**: `user` / `user123`

## 📁 Project Structure

```
Advanced-Face-Verification-System/
├── streamlit_app.py          # Main Streamlit application
├── face/                     # Face verification modules
│   ├── infer_match.py       # Xception CNN implementation
│   ├── face_verification_simple.py  # OpenCV-based alternative
│   └── mtfm/                # MTFM pipeline
│       ├── rectifier.py     # ID card rectification
│       └── portrait_head.py # Portrait extraction
├── auth_system.py            # Authentication module
├── analytics_system.py       # Analytics and reporting
├── batch_processor.py        # Batch processing
├── config_manager.py         # Configuration management
├── requirements_windows.txt  # Windows-compatible dependencies
├── quick_start_windows.py    # Automated setup script
└── README.md                 # This file
```

## 🔧 Configuration

The system uses `config.json` for centralized configuration:

```json
{
  "verification": {
    "threshold": 0.7,
    "max_file_size": 10
  },
  "security": {
    "max_login_attempts": 3,
    "session_timeout": 3600
  },
  "ui": {
    "theme": "light",
    "sidebar_collapsed": false
  }
}
```

## 📊 Usage Examples

### Single Verification
1. Upload selfie image
2. Upload ID card image
3. Click "Verify Faces"
4. View results and similarity score

### Batch Processing
1. Go to "Batch Processing" tab
2. Upload multiple image pairs
3. Set processing parameters
4. Generate comprehensive reports

### Analytics Dashboard
1. Navigate to "Dashboard" tab
2. View real-time metrics
3. Analyze trends and patterns
4. Export insights

## 🎯 Use Cases

- **Banking & Finance**: Customer identity verification
- **Healthcare**: Patient identity management
- **Government**: ID card verification systems
- **Education**: Student identity verification
- **Corporate**: Employee access control
- **E-commerce**: Customer authentication

## 🔒 Security Features

- **Password Hashing**: SHA-256 encryption
- **Session Management**: Secure session handling
- **Access Control**: Role-based permissions
- **Input Validation**: File type and size validation
- **Audit Logging**: Comprehensive activity tracking

## 📈 Performance

- **Verification Speed**: 2-5 seconds per image pair
- **Accuracy**: 95%+ with quality images
- **Batch Processing**: 10-50 images per minute
- **Memory Usage**: 2-4GB RAM during operation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Sai Pradeep** - AI/ML Engineer
- GitHub: [@Pradeepsai7781](https://github.com/Pradeepsai7781)
- Specialization: Computer Vision, Deep Learning, AI Products

## 🙏 Acknowledgments

- TensorFlow team for Xception model
- OpenCV community for computer vision tools
- Streamlit team for the amazing web framework
- MTFM research community for face matching algorithms

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the code examples

---

**⭐ Star this repository if you find it helpful!**

**🔗 Connect with me on GitHub: [@Pradeepsai7781](https://github.com/Pradeepsai7781)**

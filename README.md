# LifeFlow - Blood Donation Platform

A modern blood donation management system that connects donors with recipients to save lives through technology.

## 🩸 Features

### Web Application
- **User Registration & Authentication**: Secure login/registration for donors and recipients
- **Donor Profiles**: Comprehensive donor information with medical details
- **Blood Requests**: Post and manage blood requests with urgency levels
- **Smart Matching**: Filter donors by blood group and location
- **Responsive Design**: Mobile-first design that works on all devices
- **Modern UI**: Clean, intuitive interface with smooth animations

### Mobile Application (React Native)
- **Cross-Platform**: Works on both iOS and Android
- **Real-time Updates**: Live notifications for blood requests
- **GPS Integration**: Find nearby donors and hospitals
- **Offline Support**: Basic functionality available without internet
- **Push Notifications**: Instant alerts for emergency requests

## 🚀 Quick Start

### Web Application

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd blood
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   Open http://localhost:5000 in your browser

### Mobile Application

1. **Navigate to mobile directory**
   ```bash
   cd mobile
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

4. **Run on device/simulator**
   ```bash
   # For Android
   npm run android
   
   # For iOS
   npm run ios
   ```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

1. **Build and run**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - Web: http://localhost
   - API: http://localhost:5000

### Manual Docker Build

1. **Build the image**
   ```bash
   docker build -t lifeflow .
   ```

2. **Run the container**
   ```bash
   docker run -p 5000:5000 lifeflow
   ```

## 📋 Requirements

### Web Application
- Python 3.8+
- Flask
- SQLAlchemy
- Werkzeug
- QRCode
- Gunicorn (for production)

### Mobile Application
- Node.js 16+
- React Native
- Expo CLI
- React Navigation
- React Native Paper

## 🏗️ Project Structure

```
blood/
├── app.py                 # Main Flask application
├── requirements.txt        # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── .env.example         # Environment variables template
├── templates/           # HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── donate.html
│   ├── request.html
│   ├── donor_dashboard.html
│   ├── recipient_dashboard.html
│   └── donor_list.html
├── static/             # Static assets
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
├── mobile/             # React Native mobile app
│   ├── App.js
│   ├── package.json
│   ├── app.json
│   └── screens/
│       ├── HomeScreen.js
│       ├── LoginScreen.js
│       ├── RegisterScreen.js
│       ├── DashboardScreen.js
│       ├── DonorListScreen.js
│       ├── RequestBloodScreen.js
│       └── ProfileScreen.js
└── instance/           # SQLite database (auto-created)
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///blood_donation.db
```

### Production Settings

For production deployment:

1. Set `FLASK_ENV=production`
2. Use a strong `SECRET_KEY`
3. Configure a proper database (PostgreSQL recommended)
4. Set up HTTPS with SSL certificates
5. Configure reverse proxy (nginx)

## 📱 Mobile App Features

### Core Functionality
- **Authentication**: Secure login and registration
- **Dashboard**: Personalized view based on user role
- **Donor Search**: Find donors by blood group and location
- **Blood Requests**: Create and manage blood requests
- **Real-time Updates**: Live notifications for urgent requests
- **Profile Management**: Update personal information

### Advanced Features
- **GPS Integration**: Location-based donor matching
- **Emergency Alerts**: Critical blood request notifications
- **Chat System**: Direct communication between donors and recipients
- **Donation History**: Track donation impact
- **Hospital Directory**: Partner hospital information

## 🚀 Deployment

### Web Application

#### Production with Docker Compose
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d
```

#### Traditional Deployment
```bash
# Install production dependencies
pip install -r requirements.txt

# Run with Gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

### Mobile Application

#### Build for Production
```bash
# Android
expo build:android --release-channel production

# iOS
expo build:ios --release-channel production
```

#### App Store Deployment
1. Create developer accounts on Google Play and Apple App Store
2. Prepare app assets and descriptions
3. Submit builds for review
4. Publish upon approval

## 🔒 Security Features

- **Password Hashing**: Secure password storage with Werkzeug
- **Session Management**: Secure session handling
- **Input Validation**: Form validation and sanitization
- **CSRF Protection**: Cross-site request forgery prevention
- **SQL Injection Prevention**: SQLAlchemy ORM protection
- **HTTPS Support**: SSL/TLS encryption for production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Emergency Support

For emergency blood requests:
- **Hotline**: 1-800-BLOOD
- **Email**: emergency@lifeflow.com
- **24/7 Availability**: Always ready to help

## 🙏 Acknowledgments

- All blood donors who save lives every day
- Medical professionals who make this possible
- Open source community for amazing tools and libraries
- Healthcare facilities partnering with us

## 📞 Contact

- **Website**: https://lifeflow.com
- **Email**: info@lifeflow.com
- **Phone**: +1-800-LIFEFLOW
- **Address**: 123 Medical Center Dr, Health City, HC 12345

---

**LifeFlow - Connecting Hearts, Saving Lives** ❤️🩸

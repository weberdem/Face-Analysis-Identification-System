# 🛡️ Face Analysis & Identification System (FAIS)

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

### 📌 Proje Hakkında
Bu uygulama, MediaPipe ve OpenCV kullanarak geliştirilmiş gerçek zamanlı bir yüz analiz ve tanımlama sistemidir. Modern makine öğrenimi tekniklerini kullanarak kişileri tanımlar, yüz ifadelerini analiz eder ve tüm aktiviteleri zaman damgalı olarak kaydeder.

### 🚀 Kullanım Alanları ve Senaryolar
Bu sistem, esnek yapısı sayesinde birçok farklı sektörde kullanılabilir:
*   **🏢 Personel Takibi:** İşyerlerinde çalışanların giriş-çıkış takibi ve çalışma alanındaki varlıklarının tespiti.
*   **🛒 Market Güvenliği:** Mağazalarda şüpheli hareketlerin veya kara listedeki kişilerin tespiti.
*   **🚗 Sürücü İzleme:** Otomobillerde sürücünün uyuklama, yorgunluk veya dikkatsizlik (başka yöne bakma) durumlarının anlık tespiti ve uyarılması.
*   **🏠 Akıllı Ev Sistemleri:** Tanıdık yüzleri algılayarak kişiselleştirilmiş hoş geldin mesajları veya otomatik kapı açma sistemleri.
*   **📊 Müşteri Analizi:** Perakende mağazalarında müşterilerin genel ruh hali (mutlu, şaşkın vb.) ve mağazada geçirdikleri vaktin analizi.

### 🛠️ Kurulum
1.  Python 3.8+ yüklü olduğundan emin olun.
2.  `kurulum.bat` dosyasını çalıştırarak gerekli kütüphaneleri otomatik olarak yükleyin.
3.  `known_faces` klasörüne, tanınmasını istediğiniz kişilerin fotoğraflarını ekleyin (Örn: `known_faces/Erdem.jpg`).

### 🎮 Çalıştırma
*   Uygulamayı başlatmak için `baslat.bat` dosyasını çalıştırmanız yeterlidir.
*   Başlangıçta size iki seçenek sunulur:
    1.  **Profesyonel GUI (PyQt6):** Log ekranı ve canlı analiz verilerinin olduğu modern arayüz.
    2.  **Sade Pencere (OpenCV):** Düşük kaynak tüketen hızlı pencere.

---

## English

### 📌 About the Project
This application is a real-time face analysis and identification system developed using MediaPipe and OpenCV. It identifies individuals using modern machine learning techniques, analyzes facial expressions, and logs all activities with timestamps.

### 🚀 Use Cases and Scenarios
Thanks to its flexible architecture, this system can be utilized in various sectors:
*   **🏢 Staff Tracking:** Monitoring employee attendance and presence in designated work areas.
*   **🛒 Retail Security:** Detecting suspicious behavior or blacklisted individuals in stores.
*   **🚗 Driver Monitoring System (DMS):** Instant detection of driver drowsiness, fatigue, or distraction (looking away) to provide warnings.
*   **🏠 Smart Home Systems:** Recognizing familiar faces to provide personalized welcome messages or automated entry.
*   **📊 Customer Analytics:** Analyzing general customer mood (happy, surprised, etc.) and dwell time in retail environments.

### 🛠️ Installation
1.  Ensure Python 3.8+ is installed.
2.  Run the `kurulum.bat` file to automatically install the required dependencies.
3.  Add photos of people you want to identify into the `known_faces` folder (e.g., `known_faces/John_Doe.jpg`).

### 🎮 Running the App
*   Simply run the `baslat.bat` file to start the application.
*   You will be presented with two modes:
    1.  **Professional GUI (PyQt6):** A modern interface with live log display and analysis data.
    2.  **Simple Window (OpenCV):** A lightweight window with low resource consumption.

---

### 📂 Project Structure
*   `main.py`: Entry point for the application.
*   `gui.py`: Professional PyQt6 dashboard.
*   `modules/`: Core logic for camera, face tracking, and identification.
*   `known_faces/`: Database for faces to be identified.
*   `activity_log.txt`: Recorded history of detected events.

---
### 📜 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
### 👨‍💻 Developer
**Web Erdem**
GitHub: [Web Erdem](https://github.com/weberdem)

---
*Developed with ❤️ and AI.*

## 👨‍💻 Yazan ve Kodlayan / Written and Coded by
**Web Erdem**
- [Instagram](https://instagram.com/web.erdem)
- [TikTok](https://tiktok.com/@web.erdem)
- [YouTube](https://youtube.com/weberdem)
- [GitHub](https://github.com/weberdem)

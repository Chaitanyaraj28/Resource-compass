# 🧭 Resource Compass 2.0

### Smart Library & Academic Resource Management Platform

**One platform. Smarter learning. Better library experiences.**

Resource Compass 2.0 is a student-focused library and academic resource management platform built with Python and Streamlit. It brings book discovery, intelligent recommendations, study-seat reservations, previous-year question papers, online learning resources, and student support into one unified experience.

The platform also provides an administrative panel for managing library resources, bookings, academic content, announcements, and feedback.

\<p align="center">   \<a href="[https://chaitanyaraj28-resource-compass-app-kd8l3v.streamlit.app](https://chaitanyaraj28-resource-compass-app-kd8l3v.streamlit.app)">     \<strong>🚀 Live Demo\</strong>   \</a>   \&nbsp; • \&nbsp;   \<a href="[https://github.com/Chaitanyaraj28/Resource-compass](https://github.com/Chaitanyaraj28/Resource-compass)">     \<strong>💻 GitHub Repository\</strong>   \</a> \</p>

---

## ✨ Key Features

### 📚 1. Smart Book Catalogue

- Browse and discover academic books.
- Search books using keywords.
- Filter by category, learning level, and availability.
- Save useful resources to your personal library.
- Compare up to three books.
- Rate resources and provide feedback.

### 🤖 2. Intelligent Recommendation Engine

- Topic-based resource recommendations.
- Topic alias normalization and partial matching.
- Learning-level suitability.
- Goal-based recommendations.
- Explainable scoring with recommendation reasons.

**Recommendation scoring formula:**

| Parameter                   | Weight |
| --------------------------- | -----: |
| Topic relevance             |    40% |
| Level suitability           |    25% |
| Learning-goal compatibility |    20% |
| Format preference           |    10% |
| Student feedback            |     5% |

The engine avoids recommending unrelated resources merely to fill the results list.

### 🪑 3. Seat Reservation

- Browse available study seats.
- Filter seats by floor and zone.
- Reserve seats for today or tomorrow.
- Book for one to three hours.
- Prevent overlapping reservations.
- Cancel bookings and view booking history.

*Note: Seat availability is reservation-based and does not represent real-time physical occupancy.*

### 📝 4. PYQ Repository

- Browse previous-year question papers.
- Filter by department, semester, subject, and year.
- Upload PDF question papers.
- Validate PDF uploads.
- Admin verification before student downloads.

### 🌐 5. Online Learning Resources

- Discover curated external learning resources.
- Explore resources by category and learning level.
- View provider information.
- Identify free, freemium, and paid resources.

### 🆘 6. Help & Support

- Search frequently asked questions.
- Access library-use guidance.
- Find assistance for platform features.

### 🛡️ 7. Admin Panel

- Manage book catalogue entries.
- Maintain study-seat information.
- View and manage bookings.
- Verify uploaded PYQs.
- Add online learning resources.
- Publish announcements.
- Review feedback.
- Monitor platform analytics.

### 📊 8. Analytics Dashboard

- Visualize platform activity.
- Review resource and booking information.
- Explore feedback and usage insights through interactive charts.

---

## 🛠️ Technology Stack

| Technology   | Purpose                   |
| ------------ | ------------------------- |
| Python       | Core application logic    |
| Streamlit    | Interactive web interface |
| SQLite       | Database management       |
| Pandas       | Data processing           |
| Plotly       | Interactive analytics     |
| PyPDF        | PDF handling              |
| Git & GitHub | Version control           |

---

## 📂 Project Structure

```text
Resource-Compass/
│
├── app.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── logo.png
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── schema.sql
│   ├── seed.py
│   └── resource_compass.db
│
├── engine/
│   ├── __init__.py
│   ├── explanations.py
│   ├── recommender.py
│   ├── scoring.py
│   └── topic_matcher.py
│
├── modules/
│   ├── analytics.py
│   ├── auth.py
│   ├── book_catalogue.py
│   ├── feedback.py
│   ├── help_support.py
│   ├── online_resources.py
│   ├── pyq_manager.py
│   ├── seat_booking.py
│   └── ui.py
│
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Seat_Reservation.py
│   ├── 3_Book_Catalogue.py
│   ├── 4_PYQ_Repository.py
│   ├── 5_Online_Resources.py
│   ├── 6_My_Library.py
│   ├── 7_Help_Support.py
│   └── 8_Admin_Panel.py
│
├── tests/
│   ├── test_booking.py
│   ├── test_database.py
│   └── test_recommender.py
│
├── uploads/
│   └── pyq/
│
└── legacy/
    ├── app_v1.py
    ├── database_v1.py
    ├── recommender_v1.py
    └── resource_compass_v1.db
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or newer
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Chaitanyaraj28/Resource-compass.git
```

### 2. Navigate to the project directory

```bash
cd Resource-compass
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the local application:

```text
http://localhost:8501
```

---

## 🧪 Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

- Database initialization and migration.
- SQLite foreign-key constraints.
- Recommendation logic and topic aliases.
- Rejection of unrelated recommendations.
- Seat-booking conflict prevention.
- Booking cancellation.

---

## 🗄️ Database & Data Management

Resource Compass uses SQLite for local database management.

On first start, the application initializes its current database from the versioned schema and imports the original 38 catalogue records from the legacy database.

The original legacy database is retained as a backup and is not modified during migration.

---

## ☁️ Deployment

The application can be deployed using **Streamlit Community Cloud**.

1. Push the project to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select the `Resource-compass` repository.
5. Select the `main` branch.
6. Set the main file path to `app.py`.
7. Deploy the application.

For deployment, configure a strong private administrator password using the application's supported configuration. Never publish passwords, private credentials, or sensitive student information.

---

## 🔐 Security & Responsible Use

- Passwords should be stored using secure salted password hashing.
- Never commit private credentials or secret configuration files.
- Only upload approved academic PDFs.
- Uploaded PYQs require administrator verification.
- Check copyright and provider terms before distributing academic resources.
- Do not use demonstration credentials in a live institutional deployment.

**Academic prototype notice:** This project is developed as an academic prototype. Actual library contact information, seat policies, catalogue records, and institutional PYQs should be verified before institutional use.

---

## 🎯 Project Vision

Our goal is to make academic resource discovery and library access simpler, more organized, and more useful for students.

Resource Compass combines traditional library resource discovery with digital academic tools in one accessible platform.

**Find resources. Reserve your space. Learn smarter.**

---

## 👥 Team

**Project:** Resource Compass 2.0
**Repository:** [Chaitanyaraj28/Resource-compass](https://github.com/Chaitanyaraj28/Resource-compass)

Built as an academic Design Thinking project.

---

\<p align="center">
&#x20; ⭐ If you find this project useful, consider giving the repository a star!
\</p>

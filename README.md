# Resource Compass 2.0

**Smart Library & Academic Resource Management Platform**

Resource Compass 2.0 turns the original academic-resource recommender into a unified Streamlit library portal. Students can find appropriate books, reserve study seats, discover learning resources, browse approved PYQs, save useful material, and provide feedback. Library administrators can manage academic content, study seats, verification, announcements, and basic analytics.

> This is an academic prototype. Seat availability is reservation-based—not real-time physical occupancy—and institutional content must be verified before public deployment.

## Features

- **Student authentication:** registration, secure salted password hashes, role-aware sessions, sign out.
- **Student dashboard:** quick actions, recommended books, upcoming bookings, announcements, and PYQ visibility.
- **Seat reservation:** floor/zone filters, one-to-three-hour bookings for today/tomorrow, transactional overlap prevention, cancellation, and history.
- **Book catalogue:** keyword search, category/level/availability filters, saved resources, ratings, feedback, and three-book comparison.
- **Explainable recommendations:** topic aliases, conservative partial matching, weighted score, and a plain-language reason.
- **PYQ repository:** structured department/semester/subject/year filtering, safe PDF upload, and administrator verification before download.
- **Online resources:** curated external resources with category, level, provider, and free/freemium/paid labelling.
- **Help & support:** searchable FAQs and library-use guidance.
- **Admin panel:** catalogue additions, seat maintenance status, booking view, PYQ verification, online-resource additions, announcements, feedback, and Plotly analytics.

## Recommendation formula

```text
Score = 40% topic relevance
      + 25% level suitability
      + 20% learning-goal compatibility
      + 10% format preference
      +  5% student feedback
```

Unrelated resources are never added merely to fill a recommendation list.

## Project structure

```text
Resource-Compass/
├── app.py
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Seat_Reservation.py
│   ├── 3_Book_Catalogue.py
│   ├── 4_PYQ_Repository.py
│   ├── 5_Online_Resources.py
│   ├── 6_My_Library.py
│   ├── 7_Help_Support.py
│   └── 8_Admin_Panel.py
├── modules/
├── engine/
├── database/
│   ├── connection.py
│   ├── schema.sql
│   ├── seed.py
│   └── resource_compass.db       # generated locally; ignored by Git
├── uploads/pyq/
├── tests/
├── .streamlit/config.toml
└── legacy/                       # preserved v1 source and database backup
```

## Run locally

```bash
git clone https://github.com/Chaitanyaraj28/Resource-compass.git
cd Resource-compass
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On first start, the application creates `database/resource_compass.db` from the versioned schema and imports the 38 original v1 catalogue records from `legacy/resource_compass_v1.db`. The original database is never modified.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Student | `student@resourcecompass.demo` | `Student@123` |
| Admin | `admin@resourcecompass.demo` | `Admin@123` |

For deployment, set `RC2_ADMIN_PASSWORD` to a strong private value before the first run. Never use the demonstration credentials in a live college portal.

## Test

```bash
python -m unittest discover -s tests -v
```

The test suite verifies legacy-resource migration, SQLite foreign keys and core tables, DSA alias recommendations, unrelated-topic rejection, booking conflict prevention, and cancellation.

## Data and deployment notes

- Store only approved PYQ PDFs. Uploaded files are restricted to PDF signatures and a 10 MB size limit, then require admin verification before student download.
- Check copyright and provider terms before publishing book links or question papers.
- Streamlit Community Cloud is suitable for a demo. For durable multi-user deployment, move SQLite and uploaded PDFs to managed database/object storage.
- Add actual library contact details, floor layout, seat policy, and verified catalogue/PYQ records before final presentation.

## Legacy prototype

The original recommendation prototype is retained in `legacy/` as `app_v1.py`, `database_v1.py`, `recommender_v1.py`, and `resource_compass_v1.db`.

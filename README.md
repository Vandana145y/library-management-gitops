# 📚 Library Inventory Management System

A web-based Library Management System developed using Python and Django. This application helps librarians manage books, members, book circulation, reservations, fines, inventory, and reports.

## 🚀 Features

### 👤 User Management
- User registration and login
- Member management
- Member profile details
- Role-based access for librarians and members

### 📖 Book Management
- Add new books
- Edit book details
- Delete books
- Search books by title, author, or category

### 📚 Book Circulation
- Issue books to members
- Return books
- View issue history
- Track due dates

### 📌 Reservation Management
- Reserve unavailable books
- View personal reservations
- Approve or cancel reservations
- Issue reserved books

### 💰 Fine Management
- Automatic overdue fine calculation
- Track pending fines
- Record fine payments

### 📊 Inventory and Reports
- Total book copies
- Available and issued copies
- Reserved copies
- Category-wise inventory
- Low-stock book alerts
- Fine collection reports

### 🔐 Security
- User authentication
- Role-based permissions
- Custom 403, 404, and 500 error pages
- Environment-based secret key configuration

## 🛠️ Technologies Used

- Python
- Django
- HTML
- CSS
- SQLite
- python-dotenv

## 📂 Project Structure

```text
Library-Management/
│
├── accounts/
├── books/
├── circulation/
├── ai_services/
├── library_project/
├── templates/
├── static/
├── manage.py
├── requirements.txt
├── .env
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd Library-Management
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Create a `.env` file

Add your own secret key:

```text
SECRET_KEY=your_generated_secret_key
```

Never upload your `.env` file to GitHub.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

### 8. Open in your browser

```text
http://127.0.0.1:8000/
```

## 👨‍💻 Author

Developed as a Python and Django web development project.

## 📌 Future Improvements

- Online fine payment integration
- Email notifications for due dates
- Advanced analytics dashboard
- AI-powered book recommendations
- Cloud deployment

---

**Note:** This project is intended for learning and demonstration. Configure production security and hosting before public deployment.
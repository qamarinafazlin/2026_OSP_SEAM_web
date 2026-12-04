# EwhaMarket 🍪

**EwhaMarket** is a small marketplace website where Ewha international students sell snacks from home and review each other's products.
It was built by **Team SEAM** for the *2026 Open Software Platform* course using **Python Flask** and **Firebase Realtime Database**.

📖 Project blog: see the [`docs/`](docs/) folder (GitHub Pages)

---

## Features

- **Sign up / Log in / Log out:** passwords are stored as SHA-256 hashes, and the login state is kept in the Flask session across every page.
- **Product list:** a 3 × 2 grid showing 6 products per page, with page numbers.
- **Product detail:** shows the photo, price, seller, pickup address and status. Each product has its own URL.
- **Product registration:** a form with a photo upload. The data is saved to Firebase and the result is shown after submitting.
- **Review list:** a 2 × 2 grid showing 4 reviews per page.
- **Review detail:** shows the title, product, author, star rating (★★★★☆), photo and review text.
- **Review registration:** a 1–5 rating and a photo. The product name is filled in automatically when you come from a product's detail page.
- **Like button (team feature):** ♡ Like / ♥ Liked switches without reloading the page (AJAX), and each user's likes are saved separately in Firebase.

## Pages

| Page | URL |
|---|---|
| Main | `/` |
| Sign up | `/signup` |
| Log in | `/login` |
| Log out | `/logout` |
| Product list | `/list?page=<n>` |
| Product detail | `/view_detail/<product name>` |
| Product registration | `/reg_items` → `/result` |
| Review list | `/review?page=<n>` |
| Review detail | `/view_review_detail/<review id>` |
| Review registration | `/reg_reviews?name=<product name>` → `/submit_review_post` |
| Like (AJAX API) | `/item_like/<product name>` (GET / POST) |

## Tech Stack

- **Back end:** Python, Flask
- **Front end:** HTML, CSS, Jinja2 templates, JavaScript (Fetch API)
- **Database:** Firebase Realtime Database, accessed through [Pyrebase](https://github.com/nhorvath/Pyrebase4)

## Database Structure

```
user/<push id>
    id, pw (SHA-256 hash), nickname
item/<product name>
    seller, price, addr, status, email, img_path
review/<push id>
    title, product_name, body, rating, img_path, author
heart/<user id>/<product name>
    liked: true | false
```

Uploaded images are saved in `static/images/`. The database stores only the file name.

## Project Structure

```
├── app.py              # Flask routes
├── database.py         # DBhandler: all Firebase reads and writes
├── templates/          # Jinja2 pages (index.html is the shared layout)
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/         # product and review photos
└── docs/               # project blog (GitHub Pages)
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/qamarinafazlin/2026_osp_project_SEAM.git
cd 2026_osp_project_SEAM
```

### 2. Create a virtual environment and install packages

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install flask pyrebase4
```

### 3. Add your Firebase settings

Create a project in the [Firebase console](https://console.firebase.google.com/) and turn on **Realtime Database**.
Then create the file `authentication/firebase_auth.json`:

```json
{
  "apiKey": "YOUR_API_KEY",
  "authDomain": "YOUR_PROJECT.firebaseapp.com",
  "databaseURL": "https://YOUR_PROJECT-default-rtdb.firebaseio.com",
  "projectId": "YOUR_PROJECT",
  "storageBucket": "YOUR_PROJECT.appspot.com",
  "messagingSenderId": "YOUR_SENDER_ID",
  "appId": "YOUR_APP_ID"
}
```

> ⚠️ `authentication/` is listed in `.gitignore`. Never commit your Firebase keys.

### 4. Run the app

```bash
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Team SEAM

| Name | GitHub | Role |
|---|---|---|
| [Name] | [@qamarinafazlin](https://github.com/qamarinafazlin) | 
| [Yuzana Win] | [@yuzanawinnnn](https://github.com/yuzanawinnnn) | 
| [Name] | [@gunbileganudari151-a11y](https://github.com/gunbileganudari151-a11y) | 
| [Name] | [@fatinsaraaa](https://github.com/fatinsaraaa) | 

## License

This project is licensed under the [MIT License](LICENSE).

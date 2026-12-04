# Snack Passport 🍪

**Snack Passport** is Ewha's international snack market. International students at Ewha list snacks from home (Malaysia, Mongolia and Myanmar) and meet buyers in person around campus to hand them over. Students can review the snacks they tried, and post **requests** for things they miss so someone travelling home can bring them back.

It was built by **Team SEAM** for the *2026 Open Software Platform* course using **Python Flask** and **Firebase Realtime Database**.

---

## Features

- **Sign up / Log in / Log out**
  - A **Check ID** button tells you if an ID is free before you submit.
  - IDs must be 4–20 letters or numbers, and passwords at least 8 characters, typed twice to confirm.
  - Passwords are stored as SHA-256 hashes, never as plain text.
  - You stay logged in on every page.
- **Product list (main page):** 8 snacks per page, newest first, with **country filter** buttons (All · Malaysia · Mongolia · Myanmar).
- **Product detail:** photo, price, country, pickup place, status and description, plus the snack's reviews, average star rating and the seller's email.
- **Sell a snack:**
  - Upload a photo and see a live preview before you submit.
  - The seller is always the logged-in user.
  - Duplicate product names are rejected.
- **Status updates:** the seller can mark a snack **On sale**, **Reserved** or **Sold out**.
- **Review list and review detail:** 8 review cards per page, coloured by the snack's country.
- **Write a review:** 1–5 stars, a title, text and an optional photo. Opening it from a product page fills in the product.
- **Snack requests (team feature):** ask for something from home and someone can offer to bring it.
  - Each request moves through three stages: **open → accepted → received**.
  - The list can be filtered by Open, Accepted, Received and Mine.
  - Once a request is accepted, the requester and the helper can see each other's email.
  - A requester can cancel their own request while it is still open.
- **Safe uploads:** only JPG, PNG and WebP images up to 5 MB are accepted. Each file gets a unique name so photos never overwrite each other.

## Pages

| Page | URL |
|---|---|
| Product list (main) | `/` · `/?country=<country>` |
| Product detail | `/view_detail/<product name>` |
| Sell a snack | `/reg_items` |
| Review list | `/review` |
| Review detail | `/review/<review id>` |
| Write a review | `/reg_review` · `/reg_review?product=<product name>` |
| Sign up | `/signup` |
| Log in / Log out | `/login` · `/logout` |
| Request list | `/requests` · `/requests?show=open\|accepted\|received\|mine` |
| Make a request | `/requests/new` |
| Request detail | `/requests/<request id>` |

## Tech Stack

- **Back end:** Python, Flask
- **Front end:** HTML, CSS, JavaScript
- **Database:** Firebase Realtime Database, accessed through [Pyrebase4](https://github.com/nhorvath/Pyrebase4)

## Database Structure

```
user/<push id>
    id, pw (SHA-256 hash), email, phone
item/<product name>
    seller, price, country, pickup, status, description,
    img_path, listed_date, created_at
review/<push id>
    product_name, reviewer_id, rating, title, content,
    img_path, date, created_at
request/<push id>
    item, country, store, budget, needed_by, description, img_path,
    requester, helper, status (open | accepted | received), date, created_at
```

Uploaded images are saved in `static/images/`. The database stores only the file name.

## Project Structure

```
├── app.py              # Flask routes
├── database.py         # DBhandler: all Firebase reads and writes
├── requirements.txt
├── templates/          # HTML pages (base.html is the shared layout)
└── static/
    ├── css/            # style.css, pages.css, reviews.css, requests.css
    ├── js/script.js    # country filter, photo preview, form checks
    └── images/         # product, review and request photos
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/qamarinafazlin/2026_OSP_SEAM_web.git
cd 2026_OSP_SEAM_web
```

### 2. Create a virtual environment and install packages

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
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

> ⚠️ `authentication/firebase_auth.json` is listed in `.gitignore`. Never commit your Firebase keys.

### 4. Run the app

```bash
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Team SEAM

| Name | GitHub | Role |
|---|---|---|
| [Nur Qamarina Binti Mohd] | [@qamarinafazlin](https://github.com/qamarinafazlin) | 
| [Yuzana Win] | [@yuzanawinnnn](https://github.com/yuzanawinnnn) | 
| [Anudari Gunbileg] | [@gunbileganudari151-a11y](https://github.com/gunbileganudari151-a11y) | 
| [Fazlin Shah] | [@fatinsaraaa](https://github.com/fatinsaraaa) | 

## License

This project is licensed under the [MIT License](LICENSE).

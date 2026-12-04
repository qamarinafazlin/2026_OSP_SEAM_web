import hashlib
import os
import uuid

from flask import (Flask, render_template, request, abort, session,
                   redirect, flash, jsonify, url_for)

from database import DBhandler

app = Flask(__name__)
app.config["SECRET_KEY"] = "helloosp"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # uploads up to 5 MB

DB = DBhandler()

IMAGE_FOLDER = os.path.join("static", "images")
os.makedirs(IMAGE_FOLDER, exist_ok=True)

ALLOWED_IMAGES = {"jpg", "jpeg", "png", "webp"}
COUNTRIES = ["Malaysia", "Mongolia", "Myanmar"]
STATUSES = ["On sale", "Reserved", "Sold out"]
PRODUCTS_PER_PAGE = 8
REVIEWS_PER_PAGE = 8


BAD_NAME_CHARS = set(".$#[]/")

# Review card colour per country (same colours as the review list design)
COUNTRY_COLORS = {"Malaysia": "#E9C949", "Myanmar": "#E56869", "Mongolia": "#4D98E7"}


# =====================================================================
# HELPERS
# =====================================================================

def hash_password(pw):
    """Slide 57: store passwords as a sha256 hash, never as plain text."""
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


def save_image(field_name):
    """Save an uploaded image to static/images. Returns the filename, or ''."""
    file = request.files.get(field_name)
    if not file or file.filename == "":
        return ""
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_IMAGES:
        return None   # wrong file type
    filename = f"{uuid.uuid4().hex}.{ext}"   # unique name, so photos never overwrite each other
    file.save(os.path.join(IMAGE_FOLDER, filename))
    return filename


def image_url(img_path):
    return url_for("static", filename=f"images/{img_path}") if img_path else ""


def paginate(rows, per_page):
    """Cut a list into one page. Returns (rows_on_page, page, total_pages)."""
    page = request.args.get("page", 1, type=int)
    total_pages = max(1, (len(rows) + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))
    start = (page - 1) * per_page
    return rows[start:start + per_page], page, total_pages


def find_product_name(name):
    """Match a typed product name to a real product, ignoring upper/lower case."""
    if not name:
        return None
    wanted = name.strip().lower()
    for real_name in DB.get_items():
        if real_name.lower() == wanted:
            return real_name
    return None


def to_product(name, item):
    """Turn Firebase data into the shape the templates use."""
    return {
        "id": name,
        "name": name,
        "price": int(item.get("price", 0) or 0),
        "country": item.get("country", ""),
        "status": item.get("status", "On sale"),
        "seller": item.get("seller", ""),
        "pickup": item.get("pickup", ""),
        "description": item.get("description", ""),
        "listed_date": item.get("listed_date", ""),
        "image_url": image_url(item.get("img_path")),
        "extra_images": [],
    }


def to_review(key, r, items=None):
    """Turn Firebase data into the shape the review templates use."""
    items = items if items is not None else DB.get_items()
    product_name = r.get("product_name", "")
    real_name = next((n for n in items if n.lower() == product_name.strip().lower()), None)
    product = items.get(real_name) if real_name else None
    return {
        "id": key,
        "title": r.get("title", ""),
        "product_name": product_name,
        "rating": int(r.get("rating", 0) or 0),
        "content": r.get("content", ""),
        "reviewer_id": r.get("reviewer_id", ""),
        "date": r.get("date", ""),
        "image": image_url(r.get("img_path")),
        "product_id": real_name,
        "price": "{:,}".format(int(product.get("price", 0))) if product else "—",
        "color": COUNTRY_COLORS.get(product.get("country")) if product else None,
        "country": product.get("country", "") if product else "",
    }


def must_be_logged_in(message):
    """Returns a redirect to the login page if nobody is logged in, else None."""
    if not session.get("id"):
        flash(message)
        return redirect("/login")
    return None


# =====================================================================
# PRODUCTS
# =====================================================================

@app.route("/")
def main():
    country = request.args.get("country")
    if country not in COUNTRIES:
        country = None

    products = [to_product(name, item) for name, item in DB.get_items().items()]
    if country:
        products = [p for p in products if p["country"] == country]

    page_products, page, total_pages = paginate(products, PRODUCTS_PER_PAGE)
    return render_template("main.html", products=page_products, total=len(products),
                           page=page, total_pages=total_pages, country=country)


@app.route("/view_detail/<path:name>")
def view_detail(name):
    item = DB.get_item_byname(name)
    if not item:
        abort(404)

    product = to_product(name, item)
    product["seller_email"] = DB.get_user_email(product["seller"])

    items = DB.get_items()
    reviews = [to_review(key, r, items) for key, r in DB.get_reviews_by_product(name).items()]
    if reviews:
        product["rating"] = round(sum(r["rating"] for r in reviews) / len(reviews), 1)

    return render_template("product_detail.html", product=product, reviews=reviews)


@app.route("/update_status/<path:name>", methods=["POST"])
def update_status(name):
    """The seller changes a product to On sale / Reserved / Sold out."""
    not_logged_in = must_be_logged_in("Log in first.")
    if not_logged_in:
        return not_logged_in

    item = DB.get_item_byname(name)
    if not item:
        abort(404)

    new_status = request.form.get("status")
    if item.get("seller") != session["id"]:
        flash("Only the seller can change this snack's status.")
    elif new_status not in STATUSES:
        flash("Choose On sale, Reserved or Sold out.")
    else:
        DB.update_item(name, {"status": new_status})
        flash(f"{name} is now marked as {new_status}.")
    return redirect(url_for("view_detail", name=name))


@app.route("/reg_items", methods=["GET", "POST"])
def register_product():
    if request.method == "GET":
        return render_template("register_product.html")

    # ----- POST: save the new product -----
    not_logged_in = must_be_logged_in("Log in first to sell a snack.")
    if not_logged_in:
        return not_logged_in

    form = request.form
    name = form.get("name", "").strip()

    if not name or any(c in BAD_NAME_CHARS for c in name):
        flash("Product names can't be empty or contain . $ # [ ] /")
        return redirect("/reg_items")
    if find_product_name(name):
        flash(f"A snack called \"{name}\" is already listed. Try a different name.")
        return redirect("/reg_items")
    if form.get("country") not in COUNTRIES or form.get("status") not in STATUSES:
        flash("Choose a country and status from the list.")
        return redirect("/reg_items")
    try:
        price = int(form.get("price", ""))
        if price < 1:
            raise ValueError
    except ValueError:
        flash("Price must be a whole number above 0.")
        return redirect("/reg_items")

    img_path = save_image("image")
    if img_path is None:
        flash("The picture must be a JPG, PNG or WebP image.")
        return redirect("/reg_items")

    data = {
        "seller": session["id"],          # always the logged-in user
        "price": price,
        "country": form["country"],
        "pickup": form.get("pickup", "").strip(),
        "status": form["status"],
        "description": form.get("description", "").strip(),
    }
    DB.insert_item(name, data, img_path)
    flash(f"{name} is now listed!")
    return redirect(url_for("view_detail", name=name))


# =====================================================================
# REVIEWS
# =====================================================================

@app.route("/review")
def review_list():
    items = DB.get_items()
    reviews = [to_review(key, r, items) for key, r in DB.get_reviews().items()]
    page_reviews, page, total_pages = paginate(reviews, REVIEWS_PER_PAGE)
    return render_template("review_list.html", reviews=page_reviews,
                           total_reviews=len(reviews), page=page, total_pages=total_pages)


@app.route("/review/<review_id>")
def review_detail(review_id):
    r = DB.get_review_byid(review_id)
    if not r:
        abort(404)
    return render_template("review_detail.html", review=to_review(review_id, r))


@app.route("/reg_review", methods=["GET", "POST"])
def write_review():
    if request.method == "GET":
        return render_template("write_review.html",
                               product_names=list(DB.get_items().keys()),
                               selected=request.args.get("product", ""))

    # ----- POST: save the review -----
    not_logged_in = must_be_logged_in("Log in first to write a review.")
    if not_logged_in:
        return not_logged_in

    form = request.form
    try:
        rating = int(form.get("rating", ""))
        if not 1 <= rating <= 5:
            raise ValueError
    except ValueError:
        flash("Pick a rating from 1 to 5 stars.")
        return redirect("/reg_review")

    img_path = save_image("image")
    if img_path is None:
        flash("The picture must be a JPG, PNG or WebP image.")
        return redirect("/reg_review")

    typed_name = form.get("product_name", "").strip()
    data = {
        "product_name": find_product_name(typed_name) or typed_name,
        "reviewer_id": session["id"],     # always the logged-in user
        "rating": rating,
        "title": form.get("title", "").strip(),
        "content": form.get("content", "").strip(),
    }
    DB.reg_review(data, img_path)
    flash("Thanks! Your review is posted.")
    return redirect("/review")


# =====================================================================
# ACCOUNTS 
# =====================================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("signup.html")

    # ----- POST: create the account -----
    form = request.form
    user_id = form.get("id", "").strip()

    if not (4 <= len(user_id) <= 20 and user_id.isalnum() and user_id.isascii()):
        flash("ID must be 4–20 letters or numbers.")
        return redirect("/signup")
    if len(form.get("password", "")) < 8:
        flash("Password must be at least 8 characters.")
        return redirect("/signup")
    if form.get("password") != form.get("confirm_password"):
        flash("Passwords don't match.")
        return redirect("/signup")

    data = {"id": user_id, "email": form.get("email", "").strip(),
            "phone": form.get("phone", "").strip()}
    if DB.insert_user(data, hash_password(form["password"])):
        flash("Account created! You can log in now.")
        return redirect("/login")

    flash("That ID is already taken. Try another one.")
    return redirect("/signup")


@app.route("/check_id")
def check_id():
    """Used by the Check ID button on the signup page (static/js/script.js)."""
    user_id = request.args.get("id", "").strip()
    return jsonify(available=bool(user_id) and DB.user_duplicate_check(user_id))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    # ----- POST: check ID and password -----
    user_id = request.form.get("id", "").strip()
    if DB.find_user(user_id, hash_password(request.form.get("pw", ""))):
        session["id"] = user_id
        flash(f"Welcome back, {user_id}!")
        return redirect("/")

    flash("Wrong ID or password.")
    return redirect("/login")


@app.route("/logout")
def logout():
    session.clear()
    flash("You're logged out.")
    return redirect("/")

# =====================================================================
# SNACK REQUESTS
# open -> accepted (helper found) -> received
# =====================================================================
from datetime import date

REQUESTS_PER_PAGE = 8
REQUEST_FILTERS = ["open", "accepted", "received", "mine"]


def to_request(key, r):
    """Turn Firebase data into the shape the request templates use."""
    needed_by = r.get("needed_by", "")
    return {
        "id": key,
        "item": r.get("item", ""),
        "country": r.get("country", ""),
        "store": r.get("store", ""),
        "budget": int(r.get("budget", 0) or 0),
        "needed_by": needed_by,
        "overdue": bool(needed_by) and r.get("status") == "open"
                   and needed_by < date.today().isoformat(),
        "description": r.get("description", ""),
        "image_url": image_url(r.get("img_path")),
        "requester": r.get("requester", ""),
        "helper": r.get("helper", ""),
        "status": r.get("status", "open"),
        "date": r.get("date", ""),
    }


@app.route("/requests")
def request_list():
    show = request.args.get("show")
    if show not in REQUEST_FILTERS:
        show = None

    requests = [to_request(k, r) for k, r in DB.get_requests().items()]
    me = session.get("id")
    if show == "mine":
        requests = [r for r in requests if me and me in (r["requester"], r["helper"])]
    elif show:
        requests = [r for r in requests if r["status"] == show]

    page_requests, page, total_pages = paginate(requests, REQUESTS_PER_PAGE)
    return render_template("request_list.html", requests=page_requests, total=len(requests),
                           page=page, total_pages=total_pages, show=show)


@app.route("/requests/new", methods=["GET", "POST"])
def request_new():
    if request.method == "GET":
        return render_template("request_new.html", today=date.today().isoformat())

    # ----- POST: save the new request -----
    not_logged_in = must_be_logged_in("Log in first to post a request.")
    if not_logged_in:
        return not_logged_in

    form = request.form
    item = form.get("item", "").strip()
    if not item:
        flash("Tell us what you'd like someone to bring.")
        return redirect("/requests/new")
    if form.get("country") not in COUNTRIES:
        flash("Choose a country from the list.")
        return redirect("/requests/new")
    try:
        budget = int(form.get("budget", ""))
        if budget < 1:
            raise ValueError
    except ValueError:
        flash("Budget must be a whole number above 0.")
        return redirect("/requests/new")

    needed_by = form.get("needed_by", "").strip()
    if needed_by:
        try:
            if date.fromisoformat(needed_by) < date.today():
                flash("The 'needed by' date can't be in the past.")
                return redirect("/requests/new")
        except ValueError:
            flash("Pick a valid 'needed by' date.")
            return redirect("/requests/new")

    img_path = save_image("image")
    if img_path is None:
        flash("The picture must be a JPG, PNG or WebP image.")
        return redirect("/requests/new")

    data = {
        "item": item,
        "country": form["country"],
        "store": form.get("store", "").strip(),
        "budget": budget,
        "needed_by": needed_by,
        "description": form.get("description", "").strip(),
        "requester": session["id"],       # always the logged-in user
    }
    DB.insert_request(data, img_path)
    flash("Your request is posted! We'll show it here when someone offers to help.")
    return redirect("/requests?show=mine")


@app.route("/requests/<request_id>")
def request_detail(request_id):
    r = DB.get_request_byid(request_id)
    if not r:
        abort(404)
    req = to_request(request_id, r)

    me = session.get("id")
    # emails are only shared between the requester and the helper
    other_email = None
    if req["status"] != "open" and me == req["requester"]:
        other_email = DB.get_user_email(req["helper"])
    elif req["status"] != "open" and me == req["helper"]:
        other_email = DB.get_user_email(req["requester"])

    return render_template("request_detail.html", req=req, me=me, other_email=other_email)


@app.route("/requests/<request_id>/accept", methods=["POST"])
def request_accept(request_id):
    not_logged_in = must_be_logged_in("Log in first to help with a request.")
    if not_logged_in:
        return not_logged_in

    r = DB.get_request_byid(request_id)
    if not r:
        abort(404)
    if r.get("requester") == session["id"]:
        flash("You can't accept your own request.")
    elif r.get("status") != "open":
        flash("Someone else is already helping with this one.")
    else:
        DB.update_request(request_id, {"status": "accepted", "helper": session["id"]})
        flash("Thanks for helping! Email the requester to plan the details.")
    return redirect(f"/requests/{request_id}")


@app.route("/requests/<request_id>/received", methods=["POST"])
def request_received(request_id):
    not_logged_in = must_be_logged_in("Log in first.")
    if not_logged_in:
        return not_logged_in

    r = DB.get_request_byid(request_id)
    if not r:
        abort(404)
    if r.get("requester") != session["id"] or r.get("status") != "accepted":
        flash("Only the person who asked can mark this as received.")
    else:
        DB.update_request(request_id, {"status": "received"})
        flash("Yay, enjoy your taste of home! Request marked as received.")
    return redirect(f"/requests/{request_id}")

@app.route("/requests/<request_id>/release", methods=["POST"])
def request_release(request_id):
    """The helper can't help anymore, or the requester wants someone else.
    The request goes back to "Looking for help" so others can accept it."""
    not_logged_in = must_be_logged_in("Log in first.")
    if not_logged_in:
        return not_logged_in

    r = DB.get_request_byid(request_id)
    if not r:
        abort(404)
    me = session["id"]
    helper = r.get("helper")
    if r.get("status") != "accepted" or me not in (r.get("requester"), helper):
        flash("Only the requester or the helper can do this.")
    else:
        DB.update_request(request_id, {"status": "open", "helper": ""})
        if me == helper:
            flash("No problem! The request is open again so someone else can help.")
        else:
            flash("The request is open again. We'll show the new helper here.")
    return redirect(f"/requests/{request_id}")


@app.route("/requests/<request_id>/cancel", methods=["POST"])
def request_cancel(request_id):
    not_logged_in = must_be_logged_in("Log in first.")
    if not_logged_in:
        return not_logged_in

    r = DB.get_request_byid(request_id)
    if not r:
        abort(404)
    if r.get("requester") != session["id"] or r.get("status") != "open":
        flash("You can only cancel your own requests that nobody has accepted yet.")
        return redirect(f"/requests/{request_id}")

    DB.delete_request(request_id)
    flash("Your request was cancelled.")
    return redirect("/requests?show=mine")

@app.errorhandler(413)
def too_large(e):
    flash("That picture is too big. Please choose one under 5 MB.")
    return redirect(request.path)


if __name__ == "__main__":
    app.run(debug=True)
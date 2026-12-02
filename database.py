import pyrebase
import json
import time
from datetime import date


class DBhandler:


   
    def __init__(self):
        with open('./authentication/firebase_auth.json') as f:
            config = json.load(f)
        firebase = pyrebase.initialize_app(config)
        self.db = firebase.database()


   
    def insert_user(self, data, pw):
        user_info = {
            "id": data['id'],
            "pw": pw,
            "email": data['email'],
            "phone": data.get('phone', '')
        }
        if self.user_duplicate_check(str(data['id'])):
            self.db.child("user").push(user_info)
            return True
        else:
            return False

    
    def user_duplicate_check(self, id_string):
        users = self.db.child("user").get()
        if str(users.val()) == "None":
            return True
        else:
            for res in users.each():
                value = res.val()
                if value['id'] == id_string:
                    return False
            return True

    # ---------- Login: True if ID + hashed password match ----------
    def find_user(self, id_, pw):
        users = self.db.child("user").get()
        if str(users.val()) == "None":
            return False
        for res in users.each():
            value = res.val()
            if value['id'] == id_ and value['pw'] == pw:
                return True
        return False

    # ---------- Seller's email, for the "Contact seller" button ----------
    def get_user_email(self, id_):
        users = self.db.child("user").get()
        if str(users.val()) == "None":
            return None
        for res in users.each():
            value = res.val()
            if value['id'] == id_:
                return value.get('email')
        return None

    def insert_item(self, name, data, img_path):
        item_info = {
            "seller": data['seller'],
            "price": data['price'],
            "country": data['country'],
            "pickup": data['pickup'],
            "status": data['status'],
            "description": data['description'],
            "img_path": img_path,
            "listed_date": date.today().isoformat(),
            "created_at": time.time()
        }
        self.db.child("item").child(name).set(item_info)
        print(data, img_path)
        return True

    # ---------- All products as {name: info}, newest first ----------
    def get_items(self):
        items = self.db.child("item").get()
        if str(items.val()) == "None":
            return {}
        result = {}
        for res in items.each():
            result[res.key()] = res.val()
        return dict(sorted(result.items(),
                           key=lambda kv: kv[1].get("created_at", 0),
                           reverse=True))

    # ---------- One product, or None ----------
    def get_item_byname(self, name):
        return self.db.child("item").child(name).get().val()


    # ----------change only some fields of a product (e.g. status) ----------
    def update_item(self, name, changes):
        self.db.child("item").child(name).update(changes)
        return True
  

    # ---------- Save a review with an auto-generated key ----------
    def reg_review(self, data, img_path):
        review_info = {
            "product_name": data['product_name'],
            "reviewer_id": data['reviewer_id'],
            "rating": int(data['rating']),
            "title": data['title'],
            "content": data['content'],
            "img_path": img_path,
            "date": date.today().isoformat(),
            "created_at": time.time()
        }
        self.db.child("review").push(review_info)
        return True

    # ---------- All reviews as {key: info}, newest first ----------
    def get_reviews(self):
        reviews = self.db.child("review").get()
        if str(reviews.val()) == "None":
            return {}
        result = {}
        for res in reviews.each():
            result[res.key()] = res.val()
        return dict(sorted(result.items(),
                           key=lambda kv: kv[1].get("created_at", 0),
                           reverse=True))

    # ---------- Reviews for one product ----------
    def get_reviews_by_product(self, product_name):
        wanted = product_name.strip().lower()
        return {key: r for key, r in self.get_reviews().items()
                if r.get("product_name", "").strip().lower() == wanted}

    # ---------- One review, or None ----------
    def get_review_byid(self, review_id):
        return self.db.child("review").child(review_id).get().val()





#for request

      # ---------- Save a new request ----------
    def insert_request(self, data, img_path):
        request_info = {
            "item": data['item'],
            "country": data['country'],
            "store": data['store'],
            "budget": data['budget'],
            "needed_by": data['needed_by'],
            "description": data['description'],
            "img_path": img_path,
            "requester": data['requester'],
            "helper": "",
            "status": "open",
            "date": date.today().isoformat(),
            "created_at": time.time()
        }
        self.db.child("request").push(request_info)
        return True

    # ---------- All requests as {key: info}, newest first ----------
    def get_requests(self):
        requests = self.db.child("request").get()
        if str(requests.val()) == "None":
            return {}
        result = {}
        for res in requests.each():
            result[res.key()] = res.val()
        return dict(sorted(result.items(),
                           key=lambda kv: kv[1].get("created_at", 0),
                           reverse=True))

    # ---------- One request, or None ----------
    def get_request_byid(self, request_id):
        return self.db.child("request").child(request_id).get().val()

    # ---------- Slide 15: change only some fields (status, helper) ----------
    def update_request(self, request_id, changes):
        self.db.child("request").child(request_id).update(changes)
        return True

    # ---------- Slide 17: delete a request ----------
    def delete_request(self, request_id):
        self.db.child("request").child(request_id).remove()
        return True
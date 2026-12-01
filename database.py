import pyrebase
import json


class DBhandler:
  
    def __init__(self):
        with open('./authentication/firebase_auth.json') as f:
            config = json.load(f)
        firebase = pyrebase.initialize_app(config)
        self.db = firebase.database()

   
    def insert_item(self, name, data, img_path):
        item_info = {
            "seller": data['seller'],
            "price": data['price'],
            "country": data['country'],
            "pickup": data['pickup'],
            "status": data['status'],
            "description": data['description'],
            "img_path": img_path
        }
        self.db.child("item").child(name).set(item_info)
        print(data, img_path)
        return True

    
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

    
    def find_user(self, id_, pw):
        users = self.db.child("user").get()
        if str(users.val()) == "None":
            return False
        for res in users.each():
            value = res.val()
            if value['id'] == id_ and value['pw'] == pw:
                return True
        return False
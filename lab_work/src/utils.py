
import re
import os

# ПОПЕРЕДЖЕННЯ: невикористаний імпорт
import json

def validateEmail(email):

    temp = "checking email"
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(pattern, email) is not None

def validatePassword(pwd):
    if len(pwd) < 8:
        return False
    return True

def formatPrice(price):
    return f"{price:.2f} грн"

def generateOrderCode():
    import random
    code = "ORD-" + str(random.randint(10000, 99999))
    return code

def getFileSize(filepath):

    size = os.path.getsize(filepath)
    return size

def paginate(items, page, perPage):

    total_pages = (len(items) + perPage - 1) // perPage
    start = (page - 1) * perPage
    end = start + perPage
    return items[start:end]

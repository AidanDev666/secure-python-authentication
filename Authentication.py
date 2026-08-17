import os  
import random
import smtplib
from email.mime.text import MIMEText
verification_codes = {}
def main():
    while True:
        n = menu()
        match n:
            case "1":
                register()
            case "2":
                login()
            case "3":
                break
def is_valid_email(email):
    if "@" not in email or email.index("@") == 0:
        return False
    if email.count("@") > 1 or email.rfind("@") == len(email) - 1:
        return False
    if '.' not in email.split("@")[1]:
        return False
    for char in email.split("@")[0]:
        if not char.isalnum() and char not in "._-":
            return False
    return True
def is_valid_password(password):
    if len(password) < 8 or len(password) > 32:
        return False
    count_upper = 0
    count_lower = 0
    count_number = 0
    count_symbol = 0
    number = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]
    symbol = ["!", "@", "#", "$", "%", "^", "&", "*", "-", "_", "=", "+", "/", "?", ">", "<"]
    for pas in password:
        if pas.isalnum() or pas in symbol:
            if pas.islower():
                count_lower += 1
            if pas.isupper():
                count_upper += 1
            if pas in number:
                count_number += 1
            if pas in symbol:
                count_symbol += 1
        else:
            return False
    return count_lower >= 1 and count_upper >= 1 and count_symbol >= 1 and count_number >= 1
def validate_national_id(nid):
    if not nid.isnumeric():
        return "National ID is empty."
    if len(nid) != 10:
        return "ID does not have 10 numbers."
    sum = 0
    for t in range(len(nid) - 1):
        sum += int(nid[t]) * (10 + t)
    t1 = sum % 11
    if t1 > 2:
        t1 = 11 - t1
    if t1 == int(nid[-1]):
        return "ok"
    else:
        return "no"
def send_email(to_email, subject, body):
    from_email = os.getenv("EMAIL_USER")  
    password = os.getenv("EMAIL_PASS")     
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(from_email, password)
            server.send_message(msg)
            print("Verification code sent.")
    except Exception as e:
        print(f"Error sending email: {e}")
def generate_verification_code(email):
    code = random.randint(100000, 999999)
    verification_codes[email] = code
    send_email(email, "Your Verification Code", f"Your verification code is: {code}")
def register():
    last_name = input("Please enter your last name: ")
    email = input("Please enter your email: ")
    id=input("Please enter your id: ")
    password = input("Please enter your password: ")    
    if not is_valid_email(email):
        print("Invalid email format.")
    elif not is_valid_password(password):
        print("Password must be at least 8 characters long and contain uppercase, lowercase, numbers, and symbols.")
    else:
        generate_verification_code(email)
        print("Registration successful. Check your email for the verification code.")
        
        code = input("Enter the verification code sent to your email: ")
        if verification_codes.get(email) == int(code):
            print("Email verified successfully!")
        else:
            print("Invalid verification code.")
def login():
    email = input("Please enter your email: ")
    code = input("Please enter your verification code: ")
    if email in verification_codes and verification_codes[email] == int(code):
        print("Login successful!")
        print("Note: Your verification code is now invalid.")
        del verification_codes[email]  
    else:
        print("Invalid email or verification code.")
def menu():
    print("1. Register")
    print("2. Login")
    print("3. Exit")
    return input("Select an option: ")
if __name__ == "__main__":
    main()
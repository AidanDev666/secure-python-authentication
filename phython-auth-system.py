from nicegui import ui
import sqlite3
import random
import smtplib
from email.message import EmailMessage

# --- CONFIGURATION ---
DB_FILE = 'users.db'
EMAIL_SENDER = 'your_email@gmail.com'
EMAIL_PASSWORD = 'your_app_password'

# --- SIMPLE HASH FUNCTION ---
def simple_hash(text):
    return ''.join(str(ord(c) * 3) for c in text)

# --- SEND EMAIL CODE ---
def send_verification_code(email, code):
    msg = EmailMessage()
    msg['Subject'] = 'Your Verification Code'
    msg['From'] = EMAIL_SENDER
    msg['To'] = email
    msg.set_content(f'Your verification code is: {code}')

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
        smtp.send_message(msg)

# --- DATABASE INIT ---
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    password TEXT,
    first_name TEXT,
    last_name TEXT,
    nickname TEXT,
    national_id TEXT,
    verified INTEGER,
    code TEXT
)
''')
conn.commit()

# --- GLOBAL STATE ---
is_login = False
form_container = None

# --- VALIDATION ---
def is_valid_email(email):
    return "@" in email and "." in email and len(email) >= 6

def is_valid_password(p):
    return len(p) >= 6

def is_valid_national_id(nid):
    return nid.isdigit() and len(nid) in (10, 11, 12)

# --- UI FUNCTIONS ---
def show_form():
    global form_container
    ui.page_title("Login & Register")
    form_container.clear()

    with form_container:
        ui.label('Login' if is_login else 'Register').style('font-size: 24px; margin-bottom: 20px; color: #2ecc71;')

        email = ui.input('Email').props('type=email filled').style('background-color: #34495e; color: white;')
        password = ui.input('Password').props('type=password filled').style('background-color: #34495e; color: white;')

        if is_login:
            def login_action():
                if not is_valid_email(email.value) or not is_valid_password(password.value):
                    ui.notify('Invalid email or password format', color='red')
                    return
                hashed = simple_hash(password.value)
                cursor.execute('SELECT * FROM users WHERE email=? AND password=? AND verified=1', (email.value, hashed))
                if cursor.fetchone():
                    ui.notify('Login successful 🎉', color='green')
                else:
                    ui.notify('Invalid credentials or email not verified', color='red')

            ui.button('Login', on_click=login_action).style('background-color: #2ecc71; color: white; font-weight: bold;')

        else:
            first_name = ui.input('First Name').props('filled').style('background-color: #34495e; color: white;')
            last_name = ui.input('Last Name').props('filled').style('background-color: #34495e; color: white;')
            nickname = ui.input('Nickname').props('filled').style('background-color: #34495e; color: white;')
            national_id = ui.input('National ID').props('filled').style('background-color: #34495e; color: white;')
            code = ui.input('Verification Code').props('filled').style('background-color: #34495e; color: white;')

            def register_action():
                if not (is_valid_email(email.value) and is_valid_password(password.value) and is_valid_national_id(national_id.value)):
                    ui.notify('Please check your inputs', color='red')
                    return

                hashed = simple_hash(password.value)
                cursor.execute('SELECT * FROM users WHERE email=?', (email.value,))
                user = cursor.fetchone()

                if user:
                    if user[6] == 0 and user[7] == code.value:
                        cursor.execute('UPDATE users SET verified=1 WHERE email=?', (email.value,))
                        conn.commit()
                        ui.notify('Email verified and registration complete ✅', color='green')
                    else:
                        ui.notify('Email already exists or wrong code', color='red')
                else:
                    verification_code = str(random.randint(100000, 999999))
                    try:
                        send_verification_code(email.value, verification_code)
                    except Exception as e:
                        ui.notify(f"Email send failed: {e}", color='red')
                        return

                    cursor.execute('''
                        INSERT INTO users (email, password, first_name, last_name, nickname, national_id, verified, code)
                        VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                    ''', (email.value, hashed, first_name.value, last_name.value, nickname.value, national_id.value, verification_code))
                    conn.commit()
                    ui.notify('Verification code sent. Please enter it to complete registration.', color='orange')

            ui.button('Register', on_click=register_action).style('background-color: #2ecc71; color: white; font-weight: bold;')

        ui.separator()
        toggle_label = "Don't have an account? Register" if is_login else "Already have an account? Login"
        ui.button(toggle_label, on_click=toggle_form).props('flat').style('color: #2ecc71')


def toggle_form():
    global is_login
    is_login = not is_login
    show_form()

# --- MAIN UI ---
with ui.column().classes('items-center justify-center min-h-screen').style('background-color: #1b2b34;'):
    form_container = ui.column().style('width: 420px; background-color: #2c3e50; padding: 30px; border-radius: 50px; color: #ecf0f1;')
    show_form()

ui.run()

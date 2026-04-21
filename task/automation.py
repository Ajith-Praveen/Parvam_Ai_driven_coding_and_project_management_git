# ==========================================
# PARVAM ULTRA PRO LOGIN MANAGER
# Full CSV Dynamic Version
# ==========================================

import customtkinter as ctk
import pandas as pd
import threading
import time
import os

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# SETTINGS
# ==========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

URL = "https://scholar.parvam.in/student/login"

EMAIL_XPATH = '/html/body/div[1]/div/div/div/div[2]/div/div/form/div/div[2]/div/div[2]/div[1]/input'
PASSWORD_XPATH = '/html/body/div[1]/div/div/div/div[2]/div/div/form/div/div[2]/div/div[2]/div[2]/input'
SUBMIT_XPATH = '/html/body/div[1]/div/div/div/div[2]/div/div/form/div/div[2]/div/div[4]/button'

CSV_FILE = "task\\users.csv"

# ==========================================
# CREATE CSV IF NOT EXISTS
# ==========================================

if not os.path.exists(CSV_FILE):
    sample = pd.DataFrame({
        "Name": ["Ajith", "Rahul", "Priya", "Arun"],
        "Email": [
            "ajithasha0085@gmail.com",
            "rahul@gmail.com",
            "priya@gmail.com",
            "arun@gmail.com"
        ],
        "Password": [
            "Ajith1985@",
            "rahul123",
            "priya123",
            "arun123"
        ]
    })
    sample.to_csv(CSV_FILE, index=False)

# ==========================================
# LOAD USERS
# ==========================================

def load_users():
    global df

    try:
        df = pd.read_csv(CSV_FILE)

        df.columns = df.columns.str.strip()
        df = df.dropna()
        df["Name"] = df["Name"].astype(str).str.strip()
        df["Email"] = df["Email"].astype(str).str.strip()
        df["Password"] = df["Password"].astype(str).str.strip()

    except Exception as e:
        print("CSV Error:", e)

        df = pd.DataFrame({
            "Name": ["Ajith"],
            "Email": ["ajithasha0085@gmail.com"],
            "Password": ["Ajith1985@"]
        })

load_users()

# ==========================================
# LOGIN FUNCTION
# ==========================================

def automate_login(username):
    try:
        user = df[df["Name"] == username].iloc[0]

        email = user["Email"]
        password = user["Password"]

        status_label.configure(text=f"Launching browser for {username}...")

        edge_options = Options()
        edge_options.add_argument("--start-maximized")

        driver = webdriver.Edge(options=edge_options)
        wait = WebDriverWait(driver, 20)

        driver.get(URL)

        # Email
        email_box = wait.until(
            EC.presence_of_element_located((By.XPATH, EMAIL_XPATH))
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            email_box
        )

        time.sleep(1)
        email_box.clear()
        email_box.send_keys(email)

        # Password
        pass_box = wait.until(
            EC.presence_of_element_located((By.XPATH, PASSWORD_XPATH))
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            pass_box
        )

        time.sleep(1)
        pass_box.clear()
        pass_box.send_keys(password)

        # Submit
        btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, SUBMIT_XPATH))
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            btn
        )

        time.sleep(1)
        btn.click()

        status_label.configure(text=f"✅ Logged in as {username}")

    except Exception as e:
        status_label.configure(text=f"❌ Error: {str(e)}")

# ==========================================
# START LOGIN THREAD
# ==========================================

def login_now():
    user = combo.get()

    threading.Thread(
        target=automate_login,
        args=(user,),
        daemon=True
    ).start()

# ==========================================
# SEARCH FILTER
# ==========================================

def filter_users(event=None):
    text = search_box.get().lower()

    names = df["Name"].tolist()

    filtered = [x for x in names if text in x.lower()]

    if filtered:
        combo.configure(values=filtered)
        combo.set(filtered[0])

# ==========================================
# REFRESH CSV
# ==========================================

def refresh_users():
    load_users()
    combo.configure(values=df["Name"].tolist())
    combo.set(df["Name"].tolist()[0])
    status_label.configure(text="🔄 User list refreshed")

# ==========================================
# GUI
# ==========================================

app = ctk.CTk()
app.geometry("950x620")
app.title("⚡ PARVAM ULTRA PRO LOGIN MANAGER")
app.resizable(False, False)

# LEFT PANEL
left = ctk.CTkFrame(app, width=300, corner_radius=0)
left.pack(side="left", fill="y")

title = ctk.CTkLabel(
    left,
    text="⚡ PARVAM\nULTRA PRO",
    font=("Arial Black", 30)
)
title.pack(pady=60)

desc = ctk.CTkLabel(
    left,
    text="Dynamic CSV Login System\nCreated for Ajith",
    font=("Arial", 16)
)
desc.pack()

# RIGHT PANEL
right = ctk.CTkFrame(app, corner_radius=0)
right.pack(side="right", expand=True, fill="both")

header = ctk.CTkLabel(
    right,
    text="Dashboard",
    font=("Arial Black", 28)
)
header.pack(pady=30)

# SEARCH BOX
search_box = ctk.CTkEntry(
    right,
    width=360,
    height=45,
    placeholder_text="🔍 Search User..."
)
search_box.pack(pady=10)
search_box.bind("<KeyRelease>", filter_users)

# USER DROPDOWN
combo = ctk.CTkComboBox(
    right,
    values=df["Name"].tolist(),
    width=360,
    height=45,
    font=("Arial", 18)
)
combo.pack(pady=20)
combo.set(df["Name"].tolist()[0])

# LOGIN BUTTON
login_btn = ctk.CTkButton(
    right,
    text="🚀 LOGIN NOW",
    width=300,
    height=60,
    font=("Arial Black", 22),
    corner_radius=15,
    command=login_now
)
login_btn.pack(pady=20)

# REFRESH BUTTON
refresh_btn = ctk.CTkButton(
    right,
    text="🔄 REFRESH CSV",
    width=220,
    height=45,
    font=("Arial", 18),
    command=refresh_users
)
refresh_btn.pack(pady=10)

# STATUS
status_label = ctk.CTkLabel(
    right,
    text="Ready...",
    font=("Arial", 18)
)
status_label.pack(pady=30)

# FOOTER
footer = ctk.CTkLabel(
    right,
    text="Version 3.0 • Ultra Premium Build",
    font=("Arial", 13)
)
footer.pack(side="bottom", pady=20)

app.mainloop()
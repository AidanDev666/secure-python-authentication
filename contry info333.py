import customtkinter as ctk
from tkinter import messagebox
from countryinfo import CountryInfo






def show_country_info():
    country_name = country_entry.get()
    


ctk.set_appearance_mode("dark")

main_window = ctk.CTk()
main_window.title("Login Page")
main_window.geometry("400x400")






country_label = ctk.CTkLabel(main_window, text="Country Name:")
country_label.pack(pady=10)
country_entry = ctk.CTkEntry(main_window)
country_entry.pack(pady=10)

country_info_button = ctk.CTkButton(main_window, text="Show Country Info", command=show_country_info)
country_info_button.pack(pady=20)

main_window.mainloop()
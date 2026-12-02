"""Tkinter desktop weather application using OpenWeatherMap."""
import os
import tkinter as tk
from tkinter import messagebox, ttk

import requests

API_URL = "https://api.openweathermap.org/data/2.5/weather"
TIMEOUT = 10


def fetch_weather(city: str, api_key: str) -> dict:
    response = requests.get(
        API_URL,
        params={"q": city, "appid": api_key, "units": "metric"},
        timeout=TIMEOUT,
    )
    if response.status_code == 404:
        raise ValueError("City not found. Check the spelling and try again.")
    response.raise_for_status()
    payload = response.json()

    main = payload.get("main", {})
    weather = payload.get("weather", [])
    wind = payload.get("wind", {})
    if not main or not weather:
        raise ValueError("The weather service returned incomplete data.")

    country = payload.get("sys", {}).get("country", "")
    return {
        "city": f'{payload.get("name", city)}, {country}'.strip(", "),
        "temperature": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "humidity": main.get("humidity"),
        "pressure": main.get("pressure"),
        "wind_speed": wind.get("speed"),
        "description": weather[0].get("description", "Unavailable").capitalize(),
    }


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Application")
        self.root.geometry("510x440")
        self.root.minsize(470, 410)
        self.root.configure(bg="#edf4fb")
        self.api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
        self.city_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Enter a city to view current weather.")
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", background="#edf4fb", foreground="#17324d",
                        font=("Segoe UI", 19, "bold"))
        style.configure("Muted.TLabel", background="#edf4fb", foreground="#52677d")
        style.configure("Card.TFrame", background="white")
        style.configure("Field.TLabel", background="white", foreground="#52677d")
        style.configure("Value.TLabel", background="white", foreground="#17324d",
                        font=("Segoe UI", 13, "bold"))

        outer = tk.Frame(self.root, bg="#edf4fb", padx=24, pady=20)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Weather Application", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Current conditions by city", style="Muted.TLabel").pack(
            anchor="w", pady=(2, 16)
        )

        search = tk.Frame(outer, bg="#edf4fb")
        search.pack(fill="x")
        self.city_entry = ttk.Entry(search, textvariable=self.city_var)
        self.city_entry.pack(side="left", fill="x", expand=True)
        self.city_entry.bind("<Return>", lambda _event: self.search_weather())
        self.search_button = ttk.Button(search, text="Search", command=self.search_weather)
        self.search_button.pack(side="left", padx=(8, 0))
        ttk.Button(search, text="Clear", command=self.clear).pack(side="left", padx=(6, 0))

        self.city_label = tk.Label(outer, text="No city selected", bg="#edf4fb",
                                   fg="#17324d", font=("Segoe UI", 14, "bold"))
        self.city_label.pack(anchor="w", pady=(20, 10))

        card = ttk.Frame(outer, style="Card.TFrame", padding=16)
        card.pack(fill="both", expand=True)
        self.values = {}
        fields = [
            ("Temperature", "temperature", "°C"),
            ("Feels like", "feels_like", "°C"),
            ("Humidity", "humidity", "%"),
            ("Pressure", "pressure", "hPa"),
            ("Wind speed", "wind_speed", "m/s"),
            ("Conditions", "description", ""),
        ]
        self.units = {key: unit for _, key, unit in fields}
        for i, (title, key, _unit) in enumerate(fields):
            cell = ttk.Frame(card, style="Card.TFrame", padding=7)
            cell.grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=5)
            ttk.Label(cell, text=title, style="Field.TLabel").pack(anchor="w")
            value = ttk.Label(cell, text="—", style="Value.TLabel")
            value.pack(anchor="w", pady=(4, 0))
            self.values[key] = value
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)
        ttk.Label(outer, textvariable=self.status_var, style="Muted.TLabel",
                  wraplength=450).pack(anchor="w", pady=(12, 0))
        self.city_entry.focus_set()

    def search_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showwarning("Missing city", "Please enter a city name.")
            self.city_entry.focus_set()
            return
        if not self.api_key:
            messagebox.showerror(
                "API key missing",
                "Set the OPENWEATHER_API_KEY environment variable. See README.md."
            )
            return

        self.search_button.config(state="disabled")
        self.status_var.set("Fetching current weather...")
        self.root.update_idletasks()
        try:
            data = fetch_weather(city, self.api_key)
            self.city_label.config(text=data["city"])
            for key, label in self.values.items():
                value = data.get(key)
                if value is None:
                    rendered = "Unavailable"
                elif isinstance(value, (int, float)):
                    rendered = f"{value:g} {self.units[key]}".strip()
                else:
                    rendered = str(value)
                label.config(text=rendered)
            self.status_var.set("Weather updated successfully.")
        except ValueError as exc:
            messagebox.showerror("Weather lookup", str(exc))
            self.status_var.set("Could not retrieve weather for that city.")
        except requests.exceptions.Timeout:
            messagebox.showerror("Timeout", "The weather service did not respond in time.")
            self.status_var.set("Request timed out.")
        except requests.exceptions.HTTPError as exc:
            messagebox.showerror("Weather service error", f"HTTP error: {exc}")
            self.status_var.set("Weather service error.")
        except requests.exceptions.RequestException:
            messagebox.showerror("Network error", "Check your internet connection and retry.")
            self.status_var.set("Network connection failed.")
        except (KeyError, TypeError):
            messagebox.showerror("Unexpected response", "The API returned unexpected data.")
            self.status_var.set("Could not read the weather response.")
        finally:
            self.search_button.config(state="normal")

    def clear(self):
        self.city_var.set("")
        self.city_label.config(text="No city selected")
        for label in self.values.values():
            label.config(text="—")
        self.status_var.set("Enter a city to view current weather.")
        self.city_entry.focus_set()


def main():
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

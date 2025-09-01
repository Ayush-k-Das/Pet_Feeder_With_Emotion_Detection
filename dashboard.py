import tkinter as tk
from tkinter import ttk
import csv
import os
import datetime

LOG_FILE = "feeder_log.csv"

class PetFeederDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("🐾 Pet Feeder Dashboard")
        self.root.geometry("800x500")  # Box-shaped
        self.root.resizable(True, True)  # Adjustable

        # Next feeding time label
        self.next_feed_label = tk.Label(self.root, text="Next Feeding Time: Not scheduled",
                                        font=("Arial", 14), fg="blue")
        self.next_feed_label.pack(pady=10)

        # Table
        columns = ("timestamp", "prediction", "confidence", "action")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=150, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Scrollbars
        scrollbar_y = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar_y.set)
        scrollbar_y.pack(side="right", fill="y")

        # Start refreshing
        self.refresh_logs()

    def refresh_logs(self):
        # Clear table
        for row in self.tree.get_children():
            self.tree.delete(row)

        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r") as f:
                reader = csv.reader(f)
                next(reader, None)  # Skip header
                rows = list(reader)

                # Update table
                for row in rows[-30:]:  # Show last 30 logs
                    ts, pred, conf, action = row
                    tag = "normal"
                    if "FEED" in action:
                        if "NO FEED" in action:
                            tag = "yellow"  # scheduled
                        else:
                            tag = "green"   # actual feed
                    elif "NO FEED" in action:
                        tag = "red"

                    self.tree.insert("", "end", values=row, tags=(tag,))

                # Update next feeding time label
                for row in reversed(rows):
                    action = row[3]
                    if "Next at" in action:
                        self.next_feed_label.config(text=f"Next Feeding Time: {action.split('Next at ')[-1]}")
                        break
                else:
                    self.next_feed_label.config(text="Next Feeding Time: Not scheduled")

        # Tag styles
        self.tree.tag_configure("green", background="#d4fcdc")
        self.tree.tag_configure("red", background="#fcd4d4")
        self.tree.tag_configure("yellow", background="#fcf7d4")

        # Refresh every 10s
        self.root.after(10000, self.refresh_logs)


if __name__ == "__main__":
    root = tk.Tk()
    app = PetFeederDashboard(root)
    root.mainloop()


import tkinter as tk
import os 
import datetime
from tkinter import ttk, filedialog, messagebox
import hashlib
import sqlite3



class ForensicsGUI:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Digital Forensic Investigation Toolkit")

        window_width = 1000
        window_height = 600
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.root.resizable(False,False)

        self.evidence_files = []
        
        self.hash_database = {}
        
        self.investigation_log = []
        
        self.setup_database()

        self.build_gui()
    
    
    def setup_database(self):
        
        
        database_path = os.path.join(os.path.dirname(__file__), "forensics.db")
        

        self.connection = sqlite3.connect(database_path)
        
        self.connection.execute("PRAGMA foreign_keys = ON")
        
        self.cursor = self.connection.cursor()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS evidence_hashes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT UNIQUE,
                file_name TEXT,
                md5 TEXT,
                sha256 TEXT,
                first_added TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS investigation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT,
                action TEXT,
                timestamp TEXT
            )
        """)

        self.connection.commit()
        
        
    def build_gui(self):

        # ===========================
        # Title
        # ===========================

        title = tk.Label(
            self.root,
            text="DIGITAL FORENSIC INVESTIGATION TOOLKIT",
            font=("Arial", 16, "bold")
        )

        title.pack(pady=5)

        
        # ===========================
        # Main Layout
        # ===========================

        main_frame = tk.Frame(self.root)

        main_frame.pack(fill="both", expand=True)

        ######################################
        # LEFT PANEL
        ######################################

        left = ttk.LabelFrame(main_frame, text="Evidence Files")

        left.pack(side="left", fill="y", padx=10, pady=10)

        self.evidence_list = tk.Listbox(left, width=25, height=18)

        self.evidence_list.pack(padx=10, pady=10)
        
        self.evidence_list.bind("<<ListboxSelect>>", self.on_file_select)

        self.add_btn = tk.Button(
            left,
            text="Add Evidence",
            width=20,
            command = self.add_evidence
        )

        self.add_btn.pack(pady=5)

        self.remove_btn = tk.Button(
            left,
            text="Remove",
            width=20,
            command = self.remove_evidence
        )

        self.remove_btn.pack()

        ######################################
        # RIGHT PANEL
        ######################################

        right = ttk.LabelFrame(main_frame, text="Investigation")

        right.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        button_frame = tk.Frame(right)

        button_frame.pack(fill="x", pady=10)

        buttons = [

            ("Metadata", self.show_metadata),
            
            ("Hashes", self.calculate_hashes),

            ("Verify Integrity", self.verify_integrity),

            ("Timeline", self.show_timeline),

            ("Generate Report", self.generate_report),
            
            ("Clear Output", self.clear_output),
            
            ("View Log", self.show_log)

        ]
        for text, command in buttons:

          b = tk.Button(
            button_frame,
            text=text,
            width=12,
            command=command
          )

          b.pack(side="left", padx=5)

        

        self.output = tk.Text(
            right,
            wrap="word",
            font=("Consolas", 10)
        )

        self.output.pack(fill="both", expand=True, padx=10, pady=10)

        ######################################
        # Status Bar
        ######################################

        self.status = tk.Label(
            self.root,
            text="Ready",
            relief="sunken",
            anchor="w"
        )

        self.status.pack(fill="x")
     
    def add_evidence(self):
        files = filedialog.askopenfilenames(
           title="Select Evidence Files"
        )
        if not files:
            return
        for file in files:

            if file in self.evidence_files:
                messagebox.showinfo(
                    "Duplicate Evidence",
                    f"{os.path.basename(file)} has already been added"
                )
                continue

            self.evidence_files.append(file)

            filename = os.path.basename(file)

            self.evidence_list.insert(tk.END, filename)
                
            self.add_log(f"Evidence Added: {os.path.basename(file)}")

        self.status.config(
            text=f"{len(self.evidence_files)} evidence file(s) loaded."
        )
                


    def remove_evidence(self):

      selected = self.evidence_list.curselection()

      if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select an evidence file."
        )
        return

      index = selected[0]
      
      filename = os.path.basename(self.evidence_files[index])

      self.evidence_list.delete(index)

      del self.evidence_files[index]
      
      self.add_log(f"Evidence Removed: {filename}")

      self.status.config(
        text=f"{len(self.evidence_files)} evidence file(s) loaded."
      )
      
    def show_metadata(self):
      selected = self.evidence_list.curselection()
      if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select an evidence file."
        )
        return
      filepath = self.evidence_files[selected[0]]
      try:
        stats = os.stat(filepath)
        filename = os.path.basename(filepath)
        extension = os.path.splitext(filepath)[1]
        size_bytes = os.path.getsize(filepath)
        if size_bytes < 1024:
           size = f"{size_bytes} Bytes"
        elif size_bytes < 1024 * 1024:
           size = f"{size_bytes / 1024:.2f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
           size = f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
           size = f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
        created = datetime.datetime.fromtimestamp(stats.st_ctime)
        modified = datetime.datetime.fromtimestamp(stats.st_mtime)
        accessed = datetime.datetime.fromtimestamp(stats.st_atime)
        readonly = not os.access(filepath, os.W_OK)
        hidden = filename.startswith(".")

        self.output.delete("1.0", tk.END)

        self.output.insert(
            tk.END,
            "=========================================\n"
            "          FILE METADATA\n"
            "=========================================\n\n"
            f"File Name      : {filename}\n"
            f"Extension      : {extension}\n"
            f"Full Path      : {filepath}\n"
            f"Size           : {size}\n\n"
            f"Created        : {created}\n"
            f"Modified       : {modified}\n"
            f"Accessed       : {accessed}\n\n"
            f"Read Only      : {'Yes' if readonly else 'No'}\n"
            f"Hidden         : {'Yes' if hidden else 'No'}\n"
            "\n=========================================\n"
        )

        self.status.config(text="Metadata extracted successfully.")
        self.add_log(f"Metadata Analysed: {filename}")

      except Exception as e:
        messagebox.showerror("Error", str(e))
    
    
    
    def calculate_hashes(self):
        selected = self.evidence_list.curselection()
        
        if not selected: 
            messagebox.showwarning(
                "No Selection",
                "Please select an evidence file"
            )
            return
        filepath = self.evidence_files[selected[0]]
        
        try: 
            md5 = hashlib.md5()
            sha256 = hashlib.sha256()
            
            with open(filepath, "rb") as file:
                while True: 
                    chunk = file.read (4096)
                    
                    if not chunk:
                        break
                    
                    md5.update(chunk)
                    sha256.update(chunk)

                
                
            md5_hash = md5.hexdigest()
            sha256_hash = sha256.hexdigest()
           
            self.cursor.execute("""
                SELECT md5, sha256
                FROM evidence_hashes
                WHERE file_path = ?
            """, (filepath,))

            stored_hash = self.cursor.fetchone()
            
            

            if stored_hash is None:
   
                self.cursor.execute("""
                    INSERT INTO evidence_hashes
                    (file_path, file_name, md5, sha256, first_added)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    filepath,
                    os.path.basename(filepath),
                    md5_hash,
                    sha256_hash,
                    datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))

                self.connection.commit()

                display_md5 = md5_hash
                display_sha256 = sha256_hash

                self.add_log(f"Original hashes stored: {os.path.basename(filepath)}")

            else:
    # File already exists in the database
                display_md5 = stored_hash[0]
                display_sha256 = stored_hash[1]

                self.add_log(f"Original hashes loaded: {os.path.basename(filepath)}")
 
            self.hash_database[filepath] = {
                "MD5": display_md5,
                "SHA256": display_sha256
            }
            self.output.delete("1.0", tk.END)
            self.output.insert(
                tk.END,
                "=========================================\n"
                "         HASH ANALYSIS\n"
                "=========================================\n\n"
                f"File : {os.path.basename(filepath)}\n\n"
                f"MD5\n\n{display_md5}\n\n"
                f"SHA256\n\n{display_sha256}\n"
                "\n=========================================\n"
            )
            self.status.config(text="Hashes calculated successfully.")
            self.add_log(f"Hashes Generated: {os.path.basename(filepath)}")
            
        except Exception as e:
            messagebox.showerror("Error", str(e)) 
    
    def verify_integrity(self):
        selected = self.evidence_list.curselection()
        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select an evidence file."
            )
            return
        filepath = self.evidence_files[selected[0]]
        # Get the original SHA-256 from the database
        self.cursor.execute("""
            SELECT sha256
            FROM evidence_hashes
            WHERE file_path = ?
        """, (filepath,))

        result = self.cursor.fetchone()

        if result is None:
            messagebox.showwarning(
               "Hash Not Found",
               "Please calculate the hash first."
            )
            return

        original_hash = result[0] 
        try:
            sha256 = hashlib.sha256()

            with open(filepath, "rb") as file:
                while True:
                    chunk = file.read(4096)

                    if not chunk:
                        break

                    sha256.update(chunk)
            current_hash = sha256.hexdigest()
            
            self.output.delete("1.0", tk.END)
            self.output.insert(
                tk.END,
                "=========================================\n"
                "      EVIDENCE INTEGRITY CHECK\n"
                "=========================================\n\n"
                f"File Name : {os.path.basename(filepath)}\n\n"
                f"Original SHA-256:\n{original_hash}\n\n"
                f"Current SHA-256:\n{current_hash}\n\n"
            )
            
            if current_hash == original_hash:
                self.output.insert(
                    tk.END,
                    "STATUS:\n"
                    "✓ Evidence Integrity VERIFIED\n"
                )

                self.status.config(text="Evidence integrity verified.")
                self.add_log(f"Integrity Verified: {os.path.basename(filepath)}")

            else:
                self.output.insert(
                    tk.END,
                    "STATUS:\n"
                    "⚠ WARNING: Evidence has been modified or corrupted.\n"
                )

                self.status.config(text="Integrity check failed.")
                self.add_log(f"Integrity FAILED: {os.path.basename(filepath)}")

        except Exception as e:
            messagebox.showerror("Error", str(e))   
    
    def show_timeline(self):
        selected = self.evidence_list.curselection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select an evidence file."
            )
            return

        filepath = self.evidence_files[selected[0]]

        try:
            stats = os.stat(filepath)

            created = datetime.datetime.fromtimestamp(stats.st_ctime)
            modified = datetime.datetime.fromtimestamp(stats.st_mtime)
            accessed = datetime.datetime.fromtimestamp(stats.st_atime)

            self.output.delete("1.0", tk.END)

            self.output.insert(
                tk.END,
                "=========================================\n"
                "          FILE TIMELINE\n"
                "=========================================\n\n"
                f"Evidence File\n"
                f"{os.path.basename(filepath)}\n\n"

                f"Creation Time\n"
                f"----------------------------------------\n"
                f"{created}\n\n"

                f"Modification Time\n"
                f"----------------------------------------\n"
                f"{modified}\n\n"

                f"Last Access Time\n"
                f"----------------------------------------\n"
                f"{accessed}\n\n"

                "Timeline Analysis\n"
                "----------------------------------------\n"
            )

            if modified > created:
                self.output.insert(
                    tk.END,
                    "✔ File was modified after creation.\n"
                )

            if accessed >= modified:
                self.output.insert(
                    tk.END,
                    "✔ File has been accessed.\n"
                )

            if modified < created:
                self.output.insert(
                    tk.END,
                    "⚠ Warning: Modification time is earlier than creation time.\n"
                )

            self.output.insert(
                tk.END,
                "\n=========================================\n"
            )

            self.status.config(text="Timeline analysis completed.")
            self.add_log(f"Timeline Analysed: {os.path.basename(filepath)}")

        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    
    def generate_report(self):
        if not self.evidence_files:
            messagebox.showwarning(
                "No Evidence",
                "Please add an evidence file before generating a report."
            )
            return
        
        selected = self.evidence_list.curselection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select an evidence file."
            )
            return

        filepath = self.evidence_files[selected[0]]

        try:
            stats = os.stat(filepath)

            filename = os.path.basename(filepath)
            extension = os.path.splitext(filepath)[1]

            size = os.path.getsize(filepath) / (1024 * 1024)

            created = datetime.datetime.fromtimestamp(stats.st_ctime)
            modified = datetime.datetime.fromtimestamp(stats.st_mtime)
            accessed = datetime.datetime.fromtimestamp(stats.st_atime)

            # Get original hashes from the database
            self.cursor.execute("""
                SELECT md5, sha256
                FROM evidence_hashes
                WHERE file_path = ?
            """, (filepath,))

            hash_record = self.cursor.fetchone()

            if hash_record:
                md5_hash = hash_record[0]
                sha256_hash = hash_record[1]
            else:
                md5_hash = "Not Calculated"
                sha256_hash = "Not Calculated"

            integrity = "NOT VERIFIED"

            if hash_record:
                sha256 = hashlib.sha256()

                with open(filepath, "rb") as file:
                    while True:
                        chunk = file.read(4096)

                        if not chunk:
                            break

                        sha256.update(chunk)

                if sha256.hexdigest() == sha256_hash:
                    integrity = "VERIFIED"
                else:
                    integrity = "FAILED"

            save_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text Files", "*.txt")],
                title="Save Investigation Report"
            )

            if not save_path:
                return

            with open(save_path, "w", encoding="utf-8") as report:
                report.write("INVESTIGATION HISTORY\n")
                report.write("-" * 55 + "\n")

                self.cursor.execute("""
                    SELECT timestamp, action
                    FROM investigation_logs
                    WHERE file_path = ?
                    ORDER BY id
                """, (filepath,))

                logs = self.cursor.fetchall()

                if logs:
                    for timestamp, action in logs:
                        report.write(f"[{timestamp}] {action}\n")
                else:
                    report.write("No investigation history available.\n")

                report.write("\n")

                report.write("=" * 55 + "\n")
                report.write("DIGITAL FORENSIC INVESTIGATION REPORT\n")
                report.write("=" * 55 + "\n\n")

                report.write(
                    f"Generated : {datetime.datetime.now()}\n\n"
                )

                report.write("EVIDENCE INFORMATION\n")
                report.write("-" * 55 + "\n")

                report.write(f"File Name      : {filename}\n")
                report.write(f"Extension      : {extension}\n")
                report.write(f"Full Path      : {filepath}\n")
                report.write(f"Size           : {size:.2f} MB\n\n")

                report.write("METADATA\n")
                report.write("-" * 55 + "\n")

                report.write(f"Created        : {created}\n")
                report.write(f"Modified       : {modified}\n")
                report.write(f"Accessed       : {accessed}\n\n")

                report.write("HASH VALUES\n")
                report.write("-" * 55 + "\n")

                report.write(f"MD5            : {md5_hash}\n\n")
                report.write(f"SHA-256        : {sha256_hash}\n\n")

                report.write("INTEGRITY CHECK\n")
                report.write("-" * 55 + "\n")

                report.write(f"Status         : {integrity}\n\n")

                report.write("TIMELINE SUMMARY\n")
                report.write("-" * 55 + "\n")

                if modified > created:
                    report.write("✓ File modified after creation.\n")

                if accessed >= modified:
                    report.write("✓ File accessed.\n")

                report.write("\n")
                report.write("=" * 55 + "\n")
                report.write("END OF REPORT\n")
                report.write("=" * 55 + "\n")

            messagebox.showinfo(
                "Success",
                "Investigation report generated successfully."
            )

            self.status.config(text="Report generated successfully.")
            self.add_log("Investigation Report Generated")

        except Exception as e:
            messagebox.showerror("Error", str(e))
            
            
    def on_file_select(self, event):
        self.output.delete("1.0", tk.END)
        self.status.config(text="File selected. Choose an analysis option.")
    
    
    def clear_output(self):
        self.output.delete("1.0", tk.END)
        self.status.config(text="Output cleared.") 
        self.add_log("Output window cleared.")
        
    def add_log(self, action):
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        log_entry = f"[{current_time}] {action}"

        self.investigation_log.append(log_entry)
        

        selected = self.evidence_list.curselection()

        if selected:
            file_path = self.evidence_files[selected[0]]
        else:
            file_path = ""

        self.cursor.execute("""
            INSERT INTO investigation_logs
            (file_path, action, timestamp)
            VALUES (?, ?, ?)
        """, (
            file_path,
            action,
            current_time
        ))

        self.connection.commit()
        
        
    def show_log(self):

        self.output.delete("1.0", tk.END)

        self.output.insert(
            tk.END,
            "=========================================\n"
            "      INVESTIGATION LOG\n"
            "=========================================\n\n"
        )

        selected = self.evidence_list.curselection()

        if selected:

            filepath = self.evidence_files[selected[0]]

            self.cursor.execute("""
                SELECT timestamp, action
                FROM investigation_logs
                WHERE file_path = ?
                ORDER BY id
            """, (filepath,))

        else:

            self.cursor.execute("""
                SELECT timestamp, action
                FROM investigation_logs
                ORDER BY id
            """)

        logs = self.cursor.fetchall()

        if not logs:
            self.output.insert(
                tk.END,
                "No investigation activities recorded.\n"
            )
        else:
            for timestamp, action in logs:
                self.output.insert(
                    tk.END,
                    f"[{timestamp}] {action}\n"
            )

        if selected:
            title = f"INVESTIGATION LOG - {os.path.basename(filepath)}"
        else:
            title = "ALL INVESTIGATION LOGS"

        self.output.insert(
            tk.END,
            "=========================================\n"
            f"{title.center(41)}\n"
            "=========================================\n\n"
        )
    
    def run(self):

        self.root.mainloop()
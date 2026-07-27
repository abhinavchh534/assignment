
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

def add_log(self, action):
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        log_entry = f"[{current_time}] {action}"

        self.investigation_log.append(log_entry)
def show_log(self):

        self.output.delete("1.0", tk.END)

        self.output.insert(
            tk.END,
            "=========================================\n"
            "      INVESTIGATION LOG\n"
            "=========================================\n\n"
        )

        if not self.investigation_log:
            self.output.insert(tk.END, "No investigation activities recorded.\n")
        else:
            for entry in self.investigation_log:
                self.output.insert(tk.END, entry + "\n")

        self.output.insert(
            tk.END,
            "\n=========================================\n"
        )

        self.status.config(text="Investigation log displayed.")
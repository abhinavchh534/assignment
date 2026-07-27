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

            md5_hash = "Not Calculated"
            sha256_hash = "Not Calculated"

            if filepath in self.hash_database:
                md5_hash = self.hash_database[filepath]["MD5"]
                sha256_hash = self.hash_database[filepath]["SHA256"]

            integrity = "NOT VERIFIED"

            if filepath in self.hash_database:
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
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
            
            self.hash_database[filepath] = {
                "MD5": md5_hash,
                "SHA256": sha256_hash
            }
            self.output.delete("1.0", tk.END)
            self.output.insert(
                tk.END,
                "=========================================\n"
                "         HASH ANALYSIS\n"
                "=========================================\n\n"
                f"File : {os.path.basename(filepath)}\n\n"
                f"MD5\n\n{md5_hash}\n\n"
                f"SHA256\n\n{sha256_hash}\n"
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
        if filepath not in self.hash_database:
            messagebox.showwarning(
                "Hash Not Found",
                "Please calculate the hashes first."
            )
            return
        try:
            sha256 = hashlib.sha256()

            with open(filepath, "rb") as file:
                while True:
                    chunk = file.read(4096)

                    if not chunk:
                        break

                    sha256.update(chunk)
            current_hash = sha256.hexdigest()
            original_hash = self.hash_database[filepath]["SHA256"]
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
    
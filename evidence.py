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
import os
import sys
import tkinter as tk
from tkinter import filedialog

class CSVChipVisualizer:
    @staticmethod
    def select_file():
        print("select_file called")
        start_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        root = tk.Tk()
        root.withdraw()
        root.lift()
        root.attributes('-topmost', True)
        root.after(100, root.attributes, '-topmost', False)

        file_path = filedialog.askopenfilename(
            parent=root,
            initialdir=start_dir,
            title="Select .CSV file",
            filetypes=[("CSV Files", "*.csv"), ("All files", "*.*")]
        )
        root.destroy()
        return file_path

if __name__ == "__main__":
    final_path = CSVChipVisualizer.select_file()
    print("Returned:", final_path)

import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import os

class ToDoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do List Manager")
        self.root.geometry("600x500")
        self.root.configure(bg="#FFB6C1")  # Light pink background
        
        # Set icon (you can change this to your own icon file)
        try:
            self.root.iconbitmap('todo.ico')
        except:
            pass
        
        # Load or initialize tasks
        self.tasks = self.load_tasks()
        
        # Custom fonts
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        self.task_font = font.Font(family="Arial", size=12)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg="#FF69B4", height=80)  # Hot pink
        title_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        title_label = tk.Label(title_frame, text="✓ To-Do List Manager", 
                              font=self.title_font, bg="#FF69B4", fg="white")
        title_label.pack(pady=20)
        
        # Main container
        main_container = tk.Frame(self.root, bg="#FFF0F5")  # Lavender blush
        main_container.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Input Frame
        input_frame = tk.Frame(main_container, bg="#FFF0F5")
        input_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(input_frame, text="New Task:", font=self.task_font, 
                bg="#FFF0F5").pack(side="left", padx=(0, 10))
        
        self.task_entry = tk.Entry(input_frame, font=self.task_font, width=40)
        self.task_entry.pack(side="left", padx=(0, 10))
        self.task_entry.bind("<Return>", lambda e: self.add_task())
        
        # Priority dropdown
        tk.Label(input_frame, text="Priority:", font=self.task_font, 
                bg="#FFF0F5").pack(side="left", padx=(20, 5))
        
        self.priority_var = tk.StringVar(value="Medium")
        priority_combo = ttk.Combobox(input_frame, textvariable=self.priority_var, 
                                     values=["Low", "Medium", "High"], width=10)
        priority_combo.pack(side="left")
        
        # Add button
        add_btn = tk.Button(input_frame, text="Add Task", command=self.add_task,
                           bg="#FF1493", fg="white", font=self.task_font,  # Deep pink
                           padx=20, cursor="hand2")
        add_btn.pack(side="left", padx=(20, 0))
        
        # Scrollable Task Frame
        self.task_canvas = tk.Canvas(main_container, bg="#FFF0F5", highlightthickness=0)
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=self.task_canvas.yview)
        self.scrollable_frame = tk.Frame(self.task_canvas, bg="#FFF0F5")
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.task_canvas.configure(scrollregion=self.task_canvas.bbox("all"))
        )
        
        self.task_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.task_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.task_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Button Frame
        button_frame = tk.Frame(main_container, bg="#FFF0F5")
        button_frame.pack(fill="x", pady=(10, 0))
        
        # Clear All button
        clear_btn = tk.Button(button_frame, text="Clear All", 
                             command=self.clear_all_tasks,
                             bg="#B22222", fg="white",  # Firebrick
                             font=self.task_font, padx=15,
                             cursor="hand2")
        clear_btn.pack(side="left")
        
        # Status bar
        self.status_bar = tk.Label(self.root, text="Ready", bg="#FFB6C1",  # Light pink
                                  anchor="w", font=("Arial", 10))
        self.status_bar.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
        
        # Load existing tasks
        self.update_tasks()
        
    def add_task(self):
        task_text = self.task_entry.get().strip()
        if not task_text:
            messagebox.showwarning("Warning", "Please enter a task!")
            return
            
        priority = self.priority_var.get()
        task = {
            "text": task_text,
            "priority": priority,
            "completed": False,
            "priority_order": {"Low": 1, "Medium": 2, "High": 3}[priority]
        }
        
        self.tasks.append(task)
        self.task_entry.delete(0, tk.END)
        self.update_tasks()
        self.save_tasks()
        self.status_bar.config(text=f"Task added: {task_text}")
        
    def update_tasks(self):
        # Clear the scrollable frame
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Add tasks as checkboxes with remove buttons
        for i, task in enumerate(self.tasks):
            # Frame for each task
            task_frame = tk.Frame(self.scrollable_frame, bg="#FFF0F5")
            task_frame.pack(fill="x", padx=5, pady=2)
            
            # Checkbox
            var = tk.BooleanVar(value=task["completed"])
            checkbox = tk.Checkbutton(task_frame, text=f"{task['text']} [{task['priority']}]", 
                                     variable=var, font=self.task_font, bg="#FFF0F5",
                                     command=lambda idx=i, v=var: self.toggle_complete(idx, v))
            checkbox.pack(side="left", fill="x", expand=True)
            
            # Set color based on priority and completion
            priority_color = {
                "High": "#FF5252",
                "Medium": "#FF9800",
                "Low": "#4CAF50"
            }[task["priority"]]
            if task["completed"]:
                checkbox.config(fg="#757575")
            else:
                checkbox.config(fg=priority_color)
            
            # Remove button
            remove_btn = tk.Button(task_frame, text="X", command=lambda idx=i: self.remove_task(idx),
                                  bg="#DC143C", fg="white", font=("Arial", 10), padx=5,
                                  cursor="hand2")
            remove_btn.pack(side="right")
                
        # Update status bar
        total = len(self.tasks)
        completed = sum(1 for task in self.tasks if task["completed"])
        self.status_bar.config(text=f"Tasks: {total} | Completed: {completed} | Pending: {total - completed}")
        
    def remove_task(self, index):
        removed_task = self.tasks.pop(index)
        self.update_tasks()
        self.save_tasks()
        self.status_bar.config(text=f"Task removed: {removed_task['text']}")
            
    def clear_all_tasks(self):
        if not self.tasks:
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all tasks?"):
            self.tasks.clear()
            self.update_tasks()
            self.save_tasks()
            self.status_bar.config(text="All tasks cleared")
            
    def toggle_complete(self, index, var):
        self.tasks[index]["completed"] = var.get()
        self.update_tasks()
        self.save_tasks()
        
        status = "completed" if self.tasks[index]["completed"] else "marked as incomplete"
        self.status_bar.config(text=f"Task {status}: {self.tasks[index]['text']}")
        
    def save_tasks(self):
        try:
            with open("todo_tasks.json", "w") as f:
                json.dump(self.tasks, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save tasks: {str(e)}")
            
    def load_tasks(self):
        try:
            if os.path.exists("todo_tasks.json"):
                with open("todo_tasks.json", "r") as f:
                    tasks = json.load(f)
                    # Ensure all tasks have the priority_order field
                    for task in tasks:
                        if "priority_order" not in task:
                            task["priority_order"] = {"Low": 1, "Medium": 2, "High": 3}[task.get("priority", "Medium")]
                    return tasks
        except Exception as e:
            print(f"Error loading tasks: {e}")
        return []
        
    def run(self):
        self.root.mainloop()

def main():
    root = tk.Tk()
    app = ToDoApp(root)
    app.run()

if __name__ == "__main__":
    main()






    
